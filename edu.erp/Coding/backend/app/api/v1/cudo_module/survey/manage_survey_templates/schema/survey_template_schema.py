from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# ==========================================
# 1. Option Schemas (The Grandchild)
# ==========================================
class TemplateOptionBase(BaseModel):
    option: str
    option_val: Optional[int] = 1

class TemplateOptionCreate(TemplateOptionBase):
    pass

class TemplateOptionResponse(TemplateOptionBase):
    template_qstn_option_id: int
    template_question_id: int
    template_id: int

    class Config:
        from_attributes = True

# ==========================================
# 2. Question Schemas (The Child)
# ==========================================
class TemplateQuestionBase(BaseModel):
    question_type_id: int
    question: str
    is_multiple_choice: Optional[int] = 0
    is_option_type: Optional[int] = 0

class TemplateQuestionCreate(TemplateQuestionBase):
    # Options are optional because Outcome Attainment templates don't have custom options
    options: Optional[List[TemplateOptionCreate]] = []

class TemplateQuestionResponse(TemplateQuestionBase):
    template_question_id: int
    template_id: int
    options: List[TemplateOptionResponse] = []

    class Config:
        from_attributes = True

# ==========================================
# 3. Template Schemas (The Parent)
# ==========================================
class SurveyTemplateBase(BaseModel):
    name: str
    description: str
    dept_id: int
    pgm_id: int
    crs_id: Optional[int] = None
    su_type_id: int
    answer_template_id: Optional[int] = None
    su_for: int
    status: Optional[int] = 0

class SurveyTemplateCreate(SurveyTemplateBase):
    # The entire array of questions (and their nested options) comes in here
    questions: List[TemplateQuestionCreate]

class SurveyTemplateUpdate(SurveyTemplateBase):
    questions: List[TemplateQuestionCreate]

class SurveyTemplateResponse(SurveyTemplateBase):
    template_id: int
    created_on: datetime
    created_by: int
    modified_on: Optional[datetime] = None
    modified_by: Optional[int] = None
    questions: List[TemplateQuestionResponse] = []

    class Config:
        from_attributes = True