from pydantic import BaseModel
from typing import Optional


class AcademyDataBase(BaseModel):
    academy: str
    institute_name: str


class AcademyDataCreate(AcademyDataBase):
    pass


class AcademyDataUpdate(AcademyDataBase):
    pass


class AcademyDataResponse(AcademyDataBase):
    acd_member_id: int

    class Config:
        from_attributes = True