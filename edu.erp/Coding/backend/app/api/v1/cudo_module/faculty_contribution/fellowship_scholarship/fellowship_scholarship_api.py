from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
import os
import shutil
import uuid


from app.core.database import get_db
from app.db.models import (
    CudosUserFellowshipScholar,
    MasterTypeDetails,
    CudosUploadUserDataFiles
)

from .schema import (
    FellowshipScholarshipCreate,
    FellowshipScholarshipUpdate,
)

router = APIRouter()


# LIST
@router.get("/list")
def get_fellowship_scholarship_list(db: Session = Depends(get_db)):

    data = (
        db.query(
            CudosUserFellowshipScholar,
            MasterTypeDetails.mt_details_name.label("type_name"),
        )
        .outerjoin(
            MasterTypeDetails,
            MasterTypeDetails.mt_details_id
            == CudosUserFellowshipScholar.type,
        )
        .order_by(desc(CudosUserFellowshipScholar.scholar_id))
        .all()
    )

    result = []

    for item, type_name in data:
        result.append(
            {
                "scholar_id": item.scholar_id,
                "fellow_scholar_for": item.fellow_scholar_for,
                "awarded_by": item.awarded_by,
                "awardee_name": item.awardee_name,
                "year": item.year,
                "end_year": item.end_year,
                "amount": str(item.amount),
                "abstract": item.abstract,
                "type": item.type,
                "type_name": type_name,
            }
        )

    return result


# DROPDOWN
@router.get("/dropdowns")
def get_dropdowns(db: Session = Depends(get_db)):

    types = (
        db.query(MasterTypeDetails)
        .filter(MasterTypeDetails.master_type_id == 20)
        .all()
    )

    return {
        "types": [
            {
                "id": item.mt_details_id,
                "name": item.mt_details_name,
            }
            for item in types
        ]
    }


# SAVE
@router.post("/save")
def save_fellowship_scholarship(
    payload: FellowshipScholarshipCreate,
    db: Session = Depends(get_db),
):

    obj = CudosUserFellowshipScholar(
        user_id=payload.user_id,
        fellow_scholar_for=payload.fellow_scholar_for,
        awarded_by=payload.awarded_by,
        awardee_name=payload.awardee_name,
        year=payload.year,
        end_year=payload.end_year,
        amount=payload.amount,
        abstract=payload.abstract,
        type=payload.type,
        created_by=payload.created_by,
    )

    db.add(obj)
    db.commit()

    return {
        "status": True,
        "message": "Saved successfully",
    }


# UPDATE
@router.put("/update/{scholar_id}")
def update_fellowship_scholarship(
    scholar_id: int,
    payload: FellowshipScholarshipUpdate,
    db: Session = Depends(get_db),
):

    obj = (
        db.query(CudosUserFellowshipScholar)
        .filter(CudosUserFellowshipScholar.scholar_id == scholar_id)
        .first()
    )

    if not obj:
        return {
            "status": False,
            "message": "Record not found",
        }

    obj.fellow_scholar_for = payload.fellow_scholar_for
    obj.awarded_by = payload.awarded_by
    obj.awardee_name = payload.awardee_name
    obj.year = payload.year
    obj.end_year = payload.end_year
    obj.amount = payload.amount
    obj.abstract = payload.abstract
    obj.type = payload.type
    obj.modified_by = payload.modified_by

    db.commit()

    return {
        "status": True,
        "message": "Updated successfully",
    }


# DELETE
@router.delete("/delete/{scholar_id}")
def delete_fellowship_scholarship(
    scholar_id: int,
    db: Session = Depends(get_db),
):

    obj = (
        db.query(CudosUserFellowshipScholar)
        .filter(CudosUserFellowshipScholar.scholar_id == scholar_id)
        .first()
    )

    if not obj:
        return {
            "status": False,
            "message": "Record not found",
        }

    db.delete(obj)
    db.commit()

    return {
        "status": True,
        "message": "Deleted successfully",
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
    db: Session = Depends(get_db),
):

    try:

        # DYNAMIC FOLDER
        upload_dir = f"uploads/{tab_ref_id}"

        os.makedirs(upload_dir, exist_ok=True)

        # UNIQUE FILE NAME
        filename = f"{uuid.uuid4().hex}_{file.filename}"

        file_path = os.path.join(upload_dir, filename)

        # SAVE FILE
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        parsed_date = None

        if actual_date and actual_date.strip() != "":
            parsed_date = datetime.strptime(
                actual_date.strip(),
                "%Y-%m-%d",
            ).date()

        # SAVE DB RECORD
        new_file = CudosUploadUserDataFiles(
            user_id=user_id,
            table_ref_id=table_ref_id,
            tab_ref_id=tab_ref_id,
            table_name=table_name,
            file_name=filename,
            description=description or "",
            actual_date=parsed_date,
            created_by=user_id,
            created_date=datetime.now(),
        )

        db.add(new_file)

        db.commit()

        return {
            "status": True,
            "message": "Uploaded Successfully",
        }

    except Exception as e:

        db.rollback()

        return {
            "status": False,
            "message": str(e),
        }


# ================= GET UPLOADED FILES =================
@router.get("/upload-list/{tab_ref_id}/{table_ref_id}")
def get_uploads(
    tab_ref_id: str,
    table_ref_id: int,
    db: Session = Depends(get_db),
):

    try:

        data = (
            db.query(CudosUploadUserDataFiles)
            .filter(
                CudosUploadUserDataFiles.table_ref_id
                == table_ref_id,
                CudosUploadUserDataFiles.tab_ref_id
                == tab_ref_id,
            )
            .all()
        )

        result = []

        for d in data:

            result.append(
                {
                    "id": d.uload_id,
                    "file_name": (
                        d.file_name.split("_", 1)[-1]
                        if "_" in d.file_name
                        else d.file_name
                    ),
                    "file_url": f"http://localhost:8000/uploads/{tab_ref_id}/{d.file_name}",
                    "description": d.description or "",
                    "actual_date": (
                        d.actual_date.strftime("%Y-%m-%d")
                        if d.actual_date
                        else ""
                    ),
                }
            )

        return {
            "status": True,
            "data": result,
        }

    except Exception as e:

        return {
            "status": False,
            "message": str(e),
        }


# ================= UPDATE FILE =================
@router.put("/upload/update/{id}")
def update_upload(
    id: int,
    description: str = Form(None),
    actual_date: str = Form(None),
    db: Session = Depends(get_db),
):

    try:

        obj = (
            db.query(CudosUploadUserDataFiles)
            .filter(
                CudosUploadUserDataFiles.uload_id == id
            )
            .first()
        )

        if not obj:

            return {
                "status": False,
                "message": "File not found",
            }

        obj.description = description

        if actual_date and actual_date.strip() != "":

            obj.actual_date = datetime.strptime(
                actual_date,
                "%Y-%m-%d",
            ).date()

        db.commit()

        return {
            "status": True,
            "message": "Updated Successfully",
        }

    except Exception as e:

        db.rollback()

        return {
            "status": False,
            "message": str(e),
        }


# ================= DELETE FILE =================
@router.delete("/upload/{id}")
def delete_upload(
    id: int,
    db: Session = Depends(get_db),
):

    try:

        obj = (
            db.query(CudosUploadUserDataFiles)
            .filter(
                CudosUploadUserDataFiles.uload_id == id
            )
            .first()
        )

        if not obj:

            return {
                "status": False,
                "message": "File not found",
            }

        # FILE PATH
        file_path = os.path.join(
            f"uploads/{obj.tab_ref_id}",
            obj.file_name,
        )

        # DELETE PHYSICAL FILE
        if os.path.exists(file_path):

            os.remove(file_path)

        # DELETE DB RECORD
        db.delete(obj)

        db.commit()

        return {
            "status": True,
            "message": "Deleted Successfully",
        }

    except Exception as e:

        db.rollback()

        return {
            "status": False,
            "message": str(e),
        }