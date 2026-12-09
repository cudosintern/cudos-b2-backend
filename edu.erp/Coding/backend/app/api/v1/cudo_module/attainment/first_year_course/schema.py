"""
Merged schemas, enums, and constants for First Year Course Attainment.
"""
from typing import Optional, List, Dict, Any
from enum import Enum, IntEnum
from pydantic import BaseModel, Field, field_validator

# ============================================================
# Enums
# ============================================================
class ExportType(str, Enum):
    """PDF Page 32-33: export_type = pdf or doc"""
    PDF = "pdf"
    DOC = "doc"
    DOCX = "docx"


class TabName(str, Enum):
    """PDF Page 32-33: tab_name = direct_attainment or course"""
    DIRECT_ATTAINMENT = "direct_attainment"
    COURSE_ATTAINMENT = "course"


class AttainmentLevel(IntEnum):
    """Used for response clarity. Actual values come from the database."""
    ZERO = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3


class AssessmentType(str, Enum):
    """
    Used for API validation in /course endpoint.
    CIA/CCE are treated as the same type internally; label is determined by univ_type_flag.
    """
    CIA = "CIA"
    MTE = "MTE"
    TEE = "TEE"
    # Aliases for display only (not used in internal logic)
    CCE = "CCE"
    SEE = "SEE"


class OrganisationType(str, Enum):
    """PDF Page 4-5: org_type decides the screen."""
    TIER_II = "TIER-II"
    TIER_I = "TIER-I"  # Any value other than "TIER-II"


class OccasionNotSelected(IntEnum):
    """
    Internal helper only. Not explicitly in the PDF as an enum.
    0 = all occasions selected, 1+ = selected occasions.
    """
    ALL = 0
    SELECTED = 1


# ============================================================
# Constants
# ============================================================
QP_ROLLOUT_NOT_STARTED = 0
QP_ROLLOUT_IN_PROGRESS = 1
QP_ROLLOUT_COMPLETED = 2

QPD_TYPE_CIA = 3
QPD_TYPE_TEE = 5

ASSESS_TYPE_CIA = 3
ASSESS_TYPE_TEE = 5

ORG_CONFIG_PO_ID = 6

AO_TYPE_CIA = 1
AO_TYPE_TEE = 2

FIRST_YEAR_FLAG_ENABLED = 1

ASSESSMENT_LABELS = {
    0: {"internal": "CIA", "external": "TEE"},
    1: {"internal": "CCE", "external": "SEE"},
}

DEFAULT_INTERNAL_LABEL = "CIA"
DEFAULT_EXTERNAL_LABEL = "TEE"


# ============================================================
# Request Schemas
# ============================================================
class PageContextRequest(BaseModel):
    """Request for page-context endpoint."""
    pass


class CoursesRequest(BaseModel):
    """Request for courses endpoint."""
    term_id: int = Field(..., description="Term/Semester ID")


class CourseContextRequest(BaseModel):
    """Request for course-context endpoint."""
    crclm_id: int = Field(..., description="Curriculum/Academic Batch ID")
    term_id: int = Field(..., description="Term/Semester ID")
    course_id: int = Field(..., description="Course ID")


class SectionContextRequest(BaseModel):
    """Request for section-context endpoint."""
    crclm_id: int = Field(..., description="Curriculum/Academic Batch ID")
    term_id: int = Field(..., description="Term/Semester ID")
    course_id: int = Field(..., description="Course ID")
    section_id: int = Field(..., description="Section ID")


class DirectAttainmentRequest(BaseModel):
    """Request for direct attainment endpoint."""
    crclm_id: int = Field(..., description="Curriculum/Academic Batch ID")
    term_id: int = Field(..., description="Term/Semester ID")
    course_id: int = Field(..., description="Course ID")
    section_id: int = Field(..., description="Section ID")
    occasion_ids: List[int] = Field(default_factory=list, description="List of occasion IDs")
    department_ids: List[str] = Field(default_factory=list, description="List of department acronyms")
    occasion_not_selected: int = Field(default=1, description="0=all occasions, 1=selected occasions")
    tier: str = Field("TIER-II", description="TIER-I or TIER-II")


class CourseAttainmentRequest(BaseModel):
    """Request for course attainment endpoint."""
    crclm_id: int = Field(..., description="Curriculum/Academic Batch ID")
    term_id: int = Field(..., description="Term/Semester ID")
    course_id: int = Field(..., description="Course ID")
    type_values: List[AssessmentType] = Field(
        default_factory=list,
        description="List of assessment types (CIA, MTE, TEE, CCE, SEE)"
    )
    type_not_selected: int = Field(default=1, description="0=all types, 1=selected types")
    department_ids: List[str] = Field(default_factory=list, description="List of department acronyms")
    tier: str = Field("TIER-II", description="TIER-I or TIER-II")


class CloQuestionsRequest(BaseModel):
    """Request for CLO mapped questions endpoint."""
    clo_id: int = Field(..., description="CLO ID")
    occasion_id: Optional[int] = Field(default=None, description="Occasion ID (qpd_id)")
    section_id: Optional[int] = Field(default=None, description="Section ID")
    occasion_not_selected: int = Field(default=1, description="0=all occasions, 1=selected occasions")


class ExportRequest(BaseModel):
    """Request for export endpoint."""
    export_type: ExportType = Field(..., description="Export format: pdf, doc, docx")
    tab_name: TabName = Field(..., description="Tab to export: direct_attainment, course")
    crclm_id: int = Field(..., description="Curriculum/Academic Batch ID")
    term_id: int = Field(..., description="Term/Semester ID")
    course_id: int = Field(..., description="Course ID")
    section_id: Optional[int] = Field(default=None, description="Section ID (required for direct tab)")
    occasion_ids: List[int] = Field(default_factory=list, description="List of occasion IDs")
    department_ids: List[str] = Field(default_factory=list, description="List of department acronyms")
    type_values: List[AssessmentType] = Field(
        default_factory=list,
        description="List of assessment types (for course tab)"
    )
    type_not_selected: int = Field(default=1, description="0=all types, 1=selected types")
    occasion_not_selected: int = Field(default=1, description="0=all occasions, 1=selected occasions")
    chart_image: Optional[str] = Field(default=None, description="Base64 encoded chart image")
    tier: str = Field("TIER-II", description="TIER-I or TIER-II")

    @field_validator("type_values", mode="before")
    @classmethod
    def make_types_uppercase(cls, v):
        """Allow case-insensitive input by making type string elements uppercase."""
        if isinstance(v, list):
            return [x.upper() if isinstance(x, str) else x for x in v]
        return v


# ============================================================
# Response Schemas
# ============================================================
class PageContextResponse(BaseModel):
    """Response for page-context endpoint."""
    user_id: int = Field(..., description="User ID")
    role: str = Field(..., description="User role")
    org_type: Optional[str] = Field(None, description="Organisation type (TIER-II, TIER-I)")
    org_name: Optional[str] = Field(None, description="Organisation name")
    first_year_flag: int = Field(0, description="First-year flag")
    univ_type_flag: int = Field(0, description="University label flag (0=CIA/TEE, 1=CCE/SEE)")
    tee_section_flag: int = Field(0, description="TEE section-wise finalization flag")
    mte_flag: int = Field(0, description="MTE enabled flag")
    programs: List[Dict[str, Any]] = Field(default_factory=list, description="Available programs")
    curriculums: List[Dict[str, Any]] = Field(default_factory=list, description="Available curriculums")
    access_granted: bool = Field(False, description="Whether user has access")


class CoursesResponse(BaseModel):
    """Response for courses endpoint."""
    courses: List[Dict[str, Any]] = Field(..., description="List of courses")


class CourseContextResponse(BaseModel):
    """Response for course-context endpoint."""
    sections: List[Dict[str, Any]] = Field(..., description="List of sections")
    assessment_types: List[Dict[str, Any]] = Field(..., description="List of assessment types")
    departments: List[str] = Field(..., description="List of department acronyms")


class SectionContextResponse(BaseModel):
    """Response for section-context endpoint."""
    occasions: List[Dict[str, Any]] = Field(..., description="List of assessment occasions")
    departments: List[str] = Field(..., description="List of department acronyms")


class DirectAttainmentRow(BaseModel):
    """Single row in direct attainment response."""
    clo_id: int = Field(..., description="CLO ID")
    clo_code: str = Field(..., description="CLO code (e.g., CO1)")
    clo_statement: str = Field(..., description="CLO statement")
    threshold_percent: Optional[float] = Field(None, description="Threshold percentage")
    threshold_attainment: Optional[float] = Field(None, description="Threshold attainment level")
    average_attainment: Optional[float] = Field(None, description="Average attainment percentage")
    attainment_level: Optional[int] = Field(None, description="Attainment level (0-3)")


class ChartSeriesItem(BaseModel):
    """Single series in a chart."""
    name: str = Field(..., description="Series name")
    data: List[float] = Field(..., description="Series data values")
    color: str = Field(..., description="Series color hex code")


class ValidationFailures(BaseModel):
    missing_marks: List[str] = Field(default_factory=list, description="List of occasions with missing marks")
    missing_qp: List[str] = Field(default_factory=list, description="List of occasions with missing QP definition")
    not_rolled_out: List[str] = Field(default_factory=list, description="List of occasions with QP not rolled out")
    missing_mapping: List[str] = Field(default_factory=list, description="List of occasions with missing CO mapping")
    missing_attainment: List[str] = Field(default_factory=list, description="List of occasions with missing attainment finalization")


class DirectAttainmentChartData(BaseModel):
    """Chart data for direct attainment."""
    labels: List[str] = Field(default_factory=list, description="CO labels")
    series: List[ChartSeriesItem] = Field(default_factory=list, description="Chart series list")


class DirectAttainmentResponse(BaseModel):
    """Response for direct attainment endpoint (PDF Page 34-35)."""
    filters: Dict[str, Any] = Field(..., description="Applied filters")
    warnings: List[str] = Field(default_factory=list, description="Warning messages")
    notes: List[str] = Field(default_factory=list, description="Notes/instructions")
    students: List[Dict[str, Any]] = Field(default_factory=list, description="Student details")
    rows: List[DirectAttainmentRow] = Field(default_factory=list, description="CO attainment rows")
    chart: DirectAttainmentChartData = Field(..., description="Chart data")
    target_levels: List[Dict[str, Any]] = Field(default_factory=list, description="Target levels configurations")
    cia_weightage: Optional[float] = Field(None, description="CIA weightage")
    error: Optional[str] = Field(None, description="Error message")
    error_marks: Optional[str] = Field(None, description="Error marks message")
    validation_failures: Optional[ValidationFailures] = None


class CourseAttainmentRow(BaseModel):
    """Single row in course attainment response."""
    clo_id: int = Field(..., description="CLO ID")
    clo_code: str = Field(..., description="CLO code")
    clo_statement: str = Field(..., description="CLO statement")
    threshold_percent: Optional[float] = Field(None, description="Threshold percentage")
    average_attainment: Optional[float] = Field(None, description="Average attainment percentage")
    attainment_level: Optional[int] = Field(None, description="Attainment level (0-3)")
    cce_attainment: Optional[float] = Field(None, description="CCE/CIA attainment")
    mte_attainment: Optional[float] = Field(None, description="MTE attainment")
    see_attainment: Optional[float] = Field(None, description="SEE/TEE attainment")


class PoAttainmentRow(BaseModel):
    """Single row in PO attainment response."""
    po_id: int = Field(..., description="PO ID")
    po_code: str = Field(..., description="PO code")
    po_statement: str = Field(..., description="PO statement")
    actual_secured_percent: Optional[float] = Field(None, description="Actual secured marks percentage")
    threshold_attainment: Optional[float] = Field(None, description="Threshold-based attainment")
    weighted_average_attainment: Optional[float] = Field(None, description="Weighted average method attainment")
    relative_weighted_attainment: Optional[float] = Field(None, description="Relative weighted method attainment")
    attainment_level: Optional[int] = Field(None, description="Attainment level")
    threshold_level: Optional[int] = Field(None, description="Threshold method level")
    weighted_level: Optional[int] = Field(None, description="Weighted average method level")
    relative_level: Optional[int] = Field(None, description="Relative weighted average method level")


class CourseAttainmentChartData(BaseModel):
    """Chart data for course attainment."""
    labels: List[str] = Field(default_factory=list, description="CO/PO labels")
    series: List[ChartSeriesItem] = Field(default_factory=list, description="Chart series list")


class CourseAttainmentResponse(BaseModel):
    """Response for course attainment endpoint."""
    filters: Dict[str, Any] = Field(..., description="Applied filters")
    warnings: List[str] = Field(default_factory=list, description="Warning messages")
    notes: List[str] = Field(default_factory=list, description="Notes/instructions")
    co_rows: List[CourseAttainmentRow] = Field(default_factory=list, description="CO attainment rows")
    po_rows: List[PoAttainmentRow] = Field(default_factory=list, description="PO attainment rows")
    po_mapping_rows: List[Dict[str, Any]] = Field(default_factory=list, description="CO-PO mapping matrix")
    po_list: List[Dict[str, Any]] = Field(default_factory=list, description="List of all curriculum POs with statements")
    org_config_po: Dict[str, bool] = Field(default_factory=dict, description="PO column visibility configuration")
    map_level_weightage: List[Dict[str, Any]] = Field(default_factory=list, description="Map level weightage")
    chart: CourseAttainmentChartData = Field(..., description="Chart data")
    target_levels: List[Dict[str, Any]] = Field(default_factory=list, description="Target levels configurations")
    actual_attainment: Optional[float] = Field(None, description="Actual course attainment")
    weightage_attainment: Optional[float] = Field(None, description="Weighted course attainment")
    error: Optional[str] = Field(None, description="Error message")
    validation_failures: Optional[ValidationFailures] = None


class CloQuestionDetail(BaseModel):
    """Question detail in CLO questions response."""
    question_id: int = Field(..., description="Question ID")
    question_content: str = Field(..., description="Question content")
    marks: float = Field(..., description="Marks assigned")
    occasion: Optional[str] = Field(None, description="Occasion name")
    q_no: Optional[str] = Field(None, description="Question number")


class CloQuestionsResponse(BaseModel):
    """Response for CLO mapped questions endpoint."""
    clo_id: int = Field(..., description="CLO ID")
    clo_code: str = Field(..., description="CLO code")
    clo_statement: str = Field(..., description="CLO statement")
    questions: List[CloQuestionDetail] = Field(default_factory=list, description="List of mapped questions")


# ============================================================
# Export Schemas
# ============================================================
class CceExportData(BaseModel):
    """Data for CCE direct attainment export."""
    curriculum: str = Field(..., description="Curriculum name")
    term: str = Field(..., description="Term name")
    course: str = Field(..., description="Course name")
    course_code: str = Field(..., description="Course code")
    section: str = Field(..., description="Section name")
    occasion_names: str = Field(..., description="Occasion names (comma-separated)")
    school_names: str = Field(..., description="Department names (comma-separated)")
    target_levels: List[Dict[str, Any]] = Field(default_factory=list, description="Target levels table")
    co_attainments: List[Dict[str, Any]] = Field(default_factory=list, description="CO attainment table")
    actual_attainment: float = Field(0.0, description="Actual course attainment")
    weightage_attainment: float = Field(0.0, description="Weighted course attainment")
    students: List[Dict[str, Any]] = Field(default_factory=list, description="Student details")
    warnings: List[str] = Field(default_factory=list, description="Warning messages")
    notes: List[str] = Field(default_factory=list, description="Notes/instructions")
    chart_image: Optional[str] = Field(None, description="Base64 encoded chart image")


class PoExportData(BaseModel):
    """Data for PO attainment export."""
    target_levels: List[Dict[str, Any]] = Field(default_factory=list, description="Target levels table")
    co_attainments: List[Dict[str, Any]] = Field(default_factory=list, description="CO attainment table")
    po_mapping_matrix: List[Dict[str, Any]] = Field(default_factory=list, description="CO-PO mapping matrix")
    po_attainments: List[Dict[str, Any]] = Field(default_factory=list, description="PO attainment table")
    map_level_weightage: List[Dict[str, Any]] = Field(default_factory=list, description="Map level weightage")
    actual_attainment: Optional[float] = Field(None, description="Actual course attainment")
    weightage_attainment: Optional[float] = Field(None, description="Weighted course attainment")


class CourseExportData(BaseModel):
    """Data for course attainment export."""
    curriculum: str = Field(..., description="Curriculum name")
    term: str = Field(..., description="Term name")
    course: str = Field(..., description="Course name")
    course_code: str = Field(..., description="Course code")
    selected_types: List[str] = Field(default_factory=list, description="Selected assessment types")
    selected_departments: List[str] = Field(default_factory=list, description="Selected departments")
    po_data: PoExportData = Field(..., description="PO export data")
    chart_image: Optional[str] = Field(None, description="Base64 encoded chart image")
    warnings: List[str] = Field(default_factory=list, description="Warning messages")
