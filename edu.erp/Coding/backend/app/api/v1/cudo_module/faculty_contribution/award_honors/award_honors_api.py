from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db

from .schema import AwardCreate
from fastapi import UploadFile, File, Form
from datetime import datetime
import os
import uuid
import shutil

from app.db.models import (
    CudosUserAwardsHonours,
    CudosUploadUserDataFiles
)

router = APIRouter()


# ================= LIST =================
@router.get("/")
def get_awards(db: Session = Depends(get_db)):

    data = db.query(CudosUserAwardsHonours).all()

    result = []

    for item in data:
        result.append({
            "id": item.award_id,
            "awarded_name": item.award_name,
            "awarded_for": item.award_for,
            "awarded_organization": item.spo_oganization,
            "venue": item.venue,
            "award_details": item.remarks,
            "awarded_year": str(item.year),
        })

    return {
        "status": True,
        "data": result
    }


# ================= SAVE =================
@router.post("/")
def save_award(
    payload: AwardCreate,
    db: Session = Depends(get_db)
):

    obj = CudosUserAwardsHonours(
        user_id=1,
        award_name=payload.award_name,
        award_for=payload.award_for,
        spo_oganization=payload.spo_oganization,
        venue=payload.venue,
        remarks=payload.remarks,
        cash_award=payload.cash_award,
        year=payload.year,
        created_by=1
    )

    db.add(obj)

    db.commit()

    return {
        "status": True,
        "message": "Award saved successfully"
    }


# ================= UPDATE =================
@router.put("/{award_id}")
def update_award(
    award_id: int,
    payload: AwardCreate,
    db: Session = Depends(get_db)
):

    obj = db.query(CudosUserAwardsHonours).filter(
        CudosUserAwardsHonours.award_id == award_id
    ).first()

    if not obj:
        return {
            "status": False,
            "message": "Record not found"
        }

    obj.award_name = payload.award_name
    obj.award_for = payload.award_for
    obj.spo_oganization = payload.spo_oganization
    obj.venue = payload.venue
    obj.remarks = payload.remarks
    obj.cash_award = payload.cash_award
    obj.year = payload.year
    obj.modified_by = 1

    db.commit()

    return {
        "status": True,
        "message": "Updated successfully"
    }


# ================= DELETE =================
@router.delete("/{award_id}")
def delete_award(
    award_id: int,
    db: Session = Depends(get_db)
):

    obj = db.query(CudosUserAwardsHonours).filter(
        CudosUserAwardsHonours.award_id == award_id
    ).first()

    if not obj:
        return {
            "status": False,
            "message": "Record not found"
        }

    db.delete(obj)

    db.commit()

    return {
        "status": True,
        "message": "Deleted successfully"
    }

@router.post("/upload")
def upload_file(
    user_id: int = Form(...),
    table_ref_id: int = Form(...),
    tab_ref_id: str = Form(...),
    table_name: str = Form(...),
    description: str = Form(None),
    actual_date: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:

        upload_dir = "uploads/award_honors"

        os.makedirs(upload_dir, exist_ok=True)

        filename = f"{uuid.uuid4().hex}_{file.filename}"

        file_path = os.path.join(upload_dir, filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        print("ACTUAL DATE:", actual_date)
        parsed_date = None

        if actual_date and actual_date.strip() != "":
            parsed_date = datetime.strptime(
                actual_date.strip(),
                "%Y-%m-%d"
            ).date()

        new_file = CudosUploadUserDataFiles(
            user_id=user_id,
            table_ref_id=table_ref_id,
            tab_ref_id=tab_ref_id,
            table_name=table_name,
            file_name=filename,
            description=description or "",
            actual_date=parsed_date,
            created_by=user_id,
            created_date=datetime.now()
        )

        db.add(new_file)

        db.commit()

        return {
            "status": True,
            "message": "Uploaded Successfully"
        }

    except Exception as e:

        db.rollback()

        return {
            "status": False,
            "message": str(e)
        }


# ================= GET UPLOADED FILES =================
@router.get("/upload-list/{tab_ref_id}/{table_ref_id}")
def get_uploads(
    tab_ref_id: str,
    table_ref_id: int,
    db: Session = Depends(get_db)
):
    try:

        data = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.table_ref_id == table_ref_id,
            CudosUploadUserDataFiles.tab_ref_id == tab_ref_id
        ).all()

        result = []

        for d in data:

            result.append({
                "id": d.uload_id,

                "file_name":
                    d.file_name.split("_", 1)[-1]
                    if "_" in d.file_name
                    else d.file_name,

                "file_url":
                    f"http://localhost:8000/uploads/award_honors/{d.file_name}",

                "description": d.description or "",

                "actual_date":
                    d.actual_date.strftime("%Y-%m-%d")
                    if d.actual_date
                    else ""
            })

        return {
            "status": True,
            "data": result
        }

    except Exception as e:

        return {
            "status": False,
            "message": str(e)
        }


# ================= UPDATE FILE =================
@router.put("/upload/update/{id}")
def update_upload(
    id: int,
    description: str = Form(None),
    actual_date: str = Form(None),
    db: Session = Depends(get_db)
):
    try:

        obj = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.uload_id == id
        ).first()

        if not obj:
            return {
                "status": False,
                "message": "File not found"
            }

        obj.description = description

        if actual_date:
            obj.actual_date = datetime.strptime(
                actual_date,
                "%Y-%m-%d"
            ).date()

        db.commit()

        return {
            "status": True,
            "message": "Updated Successfully"
        }

    except Exception as e:

        db.rollback()

        return {
            "status": False,
            "message": str(e)
        }


# ================= DELETE FILE =================
@router.delete("/upload/{id}")
def delete_upload(
    id: int,
    db: Session = Depends(get_db)
):
    try:

        obj = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.uload_id == id
        ).first()

        if not obj:
            return {
                "status": False,
                "message": "File not found"
            }

        file_path = os.path.join(
            "uploads/award_honors",
            obj.file_name
        )

        if os.path.exists(file_path):
            os.remove(file_path)

        db.delete(obj)

        db.commit()

        return {
            "status": True,
            "message": "Deleted Successfully"
        }

    except Exception as e:

        db.rollback()

        return {
            "status": False,
            "message": str(e)
        }