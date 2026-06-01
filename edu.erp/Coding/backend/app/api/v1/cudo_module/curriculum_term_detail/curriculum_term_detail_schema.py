from pydantic import BaseModel
from typing import Optional, List

# =====================================================
# PYDANTIC SCHEMAS
# =====================================================
class CurriculumTermDetailBase(BaseModel):
    si_no: Optional[int] = None
    term_name: str
    duration_weeks: int
    total_credits: int
    total_theory_courses: int
    total_practical_others: int
    academic_start_year: int
    academic_end_year: int
    academic_year: int

class CurriculumTermDetailCreateRequest(BaseModel):
    academic_batch_id: int
    details: List[CurriculumTermDetailBase]

class CurriculumTermDetailUpdateRequest(CurriculumTermDetailBase):
    academic_batch_id: int
