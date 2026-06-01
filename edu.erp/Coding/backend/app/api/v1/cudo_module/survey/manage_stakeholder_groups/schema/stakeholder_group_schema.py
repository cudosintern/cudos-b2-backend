from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class StakeholderGroupBase(BaseModel):
    title: str
    description: Optional[str] = None

class StakeholderGroupCreate(StakeholderGroupBase):
    pass

class StakeholderGroupUpdate(StakeholderGroupBase):
    pass

class StakeholderGroupResponse(StakeholderGroupBase):
    stakeholder_group_id: int
    status: int
    created_on: datetime
    created_by: int
    modified_on: Optional[datetime] = None
    modified_by: Optional[int] = None
    student_group: Optional[int] = 0

    class Config:
        from_attributes = True

class StatusTogglePayload(BaseModel):
    record_id: int
    status: int