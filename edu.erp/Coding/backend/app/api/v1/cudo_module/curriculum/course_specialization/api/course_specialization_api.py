from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException

# Import Model and Schemas
from app.api.v1.cudo_module.curriculum.course_specialization.model.course_specialization_model import CudosCourseDomain
from app.api.v1.cudo_module.curriculum.course_specialization.schema.course_specialization_schema import (
    CourseDomainCreate, CourseDomainUpdate, CourseDomainResponse
)

router = APIRouter()

@router.post("")
def create_course_specialization(
    request: CourseDomainCreate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        user_id = current_user.get("user_id")
        
        new_domain = CudosCourseDomain(
            **request.dict(),
            created_by=user_id,
            create_date=date.today()
        )
        db.add(new_domain)
        db.commit()
        db.refresh(new_domain)
        
        response_data = CourseDomainResponse.from_orm(new_domain).dict()
        return returnSuccess(response_data, message="Course Specialization created successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error creating Course Specialization: {str(e)}")

@router.get("")
def get_all_course_specializations(db: Session = Depends(get_db)):
    try:
        domains = db.query(CudosCourseDomain).all()
        data = [CourseDomainResponse.from_orm(d).dict() for d in domains]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching Course Specializations: {str(e)}")

@router.put("/{crs_domain_id}")
def update_course_specialization(
    crs_domain_id: int, 
    request: CourseDomainUpdate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        user_id = current_user.get("user_id")
        domain = db.query(CudosCourseDomain).filter(CudosCourseDomain.crs_domain_id == crs_domain_id).first()
        
        if not domain:
            return returnException("Course Specialization not found")

        update_data = request.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(domain, key, value)
            
        domain.modified_by = user_id
        domain.modify_date = date.today()

        db.commit()
        db.refresh(domain)
        
        response_data = CourseDomainResponse.from_orm(domain).dict()
        return returnSuccess(response_data, message="Course Specialization updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating Course Specialization: {str(e)}")

@router.delete("/{crs_domain_id}")
def delete_course_specialization(crs_domain_id: int, db: Session = Depends(get_db)):
    try:
        domain = db.query(CudosCourseDomain).filter(CudosCourseDomain.crs_domain_id == crs_domain_id).first()
        if not domain:
            return returnException("Course Specialization not found")
            
        db.delete(domain)
        db.commit()
        return returnSuccess(None, message="Course Specialization deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error deleting Course Specialization: {str(e)}")