from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict


class TloBase(BaseModel):
    topic_id: int
    academic_batch_id: int
    semester_id: int
    crs_id: int
    outcome: str
    bloom: Optional[str] = None
    delivery_method: Optional[str] = None
    delivery_approach: Optional[str] = None
    code: Optional[str] = None


class TloCreate(TloBase):
    pass


class TloUpdate(BaseModel):
    topic_id: Optional[int] = None
    academic_batch_id: Optional[int] = None
    semester_id: Optional[int] = None
    crs_id: Optional[int] = None
    outcome: Optional[str] = None
    bloom: Optional[str] = None
    delivery_method: Optional[str] = None
    delivery_approach: Optional[str] = None
    code: Optional[str] = None


class TloInDB(TloBase):
    tlo_id: int
    created_by: Optional[int] = None
    modified_by: Optional[int] = None
    created_date: Optional[date] = None
    modified_date: Optional[date] = None

    model_config = ConfigDict(from_attributes=True)
