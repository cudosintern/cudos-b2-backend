from pydantic import BaseModel
from typing import Optional
from datetime import date


class SeminarWorkshopBase(BaseModel):
    program_title: str
    training_type: int
    level: int
    user_role: int
    invited: int
    event_organizer: Optional[str] = None
    venue: Optional[str] = None
    from_date: date
    to_date: date
    highlight: Optional[str] = None


class SeminarWorkshopCreate(SeminarWorkshopBase):
    pass


class SeminarWorkshopUpdate(SeminarWorkshopBase):
    pass


class SeminarWorkshopResponse(SeminarWorkshopBase):
    twca_id: int

    class Config:
        from_attributes = True