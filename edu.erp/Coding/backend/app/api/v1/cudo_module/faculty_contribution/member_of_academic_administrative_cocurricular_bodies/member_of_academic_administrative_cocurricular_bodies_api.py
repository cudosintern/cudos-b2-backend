from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.db.models import CudosAcademyData

from .schema import (
    AcademyDataCreate,
    AcademyDataUpdate
)

academy_router = APIRouter()


# =========================
# LIST
# =========================
@academy_router.get("")
def get_academy_data(
    db: Session = Depends(get_db)
):
    data = db.query(CudosAcademyData).all()

    return {
        "success": True,
        "data": data
    }


# =========================
# CREATE
# =========================
@academy_router.post("")
def create_academy_data(
    payload: AcademyDataCreate,
    db: Session = Depends(get_db)
):
    new_data = CudosAcademyData(
        academy=payload.academy,
        institute_name=payload.institute_name,
        created_by="1"
    )

    db.add(new_data)

    db.commit()

    db.refresh(new_data)

    return {
        "success": True,
        "message": "Created successfully",
        "data": new_data
    }


# =========================
# UPDATE
# =========================
@academy_router.put("/{id}")
def update_academy_data(
    id: int,
    payload: AcademyDataUpdate,
    db: Session = Depends(get_db)
):
    data = (
        db.query(CudosAcademyData)
        .filter(CudosAcademyData.acd_member_id == id)
        .first()
    )

    if not data:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    data.academy = payload.academy
    data.institute_name = payload.institute_name

    db.commit()

    db.refresh(data)

    return {
        "success": True,
        "message": "Updated successfully",
        "data": data
    }


# =========================
# DELETE
# =========================
@academy_router.delete("/{id}")
def delete_academy_data(
    id: int,
    db: Session = Depends(get_db)
):
    data = (
        db.query(CudosAcademyData)
        .filter(CudosAcademyData.acd_member_id == id)
        .first()
    )

    if not data:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    db.delete(data)

    db.commit()

    return {
        "success": True,
        "message": "Deleted successfully"
    }