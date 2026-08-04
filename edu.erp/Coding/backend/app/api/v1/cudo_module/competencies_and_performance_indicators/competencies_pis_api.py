from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
from pydantic import BaseModel
from app.core.database import get_db
from app.db.models import (
    IEMSAcademicBatch, PO, Curriculum, 
    CudosPerformanceIndicator, CudosMeasure, CudosComment
)
from app.utils.http_return_helper import returnSuccess, returnException
from datetime import datetime

router = APIRouter()

class POPayload(BaseModel):
    academic_batch_id: Optional[int] = None

class CompetencyPayload(BaseModel):
    pi_id: Optional[int] = None
    pi_statement: str
    po_id: int
    user_id: Optional[int] = None

class PIPayload(BaseModel):
    msr_id: Optional[int] = None
    msr_statement: str
    pi_id: int  # ID of the Competency
    pi_codes: Optional[str] = None
    user_id: Optional[int] = None


@router.get("/get_curriculum_list")
def get_curriculum_list(db: Session = Depends(get_db)):
    """
    Get a simplified list of academic batches (often used as curriculum context).
    """
    try:
        batches = db.query(IEMSAcademicBatch).filter(
            IEMSAcademicBatch.status == 1
        ).all()

        return returnSuccess([
            {
                "academic_batch_id": b.academic_batch_id,
                "academic_batch_code": b.academic_batch_code
            }
            for b in batches
        ])
    except Exception as e:
        return returnException(str(e))

@router.post("/get_po_list")
def get_po_list(payload: POPayload, db: Session = Depends(get_db)):
    """
    Fetch PO Code and PO statements in List by using academic batch id.
    Includes latest BoS comment per PO.
    """
    try:
        academic_batch_id = payload.academic_batch_id
        
        if not academic_batch_id:
            return returnException("academic_batch_id must be provided")

        pos = db.query(PO).filter(
            PO.academic_batch_id == academic_batch_id,
            PO.state_id == 1
        ).all()

        # Fetch latest BoS comment for each PO in one go
        po_ids = [po.po_id for po in pos]
        comments_map = {}
        if po_ids:
            latest_comments = (
                db.query(CudosComment)
                .filter(CudosComment.po_id.in_(po_ids))
                .order_by(CudosComment.po_id, CudosComment.created_date.desc())
                .all()
            )
            # Keep only the latest comment per po_id
            for c in latest_comments:
                if c.po_id not in comments_map:
                    comments_map[c.po_id] = c.cmt_statement

        return returnSuccess([
            {
                "po_id": po.po_id,
                "po_code": po.po_code,
                "po_statement": po.po_statement,
                "bos_comments": comments_map.get(po.po_id, None)
            }
            for po in pos
        ])
    except Exception as e:
        return returnException(str(e))

@router.post("/manage_competency")
def manage_competency(payload: CompetencyPayload, db: Session = Depends(get_db)):
    """
    Add or Edit Competency (CudosPerformanceIndicator)
    """
    try:
        if payload.pi_id:
            # Edit existing
            comp = db.query(CudosPerformanceIndicator).filter(
                CudosPerformanceIndicator.pi_id == payload.pi_id
            ).first()
            if not comp:
                return returnException("Competency not found")
            
            comp.pi_statement = payload.pi_statement
            comp.po_id = payload.po_id
            comp.modified_by = payload.user_id
            comp.modify_date = datetime.now().date()
        else:
            # Add new
            comp = CudosPerformanceIndicator(
                pi_statement=payload.pi_statement,
                po_id=payload.po_id,
                created_by=payload.user_id,
                create_date=datetime.now().date()
            )
            db.add(comp)
        
        db.commit()
        db.refresh(comp)
        return returnSuccess({"pi_id": comp.pi_id}, "Competency saved successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.delete("/delete_competency/{pi_id}")
def delete_competency(pi_id: int, db: Session = Depends(get_db)):
    """
    Delete Competency and its associated PIs
    """
    try:
        # First delete associated PIs (Measures)
        db.query(CudosMeasure).filter(CudosMeasure.pi_id == pi_id).delete()
        
        # Then delete the competency
        comp = db.query(CudosPerformanceIndicator).filter(
            CudosPerformanceIndicator.pi_id == pi_id
        ).first()
        if not comp:
            return returnException("Competency not found")
        
        db.delete(comp)
        db.commit()
        return returnSuccess(None, "Competency and its PIs deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.post("/manage_pi")
def manage_pi(payload: PIPayload, db: Session = Depends(get_db)):
    """
    Add or Edit Performance Indicator (CudosMeasure)
    """
    try:
        if payload.msr_id:
            # Edit existing
            pi = db.query(CudosMeasure).filter(
                CudosMeasure.msr_id == payload.msr_id
            ).first()
            if not pi:
                return returnException("Performance Indicator not found")
            
            pi.msr_statement = payload.msr_statement
            pi.pi_id = payload.pi_id
            pi.pi_codes = payload.pi_codes
        else:
            # Add new
            pi = CudosMeasure(
                msr_statement=payload.msr_statement,
                pi_id=payload.pi_id,
                pi_codes=payload.pi_codes
            )
            db.add(pi)
        
        db.commit()
        db.refresh(pi)
        return returnSuccess({"msr_id": pi.msr_id}, "Performance Indicator saved successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.delete("/delete_pi/{msr_id}")
def delete_pi(msr_id: int, db: Session = Depends(get_db)):
    """
    Delete Performance Indicator (CudosMeasure)
    """
    try:
        pi = db.query(CudosMeasure).filter(
            CudosMeasure.msr_id == msr_id
        ).first()
        if not pi:
            return returnException("Performance Indicator not found")
        
        db.delete(pi)
        db.commit()
        return returnSuccess(None, "Performance Indicator deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.get("/view_competencies_and_pis")
def view_competencies_and_pis(po_id: int, db: Session = Depends(get_db)):
    """
    View Competencies and their nested PIs for a specific PO.
    Returns po_code and po_statement so the frontend modal always shows
    the correct PO regardless of UI state.
    """
    try:
        # Fetch the PO to get its code and statement
        po = db.query(PO).filter(PO.po_id == po_id).first()
        if not po:
            return returnException(f"Program Outcome with id={po_id} not found")

        competencies = db.query(CudosPerformanceIndicator).filter(
            CudosPerformanceIndicator.po_id == po_id
        ).all()
        
        result_competencies = []
        for comp in competencies:
            pis = db.query(CudosMeasure).filter(
                CudosMeasure.pi_id == comp.pi_id
            ).all()
            
            result_competencies.append({
                "pi_id": comp.pi_id,
                "pi_statement": comp.pi_statement,
                "performance_indicators": [
                    {
                        "msr_id": pi.msr_id,
                        "msr_statement": pi.msr_statement,
                        "pi_codes": pi.pi_codes
                    }
                    for pi in pis
                ]
            })
        
        # Return a structured object with PO info + competencies
        # Frontend openView() handles both array and object responses
        return returnSuccess({
            "po_id": po.po_id,
            "po_code": po.po_code,
            "po_statement": po.po_statement,
            "academic_batch_id": po.academic_batch_id,
            "competencies": result_competencies
        })
    except Exception as e:
        return returnException(str(e))

@router.get("/get_bos_comments")
def get_bos_comments(po_id: Optional[int] = None, academic_batch_id: Optional[int] = None, db: Session = Depends(get_db)):
    """
    View BOS comments for a PO or Curriculum
    """
    try:
        query = db.query(CudosComment)
        if po_id:
            query = query.filter(CudosComment.po_id == po_id)
        if academic_batch_id:
            query = query.filter(CudosComment.academic_batch_id == academic_batch_id)
            
        comments = query.all()
        return returnSuccess([
            {
                "comment_id": c.comment_id,
                "cmt_statement": c.cmt_statement,
                "created_date": c.created_date
            }
            for c in comments
        ])
    except Exception as e:
        return returnException(str(e))

