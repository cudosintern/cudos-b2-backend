# =========================================
# schema.py
# =========================================

from pydantic import BaseModel
from typing import Optional
from datetime import date


class ResearchProjectBase(BaseModel):
    project_title: str

    role: int

    sanctioned_date: date

    duration: Optional[int] = None

    collaboration: Optional[str] = None

    team_members: Optional[str] = None

    status: int

    quantum_amount: Optional[int] = None

    funding_agency: Optional[str] = None

    amount_utilized: Optional[int] = None

    outcome_project: Optional[str] = None


class ResearchProjectCreate(ResearchProjectBase):
    pass


class ResearchProjectUpdate(ResearchProjectBase):
    pass