from pydantic import BaseModel
from typing import Optional
from datetime import date


class ConferenceSeminarSchema(BaseModel):

    program_title: str

    type: int

    level: int

    event_organizer: Optional[str] = None

    collaboration: Optional[str] = None

    start_date: date

    end_date: date

    sponsored_by: str

    your_role: str

    duration_hours: Optional[int] = None

    duration_minutes: Optional[int] = None

    no_of_participants: Optional[int] = None

    venue: Optional[str] = None

    amount: Optional[float] = None

    days: Optional[int] = None

    highlights: Optional[str] = None

    user_id: int

    created_by: Optional[int] = None

    modified_by: Optional[int] = None