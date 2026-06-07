from pydantic import BaseModel
from typing import Optional
from datetime import date


class PatentBase(BaseModel):
    patent_title: str
    inventors: Optional[str] = ""
    patent_no: str
    abstract: str
    link: Optional[str] = ""
    status: Optional[int] = None
    patent_type: Optional[int] = None
    year: Optional[date] = None


class PatentCreate(PatentBase):
    pass


class PatentUpdate(PatentBase):
    pass


class PatentResponse(PatentBase):
    patent_id: int
    user_id: int

    class Config:
        from_attributes = True