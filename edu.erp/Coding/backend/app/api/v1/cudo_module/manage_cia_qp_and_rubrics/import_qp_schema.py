"""
Pydantic schemas for importing a QP from another Curriculum/Course into
an Assessment Occasion.
"""
from pydantic import BaseModel
from typing import Optional, List


# ─── Import QP Mapping ────────────────────────────────────────────────────────

class ImportQPMappingItem(BaseModel):
    entity_id: int
    actual_mapped_id: Optional[int] = None
    mapped_marks: float = 0.0
    mapped_percentage: int = 0


# ─── Import QP Question ───────────────────────────────────────────────────────

class ImportQPQuestionItem(BaseModel):
    qp_mq_flag: Optional[int] = 0
    question_no: Optional[str] = None
    qp_subq_code: Optional[str] = None
    question_text: Optional[str] = None
    marks: Optional[float] = 0.0
    mappings: List[ImportQPMappingItem] = []


# ─── Import QP Unit ───────────────────────────────────────────────────────────

class ImportQPUnitItem(BaseModel):
    unit_no: Optional[str] = None
    qp_total_unitquestion: Optional[int] = 0
    qp_attempt_unitquestion: Optional[int] = 0
    qp_utotal_marks: Optional[float] = 0.0
    FM: Optional[int] = 0
    questions: List[ImportQPQuestionItem] = []


# ─── Import QP Request ────────────────────────────────────────────────────────

class ImportQPRequest(BaseModel):
    """
    Payload for POST /import-qp

    Copies a QP definition (from a source occasion/course) into the
    target academic context and links it to the given assessment occasion.
    """
    # Target context
    ao_id: int                           # Assessment Occasion to link the new QP to
    academic_batch_id: int
    semester_id: int
    crs_id: int
    qpd_type: Optional[int] = None
    cia_model_qp: Optional[int] = 0

    # QP Header
    qpd_title: Optional[str] = None
    qpd_timing: Optional[str] = None     # stored as max 8 chars (HH:MM:SS)
    qpd_gt_marks: Optional[float] = None
    qpd_max_marks: Optional[float] = None
    qpd_notes: Optional[str] = None
    qpd_num_units: Optional[int] = None
    rubrics_flag: Optional[bool] = False
    ao_method_id: Optional[int] = None

    # Audit
    created_by: Optional[int] = 1

    # Structure
    units: List[ImportQPUnitItem] = []
