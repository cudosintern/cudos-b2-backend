from pydantic import BaseModel
from typing import Optional
from datetime import date


class ProfessionalBodyCreate(BaseModel):
    organization_name: str
    membership_no: str
    membership_type: str
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    description: Optional[str] = None


class ProfessionalBodyUpdate(BaseModel):
    organization_name: str
    membership_no: str
    membership_type: str
    from_date: Optional[date] = None
    to_date: Optional[date] = None
    description: Optional[str] = None


class ProfessionalBodyResponse(BaseModel):
    prof_body_id: int
    organization_name: str
    membership_no: str
    membership_type: str
    from_date: Optional[date]
    to_date: Optional[date]
    description: Optional[str]

    class Config:
        from_attributes = True