from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import date
from typing import Optional, List

from pydantic import BaseModel, EmailStr

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException
from app.utils.set_password_helper import set_private_password
from app.api.v1.cudo_module.board_of_studies.faculty_helper import map_faculty_type_to_id
from app.db.models import IEMSDepartment, IEMSUsers, IEMSUserDesignation

router = APIRouter()


class UserCreateRequest(BaseModel):
    faculty_type: str
    title: str
    first_name: str
    middle_name: Optional[str] = None
    last_name: str

    email: EmailStr
    employee_no: Optional[str] = None
    contact_number: Optional[str] = None
    aadhar_number: Optional[str] = None

    school: str
    designation: str
    user_group: str

    highest_qualification: Optional[str] = None
    experience: Optional[float] = None

    password: str


class UserDeleteRequest(BaseModel):
    user_id: int


@router.get("/school_dropdown")
def school_dropdown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    org_id: Optional[int] = Header(None)
):
    try:
        query = db.query(IEMSDepartment)
        if org_id is not None:
            query = query.filter(or_(IEMSDepartment.org_id == org_id, IEMSDepartment.org_id == None))
        query = query.filter(IEMSDepartment.status == 1)
        items = query.order_by(IEMSDepartment.dept_name).all()

        result = [
            {"dept_id": item.dept_id, "dept_name": item.dept_name}
            for item in items
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/users_dropdown")
def users_dropdown(
    dept_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    org_id: Optional[int] = Header(None)
):
    try:
        query = db.query(IEMSUsers).filter(IEMSUsers.status == 1)
        if dept_id is not None:
            query = query.filter(IEMSUsers.user_dept_id == dept_id)
        if org_id is not None:
            query = query.filter(or_(IEMSUsers.org_id == org_id, IEMSUsers.org_id == None))

        users = query.order_by(IEMSUsers.first_name, IEMSUsers.last_name).all()
        result = [
            {
                "user_id": user.id,
                "name": f"{user.first_name or ''} {user.last_name or ''}".strip(),
                "email": user.email
            }
            for user in users
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.post("/add_user")
def add_user(
    payload: UserCreateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        if db.query(IEMSUsers).filter(IEMSUsers.email == payload.email).first():
            return returnException("Email already exists")

        designation = db.query(IEMSUserDesignation).filter(IEMSUserDesignation.designation_name == payload.designation).first()
        if not designation:
            return returnException("Invalid Designation")
        designation_id = designation.designation_id

        faculty_type_id = map_faculty_type_to_id(payload.faculty_type)

        department = db.query(IEMSDepartment).filter(IEMSDepartment.dept_name == payload.school).first()
        dept_id = department.dept_id if department else None

        hashed_password = set_private_password(payload.password)

        new_user = IEMSUsers(
            email=payload.email,
            username=payload.email,
            password=hashed_password["password"],
            salt=hashed_password["salt"],
            first_name=payload.first_name,
            middle_name=payload.middle_name,
            last_name=payload.last_name,
            mobile=payload.contact_number,
            aadhar_number=payload.aadhar_number,
            emp_no=payload.employee_no,
            user_dept_id=dept_id,
            designation_id=designation_id,
            faculty_type=faculty_type_id,
            user_type=payload.user_group[:1].upper() if payload.user_group else None,
            user_qualification=payload.highest_qualification,
            user_experience=payload.experience,
            title=payload.title,
            create_date=date.today(),
            status=1
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return returnSuccess({"user_id": new_user.id}, message="User created successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.post("/delete_user")
def delete_user(
    payload: UserDeleteRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        actor_id = current_user.get("user_id")
        user = db.query(IEMSUsers).filter(IEMSUsers.id == payload.user_id).first()
        if not user:
            return returnException("User not found")

        user.status = 0
        user.active = 0
        user.modified_by = actor_id
        user.modify_date = date.today()

        db.commit()
        return returnSuccess("User deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))
