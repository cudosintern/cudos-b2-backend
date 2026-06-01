"""
Pydantic schemas for Manage CIA QP & Rubrics — Assessment Occasion and QP CRUD.
"""
from pydantic import BaseModel, Field
from typing import Optional, List


# ─── Assessment Occasion ──────────────────────────────────────────────────────

class AOCreateUpdateRequest(BaseModel):
    ao_id: Optional[int] = None          # If provided → update; else → create

    ao_name: str
    ao_sl_no: str = Field(default="1")
    ao_method_id: int
    ao_type_id: int = Field(default=0)
    max_marks: int
    min_marks: Optional[int] = 0
    weightage: Optional[str] = "0"
    crs_code: str
    crs_id: int
    academic_batch_id: int
    semester_id: int
    section_id: Optional[int] = None
    cia_occasion: Optional[str] = "CIA"
    bestof: Optional[bool] = False
    direct_method: Optional[int] = 1
    status: Optional[int] = 1
    created_by: Optional[int] = 1


# ─── QP Mapping ───────────────────────────────────────────────────────────────

class QPMappingItem(BaseModel):
    entity_id: int
    actual_mapped_id: Optional[int] = None
    mapped_marks: float = 0.0
    mapped_percentage: int = 0


# ─── QP Main Question ─────────────────────────────────────────────────────────

class QPMainQuestionItem(BaseModel):
    qp_mq_flag: Optional[int] = 0
    qp_mq_code: Optional[str] = None
    qp_subq_code: Optional[str] = None
    qp_content: Optional[str] = None
    qp_subq_marks: Optional[float] = 0.0
    mappings: List[QPMappingItem] = []


# ─── QP Unit ──────────────────────────────────────────────────────────────────

class QPUnitItem(BaseModel):
    qp_unit_code: Optional[str] = None
    qp_total_unitquestion: Optional[int] = 0
    qp_attempt_unitquestion: Optional[int] = 0
    qp_utotal_marks: Optional[float] = 0.0
    FM: Optional[int] = 0
    main_questions: List[QPMainQuestionItem] = []


# ─── QP Create ────────────────────────────────────────────────────────────────

class QPCreateRequest(BaseModel):
    qpd_type: Optional[int] = None
    cia_model_qp: Optional[int] = 0
    academic_batch_id: int
    semester_id: int
    crs_id: int
    qpd_title: Optional[str] = None
    qpd_timing: Optional[str] = None
    qpd_gt_marks: Optional[float] = None
    qpd_max_marks: Optional[float] = None
    qpd_notes: Optional[str] = None
    qpd_num_units: Optional[int] = None
    rubrics_flag: Optional[bool] = False
    ao_method_id: Optional[int] = None
    created_by: Optional[int] = 1
    units: List[QPUnitItem] = []


# ─── QP Update ────────────────────────────────────────────────────────────────

class QPUpdateRequest(BaseModel):
    qpd_title: Optional[str] = None
    qpd_timing: Optional[str] = None
    qpd_gt_marks: Optional[float] = None
    qpd_max_marks: Optional[float] = None
    qpd_notes: Optional[str] = None
    qpd_num_units: Optional[int] = None
    modified_by: Optional[int] = 1
    units: List[QPUnitItem] = []
