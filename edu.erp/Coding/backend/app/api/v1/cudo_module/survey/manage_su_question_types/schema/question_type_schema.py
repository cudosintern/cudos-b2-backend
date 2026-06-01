from pydantic import BaseModel
from typing import Optional
from datetime import date

class QuestionTypeBase(BaseModel):
    question_type_name: str
    description: Optional[str] = None

class QuestionTypeCreate(QuestionTypeBase):
    pass

class QuestionTypeUpdate(QuestionTypeBase):
    pass

class QuestionTypeResponse(QuestionTypeBase):
    question_type_id: int
    status: int
    modify_date: Optional[date] = None
    modified_by: Optional[int] = None

    class Config:
        from_attributes = True