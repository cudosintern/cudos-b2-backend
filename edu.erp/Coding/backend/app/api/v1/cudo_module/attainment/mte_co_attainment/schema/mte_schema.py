from pydantic import BaseModel
from typing import List, Optional

# =========================
# DROPDOWNS & METADATA
# =========================

class CurriculumResponse(BaseModel):
    academic_batch_id: int
    academic_batch: str
    pgm_title: Optional[str] = None


class TermResponse(BaseModel):
    semester_id: int
    semester: str


class CourseResponse(BaseModel):
    course_id: int
    course_code: str
    course_name: Optional[str] = None
    total_mte_weightage: Optional[float] = None


class OccasionResponse(BaseModel):
    ao_id: int
    description: str
    qpd_id: Optional[int] = None
    is_rollout: bool


class AttainmentLevelResponse(BaseModel):
    level_name: str
    level_value: int
    direct_percentage: float
    operator: str
    target_percentage: float


# =========================
# READINESS & CALCULATION
# =========================

class ReadinessItem(BaseModel):
    check_name: str
    passed: bool
    error_message: Optional[str] = None
    action_message: Optional[str] = None
    occasion_id: Optional[int] = None


class CalculatedCORow(BaseModel):
    clo_id: int
    clo_code: str
    clo_statement: str
    threshold_direct_attainment: Optional[float] = None
    threshold_direct_attainment_display: Optional[str] = None
    average_direct_attainment: Optional[float] = None
    average_direct_attainment_display: Optional[str] = None
    attainment_level: Optional[float] = None
    weighted_threshold_attainment: Optional[float] = None


class GraphData(BaseModel):
    x: List[str]
    y: List[float]
    tooltips: List[str]
    series_label: str
    y_min: int = 0
    y_max: int = 100
    y_tick_interval: int = 10


class MTECalculateRequest(BaseModel):
    curriculum_id: int
    term_id: int
    course_id: int
    section_id: Optional[int] = None
    selected_occasion_ids: List[int]


class ValidationFailures(BaseModel):
    missing_marks: List[str] = []
    missing_qp: List[str] = []
    not_rolled_out: List[str] = []
    missing_mapping: List[str] = []
    missing_attainment: List[str] = []


class MTECalculationResponse(BaseModel):
    readiness_status: List[ReadinessItem]
    co_rows: List[CalculatedCORow]
    course_levels: List[AttainmentLevelResponse]
    can_finalize: bool
    graph_data: Optional[GraphData] = None
    actual_course_attainment: Optional[float] = None
    course_attainment_after_weightage: Optional[float] = None
    validation_failures: Optional[ValidationFailures] = None


# =========================
# DRILLDOWN & QUESTIONS MODALS
# =========================

class MappedQuestionResponse(BaseModel):
    qp_mq_code: str
    qp_subq_code: Optional[str] = None
    qp_subq_marks: float
    mapped_marks: float
    mapped_percentage: float
    clo_code: str
    ao_name: Optional[str] = None
    qp_content: Optional[str] = None
    clo_statement: Optional[str] = None


class DrilldownResponse(BaseModel):
    ao_name: str
    mte_weightage: float
    clo_code: str
    clo_statement: str
    attainment_percentage: float
    attainment_level: float


# =========================
# FINALIZATION
# =========================

class MTEFinalizeRequest(BaseModel):
    curriculum_id: int
    term_id: int
    course_id: int
    section_id: Optional[int] = None
    selected_occasion_ids: List[int]


class MTEFinalizeResponse(BaseModel):
    success: bool
    message: str


class MTEExportRequest(BaseModel):
    curriculum_id: int
    term_id: int
    course_id: int
    selected_occasion_ids: List[int]
    section_id: Optional[int] = None
    format: str  # "pdf" or "docx"