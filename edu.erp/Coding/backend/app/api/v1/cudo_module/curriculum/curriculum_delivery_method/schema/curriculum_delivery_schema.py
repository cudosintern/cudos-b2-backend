from pydantic import BaseModel
from typing import Optional, List
from datetime import date

class DeliveryMethodBase(BaseModel):
    delivery_mtd_name: str
    delivery_mtd_desc: Optional[str] = None
    academic_batch_id: Optional[int] = None
    crs_id: Optional[int] = None
    import_ref_crclm_dm_id: Optional[int] = None
    
    bloom_levels: Optional[List[int]] = [] 

class DeliveryMethodCreate(DeliveryMethodBase):
    pass

class DeliveryMethodUpdate(DeliveryMethodBase):
    pass

class DeliveryMethodResponse(DeliveryMethodBase):
    crclm_dm_id: int
    created_by: Optional[int] = None
    modified_by: Optional[int] = None
    created_date: Optional[date] = None
    modified_date: Optional[date] = None

    class Config:
        from_attributes = True