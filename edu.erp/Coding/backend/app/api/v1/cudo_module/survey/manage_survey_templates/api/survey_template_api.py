from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException

# Import your models and schemas (adjust paths as needed)
from app.db.models import (
    CudosSuTemplate, 
    CudosSuTemplateQuestions, 
    CudosSuTemplateQstnOptions,
    IEMSDepartment,
    IEMProgram
)
# Assuming you have these master tables defined in models.py based on foreign keys
# from app.db.models import CudosSuQuestionTypes, CudosSuAnswerTemplates 

from app.api.v1.survey.manage_survey_templates.schema.survey_template_schema import (
    SurveyTemplateCreate, 
    SurveyTemplateUpdate, 
    SurveyTemplateResponse
)

router = APIRouter()

# ==========================================
# 1. Master Data Endpoints (For Dropdowns)
# ==========================================

@router.get("/survey-for-options")
def get_survey_for_options():
    """Static list of survey categories based on your requirements."""
    # IDs here are mocked (1-8). You can adjust them to match your actual DB Enums if needed.
    data = [
        {"id": 1, "name": "PEO", "type_id": 1, "type_name": "Outcome Attainment Template"},
        {"id": 2, "name": "PO", "type_id": 1, "type_name": "Outcome Attainment Template"},
        {"id": 3, "name": "CO", "type_id": 1, "type_name": "Outcome Attainment Template"},
        {"id": 4, "name": "Faculty Feedback", "type_id": 1, "type_name": "Outcome Attainment Template"},
        {"id": 5, "name": "Facility Feedback", "type_id": 2, "type_name": "Improvement Template"},
        {"id": 6, "name": "Student Satisfactory", "type_id": 2, "type_name": "Improvement Template"},
        {"id": 7, "name": "Bulk Student Satisfactory", "type_id": 2, "type_name": "Improvement Template"},
        {"id": 8, "name": "CAY Student Satisfactory", "type_id": 2, "type_name": "Improvement Template"},
    ]
    return returnSuccess(data)

@router.get("/question-types")
def get_question_types(db: Session = Depends(get_db)):
    """Fetch question types from cudos_su_question_types"""
    try:
        # Assuming you have a CudosSuQuestionTypes model. 
        # Fallback to a raw query if the model isn't imported.
        result = db.execute("SELECT question_type_id, type_name FROM cudos_su_question_types WHERE status = 1").fetchall()
        data = [{"id": row[0], "name": row[1]} for row in result]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching question types: {str(e)}")

@router.get("/answer-templates")
def get_answer_templates(db: Session = Depends(get_db)):
    """Fetch Feedback Options for Outcome Attainment templates"""
    try:
        result = db.execute("SELECT answer_template_id, title FROM cudos_su_answer_templates WHERE status = 1").fetchall()
        data = [{"id": row[0], "name": row[1]} for row in result]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching answer templates: {str(e)}")


# ==========================================
# 2. Main CRUD Endpoints
# ==========================================

@router.get("/list")
def list_templates(
    dept_id: Optional[int] = Query(None),
    pgm_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    try:
        query = db.query(CudosSuTemplate)
        if dept_id:
            query = query.filter(CudosSuTemplate.dept_id == dept_id)
        if pgm_id:
            query = query.filter(CudosSuTemplate.pgm_id == pgm_id)
            
        templates = query.order_by(CudosSuTemplate.template_id.desc()).all()
        
        # Returning a simplified list for the data grid
        data = []
        for t in templates:
            data.append({
                "template_id": t.template_id,
                "name": t.name,
                "description": t.description,
                "su_for": t.su_for,
                "status": t.status
            })
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching templates: {str(e)}")


@router.get("/get/{template_id}")
def get_template(template_id: int, db: Session = Depends(get_db)):
    """Fetch a single template with ALL its nested questions and options."""
    try:
        # Because we used SQLAlchemy relationships (back_populates), 
        # query.first() will automatically fetch the linked questions and options.
        template = db.query(CudosSuTemplate).filter(CudosSuTemplate.template_id == template_id).first()
        if not template:
            return returnException("Template not found")
            
        return returnSuccess(SurveyTemplateResponse.model_validate(template).model_dump())
    except Exception as e:
        return returnException(f"Error fetching template details: {str(e)}")


@router.post("/save")
def create_template(
    request: SurveyTemplateCreate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        user_id = current_user.get("user_id", current_user.get("id", 1)) if current_user else 1

        # 1. Insert Parent Template
        new_template = CudosSuTemplate(
            name=request.name,
            description=request.description,
            dept_id=request.dept_id,
            pgm_id=request.pgm_id,
            crs_id=request.crs_id,
            su_type_id=request.su_type_id,
            answer_template_id=request.answer_template_id,
            su_for=request.su_for,
            status=request.status,
            created_by=user_id,
            created_on=datetime.now()
        )
        db.add(new_template)
        db.flush() # Flush to generate the new template_id

        # 2. Loop through and Insert Questions
        for q in request.questions:
            new_question = CudosSuTemplateQuestions(
                template_id=new_template.template_id,
                question_type_id=q.question_type_id,
                question=q.question,
                is_multiple_choice=q.is_multiple_choice,
                is_option_type=q.is_option_type
            )
            db.add(new_question)
            db.flush() # Flush to generate the new template_question_id

            # 3. Logic Check: Insert Options ONLY for Improvement Templates (e.g., su_type_id == 2)
            # and ONLY if the question is Single (0) or Multiple Choice (1). Descriptive (595) has no options.
            if request.su_type_id == 2 and q.is_multiple_choice in [0, 1]:
                for opt in q.options:
                    new_option = CudosSuTemplateQstnOptions(
                        template_question_id=new_question.template_question_id,
                        template_id=new_template.template_id,
                        option=opt.option,
                        option_val=opt.option_val
                    )
                    db.add(new_option)

        db.commit()
        return returnSuccess(None, message="Survey Template created successfully")

    except Exception as e:
        db.rollback()
        return returnException(f"Error saving template: {str(e)}")


@router.put("/update/{template_id}")
def update_template(
    template_id: int,
    request: SurveyTemplateUpdate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        user_id = current_user.get("user_id", current_user.get("id", 1)) if current_user else 1

        template = db.query(CudosSuTemplate).filter(CudosSuTemplate.template_id == template_id).first()
        if not template:
            return returnException("Template not found")

        # 1. Update Parent Template Details
        template.name = request.name
        template.description = request.description
        template.dept_id = request.dept_id
        template.pgm_id = request.pgm_id
        template.su_type_id = request.su_type_id
        template.answer_template_id = request.answer_template_id
        template.su_for = request.su_for
        template.status = request.status
        template.modified_by = user_id
        template.modified_on = datetime.now()

        # 2. Hard-Delete Old Questions & Options
        # Because we set cascade="all, delete-orphan" on the options relationship,
        # deleting the questions will automatically wipe the related options from DB.
        db.query(CudosSuTemplateQuestions).filter(CudosSuTemplateQuestions.template_id == template_id).delete()
        db.flush()

        # 3. Re-insert the updated Questions & Options
        for q in request.questions:
            new_question = CudosSuTemplateQuestions(
                template_id=template.template_id,
                question_type_id=q.question_type_id,
                question=q.question,
                is_multiple_choice=q.is_multiple_choice,
                is_option_type=q.is_option_type
            )
            db.add(new_question)
            db.flush()

            if request.su_type_id == 2 and q.is_multiple_choice in [0, 1]:
                for opt in q.options:
                    new_option = CudosSuTemplateQstnOptions(
                        template_question_id=new_question.template_question_id,
                        template_id=template.template_id,
                        option=opt.option,
                        option_val=opt.option_val
                    )
                    db.add(new_option)

        db.commit()
        return returnSuccess(None, message="Survey Template updated successfully")

    except Exception as e:
        db.rollback()
        return returnException(f"Error updating template: {str(e)}")


@router.delete("/delete/{template_id}")
def delete_template(template_id: int, db: Session = Depends(get_db)):
    """Deletes a template. Cascades to questions and options automatically."""
    try:
        template = db.query(CudosSuTemplate).filter(CudosSuTemplate.template_id == template_id).first()
        if not template:
            return returnException("Template not found")
            
        db.delete(template)
        db.commit()
        return returnSuccess(None, message="Template deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error deleting template: {str(e)}")