from pydantic import BaseModel, Field
from typing import Optional, List


class ProgramItem(BaseModel):
    pgm_id: int
    pgm_title: str
    pgm_acronym: str
    pgm_specialization: Optional[str] = None
    dept_id: int
    pgmtype_id: int
    status: int
    org_id: int

    class Config:
        from_attributes = True


class ProgramDetailsResponse(BaseModel):
    total_no_of_terms: Optional[int] = Field(None, alias="total_terms")
    total_credits: Optional[int] = None
    term_min_credits: Optional[int] = None
    term_max_credits: Optional[int] = None
    term_min_duration: Optional[int] = None
    term_max_duration: Optional[int] = None

    class Config:
        from_attributes = True
        populate_by_name = True


class ProgramListResponse(BaseModel):
    programs: List[ProgramItem]
