from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Form,
    File,
    UploadFile
)

from sqlalchemy.orm import Session
from sqlalchemy import text

import os
import uuid
import shutil

from datetime import datetime

from app.core.database import get_db
from app.db.models import (
    MasterTypeDetails,
    CudosUploadUserDataFiles
)

from app.api.v1.cudo_module.faculty_contribution.econtent_development_certifications.schema import (
    EContentCreate,
    EContentUpdate
)

router = APIRouter()


# ================= DROPDOWN =================

@router.get("/dropdown")
def get_econtent_dropdown(db: Session = Depends(get_db)):
    query = text("""
        SELECT mt_details_id, mt_details_name
        FROM cudos_master_type_details
        WHERE master_type_id = 66
    """)

    result = db.execute(query).fetchall()

    return [
        {
            "id": row.mt_details_id,
            "name": row.mt_details_name
        }
        for row in result
    ]


# ================= LIST =================

@router.get("/list/{user_id}/{flag}")
def get_list(
    user_id: int,
    flag: int,
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT *
        FROM cudos_fc_econtent_certification
        WHERE user_id = :user_id
        AND econtent_dev_cert_flag = :flag
        ORDER BY fec_id DESC
    """)

    result = db.execute(query, {
        "user_id": user_id,
        "flag": flag
    }).mappings().all()

    return result


# ================= SAVE =================

@router.post("/save")
def save_record(
    payload: EContentCreate,
    db: Session = Depends(get_db)
):
    query = text("""
        INSERT INTO cudos_fc_econtent_certification (
            econtent_type,
            econtent_crs_dev,
            econtent_crs_passed,
            econtent_crs_offered,
            grade_obtained,
            econtent_dev_cert_flag,
            ass_year,
            user_id,
            created_by,
            created_date
        )
        VALUES (
            :econtent_type,
            :econtent_crs_dev,
            :econtent_crs_passed,
            :econtent_crs_offered,
            :grade_obtained,
            :econtent_dev_cert_flag,
            :ass_year,
            :user_id,
            1,
            NOW()
        )
    """)

    db.execute(query, payload.dict())
    db.commit()

    return {"message": "Saved Successfully"}


# ================= UPDATE =================

@router.put("/update/{fec_id}")
def update_record(
    fec_id: int,
    payload: EContentUpdate,
    db: Session = Depends(get_db)
):
    query = text("""
        UPDATE cudos_fc_econtent_certification
        SET
            econtent_type = :econtent_type,
            econtent_crs_dev = :econtent_crs_dev,
            econtent_crs_passed = :econtent_crs_passed,
            econtent_crs_offered = :econtent_crs_offered,
            grade_obtained = :grade_obtained,
            econtent_dev_cert_flag = :econtent_dev_cert_flag,
            ass_year = :ass_year,
            modified_by = 1,
            modified_date = NOW()
        WHERE fec_id = :fec_id
    """)

    data = payload.dict()
    data["fec_id"] = fec_id

    result = db.execute(query, data)

    db.commit()

    if result.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    return {"message": "Updated Successfully"}


# ================= DELETE =================

@router.delete("/delete/{fec_id}")
def delete_record(
    fec_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        DELETE FROM cudos_fc_econtent_certification
        WHERE fec_id = :fec_id
    """)

    db.execute(query, {"fec_id": fec_id})
    db.commit()

    return {"message": "Deleted Successfully"}

@router.post("/upload")
def upload_econtent_file(
    user_id: int = Form(...),
    fec_id: int = Form(...),
    description: str = Form(None),
    actual_date: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    try:

        upload_dir = (
            "uploads/e_content_development_certification"
        )

        os.makedirs(upload_dir, exist_ok=True)

        filename = (
            f"{uuid.uuid4().hex}_{file.filename}"
        )

        file_path = os.path.join(
            upload_dir,
            filename
        )

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(
                file.file,
                buffer
            )

        parsed_date = None

        if actual_date:

            parsed_date = datetime.strptime(
                actual_date,
                "%Y-%m-%d"
            ).date()

        new_file = CudosUploadUserDataFiles(

            user_id=user_id,

            table_ref_id=fec_id,

            tab_ref_id=(
                "faculty_econtent_development_certification"
            ),

            table_name=(
                "cudos_fc_econtent_certification"
            ),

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

@router.get("/upload-list/{fec_id}")
def get_uploads(
    fec_id: int,
    db: Session = Depends(get_db)
):

    try:

        data = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.table_ref_id == fec_id,
            CudosUploadUserDataFiles.tab_ref_id ==
            "faculty_econtent_development_certification"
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
                    f"http://localhost:8000/uploads/e_content_development_certification/{d.file_name}",

                "description":
                    d.description or "",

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
            "uploads/"
            "e_content_development_certification/"
            f"{row.file_name}"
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