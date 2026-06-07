from pydantic import BaseModel
from typing import Optional


class AwardCreate(BaseModel):
    award_name: str
    award_for: str
    spo_oganization: Optional[str] = None
    venue: Optional[str] = None
    remarks: Optional[str] = None
    cash_award: Optional[float] = 0
    year: str


class AwardResponse(BaseModel):
    award_id: int
    award_name: str
    award_for: str
    spo_oganization: Optional[str]
    venue: Optional[str]
    remarks: Optional[str]
    cash_award: Optional[float]
    year: str

    class Config:
        from_attributes = True