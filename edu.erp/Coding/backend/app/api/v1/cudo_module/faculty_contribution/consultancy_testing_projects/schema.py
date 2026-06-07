from pydantic import BaseModel
from typing import Optional
from datetime import date


class ConsultancyProjectCreate(BaseModel):
    project_code: str
    project_title: str
    client: str
    user_role: int
    consultant: str
    co_consultant: Optional[str] = None
    amount: float
    abstract: str
    status: int
    year: date
    completion_year: Optional[date] = None


class InnovativeProjectCreate(BaseModel):
    event_name: str
    date_of_event: date
    place_of_event: str
    website: Optional[str] = None