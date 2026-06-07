from fastapi import APIRouter, Depends, HTTPException,  File, Form, UploadFile
import os
import uuid
import shutil

from datetime import datetime
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.db.models import (
    FacultyInternshipTrainingIndustry,
    CudosUnit,
    CudosUploadUserDataFiles
)
from .schema import (
    FacultyInternshipCreate,
    FacultyInternshipUpdate
)
from datetime import datetime

router = APIRouter()


# =========================
# GET DURATION UNITS
# =========================
@router.get("/duration-units")
def get_duration_units(db: Session = Depends(get_db)):

    data = (
        db.query(CudosUnit)
        .filter(CudosUnit.unit_id.in_([1, 4, 5]))
        .all()
    )

    return data


# =========================
# GET LIST
# =========================
@router.get("/list/{user_id}")
def get_list(user_id: int, db: Session = Depends(get_db)):

    data = (
        db.query(FacultyInternshipTrainingIndustry)
        .filter(
            FacultyInternshipTrainingIndustry.user_id == user_id
        )
        .all()
    )

    return data


# =========================
# CREATE
# =========================
@router.post("/create")
def create_data(
    payload: FacultyInternshipCreate,
    db: Session = Depends(get_db)
):

    obj = FacultyInternshipTrainingIndustry(
        user_id=1,
        user_itci_name=payload.user_itci_name,
        user_itci_comp_place=payload.user_itci_comp_place,
        outcome_itci=payload.outcome_itci,
        duration=payload.duration,
        duration_unit=payload.duration_unit,
        ass_year=payload.ass_year,
        created_by=1,
        created_date=datetime.now()
    )

    db.add(obj)
    db.commit()
    db.refresh(obj)

    return {
        "success": True,
        "message": "Saved successfully"
    }


# =========================
# UPDATE
# =========================
@router.put("/update/{fc_itci_id}")
def update_data(
    fc_itci_id: int,
    payload: FacultyInternshipUpdate,
    db: Session = Depends(get_db)
):

    obj = (
        db.query(FacultyInternshipTrainingIndustry)
        .filter(
            FacultyInternshipTrainingIndustry.fc_itci_id
            == fc_itci_id
        )
        .first()
    )

    if not obj:
        raise HTTPException(status_code=404, detail="Record not found")

    obj.user_itci_name = payload.user_itci_name
    obj.user_itci_comp_place = payload.user_itci_comp_place
    obj.outcome_itci = payload.outcome_itci
    obj.duration = payload.duration
    obj.duration_unit = payload.duration_unit
    obj.ass_year = payload.ass_year
    obj.modified_by = 1
    obj.modified_date = datetime.now()

    db.commit()

    return {
        "success": True,
        "message": "Updated successfully"
    }


# =========================
# DELETE
# =========================
@router.delete("/delete/{fc_itci_id}")
def delete_data(
    fc_itci_id: int,
    db: Session = Depends(get_db)
):

    obj = (
        db.query(FacultyInternshipTrainingIndustry)
        .filter(
            FacultyInternshipTrainingIndustry.fc_itci_id
            == fc_itci_id
        )
        .first()
    )

    if not obj:
        raise HTTPException(status_code=404, detail="Record not found")

    db.delete(obj)
    db.commit()

    return {
        "success": True,
        "message": "Deleted successfully"
    }

@router.post("/upload")
def upload_internship_training_file(
    user_id: int = Form(...),
    internship_training_id: int = Form(...),
    description: str = Form(None),
    actual_date: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    try:

        upload_dir = "uploads/faculty_internship_training"

        os.makedirs(upload_dir, exist_ok=True)

        filename = f"{uuid.uuid4().hex}_{file.filename}"

        file_path = os.path.join(upload_dir, filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        parsed_date = None

        if actual_date:

            parsed_date = datetime.strptime(
                actual_date,
                "%Y-%m-%d"
            ).date()

        new_file = CudosUploadUserDataFiles(

            user_id=user_id,

            table_ref_id=internship_training_id,

            tab_ref_id="faculty_internship_training",

            table_name="cudos_fc_intrn_train_collab_industry",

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

@router.get("/upload-list/{internship_training_id}")
def get_uploads(
    internship_training_id: int,
    db: Session = Depends(get_db)
):

    try:

        data = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.table_ref_id == internship_training_id,
            CudosUploadUserDataFiles.tab_ref_id == "faculty_internship_training"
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
                    f"http://localhost:8000/uploads/faculty_internship_training/{d.file_name}",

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

@router.delete("/upload/{id}")
def delete_upload(
    id: int,
    db: Session = Depends(get_db)
):

    try:

        row = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.uload_id == id
        ).first()

        if not row:

            return {
                "status": False,
                "message": "File not found"
            }

        file_path = (
            f"uploads/faculty_internship_training/{row.file_name}"
        )

        if os.path.exists(file_path):
            os.remove(file_path)

        db.delete(row)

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

@router.put("/upload/update/{id}")
def update_upload(
    id: int,
    description: str = Form(None),
    actual_date: str = Form(None),
    db: Session = Depends(get_db)
):

    try:

        row = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.uload_id == id
        ).first()

        if not row:

            return {
                "status": False,
                "message": "File not found"
            }

        if description is not None:
            row.description = description

        if actual_date:

            row.actual_date = datetime.strptime(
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