from pydantic import BaseModel
from typing import Optional
from datetime import date


class EContentBase(BaseModel):
    econtent_type: Optional[str] = None
    econtent_crs_dev: Optional[str] = None
    econtent_crs_passed: Optional[str] = None
    econtent_crs_offered: Optional[str] = None
    grade_obtained: Optional[str] = None
    econtent_dev_cert_flag: int
    ass_year: Optional[date] = None
    user_id: str


class EContentCreate(EContentBase):
    pass


class EContentUpdate(EContentBase):
    pass


class EContentResponse(EContentBase):
    fec_id: int

    class Config:
        from_attributes = True