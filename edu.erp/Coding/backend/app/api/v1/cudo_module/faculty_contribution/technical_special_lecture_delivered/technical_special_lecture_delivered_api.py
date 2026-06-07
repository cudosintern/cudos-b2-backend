from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.db.models import (
    TechnicalSpecialLectureDelivered,
    MasterTypeDetails,)
from .schema import (
    TechnicalLectureCreate,
    TechnicalLectureUpdate,
)

router = APIRouter()

@router.get("/dropdowns")
def get_dropdowns(
    db: Session = Depends(get_db),
):
    nationality_list = (
        db.query(MasterTypeDetails)
        .filter(
            MasterTypeDetails.master_type_id == 21,
            MasterTypeDetails.mt_details_id.in_([68, 69]),
        )
        .all()
    )

    return {
    "status": True,
    "data": {
        "nationality": [
                {
                    "mt_details_id": item.mt_details_id,
                    "mt_details_name": item.mt_details_name,
                }
                for item in nationality_list
            ]
        }
    }
# ================= CREATE =================

@router.post("/create")
def create_lecture(
    payload: TechnicalLectureCreate,
    db: Session = Depends(get_db),
):
    lecture = TechnicalSpecialLectureDelivered(
        topic_of_lecture=payload.topic_of_lecture,
        nationality=str(payload.nationality),
        date=payload.lecture_date,
        institution=payload.institution,
        created_by=str(payload.created_by or ""),
        created_date=str(datetime.now()),
    )

    db.add(lecture)
    db.commit()
    db.refresh(lecture)

    return {
        "status": True,
        "message": "Created Successfully",
        "data": lecture,
    }


# ================= LIST =================

@router.get("/list")
def get_lectures(
    db: Session = Depends(get_db),
):
    data = (
        db.query(TechnicalSpecialLectureDelivered)
        .order_by(
            TechnicalSpecialLectureDelivered.topic_id.desc()
        )
        .all()
    )

    return {
        "status": True,
        "data": data,
    }


# ================= UPDATE =================

@router.put("/update/{id}")
def update_lecture(
    id: int,
    payload: TechnicalLectureUpdate,
    db: Session = Depends(get_db),
):
    lecture = (
        db.query(TechnicalSpecialLectureDelivered)
        .filter(
            TechnicalSpecialLectureDelivered.topic_id == id
        )
        .first()
    )

    if not lecture:
        raise HTTPException(
            status_code=404,
            detail="Record not found",
        )

    lecture.topic_of_lecture = payload.topic_of_lecture
    lecture.nationality = str(payload.nationality)
    lecture.date = payload.lecture_date
    lecture.institution = payload.institution

    db.commit()

    return {
        "status": True,
        "message": "Updated Successfully",
    }


# ================= DELETE =================

@router.delete("/delete/{id}")
def delete_lecture(
    id: int,
    db: Session = Depends(get_db),
):
    lecture = (
        db.query(TechnicalSpecialLectureDelivered)
        .filter(
            TechnicalSpecialLectureDelivered.topic_id == id
        )
        .first()
    )

    if not lecture:
        raise HTTPException(
            status_code=404,
            detail="Record not found",
        )

    db.delete(lecture)

    db.commit()

    return {
        "status": True,
        "message": "Deleted Successfully",
    }