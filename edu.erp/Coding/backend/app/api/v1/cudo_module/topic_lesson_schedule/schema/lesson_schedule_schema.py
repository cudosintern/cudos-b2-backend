from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict


class LessonScheduleBase(BaseModel):
    portion_ref: Optional[str] = None
    portion_per_hour: str
    academic_batch_id: int
    semester_id: Optional[int] = None
    crs_id: int
    topic_id: int
    conduction_date: Optional[date] = None
    actual_delivery_date: Optional[date] = None


class LessonScheduleCreate(LessonScheduleBase):
    pass


class LessonScheduleUpdate(BaseModel):
    portion_ref: Optional[str] = None
    portion_per_hour: Optional[str] = None
    academic_batch_id: Optional[int] = None
    semester_id: Optional[int] = None
    crs_id: Optional[int] = None
    topic_id: Optional[int] = None
    conduction_date: Optional[date] = None
    actual_delivery_date: Optional[date] = None


class LessonScheduleInDB(LessonScheduleBase):
    lesson_schedule_id: int
    created_by: Optional[int] = None
    modified_by: Optional[int] = None
    created_date: Optional[date] = None
    modified_date: Optional[date] = None

    model_config = ConfigDict(from_attributes=True)
