from fastapi import APIRouter, Depends, HTTPException, Header, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from datetime import datetime
from typing import Optional, List

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException
from app.db.models import AccreditationType, AccreditationTypeDetails, MasterTypeDetails
from app.api.v1.cudo_module.generic_program_outcome.generic_po_schema import (
    AccreditationTypeCreate,
    AccreditationTypeUpdate,
    AccreditationTypeResponse,
    AccreditationTypeDetailsCreate,
    AccreditationTypeDetailsNestedUpdate,
    AccreditationTypeDetailsResponse
)
from app.api.v1.cudo_module.program_outcome.model.po_type_model import PoType
from app.api.v1.cudo_module.program_outcome.schema.po_type_schema import (
    PoTypeCreate,
    PoTypeUpdate
)

router = APIRouter()

# --- Accreditation Type Endpoints ---

@router.get("/accreditation_types")
def list_accreditation_types(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    org_id: Optional[int] = Header(None)
):
    """
    Fetch all Accreditation Types with their POs.
    """
    try:
        query = db.query(AccreditationType).options(joinedload(AccreditationType.details))
        if search:
            search_term = f"%{search.strip()}%"
            query = query.filter(
                func.lower(AccreditationType.atype_name).like(func.lower(search_term)) |
                func.lower(AccreditationType.atype_description).like(func.lower(search_term))
            )
        
        items = query.order_by(AccreditationType.atype_id.desc()).offset(skip).limit(limit).all()
        response_data = [AccreditationTypeResponse.model_validate(item).model_dump() for item in items]
        return returnSuccess(response_data)
    except Exception as e:
        return returnException(f"Error fetching Accreditation Types: {str(e)}")


@router.post("/accreditation_types")
def create_accreditation_type(
    request: AccreditationTypeCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    org_id: Optional[int] = Header(None)
):
    try:
        user_id = current_user.get('user_id')
        
        # Check for existing Accreditation Type by name
        existing = db.query(AccreditationType).filter(
            func.lower(AccreditationType.atype_name) == func.lower(request.atype_name.strip())
        ).first()
        if existing:
             return returnException(f"Accreditation Type '{request.atype_name}' already exists")

        # Create Accreditation Type
        new_item = AccreditationType(
            atype_name=request.atype_name.strip(),
            atype_description=request.atype_description.strip(),
            entity_id=request.entity_id,
            created_by=user_id,
            created_date=datetime.now()
        )
        db.add(new_item)
        db.flush() # Flush to get the ID for new_item

        # Process nested Details if present
        if request.details:
            for detail_data in request.details:
                # Check PO Type if provided
                if detail_data.po_type_id:
                     po_type = db.query(PoType).filter(PoType.po_type_id == detail_data.po_type_id).first()
                     if not po_type:
                         raise Exception(f"PO Type with ID {detail_data.po_type_id} not found")

                new_detail = AccreditationTypeDetails(
                    po_code=detail_data.po_code.strip(),
                    atype_details_name=detail_data.atype_details_name.strip(),
                    atype_details_description=detail_data.atype_details_description.strip(),
                    po_type_id=detail_data.po_type_id,
                    atype_id=new_item.atype_id, 
                    created_by=user_id,
                    created_date=datetime.now()
                )
                db.add(new_detail)

        db.commit()
        db.refresh(new_item)
        # Re-fetch with relationships for response
        query = db.query(AccreditationType).filter(AccreditationType.atype_id == new_item.atype_id).options(joinedload(AccreditationType.details))
        final_item = query.first()
        return returnSuccess(AccreditationTypeResponse.model_validate(final_item).model_dump(), message="Created successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error creating Accreditation Type: {str(e)}")


@router.put("/accreditation_types/{id}")
def update_accreditation_type(
    id: int,
    request: AccreditationTypeUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    org_id: Optional[int] = Header(None)
):
    try:
        user_id = current_user.get('user_id')
        item = db.query(AccreditationType).filter(AccreditationType.atype_id == id).first()
        if not item:
            raise HTTPException(status_code=404, detail="Accreditation Type not found")

        if request.atype_name and request.atype_name.strip() != item.atype_name:
             existing = db.query(AccreditationType).filter(
                func.lower(AccreditationType.atype_name) == func.lower(request.atype_name.strip()),
                AccreditationType.atype_id != id
             ).first()
             if existing:
                 return returnException(f"Accreditation Type '{request.atype_name}' already exists")
             item.atype_name = request.atype_name.strip()

        if request.atype_description is not None:
            item.atype_description = request.atype_description.strip()
        if request.entity_id is not None:
            item.entity_id = request.entity_id
        
        item.modified_by = user_id
        item.modified_date = datetime.now()

        # Handle Nested Details
        if request.details is not None:
             # Fetch existing Details
             existing_details = db.query(AccreditationTypeDetails).filter(AccreditationTypeDetails.atype_id == id).all()
             existing_detail_map = {d.atype_details_id: d for d in existing_details}
             
             incoming_detail_ids = set()
             
             for detail_data in request.details:
                 if detail_data.atype_details_id and detail_data.atype_details_id in existing_detail_map:
                     # Update existing
                     existing_detail = existing_detail_map[detail_data.atype_details_id]
                     if detail_data.po_code: existing_detail.po_code = detail_data.po_code.strip()
                     if detail_data.atype_details_name: existing_detail.atype_details_name = detail_data.atype_details_name.strip()
                     if detail_data.atype_details_description: existing_detail.atype_details_description = detail_data.atype_details_description.strip()
                     if detail_data.po_type_id: existing_detail.po_type_id = detail_data.po_type_id
                     
                     existing_detail.modified_by = user_id
                     existing_detail.modified_date = datetime.now()
                     incoming_detail_ids.add(detail_data.atype_details_id)
                 else:
                     # Create new Detail
                     new_detail = AccreditationTypeDetails(
                         po_code=detail_data.po_code.strip(),
                         atype_details_name=detail_data.atype_details_name.strip(),
                         atype_details_description=detail_data.atype_details_description.strip(),
                         po_type_id=detail_data.po_type_id,
                         atype_id=id,
                         created_by=user_id,
                         created_date=datetime.now()
                     )
                     db.add(new_detail)
             
             # Delete missing Details
             for detail_id, detail in existing_detail_map.items():
                 if detail_id not in incoming_detail_ids:
                     db.delete(detail)

        db.commit()
        
        # Refresh and return
        query = db.query(AccreditationType).filter(AccreditationType.atype_id == id).options(joinedload(AccreditationType.details))
        final_item = query.first()
        return returnSuccess(AccreditationTypeResponse.model_validate(final_item).model_dump(), message="Updated successfully")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating Accreditation Type: {str(e)}")


@router.delete("/accreditation_types/{id}")
def delete_accreditation_type(
    id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        # Check if item exists
        item = db.query(AccreditationType).filter(AccreditationType.atype_id == id).first()
        if not item:
            raise HTTPException(status_code=404, detail="Accreditation Type not found")
            
        # Due to cascade="all, delete-orphan" in relationship, deleting item should delete POs.
        db.delete(item)
        db.commit()
        return returnSuccess(None, message="Deleted successfully")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(f"Error from delete: {str(e)}")


@router.get("/po_types")
def list_po_types(
        db: Session = Depends(get_db),
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        org_id: Optional[int] = Header(None)
):

    try:
        query = db.query(PoType.po_type_id, PoType.po_type_name).filter(PoType.status == 1)

        # Apply search filter if provided
        if search:
            search_term = f"%{search.strip()}%"
            query = query.filter(
                func.lower(PoType.po_type_name).like(func.lower(search_term)) |
                func.lower(PoType.po_type_description).like(func.lower(search_term))
            )

        total = query.count()
        po_types = query.offset(skip).limit(limit).all()

        response_data = [{"po_type_id": po.po_type_id, "po_type_name": po.po_type_name} for po in po_types]

        return returnSuccess(response_data)
    except Exception as e:
        return returnException(f"Error fetching Program Outcomes: {str(e)}")


@router.get("/po_codes")
def list_po_codes(
        db: Session = Depends(get_db),
        org_id: Optional[int] = Header(None)
):
    """
    Fetch PO codes from cudos_master_type_details for master_type_id = 60
    """
    try:
        query = db.query(MasterTypeDetails.mt_details_id, MasterTypeDetails.mt_details_name)\
            .filter(MasterTypeDetails.master_type_id == 60, MasterTypeDetails.mtd_status == 0)

        po_codes = query.all()

        response_data = [{"mt_details_id": po.mt_details_id, "mt_details_name": po.mt_details_name} for po in po_codes]

        return returnSuccess(response_data)
    except Exception as e:
        return returnException(f"Error fetching PO Codes: {str(e)}")