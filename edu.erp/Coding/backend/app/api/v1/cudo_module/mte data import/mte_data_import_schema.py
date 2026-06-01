from pydantic import BaseModel, validator
from typing import List, Any, Optional

class APIResponse(BaseModel):
    status: bool
    message: str
    data: Optional[List[Any]] = []

class CourseGridData(BaseModel):
    course_id: int
    course_name: Optional[str] = None
    course_code: str

class CourseStatusData(BaseModel):
    course_id: int
    course_name: Optional[str] = None
    course_code: str
    status: str

class QuestionData(BaseModel):
    question_id: int
    question_no: Optional[str] = None
    question_text: Optional[str] = None
    max_marks: float
    co_mappings: List[str] = []
    bloom_levels: List[str] = []
    pi_codes: List[str] = []

class UnitData(BaseModel):
    unit_id: int
    unit_name: Optional[str] = None
    questions: List[QuestionData] = []

class QPViewData(BaseModel):
    qp_id: int
    units: List[UnitData] = []

class MarksInputData(BaseModel):
    student_id: int
    course_id: int
    qp_id: int
    question_id: int
    obtained_marks: float

    @validator('obtained_marks')
    def validate_marks(cls, v):
        if v < 0:
            raise ValueError('obtained_marks cannot be negative')
        return v

class SaveMarksInputData(BaseModel):
    student_id: int
    question_id: int
    obtained_marks: float

    @validator('obtained_marks')
    def validate_save_marks(cls, v):
        if v < 0:
            raise ValueError('obtained_marks cannot be negative')
        return v

class AttainmentRecord(BaseModel):
    student_usn: Optional[str] = None
    question_id: int
    obtained_marks: Optional[float] = None
    max_marks: float
    co_id: Optional[int] = None
