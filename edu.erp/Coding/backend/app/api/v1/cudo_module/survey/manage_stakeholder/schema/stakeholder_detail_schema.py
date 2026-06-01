from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class StakeholderDetailBase(BaseModel):
    stakeholder_group_id: int
    first_name: str
    last_name: str
    email: EmailStr
    contact: Optional[int] = None
    qualification: Optional[str] = None
    academic_batch_id: Optional[int] = 0
    student_usn: Optional[str] = 'null'
    dept_id: Optional[int] = 0
    pgm_id: Optional[int] = 0

class StakeholderDetailCreate(StakeholderDetailBase):
    pass

class StakeholderDetailUpdate(StakeholderDetailBase):
    pass

class StakeholderDetailResponse(StakeholderDetailBase):
    stakeholder_detail_id: int
    status: int
    created_on: datetime
    created_by: int
    modified_on: Optional[datetime] = None
    modified_by: Optional[int] = None

    class Config:
        from_attributes = True

class StatusTogglePayload(BaseModel):
    record_id: int
    status: int

class DuplicateCheckPayload(BaseModel):
    stakeholder_group_id: int
    academic_batch_id: int
    emails: List[str]