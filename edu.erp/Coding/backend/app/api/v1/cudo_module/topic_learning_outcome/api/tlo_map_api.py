from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy import bindparam, func, text
from sqlalchemy.orm import Session

from app.api.v1.cudo_module.topic_learning_outcome.schema.tlo_map_schema import (
    TloMapBulkSaveRequest,
    TloMapSubmitPublishRequest,
)
from app.api.v1.cudo_module.topic_learning_outcome.schema.tlo_schema import (
    TloCreate,
    TloInDB,
    TloUpdate,
)
from app.core.database import get_db
from app.db.models import CudosTlo, CudosTloCloMap, CudosTopic, CudosWorkflowState
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnException, returnSuccess

router = APIRouter(
    tags=["Topic Learning Outcome"],
    dependencies=[Depends(get_current_user)],
)


def _serialize_tlo(row: CudosTlo):
    return TloInDB(
        tlo_id=row.tlo_id,
        topic_id=row.topic_id,
        academic_batch_id=row.academic_batch_id,
        semester_id=row.semester_id,
        crs_id=row.crs_id,
        outcome=row.tlo_statement or "",
        bloom=row.bloom_level,
        delivery_method=row.delivery_method,
        delivery_approach=row.delivery_approach,
        code=row.tlo_code,
        created_by=row.created_by,
        modified_by=row.modified_by,
        created_date=row.created_date,
        modified_date=row.modified_date,
    ).model_dump()


def _resolve_publish_state_id(db: Session) -> int | None:
    candidate_names = (
        "published",
        "publish",
        "submitted for publish",
        "submit for publish",
        "submitted",
        "approved",
    )

    exact_match = (
        db.query(CudosWorkflowState)
        .filter(
            (func.lower(CudosWorkflowState.status).in_(candidate_names))
            | (func.lower(func.coalesce(CudosWorkflowState.alias_name, "")).in_(candidate_names))
        )
        .order_by(CudosWorkflowState.percent.desc(), CudosWorkflowState.state_id.asc())
        .first()
    )
    if exact_match:
        return exact_match.state_id

    partial_match = (
        db.query(CudosWorkflowState)
        .filter(
            (func.lower(CudosWorkflowState.status).like("%publish%"))
            | (func.lower(func.coalesce(CudosWorkflowState.alias_name, "")).like("%publish%"))
            | (func.lower(CudosWorkflowState.status).like("%approv%"))
            | (func.lower(func.coalesce(CudosWorkflowState.alias_name, "")).like("%approv%"))
            | (func.lower(CudosWorkflowState.status).like("%submit%"))
            | (func.lower(func.coalesce(CudosWorkflowState.alias_name, "")).like("%submit%"))
        )
        .order_by(CudosWorkflowState.percent.desc(), CudosWorkflowState.state_id.asc())
        .first()
    )
    if partial_match:
        return partial_match.state_id

    fallback_state = (
        db.query(CudosWorkflowState)
        .filter(CudosWorkflowState.state_id == 2)
        .first()
    )
    return fallback_state.state_id if fallback_state else None


def _tlo_map_columns(db: Session) -> set[str]:
    rows = db.execute(
        text(
            """
            SELECT COLUMN_NAME
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'cudos_tlo_clo_map'
            """
        )
    ).fetchall()
    return {row[0] for row in rows}


def _build_optional_equals(column: str, value_name: str, available_columns: set[str]) -> str:
    if column not in available_columns:
        return "1 = 1"
    return f"(({column} = :{value_name}) OR ({column} IS NULL AND :{value_name} IS NULL))"


def _mapping_row_to_dict(row, available_columns: set[str]) -> dict:
    data = {
        "tlo_map_id": row["tlo_map_id"],
        "tlo_id": row["tlo_id"],
        "clo_id": row["clo_id"],
        "outcome_element": row["outcome_element"] if "outcome_element" in available_columns else None,
        "pi": row["pi"] if "pi" in available_columns else None,
        "pi_codes": row["pi_codes"] if "pi_codes" in available_columns else None,
        "justification": row["justification"] if "justification" in available_columns else None,
        "academic_batch_id": row["academic_batch_id"],
        "semester_id": row["semester_id"],
        "crs_id": row["crs_id"],
        "topic_id": row["topic_id"],
    }
    if "state_id" in available_columns:
        data["state_id"] = row["state_id"]
    return data


@router.post("/save")
def save_tlo_co_map(
    request: TloMapBulkSaveRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
        today = date.today()
        available_columns = _tlo_map_columns(db)

        if "tlo_map_id" not in available_columns:
            return returnException("Table cudos_tlo_clo_map is not available in the current database schema")

        select_columns = [
            "tlo_map_id",
            "tlo_id",
            "clo_id",
            "academic_batch_id",
            "semester_id",
            "crs_id",
            "topic_id",
        ]
        for optional_column in ("outcome_element", "pi", "pi_codes", "justification", "state_id"):
            if optional_column in available_columns:
                select_columns.append(optional_column)

        existing_rows = db.execute(
            text(
                f"""
                SELECT {", ".join(select_columns)}
                FROM cudos_tlo_clo_map
                WHERE academic_batch_id = :academic_batch_id
                  AND ((semester_id = :semester_id) OR (semester_id IS NULL AND :semester_id IS NULL))
                  AND crs_id = :crs_id
                  AND topic_id = :topic_id
                """
            ),
            {
                "academic_batch_id": request.academic_batch_id,
                "semester_id": request.semester_id,
                "crs_id": request.crs_id,
                "topic_id": request.topic_id,
            },
        ).mappings().all()
        existing_by_id = {row["tlo_map_id"]: row for row in existing_rows}

        kept_ids = set()
        seen_keys = set()
        created_count = 0
        updated_count = 0

        for item in request.items:
            key = (item.tlo_id, item.clo_id, item.outcome_element, item.pi, item.pi_codes or "")
            if key in seen_keys:
                return returnException("Duplicate rows found in payload")
            seen_keys.add(key)

            tlo = (
                db.query(CudosTlo)
                .filter(
                    CudosTlo.tlo_id == item.tlo_id,
                    CudosTlo.topic_id == request.topic_id,
                    CudosTlo.academic_batch_id == request.academic_batch_id,
                    CudosTlo.semester_id == request.semester_id,
                    CudosTlo.crs_id == request.crs_id,
                    (CudosTlo.state_id.is_(None)) | (CudosTlo.state_id != 0),
                )
                .first()
            )
            if not tlo:
                return returnException(f"TLO {item.tlo_id} does not belong to selected topic context")

            if item.tlo_map_id:
                row = existing_by_id.get(item.tlo_map_id)
                if not row:
                    return returnException(f"tlo_map_id {item.tlo_map_id} does not belong to selected context")
                update_clauses = ["tlo_id = :tlo_id", "clo_id = :clo_id", "modified_by = :modified_by", "modified_date = :modified_date"]
                update_params = {
                    "tlo_map_id": item.tlo_map_id,
                    "tlo_id": item.tlo_id,
                    "clo_id": item.clo_id,
                    "modified_by": user_id,
                    "modified_date": today,
                }
                if "outcome_element" in available_columns:
                    update_clauses.append("outcome_element = :outcome_element")
                    update_params["outcome_element"] = item.outcome_element
                if "pi" in available_columns:
                    update_clauses.append("pi = :pi")
                    update_params["pi"] = item.pi
                if "pi_codes" in available_columns:
                    update_clauses.append("pi_codes = :pi_codes")
                    update_params["pi_codes"] = item.pi_codes
                if "justification" in available_columns:
                    update_clauses.append("justification = :justification")
                    update_params["justification"] = item.justification

                db.execute(
                    text(
                        f"""
                        UPDATE cudos_tlo_clo_map
                        SET {", ".join(update_clauses)}
                        WHERE tlo_map_id = :tlo_map_id
                        """
                    ),
                    update_params,
                )
                kept_ids.add(item.tlo_map_id)
                updated_count += 1
                continue

            duplicate_db = db.execute(
                text(
                    f"""
                    SELECT tlo_map_id
                    FROM cudos_tlo_clo_map
                    WHERE tlo_id = :tlo_id
                      AND clo_id = :clo_id
                      AND {_build_optional_equals("outcome_element", "outcome_element", available_columns)}
                      AND {_build_optional_equals("pi", "pi", available_columns)}
                      AND {_build_optional_equals("pi_codes", "pi_codes", available_columns)}
                      AND academic_batch_id = :academic_batch_id
                      AND ((semester_id = :semester_id) OR (semester_id IS NULL AND :semester_id IS NULL))
                      AND crs_id = :crs_id
                      AND topic_id = :topic_id
                    LIMIT 1
                    """
                ),
                {
                    "tlo_id": item.tlo_id,
                    "clo_id": item.clo_id,
                    "outcome_element": item.outcome_element,
                    "pi": item.pi,
                    "pi_codes": item.pi_codes,
                    "academic_batch_id": request.academic_batch_id,
                    "semester_id": request.semester_id,
                    "crs_id": request.crs_id,
                    "topic_id": request.topic_id,
                },
            ).mappings().first()
            if duplicate_db:
                kept_ids.add(duplicate_db["tlo_map_id"])
                continue

            insert_columns = [
                "tlo_id",
                "clo_id",
                "academic_batch_id",
                "semester_id",
                "crs_id",
                "topic_id",
                "created_by",
                "created_date",
            ]
            insert_values = [
                ":tlo_id",
                ":clo_id",
                ":academic_batch_id",
                ":semester_id",
                ":crs_id",
                ":topic_id",
                ":created_by",
                ":created_date",
            ]
            insert_params = {
                "tlo_id": item.tlo_id,
                "clo_id": item.clo_id,
                "academic_batch_id": request.academic_batch_id,
                "semester_id": request.semester_id,
                "crs_id": request.crs_id,
                "topic_id": request.topic_id,
                "created_by": user_id,
                "created_date": today,
            }
            if "outcome_element" in available_columns:
                insert_columns.append("outcome_element")
                insert_values.append(":outcome_element")
                insert_params["outcome_element"] = item.outcome_element
            if "pi" in available_columns:
                insert_columns.append("pi")
                insert_values.append(":pi")
                insert_params["pi"] = item.pi
            if "pi_codes" in available_columns:
                insert_columns.append("pi_codes")
                insert_values.append(":pi_codes")
                insert_params["pi_codes"] = item.pi_codes
            if "justification" in available_columns:
                insert_columns.append("justification")
                insert_values.append(":justification")
                insert_params["justification"] = item.justification
            if "state_id" in available_columns:
                insert_columns.append("state_id")
                insert_values.append(":state_id")
                insert_params["state_id"] = 1

            result = db.execute(
                text(
                    f"""
                    INSERT INTO cudos_tlo_clo_map ({", ".join(insert_columns)})
                    VALUES ({", ".join(insert_values)})
                    """
                ),
                insert_params,
            )
            kept_ids.add(result.lastrowid)
            created_count += 1

        delete_ids = [row["tlo_map_id"] for row in existing_rows if row["tlo_map_id"] not in kept_ids]
        if delete_ids:
            db.execute(
                text("DELETE FROM cudos_tlo_clo_map WHERE tlo_map_id IN :delete_ids").bindparams(
                    bindparam("delete_ids", expanding=True)
                ),
                {"delete_ids": delete_ids},
            )

        db.commit()
        return returnSuccess(
            {
                "created": created_count,
                "updated": updated_count,
                "deleted": len(delete_ids),
                "total": len(kept_ids),
            },
            message="TLO-CO map saved successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error saving TLO-CO map: {str(e)}")


@router.post("/submit-to-publish")
def submit_tlo_co_map_to_publish(
    request: TloMapSubmitPublishRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
        publish_state_id = _resolve_publish_state_id(db)
        available_columns = _tlo_map_columns(db)
        if publish_state_id is None:
            return returnException(
                "No valid publish workflow state found in cudos_workflow_state"
            )

        row_sql = """
            SELECT tlo_map_id
            FROM cudos_tlo_clo_map
            WHERE academic_batch_id = :academic_batch_id
              AND ((semester_id = :semester_id) OR (semester_id IS NULL AND :semester_id IS NULL))
              AND crs_id = :crs_id
        """
        row_params = {
            "academic_batch_id": request.academic_batch_id,
            "semester_id": request.semester_id,
            "crs_id": request.crs_id,
        }
        if request.topic_id:
            row_sql += " AND topic_id = :topic_id"
            row_params["topic_id"] = request.topic_id

        rows = db.execute(text(row_sql), row_params).mappings().all()
        if not rows:
            return returnException("No TLO-CO mappings found to submit for publish")

        today = date.today()
        update_clauses = ["modified_by = :modified_by", "modified_date = :modified_date"]
        update_params = {
            "academic_batch_id": request.academic_batch_id,
            "semester_id": request.semester_id,
            "crs_id": request.crs_id,
            "modified_by": user_id,
            "modified_date": today,
        }
        if "state_id" in available_columns:
            update_clauses.append("state_id = :state_id")
            update_params["state_id"] = publish_state_id
        update_sql = f"""
            UPDATE cudos_tlo_clo_map
            SET {", ".join(update_clauses)}
            WHERE academic_batch_id = :academic_batch_id
              AND ((semester_id = :semester_id) OR (semester_id IS NULL AND :semester_id IS NULL))
              AND crs_id = :crs_id
        """
        if request.topic_id:
            update_sql += " AND topic_id = :topic_id"
            update_params["topic_id"] = request.topic_id
        db.execute(text(update_sql), update_params)

        # Update CudosTopic status
        topic_query = db.query(CudosTopic).filter(
            CudosTopic.academic_batch_id == request.academic_batch_id,
            CudosTopic.semester_id == request.semester_id,
            CudosTopic.crs_id == request.crs_id,
        )
        if request.topic_id:
            topic_query = topic_query.filter(CudosTopic.topic_id == request.topic_id)
        
        topics = topic_query.all()
        for t in topics:
            t.state_id = publish_state_id
            t.modified_by = user_id
            t.modified_date = today

        db.commit()
        return returnSuccess(
            {
                "submitted_count": len(rows),
                "publish_state_id": publish_state_id,
                "academic_batch_id": request.academic_batch_id,
                "semester_id": request.semester_id,
                "crs_id": request.crs_id,
                "topic_id": request.topic_id,
            },
            message="TLO-CO map submitted to publish successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error submitting TLO-CO map to publish: {str(e)}")


@router.post("")
def create_tlo(
    request: TloCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
        duplicate = (
            db.query(CudosTlo)
            .filter(
                CudosTlo.topic_id == request.topic_id,
                CudosTlo.academic_batch_id == request.academic_batch_id,
                CudosTlo.semester_id == request.semester_id,
                CudosTlo.crs_id == request.crs_id,
                func.lower(func.coalesce(CudosTlo.tlo_statement, "")) == func.lower(request.outcome.strip()),
                (CudosTlo.state_id.is_(None)) | (CudosTlo.state_id != 0),
            )
            .first()
        )
        if duplicate:
            return returnException("Topic Learning Outcome already exists for selected Topic/Batch/Semester/Course")

        row = CudosTlo(
            tlo_code=(request.code or "").strip() or None,
            tlo_statement=request.outcome.strip(),
            academic_batch_id=request.academic_batch_id,
            semester_id=request.semester_id,
            crs_id=request.crs_id,
            topic_id=request.topic_id,
            bloom_level=(request.bloom or "").strip() or None,
            delivery_method=(request.delivery_method or "").strip() or None,
            delivery_approach=(request.delivery_approach or "").strip() or None,
            created_by=user_id,
            created_date=date.today(),
            state_id=1,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return returnSuccess(
            _serialize_tlo(row),
            message="Topic Learning Outcome created successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error creating Topic Learning Outcome: {str(e)}")


@router.get("")
def list_tlos(
    db: Session = Depends(get_db),
    topic_id: Optional[int] = None,
    academic_batch_id: Optional[int] = None,
    semester_id: Optional[int] = None,
    crs_id: Optional[int] = None,
):
    try:
        query = db.query(CudosTlo).filter((CudosTlo.state_id.is_(None)) | (CudosTlo.state_id != 0))
        if topic_id is not None:
            query = query.filter(CudosTlo.topic_id == topic_id)
        if academic_batch_id is not None:
            query = query.filter(CudosTlo.academic_batch_id == academic_batch_id)
        if semester_id is not None:
            query = query.filter(CudosTlo.semester_id == semester_id)
        if crs_id is not None:
            query = query.filter(CudosTlo.crs_id == crs_id)

        rows = query.order_by(CudosTlo.tlo_id.asc()).all()
        data = [_serialize_tlo(row) for row in rows]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching Topic Learning Outcomes: {str(e)}")


@router.get("/mappings")
def list_tlo_maps(
    db: Session = Depends(get_db),
    topic_id: Optional[int] = None,
    tlo_id: Optional[int] = None,
    clo_id: Optional[int] = None,
    academic_batch_id: Optional[int] = None,
    semester_id: Optional[int] = None,
    crs_id: Optional[int] = None,
):
    try:
        available_columns = _tlo_map_columns(db)
        if "tlo_map_id" not in available_columns:
            return returnSuccess([])

        select_columns = [
            "tlo_map_id",
            "tlo_id",
            "clo_id",
            "academic_batch_id",
            "semester_id",
            "crs_id",
            "topic_id",
        ]
        for optional_column in ("outcome_element", "pi", "pi_codes", "justification", "state_id"):
            if optional_column in available_columns:
                select_columns.append(optional_column)

        conditions = []
        params = {}
        if topic_id is not None:
            conditions.append("topic_id = :topic_id")
            params["topic_id"] = topic_id
        if tlo_id is not None:
            conditions.append("tlo_id = :tlo_id")
            params["tlo_id"] = tlo_id
        if clo_id is not None:
            conditions.append("clo_id = :clo_id")
            params["clo_id"] = clo_id
        if academic_batch_id is not None:
            conditions.append("academic_batch_id = :academic_batch_id")
            params["academic_batch_id"] = academic_batch_id
        if semester_id is not None:
            conditions.append("semester_id = :semester_id")
            params["semester_id"] = semester_id
        if crs_id is not None:
            conditions.append("crs_id = :crs_id")
            params["crs_id"] = crs_id

        sql = f"SELECT {', '.join(select_columns)} FROM cudos_tlo_clo_map"
        if conditions:
            sql += f" WHERE {' AND '.join(conditions)}"
        sql += " ORDER BY tlo_map_id ASC"

        rows = db.execute(text(sql), params).mappings().all()
        data = [_mapping_row_to_dict(row, available_columns) for row in rows]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching Topic Learning Outcome mappings: {str(e)}")


@router.get("/{tlo_id}")
def get_tlo_by_id(tlo_id: int, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosTlo).filter(CudosTlo.tlo_id == tlo_id).first()
        if row is None:
            return returnException("Topic Learning Outcome not found")
        return returnSuccess(_serialize_tlo(row))
    except Exception as e:
        return returnException(f"Error fetching Topic Learning Outcome: {str(e)}")


@router.put("/{tlo_id}")
def update_tlo(
    tlo_id: int,
    request: TloUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
        row = db.query(CudosTlo).filter(CudosTlo.tlo_id == tlo_id).first()
        if row is None:
            return returnException("Topic Learning Outcome not found")

        update_data = request.model_dump(exclude_unset=True)
        if "outcome" in update_data and update_data["outcome"] is not None:
            update_data["tlo_statement"] = update_data.pop("outcome").strip()
        if "bloom" in update_data:
            update_data["bloom_level"] = (update_data.pop("bloom") or "").strip() or None
        if "delivery_method" in update_data:
            update_data["delivery_method"] = (update_data["delivery_method"] or "").strip() or None
        if "delivery_approach" in update_data:
            update_data["delivery_approach"] = (update_data["delivery_approach"] or "").strip() or None
        if "code" in update_data:
            update_data["tlo_code"] = (update_data.pop("code") or "").strip() or None

        next_statement = update_data.get("tlo_statement", row.tlo_statement)
        if next_statement:
            duplicate = (
                db.query(CudosTlo)
                .filter(
                    CudosTlo.tlo_id != tlo_id,
                    CudosTlo.topic_id == update_data.get("topic_id", row.topic_id),
                    CudosTlo.academic_batch_id == update_data.get("academic_batch_id", row.academic_batch_id),
                    CudosTlo.semester_id == update_data.get("semester_id", row.semester_id),
                    CudosTlo.crs_id == update_data.get("crs_id", row.crs_id),
                    func.lower(func.coalesce(CudosTlo.tlo_statement, "")) == func.lower(next_statement),
                    (CudosTlo.state_id.is_(None)) | (CudosTlo.state_id != 0),
                )
                .first()
            )
            if duplicate:
                return returnException("Another Topic Learning Outcome already exists for selected context")

        for key, value in update_data.items():
            setattr(row, key, value)

        row.modified_by = user_id
        row.modified_date = date.today()
        db.commit()
        db.refresh(row)
        return returnSuccess(
            _serialize_tlo(row),
            message="Topic Learning Outcome updated successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating Topic Learning Outcome: {str(e)}")


@router.delete("/{tlo_id}")
def delete_tlo(tlo_id: int, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosTlo).filter(CudosTlo.tlo_id == tlo_id).first()
        if row is None:
            return returnException("Topic Learning Outcome not found")
        db.query(CudosTloCloMap).filter(CudosTloCloMap.tlo_id == tlo_id).delete(
            synchronize_session=False
        )
        db.query(CudosTlo).filter(CudosTlo.tlo_id == tlo_id).delete(synchronize_session=False)
        db.commit()
        return returnSuccess(None, message="Topic Learning Outcome deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error deleting Topic Learning Outcome: {str(e)}")
