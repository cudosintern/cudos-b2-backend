from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException

from app.db.models import CudosSuAnswerTemplate, CudosSuAnswerOption
from app.api.v1.cudo_module.survey.manage_response_templates.schema.response_template_schema import (
    ResponseTemplateCreate, 
    ResponseTemplateUpdate, 
    StatusTogglePayload
)

router = APIRouter()

@router.get("/list")
def get_response_templates(db: Session = Depends(get_db)):
    try:
        records = db.query(CudosSuAnswerTemplate).order_by(CudosSuAnswerTemplate.answer_template_id.desc()).all()
        
        data = []
        for r in records:
            opts = r.options_list
            data.append({
                "answer_template_id": r.answer_template_id,
                "name": r.name,
                "feedbk_flag": r.feedbk_flag,
                "status": r.status,
                "number_of_options": len(opts),
                "total_weightage": sum(o.option_val for o in opts) if opts else 0,
                "options_list": [{
                    "answer_options_id": o.answer_options_id,
                    "options": o.options,
                    "option_val": o.option_val
                } for o in opts]
            })
            
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching Response Templates: {str(e)}")

@router.post("/save")
def create_response_template(
    request: ResponseTemplateCreate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        existing = db.query(CudosSuAnswerTemplate).filter(CudosSuAnswerTemplate.name.ilike(request.name)).first()
        if existing:
            return returnException("This Template Name already exists.")
            
        user_id = current_user.get("user_id") if current_user else 1
        
        new_template = CudosSuAnswerTemplate(
            name=request.name,
            feedbk_flag=request.feedbk_flag,
            status=1,
            modified_by=user_id,
            modify_date=date.today()
        )
        db.add(new_template)
        db.flush() 
        
        for opt in request.options_list:
            new_opt = CudosSuAnswerOption(
                answer_template_id=new_template.answer_template_id,
                options=opt.options,
                option_val=opt.option_val
            )
            db.add(new_opt)
            
        db.commit()
        return returnSuccess(None, message="Response Template saved successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error saving Response Template: {str(e)}")

@router.put("/update/{id}")
def update_response_template(
    id: int, 
    request: ResponseTemplateUpdate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        template = db.query(CudosSuAnswerTemplate).filter(CudosSuAnswerTemplate.answer_template_id == id).first()
        if not template:
            return returnException("Response Template not found.")
            
        existing = db.query(CudosSuAnswerTemplate).filter(
            CudosSuAnswerTemplate.name.ilike(request.name),
            CudosSuAnswerTemplate.answer_template_id != id
        ).first()
        if existing:
            return returnException("This Template Name already exists.")
            
        template.name = request.name
        template.feedbk_flag = request.feedbk_flag
        template.modified_by = current_user.get("user_id") if current_user else 1
        template.modify_date = date.today()
        
        db.query(CudosSuAnswerOption).filter(CudosSuAnswerOption.answer_template_id == id).delete()
        
        for opt in request.options_list:
            new_opt = CudosSuAnswerOption(
                answer_template_id=id,
                options=opt.options,
                option_val=opt.option_val
            )
            db.add(new_opt)
            
        db.commit()
        return returnSuccess(None, message="Response Template updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating Response Template: {str(e)}")

@router.post("/toggle-status")
def toggle_status(
    payload: StatusTogglePayload, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        record = db.query(CudosSuAnswerTemplate).filter(CudosSuAnswerTemplate.answer_template_id == payload.record_id).first()
        if not record:
            return returnException("Response Template not found.")
            
        record.status = payload.status
        record.modified_by = current_user.get("user_id") if current_user else 1
        record.modify_date = date.today()
        
        db.commit()
        return returnSuccess(None, message="Status updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating status: {str(e)}")