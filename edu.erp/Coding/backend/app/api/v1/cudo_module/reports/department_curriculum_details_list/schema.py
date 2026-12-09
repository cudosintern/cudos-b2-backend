from pydantic import BaseModel
from typing import List, Optional


class POResponse(BaseModel):
    code: str
    text: str


class BloomResponse(BaseModel):
    no: int
    level: str
    characteristics: Optional[str]
    verbs: Optional[str]


class CurriculumDropdownResponse(BaseModel):
    academic_batch_id: int
    curriculum_name: str


class DepartmentCurriculumResponse(BaseModel):

    curriculum_name: str

    vision: Optional[str]

    mission: List[str]

    mission_elements: List[str]

    peos: List[str]

    attendees: str

    meeting_notes: str

    pos: List[POResponse]

    blooms: List[BloomResponse]