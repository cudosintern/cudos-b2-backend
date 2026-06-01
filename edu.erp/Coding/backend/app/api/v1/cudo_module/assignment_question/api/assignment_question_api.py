from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.v1.cudo_module.assignment_question.schema.assignment_question_schema import (
    AssignmentQuestionCreate,
    AssignmentQuestionInDB,
    TopicQuestionImportRequest,
    AssignmentQuestionUpdate,
)
from app.core.database import get_db
from app.db.models import BloomLevel, CudosAssessmentMethod, CudosTopicQuestion, CudosTlo, CudosTopic, IEMSCourses
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnException, returnSuccess

router = APIRouter(
    tags=["Assignment Question"],
    dependencies=[Depends(get_current_user)],
)


def _normalize_text(value):
    if value is None:
        return None
    cleaned = str(value).strip()
    return cleaned or None


def _resolve_bloom_id(db: Session, bloom_id: int | None, bloom_level: str | None) -> int | None:
    if bloom_id is not None:
        return bloom_id

    bloom_level_value = _normalize_text(bloom_level)
    if not bloom_level_value:
        return None

    row = (
        db.query(BloomLevel)
        .filter(
            (func.lower(BloomLevel.level) == func.lower(bloom_level_value))
            | (
                func.lower(func.concat(BloomLevel.level, "-", BloomLevel.learning))
                == func.lower(bloom_level_value)
            )
            | (func.lower(BloomLevel.learning) == func.lower(bloom_level_value))
        )
        .first()
    )
    return row.bloom_id if row else None


def _normalize_question_type(value: str | None) -> str:
    return (_normalize_text(value) or "review").lower()


def _is_review_type(value: str | None) -> bool:
    return "review" in _normalize_question_type(value)


def _serialize_topic_question(
    row: CudosTopicQuestion,
    bloom_level: Optional[BloomLevel] = None,
    tlo: Optional[CudosTlo] = None,
    topic: Optional[CudosTopic] = None,
    course: Optional[IEMSCourses] = None,
):
    is_review = bool(_normalize_text(row.review_question))
    bloom_value = None
    if bloom_level:
        level = _normalize_text(getattr(bloom_level, "level", None))
        learning = _normalize_text(getattr(bloom_level, "learning", None))
        bloom_value = f"{level}-{learning}" if level and learning else (level or learning)

    return {
        "id": row.question_id,
        "question_id": row.question_id,
        "question": row.review_question if is_review else row.assignment_question,
        "question_text": row.review_question if is_review else row.assignment_question,
        "type": "Review" if is_review else "Assignment / Exercise",
        "academic_batch_id": row.academic_batch_id,
        "semester_id": row.semester_id,
        "crs_id": row.crs_id,
        "topic_id": row.topic_id,
        "topic_name": getattr(topic, "topic_title", None) if topic else None,
        "tlo_id": row.tlo_id,
        "tlo_code": getattr(tlo, "tlo_code", None) if tlo else None,
        "tlo_statement": getattr(tlo, "tlo_statement", None) if tlo else None,
        "course_name": getattr(course, "crs_title", None) if course else None,
        "bloom_id": row.bloom_id,
        "bloom_level": bloom_value,
        "pi_code": row.pi_codes,
        "created_by": row.created_by,
        "created_date": row.created_date,
        "modified_by": row.modified_by,
        "modified_date": row.modified_date,
    }


def _find_duplicate_topic_question(
    db: Session,
    *,
    topic_id: int,
    crs_id: int,
    tlo_id: Optional[int],
    bloom_id: Optional[int],
    question_text: str,
    is_review: bool,
):
    question_column = (
        CudosTopicQuestion.review_question if is_review else CudosTopicQuestion.assignment_question
    )
    return (
        db.query(CudosTopicQuestion)
        .filter(
            CudosTopicQuestion.topic_id == topic_id,
            CudosTopicQuestion.crs_id == crs_id,
            CudosTopicQuestion.tlo_id == tlo_id,
            CudosTopicQuestion.bloom_id == bloom_id,
            func.lower(func.coalesce(question_column, "")) == func.lower(question_text),
        )
        .first()
    )


@router.get("/meta/bloom-levels")
def get_bloom_dropdown(db: Session = Depends(get_db)):
    try:
        rows = db.query(BloomLevel).order_by(BloomLevel.bloom_id.asc()).all()
        data = [
            {
                "bloom_id": row.bloom_id,
                "level": row.level,
                "learning": row.learning,
            }
            for row in rows
        ]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching bloom levels: {str(e)}")


@router.post("")
def create_assignment_question(
    request: AssignmentQuestionCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        bloom_id = _resolve_bloom_id(db, request.bloom_id, request.bloom_level)
        assess_name_value = _normalize_text(request.assess_name)
        user_id = current_user.get("user_id")

        if request.topic_id is not None:
            if request.academic_batch_id is None or request.semester_id is None or request.crs_id is None:
                return returnException(
                    "academic_batch_id, semester_id and crs_id are required for topic questions"
                )
            if not assess_name_value:
                return returnException("question is required")
            if bloom_id is None:
                return returnException("Valid bloom level is required")

            question_type = _normalize_question_type(request.type)
            is_review = _is_review_type(question_type)

            duplicate = _find_duplicate_topic_question(
                db,
                topic_id=request.topic_id,
                crs_id=request.crs_id,
                tlo_id=request.tlo_id,
                bloom_id=bloom_id,
                question_text=assess_name_value,
                is_review=is_review,
            )
            if duplicate:
                return returnException("Question already exists for the selected topic and Bloom level")

            row = CudosTopicQuestion(
                review_question=assess_name_value if is_review else None,
                assignment_question=assess_name_value if not is_review else None,
                academic_batch_id=request.academic_batch_id,
                semester_id=request.semester_id,
                crs_id=request.crs_id,
                topic_id=request.topic_id,
                tlo_id=request.tlo_id,
                bloom_id=bloom_id,
                pi_codes=_normalize_text(request.pi_code),
                created_by=user_id,
                created_date=date.today(),
            )
            db.add(row)
            db.commit()
            db.refresh(row)
            return returnSuccess(
                _serialize_topic_question(row),
                message="Assignment question created successfully",
            )

        if bloom_id is None:
            return returnException("bloom_id or bloom_level is required")

        duplicate = (
            db.query(CudosAssessmentMethod)
            .filter(
                func.lower(func.coalesce(CudosAssessmentMethod.assess_name, ""))
                == func.lower(assess_name_value or ""),
                CudosAssessmentMethod.bloom_id == bloom_id,
            )
            .first()
        )
        if duplicate:
            return returnException("Assignment question already exists for selected Bloom level")

        row = CudosAssessmentMethod(
            assess_name=assess_name_value,
            bloom_id=bloom_id,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return returnSuccess(
            AssignmentQuestionInDB.model_validate(row).model_dump(),
            message="Assignment question created successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error creating assignment question: {str(e)}")


@router.get("")
def list_assignment_questions(
    db: Session = Depends(get_db),
    academic_batch_id: Optional[int] = Query(default=None),
    semester_id: Optional[int] = Query(default=None),
    crs_id: Optional[int] = Query(default=None),
    topic_id: Optional[int] = Query(default=None),
    tlo_id: Optional[int] = Query(default=None),
    type: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    course_name: Optional[str] = Query(default=None),
):
    try:
        if topic_id is not None or academic_batch_id is not None or semester_id is not None or crs_id is not None or tlo_id is not None or course_name is not None:
            query = (
                db.query(CudosTopicQuestion, BloomLevel, CudosTlo, CudosTopic, IEMSCourses)
                .outerjoin(BloomLevel, BloomLevel.bloom_id == CudosTopicQuestion.bloom_id)
                .outerjoin(CudosTlo, CudosTlo.tlo_id == CudosTopicQuestion.tlo_id)
                .outerjoin(CudosTopic, CudosTopic.topic_id == CudosTopicQuestion.topic_id)
                .outerjoin(IEMSCourses, IEMSCourses.crs_id == CudosTopicQuestion.crs_id)
            )
            if academic_batch_id is not None:
                query = query.filter(CudosTopicQuestion.academic_batch_id == academic_batch_id)
            if semester_id is not None:
                query = query.filter(CudosTopicQuestion.semester_id == semester_id)
            if crs_id is not None:
                query = query.filter(CudosTopicQuestion.crs_id == crs_id)
            if topic_id is not None:
                query = query.filter(CudosTopicQuestion.topic_id == topic_id)
            if tlo_id is not None:
                query = query.filter(CudosTopicQuestion.tlo_id == tlo_id)
            course_name_value = _normalize_text(course_name)
            if course_name_value:
                query = query.filter(func.coalesce(IEMSCourses.crs_title, "").ilike(f"%{course_name_value}%"))

            normalized_type = _normalize_question_type(type)
            if type:
                if _is_review_type(normalized_type):
                    query = query.filter(func.coalesce(CudosTopicQuestion.review_question, "") != "")
                else:
                    query = query.filter(func.coalesce(CudosTopicQuestion.assignment_question, "") != "")

            search_value = _normalize_text(search)
            if search_value:
                pattern = f"%{search_value}%"
                query = query.filter(
                    func.coalesce(CudosTopicQuestion.review_question, "").ilike(pattern)
                    | func.coalesce(CudosTopicQuestion.assignment_question, "").ilike(pattern)
                    | func.coalesce(CudosTlo.tlo_code, "").ilike(pattern)
                    | func.coalesce(CudosTlo.tlo_statement, "").ilike(pattern)
                    | func.coalesce(CudosTopic.topic_title, "").ilike(pattern)
                    | func.coalesce(IEMSCourses.crs_title, "").ilike(pattern)
                )

            rows = query.order_by(CudosTopicQuestion.question_id.desc()).all()
            data = [
                _serialize_topic_question(question, bloom, tlo, topic, course)
                for question, bloom, tlo, topic, course in rows
            ]
            return returnSuccess(data)

        rows = db.query(CudosAssessmentMethod).order_by(CudosAssessmentMethod.assess_id.desc()).all()
        data = [AssignmentQuestionInDB.model_validate(row).model_dump() for row in rows]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching assignment questions: {str(e)}")


@router.post("/import")
def import_topic_questions(
    request: TopicQuestionImportRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        if not request.question_ids:
            return returnException("At least one question_id is required")

        user_id = current_user.get("user_id")
        today = date.today()

        target_topic = (
            db.query(CudosTopic)
            .filter(
                CudosTopic.topic_id == request.target_topic_id,
                CudosTopic.academic_batch_id == request.target_academic_batch_id,
                CudosTopic.semester_id == request.target_semester_id,
                CudosTopic.crs_id == request.target_crs_id,
            )
            .first()
        )
        if not target_topic:
            return returnException("Target topic does not belong to the selected curriculum/course context")

        if request.target_tlo_id is not None:
            target_tlo = (
                db.query(CudosTlo)
                .filter(
                    CudosTlo.tlo_id == request.target_tlo_id,
                    CudosTlo.topic_id == request.target_topic_id,
                    CudosTlo.academic_batch_id == request.target_academic_batch_id,
                    CudosTlo.semester_id == request.target_semester_id,
                    CudosTlo.crs_id == request.target_crs_id,
                )
                .first()
            )
            if not target_tlo:
                return returnException("Target TLO does not belong to the selected topic/curriculum context")

        source_rows = (
            db.query(CudosTopicQuestion)
            .filter(CudosTopicQuestion.question_id.in_(request.question_ids))
            .order_by(CudosTopicQuestion.question_id.asc())
            .all()
        )
        if not source_rows:
            return returnException("No source questions found for import")

        source_by_id = {row.question_id: row for row in source_rows}
        imported_ids = []
        skipped_ids = []

        for question_id in request.question_ids:
            row = source_by_id.get(question_id)
            if not row:
                skipped_ids.append(question_id)
                continue

            is_review = bool(_normalize_text(row.review_question))
            question_text = _normalize_text(row.review_question if is_review else row.assignment_question)
            if not question_text:
                skipped_ids.append(question_id)
                continue

            effective_tlo_id = request.target_tlo_id
            if effective_tlo_id is None:
                same_context = (
                    row.academic_batch_id == request.target_academic_batch_id
                    and row.semester_id == request.target_semester_id
                    and row.crs_id == request.target_crs_id
                    and row.topic_id == request.target_topic_id
                )
                effective_tlo_id = row.tlo_id if same_context else None

            duplicate = _find_duplicate_topic_question(
                db,
                topic_id=request.target_topic_id,
                crs_id=request.target_crs_id,
                tlo_id=effective_tlo_id,
                bloom_id=row.bloom_id,
                question_text=question_text,
                is_review=is_review,
            )
            if duplicate:
                skipped_ids.append(question_id)
                continue

            imported_row = CudosTopicQuestion(
                review_question=question_text if is_review else None,
                assignment_question=question_text if not is_review else None,
                academic_batch_id=request.target_academic_batch_id,
                semester_id=request.target_semester_id,
                crs_id=request.target_crs_id,
                topic_id=request.target_topic_id,
                tlo_id=effective_tlo_id,
                bloom_id=row.bloom_id,
                pi_codes=row.pi_codes,
                created_by=user_id,
                created_date=today,
            )
            db.add(imported_row)
            db.flush()
            imported_ids.append(imported_row.question_id)

        db.commit()
        return returnSuccess(
            {
                "imported_ids": imported_ids,
                "skipped_ids": skipped_ids,
                "imported_count": len(imported_ids),
                "skipped_count": len(skipped_ids),
            },
            message="Question import completed successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error importing questions: {str(e)}")


@router.get("/{assess_id}")
def get_assignment_question_by_id(assess_id: int, db: Session = Depends(get_db)):
    try:
        topic_row = (
            db.query(CudosTopicQuestion, BloomLevel, CudosTlo, CudosTopic, IEMSCourses)
            .outerjoin(BloomLevel, BloomLevel.bloom_id == CudosTopicQuestion.bloom_id)
            .outerjoin(CudosTlo, CudosTlo.tlo_id == CudosTopicQuestion.tlo_id)
            .outerjoin(CudosTopic, CudosTopic.topic_id == CudosTopicQuestion.topic_id)
            .outerjoin(IEMSCourses, IEMSCourses.crs_id == CudosTopicQuestion.crs_id)
            .filter(CudosTopicQuestion.question_id == assess_id)
            .first()
        )
        if topic_row is not None:
            question, bloom, tlo, topic, course = topic_row
            return returnSuccess(_serialize_topic_question(question, bloom, tlo, topic, course))

        row = db.query(CudosAssessmentMethod).filter(CudosAssessmentMethod.assess_id == assess_id).first()
        if row is None:
            return returnException("Assignment question not found")
        return returnSuccess(AssignmentQuestionInDB.model_validate(row).model_dump())
    except Exception as e:
        return returnException(f"Error fetching assignment question: {str(e)}")


@router.put("/{assess_id}")
def update_assignment_question(
    assess_id: int,
    request: AssignmentQuestionUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        topic_row = db.query(CudosTopicQuestion).filter(CudosTopicQuestion.question_id == assess_id).first()
        if topic_row is not None:
            update_data = request.model_dump(exclude_unset=True)
            if "assess_name" in update_data:
                update_data["assess_name"] = _normalize_text(update_data["assess_name"])

            bloom_id = _resolve_bloom_id(db, update_data.get("bloom_id"), update_data.get("bloom_level"))
            if "bloom_id" in update_data or "bloom_level" in update_data:
                if bloom_id is None:
                    return returnException("Valid bloom level is required")
                update_data["bloom_id"] = bloom_id

            update_data.pop("bloom_level", None)
            question_type = update_data.get("type")
            normalized_type = _normalize_question_type(question_type) if question_type is not None else None
            update_data.pop("type", None)

            next_question_text = update_data.get(
                "assess_name",
                _normalize_text(topic_row.review_question if _normalize_text(topic_row.review_question) else topic_row.assignment_question),
            )
            if not next_question_text:
                return returnException("question is required")

            next_topic_id = update_data.get("topic_id", topic_row.topic_id)
            next_crs_id = update_data.get("crs_id", topic_row.crs_id)
            next_tlo_id = update_data.get("tlo_id", topic_row.tlo_id)
            next_bloom_id = update_data.get("bloom_id", topic_row.bloom_id)
            next_is_review = (
                _is_review_type(normalized_type)
                if normalized_type is not None
                else bool(_normalize_text(topic_row.review_question))
            )

            duplicate = _find_duplicate_topic_question(
                db,
                topic_id=next_topic_id,
                crs_id=next_crs_id,
                tlo_id=next_tlo_id,
                bloom_id=next_bloom_id,
                question_text=next_question_text,
                is_review=next_is_review,
            )
            if duplicate and duplicate.question_id != assess_id:
                return returnException("Another question already exists for the selected topic and Bloom level")

            topic_row.review_question = next_question_text if next_is_review else None
            topic_row.assignment_question = next_question_text if not next_is_review else None
            topic_row.topic_id = next_topic_id
            topic_row.academic_batch_id = update_data.get("academic_batch_id", topic_row.academic_batch_id)
            topic_row.semester_id = update_data.get("semester_id", topic_row.semester_id)
            topic_row.crs_id = next_crs_id
            topic_row.tlo_id = next_tlo_id
            topic_row.bloom_id = next_bloom_id
            topic_row.pi_codes = _normalize_text(update_data.get("pi_code", topic_row.pi_codes))
            topic_row.modified_by = current_user.get("user_id")
            topic_row.modified_date = date.today()

            db.commit()
            db.refresh(topic_row)

            bloom = db.query(BloomLevel).filter(BloomLevel.bloom_id == topic_row.bloom_id).first() if topic_row.bloom_id else None
            tlo = db.query(CudosTlo).filter(CudosTlo.tlo_id == topic_row.tlo_id).first() if topic_row.tlo_id else None
            topic = db.query(CudosTopic).filter(CudosTopic.topic_id == topic_row.topic_id).first() if topic_row.topic_id else None
            course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == topic_row.crs_id).first() if topic_row.crs_id else None

            return returnSuccess(
                _serialize_topic_question(topic_row, bloom, tlo, topic, course),
                message="Assignment question updated successfully",
            )

        row = db.query(CudosAssessmentMethod).filter(CudosAssessmentMethod.assess_id == assess_id).first()
        if row is None:
            return returnException("Assignment question not found")

        update_data = request.model_dump(exclude_unset=True)
        if "assess_name" in update_data:
            update_data["assess_name"] = _normalize_text(update_data["assess_name"])
        if "bloom_level" in update_data and "bloom_id" not in update_data:
            update_data["bloom_id"] = _resolve_bloom_id(db, None, update_data.get("bloom_level"))
        update_data.pop("bloom_level", None)

        next_assess_name = update_data.get("assess_name", row.assess_name)
        next_bloom_id = update_data.get("bloom_id", row.bloom_id)

        if next_bloom_id is None:
            return returnException("Valid bloom level is required")

        duplicate = (
            db.query(CudosAssessmentMethod)
            .filter(
                CudosAssessmentMethod.assess_id != assess_id,
                func.lower(func.coalesce(CudosAssessmentMethod.assess_name, ""))
                == func.lower(next_assess_name or ""),
                CudosAssessmentMethod.bloom_id == next_bloom_id,
            )
            .first()
        )
        if duplicate:
            return returnException("Another assignment question already exists for selected Bloom level")

        for key, value in update_data.items():
            setattr(row, key, value)

        db.commit()
        db.refresh(row)
        return returnSuccess(
            AssignmentQuestionInDB.model_validate(row).model_dump(),
            message="Assignment question updated successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating assignment question: {str(e)}")


@router.delete("/{assess_id}")
def delete_assignment_question(assess_id: int, db: Session = Depends(get_db)):
    try:
        topic_row = db.query(CudosTopicQuestion).filter(CudosTopicQuestion.question_id == assess_id).first()
        if topic_row is not None:
            db.delete(topic_row)
            db.commit()
            return returnSuccess(None, message="Assignment question deleted successfully")

        row = db.query(CudosAssessmentMethod).filter(CudosAssessmentMethod.assess_id == assess_id).first()
        if row is None:
            return returnException("Assignment question not found")
        db.delete(row)
        db.commit()
        return returnSuccess(None, message="Assignment question deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error deleting assignment question: {str(e)}")
