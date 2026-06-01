from typing import Optional

from pydantic import BaseModel, Field, field_validator


class DropdownOption(BaseModel):
    id: int
    name: str


class CurriculumOption(BaseModel):
    academic_batch_id: int
    academic_batch_code: str
    curriculum_name: str


class TermOption(BaseModel):
    semester_id: int
    semester: Optional[int] = None
    term_name: Optional[str] = None
    display_name: str


class ModelQuestionPaperListItem(BaseModel):
    si_no: int
    crs_id: int
    qpd_id: Optional[int] = None
    course_code: str
    course_title: Optional[str] = None
    core_or_elective: str
    credits: Optional[float] = None
    total_marks: Optional[float] = None
    course_owner: Optional[str] = None
    mode: Optional[str] = None
    semester_id: int
    academic_batch_id: int
    view_qp_label: str
    manage_qp_label: str = "Add / Edit Model QP"
    import_qp_label: str = "Import Model QP"
    model_qp_status: str
    qpd_title: Optional[str] = None
    file_name: Optional[str] = None
    question_count: int = 0


class ModelQuestionPaperListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[ModelQuestionPaperListItem] = Field(default_factory=list)


class QPSectionPayload(BaseModel):
    id: Optional[int] = None
    section_name: str = Field(..., min_length=1, max_length=50)
    no_of_questions: int = Field(..., ge=1)
    max_marks: float = Field(..., gt=0)

    @field_validator("section_name")
    @classmethod
    def validate_section_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Section name is required")
        return value


class CreateFrameworkRequest(BaseModel):
    course_id: int
    curriculum_id: int
    semester_id: int
    title: str = Field(..., min_length=1, max_length=100)
    total_duration: str = Field(..., min_length=4, max_length=8)
    max_marks: float = Field(..., gt=0)
    grand_total: float = Field(..., gt=0)
    note: Optional[str] = None
    use_framework: bool = False
    framework_type_id: Optional[int] = None
    sections: list[QPSectionPayload] = Field(default_factory=list)


class UpdateFrameworkRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    total_duration: str = Field(..., min_length=4, max_length=8)
    max_marks: float = Field(..., gt=0)
    grand_total: float = Field(..., gt=0)
    note: Optional[str] = None
    sections: list[QPSectionPayload] = Field(default_factory=list)


class QuestionPayload(BaseModel):
    qp_unit_id: int
    question_text: str = Field(..., min_length=1)
    co_ids: list[int] = Field(default_factory=list)
    bloom_level_id: int
    pi_code_id: Optional[int] = None
    marks: float = Field(..., gt=0)
    question_number: str = Field(..., min_length=1, max_length=50)

    @field_validator("question_text", "question_number")
    @classmethod
    def strip_strings(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Field is required")
        return value


class ImportModelQPRequest(BaseModel):
    target_course_id: int
    target_curriculum_id: int
    target_semester_id: int
    source_qp_definition_id: int
