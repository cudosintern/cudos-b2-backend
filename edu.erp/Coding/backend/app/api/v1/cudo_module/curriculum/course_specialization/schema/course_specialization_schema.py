from pydantic import BaseModel
from typing import Optional
from datetime import date

class CourseDomainBase(BaseModel):
    crs_domain_name: str
    crs_domain_description: str
    dept_id: Optional[int] = 1 

class CourseDomainCreate(CourseDomainBase):
    pass

class CourseDomainUpdate(CourseDomainBase):
    pass

class CourseDomainResponse(CourseDomainBase):
    crs_domain_id: int
    created_by: Optional[int] = None
    modified_by: Optional[int] = None
    create_date: Optional[date] = None
    modify_date: Optional[date] = None

    class Config:
        from_attributes = True