from pydantic import BaseModel
from typing import Optional
from datetime import date

class BookChapterCreate(BaseModel):
    user_id: int
    book_title: str
    chapter_title: str
    authors: Optional[str] = None
    editor: Optional[str] = None
    isbn_no: Optional[str] = None
    description: Optional[str] = None
    publisher_details: Optional[str] = None
    year: Optional[date] = None


class BookChapterUpdate(BookChapterCreate):
    pass