from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date
from pydantic import BaseModel

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException

from app.db.models import CudosSuQuestionType
from app.api.v1.cudo_module.survey.manage_su_question_types.schema.question_type_schema import (
    QuestionTypeCreate, 
    QuestionTypeUpdate, 
    QuestionTypeResponse
)

router = APIRouter()

class StatusTogglePayload(BaseModel):
    record_id: int
    status: int

@router.get("/list")
def get_question_types(db: Session = Depends(get_db)):
    try:
        records = db.query(CudosSuQuestionType).order_by(CudosSuQuestionType.question_type_id.desc()).all()
        data = [QuestionTypeResponse.model_validate(r).model_dump() for r in records]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching Question Types: {str(e)}")

@router.post("/save")
def create_question_type(
    request: QuestionTypeCreate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        existing = db.query(CudosSuQuestionType).filter(
            CudosSuQuestionType.question_type_name.ilike(request.question_type_name)
        ).first()
        
        if existing:
            return returnException("This Question Type Name already exists.")
            
        user_id = current_user.get("user_id") if current_user else None
        
        new_record = CudosSuQuestionType(
            question_type_name=request.question_type_name,
            description=request.description,
            status=1,
            modified_by=user_id,
            modify_date=date.today()
        )
        
        db.add(new_record)
        db.commit()
        db.refresh(new_record)
        return returnSuccess(QuestionTypeResponse.model_validate(new_record).model_dump(), message="Question Type saved successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error saving Question Type: {str(e)}")

@router.put("/update/{id}")
def update_question_type(
    id: int, 
    request: QuestionTypeUpdate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        record = db.query(CudosSuQuestionType).filter(CudosSuQuestionType.question_type_id == id).first()
        if not record:
            return returnException("Question Type not found.")
            
        existing = db.query(CudosSuQuestionType).filter(
            CudosSuQuestionType.question_type_name.ilike(request.question_type_name),
            CudosSuQuestionType.question_type_id != id
        ).first()
        
        if existing:
            return returnException("This Question Type Name already exists.")
            
        user_id = current_user.get("user_id") if current_user else None
        
        record.question_type_name = request.question_type_name
        record.description = request.description
        record.modified_by = user_id
        record.modify_date = date.today()
        
        db.commit()
        return returnSuccess(None, message="Question Type updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating Question Type: {str(e)}")

@router.post("/toggle-status")
def toggle_status(
    payload: StatusTogglePayload, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        record = db.query(CudosSuQuestionType).filter(CudosSuQuestionType.question_type_id == payload.record_id).first()
        if not record:
            return returnException("Question Type not found.")
            
        record.status = payload.status
        record.modified_by = current_user.get("user_id") if current_user else None
        record.modify_date = date.today()
        
        db.commit()
        return returnSuccess(None, message="Status updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating status: {str(e)}")