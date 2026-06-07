from pydantic import BaseModel
from typing import Optional


class SponsoredProjectBase(BaseModel):
    project_title: str
    spo_oganization: str
    collaborating_organization: Optional[str] = None
    investigator: str
    co_investigator: Optional[str] = None
    amount: float
    sanc_dept: Optional[str] = None
    project_type: Optional[str] = None
    year: Optional[str] = None
    duration: int
    abstract: Optional[str] = None
    status: Optional[int] = None
    spo_status: Optional[str] = None


class SponsoredProjectCreate(SponsoredProjectBase):
    pass


class SponsoredProjectUpdate(SponsoredProjectBase):
    pass


class SponsoredProjectResponse(SponsoredProjectBase):
    s_id: int

    class Config:
        from_attributes = True