from pydantic import BaseModel
from typing import Optional


# =========================
# CREATE / UPDATE
# =========================
class BoardMemberCreate(BaseModel):
    member_position: str
    journal_name: str


# =========================
# RESPONSE
# =========================
class BoardMemberResponse(BaseModel):
    members_id: int
    member_position: str
    journal_name: str

    class Config:
        from_attributes = True