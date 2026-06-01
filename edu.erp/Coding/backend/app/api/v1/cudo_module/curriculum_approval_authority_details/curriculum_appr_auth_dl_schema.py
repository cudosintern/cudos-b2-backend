from pydantic import BaseModel
from datetime import date

class PEOPOApproverCreate(BaseModel):
    academic_batch_id: int
    approver_id: int
    dept_id: int
    last_date: date