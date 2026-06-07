from pydantic import BaseModel
from typing import Optional


class FacultyWorkloadSave(BaseModel):
    my_wid: Optional[int] = None
    user_id: int
    dept_id: int
    program_type: int
    program: int
    program_category: int

    academic_year: str   # keep this ONLY
    semester: int
    work_type: int
    type_of_work: str

    workload_percent: Optional[float] = None
    workload_hours: Optional[float] = None