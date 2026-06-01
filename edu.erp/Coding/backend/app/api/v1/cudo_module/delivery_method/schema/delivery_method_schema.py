from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class DeliveryMethodBase(BaseModel):
    delivery_mtd_name: str
    delivery_mtd_desc: Optional[str] = None
    bloom_levels: Optional[List[int]] = []

class CreateDeliveryMethod(DeliveryMethodBase):
    pass

class UpdateDeliveryMethod(BaseModel):
    delivery_mtd_name: Optional[str] = None
    delivery_mtd_desc: Optional[str] = None
    bloom_levels: Optional[List[int]] = None
    status: Optional[int] = None

class DeliveryMethodInDB(DeliveryMethodBase):
    delivery_mtd_id: int
    status: int = 1
    created_by: Optional[int] = None
    created_date: Optional[date] = None
    modified_by: Optional[int] = None
    modified_date: Optional[date] = None

    class Config:
        from_attributes = True
