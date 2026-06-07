from pydantic import BaseModel
from typing import Optional


class ResearchPublicationBase(BaseModel):
    title: Optional[str] = None
    publication_title: Optional[str] = None
    publication_type: Optional[int] = None
    publication_level: Optional[int] = None
    co_authors: Optional[str] = None
    citation_count: Optional[str] = None
    i10_index: Optional[int] = 0
    vol_no: Optional[str] = None
    issue_no: Optional[str] = None
    pages: Optional[str] = None
    publication_date: Optional[str] = None
    issn: Optional[str] = None
    doi: Optional[str] = None
    publisher: Optional[str] = None
    publication_online: Optional[str] = None
    index_terms: Optional[str] = None
    status: Optional[int] = None
    publication_prize_won: Optional[str] = None
    abstract: Optional[str] = None
    page_no: Optional[str] = None
    inst_affiliation_name: Optional[str] = None
    impact_factor: Optional[str] = None
    snip: Optional[str] = None
    sjr: Optional[str] = None
    publication_online: Optional[str] = None
    hindex: Optional[int] = 0
    conference_name: Optional[str] = None
    event_organizer_name: Optional[str] = None
    user_id: Optional[int] = None


class ResearchPublicationCreate(ResearchPublicationBase):
    pass


class ResearchPublicationUpdate(ResearchPublicationBase):
    pass