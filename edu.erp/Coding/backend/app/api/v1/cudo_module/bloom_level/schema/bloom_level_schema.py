from pydantic import BaseModel
from typing import Optional

# --- Main Schema (Used for Saving & Editing) ---
class BloomLevelSchema(BaseModel):
    bloom_id: Optional[int] = None 
    bld_id: Optional[int] = None 
    level: str 
    learning: str 
    description: str
    bloom_actionverbs: str

    class Config:
        from_attributes = True

# --- Delete Schema (Used for Deleting) ---
class BloomLevelDeleteSchema(BaseModel):
    bloom_id: int