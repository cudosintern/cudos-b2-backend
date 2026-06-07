from pydantic import BaseModel
from datetime import date, datetime

class CourseCreate(BaseModel):
    title: str
    from_date: date
    to_date: date
    duration: int
    platform: str


class CourseUpdate(CourseCreate):
    pass


class CourseResponse(BaseModel):
    id: int
    title: str
    from_date: date
    to_date: date
    duration: int
    platform: str
    created_by: int
    created_date: datetime

    class Config:
        from_attributes = True