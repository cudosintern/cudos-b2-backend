from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional, List
from datetime import datetime

# --- Accreditation Type Details Schemas ---

class AccreditationTypeDetailsBase(BaseModel):
    po_code: str
    atype_details_name: str
    atype_details_description: str
    po_type_id: int
    atype_id: Optional[int] = None

    @field_validator('po_code')
    @classmethod
    def validate_po_code(cls, v):
        if not v or not v.strip():
            raise ValueError('PO Code is required')
        if len(v.strip()) > 10:
            raise ValueError('PO Code must not exceed 10 characters')
        return v.strip()

    @field_validator('atype_details_name')
    @classmethod
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Name is required')
        if len(v.strip()) > 100:
            raise ValueError('Name must not exceed 100 characters')
        return v.strip()

    @field_validator('atype_details_description')
    @classmethod
    def validate_description(cls, v):
        if not v or not v.strip():
            raise ValueError('Description is required')
        if len(v.strip()) > 2000:
            raise ValueError('Description must not exceed 2000 characters')
        return v.strip()


class AccreditationTypeDetailsCreate(AccreditationTypeDetailsBase):
    created_by: Optional[int] = None


class AccreditationTypeDetailsUpdate(BaseModel):
    po_code: Optional[str] = None
    atype_details_name: Optional[str] = None
    atype_details_description: Optional[str] = None
    po_type_id: Optional[int] = None
    modified_by: Optional[int] = None

    @field_validator('po_code')
    @classmethod
    def validate_po_code(cls, v):
        if v is not None:
            if not v.strip():
                raise ValueError('PO Code cannot be empty')
            if len(v.strip()) > 10:
                raise ValueError('PO Code must not exceed 10 characters')
            return v.strip()
        return v

    @field_validator('atype_details_name')
    @classmethod
    def validate_name(cls, v):
        if v is not None:
            if not v.strip():
                raise ValueError('Name cannot be empty')
            if len(v.strip()) > 100:
                raise ValueError('Name must not exceed 100 characters')
            return v.strip()
        return v


class AccreditationTypeDetailsNestedUpdate(AccreditationTypeDetailsBase):
    atype_details_id: Optional[int] = None
    modified_by: Optional[int] = None


class AccreditationTypeDetailsResponse(AccreditationTypeDetailsBase):
    atype_details_id: int
    created_date: Optional[datetime] = None
    created_by: Optional[int] = None
    modified_date: Optional[datetime] = None
    modified_by: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


# --- Accreditation Type Schemas ---

class AccreditationTypeBase(BaseModel):
    atype_name: str
    atype_description: str
    entity_id: int

    @field_validator('atype_name')
    @classmethod
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Accreditation Type Name is required')
        if len(v.strip()) > 100:
            raise ValueError('Name must not exceed 100 characters')
        return v.strip()

    @field_validator('atype_description')
    @classmethod
    def validate_description(cls, v):
        if v and len(v.strip()) > 2000:
            raise ValueError('Description must not exceed 2000 characters')
        return v.strip()


class AccreditationTypeCreate(AccreditationTypeBase):
    created_by: Optional[int] = None
    details: Optional[List[AccreditationTypeDetailsCreate]] = None


class AccreditationTypeUpdate(BaseModel):
    atype_name: Optional[str] = None
    atype_description: Optional[str] = None
    entity_id: Optional[int] = None
    modified_by: Optional[int] = None
    details: Optional[List[AccreditationTypeDetailsNestedUpdate]] = None

    @field_validator('atype_name')
    @classmethod
    def validate_name(cls, v):
        if v is not None:
             if not v.strip():
                 raise ValueError('Accreditation Type Name cannot be empty')
             if len(v.strip()) > 100:
                 raise ValueError('Name must not exceed 100 characters')
             return v.strip()
        return v

    @field_validator('atype_description')
    @classmethod
    def validate_description(cls, v):
        if v is not None and len(v.strip()) > 2000:
            raise ValueError('Description must not exceed 2000 characters')
        return v.strip() if v else v


class AccreditationTypeResponse(AccreditationTypeBase):
    atype_id: int
    created_by: Optional[int] = None
    modified_by: Optional[int] = None
    created_date: Optional[datetime] = None
    modified_date: Optional[datetime] = None
    details: Optional[List[AccreditationTypeDetailsResponse]] = None

    model_config = ConfigDict(from_attributes=True)
