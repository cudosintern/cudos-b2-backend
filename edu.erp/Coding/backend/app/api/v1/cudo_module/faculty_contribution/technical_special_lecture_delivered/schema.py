from pydantic import BaseModel
from datetime import date
from typing import Optional


class TechnicalLectureBase(BaseModel):
    topic_of_lecture: str
    nationality: int
    lecture_date: date
    institution: str


class TechnicalLectureCreate(TechnicalLectureBase):
    user_id: int
    created_by: Optional[int] = None


class TechnicalLectureUpdate(TechnicalLectureBase):
    modified_by: Optional[int] = None


class TechnicalLectureResponse(TechnicalLectureBase):
    topic_id: int

    class Config:
        from_attributes = True