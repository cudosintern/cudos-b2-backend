from pydantic import BaseModel
from typing import Optional
from datetime import date


class FellowshipScholarshipBase(BaseModel):
    fellow_scholar_for: str
    awarded_by: str
    awardee_name: Optional[str] = None
    year: date
    end_year: date
    amount: float
    abstract: Optional[str] = None
    type: Optional[int] = None


class FellowshipScholarshipCreate(FellowshipScholarshipBase):
    user_id: int
    created_by: Optional[int] = None


class FellowshipScholarshipUpdate(FellowshipScholarshipBase):
    scholar_id: int
    modified_by: Optional[int] = None


class FellowshipScholarshipResponse(FellowshipScholarshipBase):
    scholar_id: int

    class Config:
        from_attributes = True