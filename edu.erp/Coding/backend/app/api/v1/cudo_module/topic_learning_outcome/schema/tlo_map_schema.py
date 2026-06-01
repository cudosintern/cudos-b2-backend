from datetime import date
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class TloMapBase(BaseModel):
    tlo_id: int
    clo_id: int
    outcome_element: Optional[int] = None
    pi: Optional[int] = None
    pi_codes: Optional[str] = None
    justification: Optional[str] = None
    academic_batch_id: int
    semester_id: Optional[int] = None
    crs_id: int
    topic_id: int


class TloMapCreate(TloMapBase):
    pass


class TloMapUpdate(BaseModel):
    tlo_id: Optional[int] = None
    clo_id: Optional[int] = None
    outcome_element: Optional[int] = None
    pi: Optional[int] = None
    pi_codes: Optional[str] = None
    justification: Optional[str] = None
    academic_batch_id: Optional[int] = None
    semester_id: Optional[int] = None
    crs_id: Optional[int] = None
    topic_id: Optional[int] = None


class TloMapInDB(TloMapBase):
    tlo_map_id: int
    created_by: Optional[int] = None
    modified_by: Optional[int] = None
    created_date: Optional[date] = None
    modified_date: Optional[date] = None

    model_config = ConfigDict(from_attributes=True)


class TloMapSaveItem(BaseModel):
    tlo_map_id: Optional[int] = None
    tlo_id: int
    clo_id: int
    outcome_element: Optional[int] = None
    pi: Optional[int] = None
    pi_codes: Optional[str] = None
    justification: Optional[str] = None


class TloMapBulkSaveRequest(BaseModel):
    academic_batch_id: int
    semester_id: Optional[int] = None
    crs_id: int
    topic_id: int
    items: List[TloMapSaveItem]


class TloMapSubmitPublishRequest(BaseModel):
    academic_batch_id: int
    semester_id: Optional[int] = None
    crs_id: int
    topic_id: Optional[int] = None
