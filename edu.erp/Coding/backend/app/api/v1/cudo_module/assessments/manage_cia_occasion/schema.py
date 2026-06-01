from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date


# ==============================
# MAIN OCCASION TYPES
# ==============================

class CreateMainOccasionSchema(BaseModel):
    course_id: int
    cia_occasion_type_id: int
    max_marks: float = Field(..., gt=0)
    min_marks: float = 0.0
    weightage: int


class UpdateMainOccasionSchema(BaseModel):
    cia_occasion_type_id: Optional[int] = None
    max_marks: Optional[float] = None
    min_marks: Optional[float] = None
    weightage: Optional[int] = None



# ==============================
# ASSESSMENT OCCASIONS (AO)
# ==============================

class CreateAOSchema(BaseModel):
    course_id: int
    section_id: int
    cmot_id: int
    
    ao_name: Optional[str] = None
    ao_method_id: int
    assessment_type_id: int
    
    max_marks: float = Field(..., gt=0)
    
    co_ids: Optional[List[int]] = []
    bloom_levels: Optional[List[int]] = []
    
    direct: int = 1
    sot_id: Optional[int] = None

class UpdateAOSchema(BaseModel):
    cmot_id: Optional[int] = None
    ao_name: Optional[str] = None
    ao_method_id: Optional[int] = None
    assessment_type_id: Optional[int] = None
    max_marks: Optional[float] = None
    
    co_ids: Optional[List[int]] = None
    bloom_levels: Optional[List[int]] = None

    direct: Optional[int] = None
    sot_id: Optional[int] = None


# ==============================
# MISC
# ==============================

class ImportOccasionSchema(BaseModel):
    course_id: int
    section_id: int
    source_course_id: int
    occasion_ids: List[int]

class CiaFinalizeSchema(BaseModel):
    course_id: int
    section_id: Optional[int] = None
    finalize: bool

class AssessmentMethodResponse(BaseModel):
    assess_id: int
    assess_name: Optional[str] = None
    bloom_id: int

    class Config:
        from_attributes = True