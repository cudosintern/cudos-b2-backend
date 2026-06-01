from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException

from app.db.models import CudosSuStakeholderDetail
from app.api.v1.cudo_module.survey.manage_stakeholder.schema.stakeholder_detail_schema import (
    StakeholderDetailCreate, 
    StakeholderDetailUpdate, 
    StakeholderDetailResponse,
    StatusTogglePayload,
    DuplicateCheckPayload
)

router = APIRouter()

@router.get("/list")
def get_stakeholders(
    stakeholder_group_id: Optional[int] = Query(None),
    dept_id: Optional[int] = Query(None),
    pgm_id: Optional[int] = Query(None),
    academic_batch_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    try:
        query = db.query(CudosSuStakeholderDetail)
        
        # Apply filters
        if stakeholder_group_id:
            query = query.filter(CudosSuStakeholderDetail.stakeholder_group_id == stakeholder_group_id)
        if dept_id:
            query = query.filter(CudosSuStakeholderDetail.dept_id == dept_id)
        if pgm_id:
            query = query.filter(CudosSuStakeholderDetail.pgm_id == pgm_id)
        if academic_batch_id:
            query = query.filter(CudosSuStakeholderDetail.academic_batch_id == academic_batch_id)
            
        records = query.order_by(CudosSuStakeholderDetail.stakeholder_detail_id.desc()).all()
        data = [StakeholderDetailResponse.model_validate(r).model_dump() for r in records]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching Stakeholders: {str(e)}")

@router.post("/save")
def create_stakeholder(
    request: StakeholderDetailCreate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        # UPDATED: Included academic_batch_id in the uniqueness check
        existing = db.query(CudosSuStakeholderDetail).filter(
            CudosSuStakeholderDetail.email == request.email,
            CudosSuStakeholderDetail.stakeholder_group_id == request.stakeholder_group_id,
            CudosSuStakeholderDetail.academic_batch_id == request.academic_batch_id
        ).first()
        
        if existing:
            return returnException("A stakeholder with this email already exists in this group and curriculum.")
            
        user_id = current_user.get("user_id", current_user.get("id", 1)) if current_user else 1
        
        new_record = CudosSuStakeholderDetail(
            **request.model_dump(),
            status=1,
            created_by=user_id,
            created_on=datetime.now()
        )
        
        db.add(new_record)
        db.commit()
        db.refresh(new_record)
        return returnSuccess(StakeholderDetailResponse.model_validate(new_record).model_dump(), message="Stakeholder added successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error saving Stakeholder: {str(e)}")

@router.put("/update/{id}")
def update_stakeholder(
    id: int, 
    request: StakeholderDetailUpdate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        record = db.query(CudosSuStakeholderDetail).filter(CudosSuStakeholderDetail.stakeholder_detail_id == id).first()
        if not record:
            return returnException("Stakeholder not found.")
            
        # UPDATED: Included academic_batch_id
        existing = db.query(CudosSuStakeholderDetail).filter(
            CudosSuStakeholderDetail.email == request.email,
            CudosSuStakeholderDetail.stakeholder_group_id == request.stakeholder_group_id,
            CudosSuStakeholderDetail.academic_batch_id == request.academic_batch_id,
            CudosSuStakeholderDetail.stakeholder_detail_id != id
        ).first()
        
        if existing:
            return returnException("This email is already in use by another stakeholder in this group and curriculum.")
            
        for key, value in request.model_dump().items():
            setattr(record, key, value)
            
        record.modified_by = current_user.get("user_id", current_user.get("id", 1)) if current_user else 1
        record.modified_on = datetime.now()
        
        db.commit()
        return returnSuccess(None, message="Stakeholder updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating Stakeholder: {str(e)}")

@router.post("/toggle-status")
def toggle_status(
    payload: StatusTogglePayload, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        record = db.query(CudosSuStakeholderDetail).filter(CudosSuStakeholderDetail.stakeholder_detail_id == payload.record_id).first()
        if not record:
            return returnException("Stakeholder not found.")
            
        record.status = payload.status
        record.modified_by = current_user.get("user_id", current_user.get("id", 1)) if current_user else 1
        record.modified_on = datetime.now()
        
        db.commit()
        return returnSuccess(None, message="Status updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating status: {str(e)}")

@router.delete("/delete/{id}")
def delete_stakeholder(id: int, db: Session = Depends(get_db)):
    try:
        record = db.query(CudosSuStakeholderDetail).filter(CudosSuStakeholderDetail.stakeholder_detail_id == id).first()
        if not record:
            return returnException("Stakeholder not found.")
            
        db.delete(record)
        db.commit()
        return returnSuccess(None, message="Stakeholder permanently deleted")
    except Exception as e:
        db.rollback()
        return returnException(f"Error deleting Stakeholder: {str(e)}")

@router.post("/bulk-save")
def bulk_create_stakeholders(
    requests: List[StakeholderDetailCreate], 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        user_id = current_user.get("user_id", current_user.get("id", 1)) if current_user else 1
        inserted_count = 0
        skipped_count = 0
        
        for req in requests:
            # UPDATED: Included academic_batch_id
            existing = db.query(CudosSuStakeholderDetail).filter(
                CudosSuStakeholderDetail.email == req.email,
                CudosSuStakeholderDetail.stakeholder_group_id == req.stakeholder_group_id,
                CudosSuStakeholderDetail.academic_batch_id == req.academic_batch_id
            ).first()
            
            if existing:
                skipped_count += 1
                continue
                
            new_record = CudosSuStakeholderDetail(
                **req.model_dump(),
                status=1,
                created_by=user_id,
                created_on=datetime.now()
            )
            db.add(new_record)
            inserted_count += 1
            
        db.commit()
        return returnSuccess(None, message=f"Bulk import complete: {inserted_count} added, {skipped_count} skipped (duplicates).")
    except Exception as e:
        db.rollback()
        return returnException(f"Error during bulk import: {str(e)}")


#Endpoint to check duplicates in real-time during preview
@router.post("/check-duplicates")
def check_duplicates(payload: DuplicateCheckPayload, db: Session = Depends(get_db)):
    try:
        existing = db.query(CudosSuStakeholderDetail.email).filter(
            CudosSuStakeholderDetail.stakeholder_group_id == payload.stakeholder_group_id,
            CudosSuStakeholderDetail.academic_batch_id == payload.academic_batch_id,
            CudosSuStakeholderDetail.email.in_(payload.emails)
        ).all()
        
        existing_emails = [r[0] for r in existing]
        return returnSuccess(existing_emails)
    except Exception as e:
        return returnException(f"Error checking duplicates: {str(e)}")