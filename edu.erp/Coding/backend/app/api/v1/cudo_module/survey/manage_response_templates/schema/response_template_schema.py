from pydantic import BaseModel
from typing import List, Optional

class ScaleOptionSchema(BaseModel):
    answer_options_id: Optional[int] = None
    options: str
    option_val: int

class ResponseTemplateCreate(BaseModel):
    name: str
    feedbk_flag: int
    options_list: List[ScaleOptionSchema]

class ResponseTemplateUpdate(ResponseTemplateCreate):
    pass

class StatusTogglePayload(BaseModel):
    record_id: int
    status: int