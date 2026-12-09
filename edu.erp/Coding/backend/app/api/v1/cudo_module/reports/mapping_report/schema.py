from pydantic import BaseModel
from typing import List, Optional


class DropdownResponse(BaseModel):
    label: str
    value: int


class MappingValue(BaseModel):
    map_level: Optional[str] = ""
    justification: Optional[str] = ""


class POPeoRow(BaseModel):
    po_id: int
    po_name: str
    values: List[MappingValue]


class COPORow(BaseModel):
    clo_id: int
    clo_statement: str
    values: List[MappingValue]


class PEODetails(BaseModel):
    peo_id: int
    peo_reference: str
    peo_statement: str