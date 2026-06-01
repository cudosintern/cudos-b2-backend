from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# -----------------------------
# CREATE SCHEMA
# -----------------------------
from pydantic import BaseModel
from typing import Optional


class AcademicBatchCreate(BaseModel):
    academic_batch_code: str
    academic_batch_desc: str
    academic_year: Optional[str] = None
    regulation_year: Optional[str] = None
    program_duration: Optional[int] = 0

    dept_id: int
    pgm_id: int
    org_id: Optional[int] = None

    total_credits: Optional[int] = 0
    lateral_entry_credits: Optional[int] = 0

    grade_type: Optional[str] = None
    is_tw_course: Optional[int] = 0

    start_year: int
    end_year: int
    total_terms: int
    academic_batch_owner: int

    cia_passing_marks: Optional[float] = 0
    tee_passing_marks: Optional[float] = 0

    import_ref_crclm_id: Optional[int] = None
    import_type: Optional[int] = None

    status: int
    created_by: int


class AcademicBatchUpdate(BaseModel):
    academic_batch_code: Optional[str] = None
    academic_batch_desc: Optional[str] = None
    academic_year: Optional[str] = None
    regulation_year: Optional[str] = None
    program_duration: Optional[int] = None

    dept_id: Optional[int] = None
    pgm_id: Optional[int] = None
    org_id: Optional[int] = None

    total_credits: Optional[int] = None
    lateral_entry_credits: Optional[int] = None

    grade_type: Optional[str] = None
    is_tw_course: Optional[int] = None

    start_year: Optional[int] = None
    end_year: Optional[int] = None
    total_terms: Optional[int] = None
    academic_batch_owner: Optional[int] = None

    cia_passing_marks: Optional[float] = None
    tee_passing_marks: Optional[float] = None

    import_ref_crclm_id: Optional[int] = None
    import_type: Optional[int] = None

    status: Optional[int] = None
    modified_by: int