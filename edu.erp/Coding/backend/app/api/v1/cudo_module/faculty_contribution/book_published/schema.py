from pydantic import BaseModel
from typing import Optional
from datetime import date


class BookPublishedBase(BaseModel):
    book_title: str
    type: int
    published_date: Optional[date] = None
    isbn: str
    book_no: Optional[str] = None
    copyright_date: Optional[date] = None
    no_of_chapters: Optional[int] = None
    author: int
    co_authors: Optional[str] = None
    languages: Optional[str] = None
    published_in: Optional[str] = None
    publisher: str
    about_book: Optional[str] = None


class BookPublishedCreate(BookPublishedBase):
    pass


class BookPublishedUpdate(BookPublishedBase):
    text_ref_id: int


class BookPublishedResponse(BookPublishedBase):
    text_ref_id: int

    class Config:
        from_attributes = True