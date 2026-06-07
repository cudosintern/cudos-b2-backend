from pydantic import BaseModel
from typing import Optional
from datetime import date


class FacultyInternshipBase(BaseModel):
    user_itci_name: str
    user_itci_comp_place: str
    outcome_itci: Optional[str] = None
    duration: int
    duration_unit: int
    ass_year: date


class FacultyInternshipCreate(FacultyInternshipBase):
    pass


class FacultyInternshipUpdate(FacultyInternshipBase):
    pass


class FacultyInternshipResponse(FacultyInternshipBase):
    fc_itci_id: int

    class Config:
        from_attributes = True