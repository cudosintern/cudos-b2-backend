from pydantic import BaseModel, Field
from typing import List, Optional


class AssessmentOccasionSchema(BaseModel):
    sl_no: int = Field(..., description="Serial Number")
    ao_id: int = Field(..., description="Assessment Occasion ID")
    ao_description: str = Field(..., description="Assessment Occasion Description")
    ao_method: str = Field(..., description="Assessment Occasion Method")
    assessment_type: str = Field(..., description="Assessment Type (e.g., QP, Individual, Rubrics)")
    max_marks: float = Field(..., description="CCE Max Marks")
    view_qp: str = Field(..., description="Status string for QP/Rubrics definition")

    class Config:
        from_attributes = True


class SchoolDropdownSchema(BaseModel):
    dept_id: int
    dept_name: str

    class Config:
        from_attributes = True


class ProgramDropdownSchema(BaseModel):
    pgm_id: int
    pgm_title: str

    class Config:
        from_attributes = True


class CurriculumDropdownSchema(BaseModel):
    academic_batch_id: int
    academic_batch_code: str

    class Config:
        from_attributes = True


class TermDropdownSchema(BaseModel):
    semester_id: int
    term_name: str

    class Config:
        from_attributes = True


class CourseGridSchema(BaseModel):
    crs_id: int
    sl_no: int
    section: Optional[str] = None
    code: str
    course_title: str
    course_type: Optional[str] = None  # Core / Elective
    credits: Optional[float] = 0.0
    total_marks: Optional[float] = 0.0
    instructor: Optional[str] = None
    mode: Optional[str] = None # Theory / Lab
    view_cce_details: str = "CCE Occasions"
    manage_cce_marks: str = "Add/Modify CCE Marks"
    upload_status: str = "Pending"
    consolidated_report: str = "View Report"
    finalize_status: str = "View & Finalise CCE marks"

    class Config:
        from_attributes = True


class DistributionItem(BaseModel):
    name: str # e.g. "CO1" or "L1"
    marks: float
    percentage: float


class QPQuestionSchema(BaseModel):
    q_no: str
    question: str
    co: str
    level: str
    pi_code: str
    marks: float


class QPSectionSchema(BaseModel):
    section_name: str
    section_marks: float
    questions: List[QPQuestionSchema]


class QPViewResponse(BaseModel):
    crs_title: str
    crs_code: str
    max_marks: float
    duration: str
    qp_title: str
    sections: List[QPSectionSchema]
    co_distribution: List[DistributionItem]
    level_distribution: List[DistributionItem]


class RubricsScaleSchema(BaseModel):
    name: str # Poor, Good, etc.
    range: str # 0-8
    description: Optional[str] = None


class RubricsCriterionSchema(BaseModel):
    sl_no: int
    criteria: str
    co_code: str
    scales: List[RubricsScaleSchema]


class RubricsViewResponse(BaseModel):
    curriculum: str
    term: str
    course: str
    section: Optional[str] = None
    ao: str
    criteria_list: List[RubricsCriterionSchema]


class CCEOccasionRequest(BaseModel):
    course_id: int
    section_id: int
    program_id: int
    curriculum_id: int
    term_id: int


class CCEGridItemSchema(BaseModel):
    sl_no: int = Field(..., description="Serial Number")
    occasion_description: str = Field(..., description="Assessment Occasion Description")
    occasion_method: str = Field(..., description="Assessment Occasion Method")
    assessment_type: str = Field(..., description="Assessment Type")
    cce_max_marks: float = Field(..., description="CCE Max Marks")
    import_cce_marks: str = Field(..., description="Links for import/download/view")

class CCEOccasionGridResponse(BaseModel):
    school: str
    program: str
    curriculum: str
    term: str
    course: str
    section: Optional[str] = None
    no_of_occasions: int
    occasions: List[CCEGridItemSchema]


class ImportMarksRequest(BaseModel):
    occasion_id: int
    student_marks: List[dict]   # [{student_id, marks}]