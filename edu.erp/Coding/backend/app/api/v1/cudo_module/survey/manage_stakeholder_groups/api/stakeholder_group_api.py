from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException

from app.db.models import CudosSuStakeholderGroup
from app.api.v1.cudo_module.survey.manage_stakeholder_groups.schema.stakeholder_group_schema import (
    StakeholderGroupCreate,
    StakeholderGroupUpdate, 
    StakeholderGroupResponse,
    StatusTogglePayload
)

router = APIRouter()

@router.get("/list")
def get_stakeholder_groups(db: Session = Depends(get_db)):
    try:
        records = db.query(CudosSuStakeholderGroup).order_by(CudosSuStakeholderGroup.stakeholder_group_id.desc()).all()
        data = [StakeholderGroupResponse.model_validate(r).model_dump() for r in records]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching Stakeholder Groups: {str(e)}")

@router.post("/save")
def create_stakeholder_group(
    request: StakeholderGroupCreate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        existing = db.query(CudosSuStakeholderGroup).filter(
            CudosSuStakeholderGroup.title.ilike(request.title)
        ).first()
        
        if existing:
            return returnException("This Stakeholder Group Title already exists.")
            
        user_id = current_user.get("user_id") if current_user else 1
        
        new_record = CudosSuStakeholderGroup(
            title=request.title,
            description=request.description,
            status=1,
            created_by=user_id,
            created_on=datetime.now(),
            student_group=0
        )
        
        db.add(new_record)
        db.commit()
        db.refresh(new_record)
        return returnSuccess(StakeholderGroupResponse.model_validate(new_record).model_dump(), message="Stakeholder Group saved successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error saving Stakeholder Group: {str(e)}")

@router.put("/update/{id}")
def update_stakeholder_group(
    id: int, 
    request: StakeholderGroupUpdate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        record = db.query(CudosSuStakeholderGroup).filter(CudosSuStakeholderGroup.stakeholder_group_id == id).first()
        if not record:
            return returnException("Stakeholder Group not found.")
            
        existing = db.query(CudosSuStakeholderGroup).filter(
            CudosSuStakeholderGroup.title.ilike(request.title),
            CudosSuStakeholderGroup.stakeholder_group_id != id
        ).first()
        
        if existing:
            return returnException("This Stakeholder Group Title already exists.")
            
        record.title = request.title
        record.description = request.description
        record.modified_by = current_user.get("user_id") if current_user else 1
        record.modified_on = datetime.now()
        
        db.commit()
        return returnSuccess(None, message="Stakeholder Group updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating Stakeholder Group: {str(e)}")

@router.post("/toggle-status")
def toggle_status(
    payload: StatusTogglePayload, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        record = db.query(CudosSuStakeholderGroup).filter(CudosSuStakeholderGroup.stakeholder_group_id == payload.record_id).first()
        if not record:
            return returnException("Stakeholder Group not found.")
            
        record.status = payload.status
        record.modified_by = current_user.get("user_id") if current_user else 1
        record.modified_on = datetime.now()
        
        db.commit()
        return returnSuccess(None, message="Status updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating status: {str(e)}")

@router.delete("/delete/{id}")
def delete_stakeholder_group(id: int, db: Session = Depends(get_db)):
    try:
        record = db.query(CudosSuStakeholderGroup).filter(CudosSuStakeholderGroup.stakeholder_group_id == id).first()
        if not record:
            return returnException("Stakeholder Group not found.")
            
        db.delete(record)
        db.commit()
        return returnSuccess(None, message="Stakeholder Group permanently deleted")
    except Exception as e:
        db.rollback()
        return returnException(f"Error deleting Stakeholder Group: {str(e)}")