from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date
from fastapi.encoders import jsonable_encoder

from app.core.database import get_db
from app.utils.http_return_helper import returnSuccess, returnException
from app.db.models import CudosPeoPoApprover
from app.api.v1.cudo_module.curriculum_approval_authority_details.curriculum_appr_auth_dl_schema import PEOPOApproverCreate

router = APIRouter()

# =====================================================
# ✅ GET ALL RECORDS (NO INPUT REQUIRED)
# =====================================================
@router.get("/peo-po-approver")
def get_all_peo_po_approver(db: Session = Depends(get_db)):
    try:
        records = db.query(CudosPeoPoApprover).filter(
            CudosPeoPoApprover.entity_id == 13
        ).all()

        if not records:
            return returnException("No records found")

        # Automatically converts date → string
        return returnSuccess(
            "Records fetched successfully",
            jsonable_encoder(records)
        )

    except Exception as e:
        return returnException(str(e))


# =====================================================
# ✅ CREATE
# =====================================================
@router.post("/peo-po-approver")
def create_peo_po_approver(
    request: PEOPOApproverCreate,
    db: Session = Depends(get_db)
):
    try:
        existing = db.query(CudosPeoPoApprover).filter(
            CudosPeoPoApprover.academic_batch_id == request.academic_batch_id,
            CudosPeoPoApprover.dept_id == request.dept_id,
            CudosPeoPoApprover.entity_id == 13
        ).first()

        if existing:
            return returnException("Approver already assigned for this school and curriculum")

        new_record = CudosPeoPoApprover(
            entity_id=13,
            academic_batch_id=request.academic_batch_id,
            approver_id=request.approver_id,
            dept_id=request.dept_id,
            last_date=request.last_date,
            created_by=request.approver_id,
            created_date=date.today()
        )

        db.add(new_record)
        db.commit()
        db.refresh(new_record)

        return returnSuccess("Approval authority saved successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))


# =====================================================
# ✅ UPDATE
# =====================================================
@router.put("/peo-po-approver/{aid}")
def update_peo_po_approver(
    aid: int,
    request: PEOPOApproverCreate,
    db: Session = Depends(get_db)
):
    try:
        record = db.query(CudosPeoPoApprover).filter(
            CudosPeoPoApprover.aid == aid,
            CudosPeoPoApprover.entity_id == 13
        ).first()

        if not record:
            return returnException("Record not found")

        existing = db.query(CudosPeoPoApprover).filter(
            CudosPeoPoApprover.academic_batch_id == request.academic_batch_id,
            CudosPeoPoApprover.dept_id == request.dept_id,
            CudosPeoPoApprover.entity_id == 13,
            CudosPeoPoApprover.aid != aid
        ).first()

        if existing:
            return returnException("Approver already assigned for this school and curriculum")

        record.academic_batch_id = request.academic_batch_id
        record.approver_id = request.approver_id
        record.dept_id = request.dept_id
        record.last_date = request.last_date
        record.modified_by = request.approver_id
        record.modified_date = date.today()

        db.commit()
        db.refresh(record)

        return returnSuccess("Approval authority updated successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))