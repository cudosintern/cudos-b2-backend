from pydantic import BaseModel
from typing import List, Optional


class DropdownOption(BaseModel):
    id: int
    name: str
    course_code: Optional[str] = None


class CourseLevelItem(BaseModel):
    name: str
    value: int
    direct_percentage: float
    target_percentage: float


class FinalizedCoAttainmentItem(BaseModel):
    co_id: int
    co_code: str
    co_statement: str
    threshold_attainment: float
    average_attainment: float
    attainment_level: float
    weighted_threshold_attainment: float


class FinalizedAttainmentResponse(BaseModel):
    status: str
    levels: List[CourseLevelItem]
    co_attainment: List[FinalizedCoAttainmentItem]
    course_attainment: float
    course_attainment_after_weightage: float
    is_finalized: bool


class CoIdRequest(BaseModel):
    co_id: int


class CoQuestionRow(BaseModel):
    assessment: str
    question_no: str
    question_content: str
    marks: float


class CoAssessmentResponse(BaseModel):
    co_id: int
    co_code: str
    co_statement: str
    questions: List[CoQuestionRow]
    blocking_message: Optional[str] = None


class DrilldownRow(BaseModel):
    sl_no: int
    co_code: str
    occasion: str
    actual_attainment_percentage: float
    actual_attainment_level: float


class DrilldownResponse(BaseModel):
    co_id: int
    co_code: str
    co_statement: str
    curriculum_name: str
    term_name: str
    course_name: str
    ia_weightage: float
    rows: List[DrilldownRow]
    total_attainment_percentage: float
    total_attainment_level: float
    blocking_message: Optional[str] = None


class CalculateAttainmentRequest(BaseModel):
    course_id: int
    section_id: int
    occasion_ids: List[int]
    assessment_type: str = "CIA"


class ExportAttainmentRequest(CalculateAttainmentRequest):
    export_type: str
