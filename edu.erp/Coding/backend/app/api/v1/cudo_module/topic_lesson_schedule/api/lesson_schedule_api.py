from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.v1.cudo_module.topic_lesson_schedule.schema.lesson_schedule_schema import (
    LessonScheduleCreate,
    LessonScheduleInDB,
    LessonScheduleUpdate,
)
from app.core.database import get_db
from app.db.models import CudosTopicLessonSchedule
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnException, returnSuccess

router = APIRouter(
    tags=["Topic Lesson Schedule"],
    dependencies=[Depends(get_current_user)],
)


@router.post("")
def create_lesson_schedule(
    request: LessonScheduleCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
        payload = request.model_dump()
        payload["portion_per_hour"] = request.portion_per_hour.strip()
        if payload.get("portion_ref") is not None:
            payload["portion_ref"] = payload["portion_ref"].strip() or None

        duplicate = (
            db.query(CudosTopicLessonSchedule)
            .filter(
                CudosTopicLessonSchedule.topic_id == payload["topic_id"],
                CudosTopicLessonSchedule.academic_batch_id == payload["academic_batch_id"],
                CudosTopicLessonSchedule.semester_id == payload["semester_id"],
                CudosTopicLessonSchedule.crs_id == payload["crs_id"],
                func.coalesce(CudosTopicLessonSchedule.portion_ref, "") == (payload["portion_ref"] or ""),
                CudosTopicLessonSchedule.portion_per_hour == payload["portion_per_hour"],
            )
            .first()
        )
        if duplicate:
            return returnException("Lesson schedule already exists for selected Topic/Batch/Semester/Course")

        row = CudosTopicLessonSchedule(
            **payload,
            created_by=user_id,
            created_date=date.today(),
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return returnSuccess(
            LessonScheduleInDB.model_validate(row).model_dump(),
            message="Lesson schedule created successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error creating lesson schedule: {str(e)}")


@router.get("")
def list_lesson_schedules(
    db: Session = Depends(get_db),
    topic_id: Optional[int] = None,
    academic_batch_id: Optional[int] = None,
    semester_id: Optional[int] = None,
    crs_id: Optional[int] = None,
    portion_ref: Optional[str] = None,
):
    try:
        query = db.query(CudosTopicLessonSchedule)
        if topic_id is not None:
            query = query.filter(CudosTopicLessonSchedule.topic_id == topic_id)
        if academic_batch_id is not None:
            query = query.filter(CudosTopicLessonSchedule.academic_batch_id == academic_batch_id)
        if semester_id is not None:
            query = query.filter(CudosTopicLessonSchedule.semester_id == semester_id)
        if crs_id is not None:
            query = query.filter(CudosTopicLessonSchedule.crs_id == crs_id)
        if portion_ref is not None:
            query = query.filter(CudosTopicLessonSchedule.portion_ref == portion_ref)

        rows = query.order_by(CudosTopicLessonSchedule.lesson_schedule_id.desc()).all()
        data = [LessonScheduleInDB.model_validate(row).model_dump() for row in rows]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching lesson schedules: {str(e)}")


@router.get("/{lesson_schedule_id}")
def get_lesson_schedule_by_id(lesson_schedule_id: int, db: Session = Depends(get_db)):
    try:
        row = (
            db.query(CudosTopicLessonSchedule)
            .filter(CudosTopicLessonSchedule.lesson_schedule_id == lesson_schedule_id)
            .first()
        )
        if row is None:
            return returnException("Lesson schedule not found")
        return returnSuccess(LessonScheduleInDB.model_validate(row).model_dump())
    except Exception as e:
        return returnException(f"Error fetching lesson schedule: {str(e)}")


@router.put("/{lesson_schedule_id}")
def update_lesson_schedule(
    lesson_schedule_id: int,
    request: LessonScheduleUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
        row = (
            db.query(CudosTopicLessonSchedule)
            .filter(CudosTopicLessonSchedule.lesson_schedule_id == lesson_schedule_id)
            .first()
        )
        if row is None:
            return returnException("Lesson schedule not found")

        update_data = request.model_dump(exclude_unset=True)
        if "portion_per_hour" in update_data and update_data["portion_per_hour"] is not None:
            update_data["portion_per_hour"] = update_data["portion_per_hour"].strip()

        if "portion_ref" in update_data or "portion_per_hour" in update_data:
            duplicate = (
                db.query(CudosTopicLessonSchedule)
                .filter(
                    CudosTopicLessonSchedule.lesson_schedule_id != lesson_schedule_id,
                    CudosTopicLessonSchedule.topic_id == update_data.get("topic_id", row.topic_id),
                    CudosTopicLessonSchedule.academic_batch_id == update_data.get("academic_batch_id", row.academic_batch_id),
                    CudosTopicLessonSchedule.semester_id == update_data.get("semester_id", row.semester_id),
                    CudosTopicLessonSchedule.crs_id == update_data.get("crs_id", row.crs_id),
                    func.coalesce(CudosTopicLessonSchedule.portion_ref, "") == update_data.get("portion_ref", row.portion_ref or ""),
                    CudosTopicLessonSchedule.portion_per_hour == update_data.get("portion_per_hour", row.portion_per_hour),
                )
                .first()
            )
            if duplicate:
                return returnException("Another lesson schedule with same details already exists")

        for key, value in update_data.items():
            setattr(row, key, value)

        row.modified_by = user_id
        row.modified_date = date.today()
        db.commit()
        db.refresh(row)
        return returnSuccess(
            LessonScheduleInDB.model_validate(row).model_dump(),
            message="Lesson schedule updated successfully",
        )
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating lesson schedule: {str(e)}")


@router.delete("/{lesson_schedule_id}")
def delete_lesson_schedule(lesson_schedule_id: int, db: Session = Depends(get_db)):
    try:
        row = (
            db.query(CudosTopicLessonSchedule)
            .filter(CudosTopicLessonSchedule.lesson_schedule_id == lesson_schedule_id)
            .first()
        )
        if row is None:
            return returnException("Lesson schedule not found")

        db.delete(row)
        db.commit()
        return returnSuccess(None, message="Lesson schedule deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error deleting lesson schedule: {str(e)}")
