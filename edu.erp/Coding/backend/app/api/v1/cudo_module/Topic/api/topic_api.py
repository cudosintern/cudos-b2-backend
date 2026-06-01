from datetime import date
from typing import Dict, List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from app.api.v1.cudo_module.Topic.schema.topic_schema import (
    TopicCreate,
    TopicInDB,
    TopicUpdate,
)
from app.core.database import get_db
from app.db.models import CudosDeliveryMethod, CudosTopic, CudosTopicDeliveryMethod, CurriculumDeliveryMethod, CudosWorkflowState
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnException, returnSuccess

router = APIRouter(
    tags=["Topic"],
    dependencies=[Depends(get_current_user)],
)


def _resolve_initial_state_id(db: Session) -> Optional[int]:
    candidate_names = (
        "draft",
        "created",
        "pending",
        "active",
        "initiated",
    )

    exact_match = (
        db.query(CudosWorkflowState)
        .filter(
            (func.lower(CudosWorkflowState.status).in_(candidate_names))
            | (func.lower(func.coalesce(CudosWorkflowState.alias_name, "")).in_(candidate_names))
        )
        .order_by(CudosWorkflowState.state_id.asc())
        .first()
    )
    if exact_match:
        return exact_match.state_id

    partial_match = (
        db.query(CudosWorkflowState)
        .filter(
            (func.lower(CudosWorkflowState.status).like("%draft%"))
            | (func.lower(func.coalesce(CudosWorkflowState.alias_name, "")).like("%draft%"))
            | (func.lower(CudosWorkflowState.status).like("%pend%"))
            | (func.lower(func.coalesce(CudosWorkflowState.alias_name, "")).like("%pend%"))
            | (func.lower(CudosWorkflowState.status).like("%active%"))
            | (func.lower(func.coalesce(CudosWorkflowState.alias_name, "")).like("%active%"))
        )
        .order_by(CudosWorkflowState.state_id.asc())
        .first()
    )
    if partial_match:
        return partial_match.state_id

    first_row = db.query(CudosWorkflowState).order_by(CudosWorkflowState.state_id.asc()).first()
    return first_row.state_id if first_row else None


def _sanitize_state_id(db: Session, requested_state_id: Optional[int]) -> Optional[int]:
    if requested_state_id is not None:
        exists = (
            db.query(CudosWorkflowState.state_id)
            .filter(CudosWorkflowState.state_id == requested_state_id)
            .first()
        )
        if exists:
            return requested_state_id
    return _resolve_initial_state_id(db)

def _normalize_delivery_method_names(
    db: Session,
    delivery_methods: List[str],
) -> List[str]:
    cleaned: List[str] = []
    numeric_ids: List[int] = []

    for value in delivery_methods:
        if value is None:
            continue

        if isinstance(value, int):
            numeric_ids.append(value)
            continue

        normalized = str(value).strip()
        if not normalized:
            continue

        if normalized.isdigit():
            numeric_ids.append(int(normalized))
            continue

        if normalized not in cleaned:
            cleaned.append(normalized)

    if numeric_ids:
        rows = (
            db.query(CudosDeliveryMethod)
            .filter(CudosDeliveryMethod.delivery_mtd_id.in_(numeric_ids))
            .all()
        )
        for row in rows:
            name = (row.delivery_mtd_name or "").strip()
            if name and name not in cleaned:
                cleaned.append(name)

    return cleaned


def _ensure_curriculum_delivery_methods(
    db: Session,
    academic_batch_id: int,
    crs_id: int,
    delivery_methods: List[str],
    user_id: Optional[int],
) -> Dict[str, int]:
    cleaned = _normalize_delivery_method_names(db, delivery_methods)

    if not cleaned:
        return {}

    rows = (
        db.query(CurriculumDeliveryMethod)
        .filter(
            CurriculumDeliveryMethod.crs_id == crs_id,
            CurriculumDeliveryMethod.delivery_mtd_name.in_(cleaned),
        )
        .all()
    )
    by_name = {
        (row.delivery_mtd_name or "").strip(): row.crclm_dm_id
        for row in rows
        if row.delivery_mtd_name
    }
    today = date.today()

    for name in cleaned:
        if name in by_name:
            continue
        row = CurriculumDeliveryMethod(
            academic_batch_id=academic_batch_id,
            crs_id=crs_id,
            delivery_mtd_name=name,
            created_by=user_id,
            created_date=today,
        )
        db.add(row)
        db.flush()
        by_name[name] = row.crclm_dm_id

    return by_name


def _sync_topic_delivery_methods(
    db: Session,
    topic_id: int,
    academic_batch_id: int,
    crs_id: int,
    delivery_methods: List[str],
    user_id: Optional[int],
):
    id_by_name = _ensure_curriculum_delivery_methods(
        db,
        academic_batch_id=academic_batch_id,
        crs_id=crs_id,
        delivery_methods=delivery_methods,
        user_id=user_id,
    )

    db.query(CudosTopicDeliveryMethod).filter(
        CudosTopicDeliveryMethod.topic_id == topic_id
    ).delete(synchronize_session=False)

    normalized_names = _normalize_delivery_method_names(db, delivery_methods)
    today = date.today()
    for name in normalized_names:
        delivery_id = id_by_name.get(name)
        if not delivery_id:
            continue
        db.add(
            CudosTopicDeliveryMethod(
                topic_id=topic_id,
                delivery_mtd_id=delivery_id,
                created_by=user_id,
                created_date=today,
            )
        )


def _get_topic_delivery_methods(db: Session, topic_ids: List[int]) -> Dict[int, List[str]]:
    if not topic_ids:
        return {}

    rows = (
        db.query(
            CudosTopicDeliveryMethod.topic_id,
            CurriculumDeliveryMethod.delivery_mtd_name,
        )
        .join(
            CurriculumDeliveryMethod,
            CurriculumDeliveryMethod.crclm_dm_id == CudosTopicDeliveryMethod.delivery_mtd_id,
            isouter=True,
        )
        .filter(CudosTopicDeliveryMethod.topic_id.in_(topic_ids))
        .all()
    )

    mapping: Dict[int, List[str]] = {}
    for topic_id, delivery_name in rows:
        if not delivery_name:
            continue
        mapping.setdefault(topic_id, []).append(delivery_name)
    return mapping


def _serialize_topic(
    row: CudosTopic,
    db: Session,
    delivery_methods: Optional[List[str]] = None,
    unit_name: Optional[str] = None,
):
    data = TopicInDB.model_validate(row).model_dump()
    data["delivery_methods"] = delivery_methods or []
    if unit_name is not None:
        data["unit"] = unit_name
    
    # Use raw SQL so this stays compatible with older/newer cudos_tlo_clo_map schemas.
    has_mapping = db.execute(
        text("SELECT 1 FROM cudos_tlo_clo_map WHERE topic_id = :topic_id LIMIT 1"),
        {"topic_id": row.topic_id},
    ).first() is not None
    data["mapping_status"] = "mapped" if has_mapping else "pending"
    
    return data


@router.get("/meta/delivery-methods")
def get_delivery_method_dropdown(db: Session = Depends(get_db)):
    try:
        rows = (
            db.query(CudosDeliveryMethod)
            .filter(CudosDeliveryMethod.status == 1)
            .order_by(CudosDeliveryMethod.delivery_mtd_name.asc())
            .all()
        )
        data = [
            {
                "delivery_mtd_id": row.delivery_mtd_id,
                "delivery_mtd_name": row.delivery_mtd_name,
            }
            for row in rows
        ]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching delivery methods: {str(e)}")


@router.get("/meta/units")
def get_topic_unit_dropdown(db: Session = Depends(get_db)):
    try:
        rows = db.execute(
            text("SELECT t_unit_id, t_unit_name FROM cudos_topic_unit ORDER BY t_unit_id ASC")
        ).fetchall()
        data = [{"value": row[0], "label": row[1]} for row in rows]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching topic units: {str(e)}")


@router.post("")
@router.post("/")
def create_topic(
    request: TopicCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
        duplicate = (
            db.query(CudosTopic)
            .filter(
                CudosTopic.academic_batch_id == request.academic_batch_id,
                CudosTopic.semester_id == request.semester_id,
                CudosTopic.crs_id == request.crs_id,
                CudosTopic.t_unit_id == request.t_unit_id,
                func.lower(CudosTopic.topic_title) == func.lower(request.topic_title.strip()),
                (CudosTopic.state_id.is_(None)) | (CudosTopic.state_id != 0),
            )
            .first()
        )
        if duplicate:
            return returnException("Topic already exists for selected Unit / Batch / Semester / Course")

        payload = request.model_dump()
        delivery_methods = payload.pop("delivery_methods", [])
        payload["topic_title"] = payload["topic_title"].strip()
        payload["state_id"] = _sanitize_state_id(db, payload.get("state_id"))

        topic = CudosTopic(
            **payload,
            created_by=user_id,
            created_date=date.today(),
        )
        db.add(topic)
        db.flush()
        _sync_topic_delivery_methods(
            db,
            topic_id=topic.topic_id,
            academic_batch_id=topic.academic_batch_id,
            crs_id=topic.crs_id,
            delivery_methods=delivery_methods,
            user_id=user_id,
        )
        db.commit()
        db.refresh(topic)
        return returnSuccess(
            _serialize_topic(topic, db, delivery_methods=delivery_methods),
            message="Topic created successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error creating topic: {str(e)}")


@router.get("")
@router.get("/")
def list_topics(
    db: Session = Depends(get_db),
    academic_batch_id: Optional[int] = None,
    semester_id: Optional[int] = None,
    crs_id: Optional[int] = None,
    t_unit_id: Optional[int] = None,
    category_id: Optional[int] = None,
    search: Optional[str] = Query(default=None),
    include_inactive: bool = False,
):
    try:
        query = db.query(CudosTopic)

        if not include_inactive:
            query = query.filter((CudosTopic.state_id.is_(None)) | (CudosTopic.state_id != 0))
        if academic_batch_id is not None:
            query = query.filter(CudosTopic.academic_batch_id == academic_batch_id)
        if semester_id is not None:
            query = query.filter(CudosTopic.semester_id == semester_id)
        if crs_id is not None:
            query = query.filter(CudosTopic.crs_id == crs_id)
        if t_unit_id is not None:
            query = query.filter(CudosTopic.t_unit_id == t_unit_id)
        if category_id is not None:
            query = query.filter(CudosTopic.category_id == category_id)
        if search:
            term = f"%{search.strip()}%"
            query = query.filter(
                func.lower(CudosTopic.topic_title).like(func.lower(term))
                | func.lower(CudosTopic.topic_code).like(func.lower(term))
            )

        rows = query.order_by(CudosTopic.topic_id.asc()).all()
        topic_ids = [row.topic_id for row in rows]
        delivery_methods_by_topic = _get_topic_delivery_methods(db, topic_ids)
        unit_rows = db.execute(text("SELECT t_unit_id, t_unit_name FROM cudos_topic_unit")).fetchall()
        units = {row[0]: row[1] for row in unit_rows}
        data = [
            _serialize_topic(
                row,
                db,
                delivery_methods=delivery_methods_by_topic.get(row.topic_id, []),
                unit_name=units.get(row.t_unit_id),
            )
            for row in rows
        ]

        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching topics: {str(e)}")


@router.get("/{topic_id}")
def get_topic_by_id(topic_id: int, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosTopic).filter(CudosTopic.topic_id == topic_id).first()
        if row is None:
            return returnException("Topic not found")
        delivery_methods = _get_topic_delivery_methods(db, [row.topic_id]).get(row.topic_id, [])
        return returnSuccess(_serialize_topic(row, db, delivery_methods=delivery_methods))
    except Exception as e:
        return returnException(f"Error fetching topic: {str(e)}")


@router.put("/{topic_id}")
def update_topic(
    topic_id: int,
    request: TopicUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
        topic = db.query(CudosTopic).filter(CudosTopic.topic_id == topic_id).first()
        if topic is None:
            return returnException("Topic not found")

        update_data = request.model_dump(exclude_unset=True)
        delivery_methods = update_data.pop("delivery_methods", None)
        if "topic_title" in update_data and update_data["topic_title"] is not None:
            update_data["topic_title"] = update_data["topic_title"].strip()

        if "topic_title" in update_data and update_data["topic_title"]:
            duplicate = (
                db.query(CudosTopic)
                .filter(
                    CudosTopic.topic_id != topic_id,
                    CudosTopic.academic_batch_id == update_data.get("academic_batch_id", topic.academic_batch_id),
                    CudosTopic.semester_id == update_data.get("semester_id", topic.semester_id),
                    CudosTopic.crs_id == update_data.get("crs_id", topic.crs_id),
                    CudosTopic.t_unit_id == update_data.get("t_unit_id", topic.t_unit_id),
                    func.lower(CudosTopic.topic_title) == func.lower(update_data["topic_title"]),
                    (CudosTopic.state_id.is_(None)) | (CudosTopic.state_id != 0),
                )
                .first()
            )
            if duplicate:
                return returnException("Another topic with same title already exists for selected context")

        for key, value in update_data.items():
            setattr(topic, key, value)

        topic.modified_by = user_id
        topic.modified_date = date.today()
        if delivery_methods is not None:
            _sync_topic_delivery_methods(
                db,
                topic_id=topic.topic_id,
                academic_batch_id=topic.academic_batch_id,
                crs_id=topic.crs_id,
                delivery_methods=delivery_methods,
                user_id=user_id,
            )

        db.commit()
        db.refresh(topic)
        return returnSuccess(
            _serialize_topic(
                topic,
                db,
                delivery_methods=delivery_methods
                if delivery_methods is not None
                else _get_topic_delivery_methods(db, [topic.topic_id]).get(topic.topic_id, []),
            ),
            message="Topic updated successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating topic: {str(e)}")


@router.delete("/{topic_id}")
def delete_topic(
    topic_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        topic = db.query(CudosTopic).filter(CudosTopic.topic_id == topic_id).first()
        if topic is None:
            return returnException("Topic not found")

        db.delete(topic)
        db.commit()
        return returnSuccess(None, message="Topic deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error deleting topic: {str(e)}")
