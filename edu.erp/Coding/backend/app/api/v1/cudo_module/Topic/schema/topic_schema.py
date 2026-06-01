from datetime import date
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class TopicBase(BaseModel):
    topic_code: Optional[str] = None
    topic_title: str
    t_unit_id: Optional[int] = None
    topic_content: Optional[str] = None
    topic_hrs: Optional[str] = None
    num_of_sessions: Optional[float] = None
    marks_expt: Optional[float] = None
    correlation_with_theory: Optional[str] = None
    conduction_date: Optional[date] = None
    actual_delivery_date: Optional[date] = None
    category_id: Optional[int] = None
    academic_batch_id: int
    semester_id: int
    crs_id: int
    state_id: Optional[int] = None
    import_ref_topic_id: Optional[int] = None
    delivery_methods: List[str] = []


class TopicCreate(TopicBase):
    pass


class TopicUpdate(BaseModel):
    topic_code: Optional[str] = None
    topic_title: Optional[str] = None
    t_unit_id: Optional[int] = None
    topic_content: Optional[str] = None
    topic_hrs: Optional[str] = None
    num_of_sessions: Optional[float] = None
    marks_expt: Optional[float] = None
    correlation_with_theory: Optional[str] = None
    conduction_date: Optional[date] = None
    actual_delivery_date: Optional[date] = None
    category_id: Optional[int] = None
    academic_batch_id: Optional[int] = None
    semester_id: Optional[int] = None
    crs_id: Optional[int] = None
    state_id: Optional[int] = None
    import_ref_topic_id: Optional[int] = None
    delivery_methods: Optional[List[str]] = None


class TopicInDB(TopicBase):
    topic_id: int
    created_by: int
    modified_by: Optional[int] = None
    created_date: date
    modified_date: Optional[date] = None

    model_config = ConfigDict(from_attributes=True)
