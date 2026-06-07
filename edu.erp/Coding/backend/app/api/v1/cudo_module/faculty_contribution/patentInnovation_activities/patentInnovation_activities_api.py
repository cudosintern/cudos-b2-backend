from datetime import datetime
import os
import uuid
import shutil

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.db.models import (
    MasterTypeDetails,
    CudosUserPatent,
    CudosUploadUserDataFiles
)

from .schema import (
    PatentCreate,
    PatentUpdate
)
router = APIRouter()


@router.get("/dropdowns")
def get_dropdowns(db: Session = Depends(get_db)):

    # REMOVE mtd_status filter temporarily
    # because records may not have value = 1

    activity_types = (
        db.query(MasterTypeDetails)
        .filter(
            MasterTypeDetails.master_type_id == 71
        )
        .all()
    )

    statuses = (
        db.query(MasterTypeDetails)
        .filter(
            MasterTypeDetails.master_type_id == 55
        )
        .all()
    )

    return {
        "activity_types": [
            {
                "id": item.mt_details_id,
                "name": item.mt_details_name
            }
            for item in activity_types
        ],

        "statuses": [
            {
                "id": item.mt_details_id,
                "name": item.mt_details_name
            }
            for item in statuses
        ]
    }

@router.post("/save")
def save_patent(
    payload: PatentCreate,
    db: Session = Depends(get_db)
):

    patent = CudosUserPatent(
        user_id=1,
        patent_title=payload.patent_title,
        inventors=payload.inventors,
        patent_no=payload.patent_no,
        abstract=payload.abstract,
        link=payload.link,
        status=payload.status,
        patent_type=payload.patent_type,
        year=payload.year,
        created_by=1,
        created_date=datetime.now()
    )

    db.add(patent)
    db.commit()
    db.refresh(patent)

    return {
        "message": "Patent saved successfully",
        "data": patent
    }

@router.get("/list")
def get_patents(
    db: Session = Depends(get_db)
):

    patents = (
        db.query(CudosUserPatent)
        .all()
    )

    return patents

@router.put("/update/{patent_id}")
def update_patent(
    patent_id: int,
    payload: PatentUpdate,
    db: Session = Depends(get_db)
):

    patent = (
        db.query(CudosUserPatent)
        .filter(CudosUserPatent.patent_id == patent_id)
        .first()
    )

    if not patent:
        raise HTTPException(
            status_code=404,
            detail="Patent not found"
        )

    patent.patent_title = payload.patent_title
    patent.inventors = payload.inventors
    patent.patent_no = payload.patent_no
    patent.abstract = payload.abstract
    patent.link = payload.link
    patent.status = payload.status
    patent.patent_type = payload.patent_type
    patent.year = payload.year
    patent.modified_by = 1
    patent.modified_date = datetime.now()

    db.commit()

    return {
        "message": "Patent updated successfully"
    }

@router.delete("/delete/{patent_id}")
def delete_patent(
    patent_id: int,
    db: Session = Depends(get_db)
):

    patent = (
        db.query(CudosUserPatent)
        .filter(CudosUserPatent.patent_id == patent_id)
        .first()
    )

    if not patent:
        raise HTTPException(
            status_code=404,
            detail="Patent not found"
        )

    db.delete(patent)
    db.commit()

    return {
        "message": "Patent deleted successfully"
    }

# =========================================================
# UPLOAD PATENT FILE
# =========================================================

@router.post("/upload")
def upload_patent_file(
    user_id: int = Form(...),
    patent_id: int = Form(...),
    description: str = Form(None),
    actual_date: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:

        # ================= CREATE FOLDER =================

        upload_dir = "uploads/patents"

        os.makedirs(upload_dir, exist_ok=True)

        # ================= UNIQUE FILE NAME =================

        filename = f"{uuid.uuid4().hex}_{file.filename}"

        file_path = os.path.join(upload_dir, filename)

        # ================= SAVE FILE =================

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # ================= DATE =================

        parsed_date = None

        if actual_date:
            try:
                parsed_date = datetime.strptime(
                    actual_date,
                    "%Y-%m-%d"
                ).date()

            except:
                return {
                    "status": False,
                    "message": "Invalid date format"
                }

        # ================= SAVE DB =================

        new_file = CudosUploadUserDataFiles(
            user_id=user_id,
            table_ref_id=patent_id,
            tab_ref_id="patent",
            table_name="cudos_user_patent",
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

# =========================================================
# GET PATENT FILES
# =========================================================

@router.get("/upload-list/{patent_id}")
def get_patent_uploads(
    patent_id: int,
    db: Session = Depends(get_db)
):
    try:

        data = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.table_ref_id == patent_id,
            CudosUploadUserDataFiles.tab_ref_id == "patent"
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
                    f"http://localhost:8000/uploads/patents/{d.file_name}",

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

# =========================================================
# DELETE PATENT FILE
# =========================================================

@router.delete("/upload/{id}")
def delete_patent_upload(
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

        # ================= DELETE PHYSICAL FILE =================

        file_path = f"uploads/patents/{row.file_name}"

        if os.path.exists(file_path):
            os.remove(file_path)

        # ================= DELETE DB RECORD =================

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

# =========================================================
# UPDATE PATENT FILE
# =========================================================

@router.put("/upload/update/{id}")
def update_patent_upload(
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

        # ================= UPDATE DESCRIPTION =================

        if description is not None:
            row.description = description

        # ================= UPDATE DATE =================

        if actual_date:

            try:
                row.actual_date = datetime.strptime(
                    actual_date,
                    "%Y-%m-%d"
                ).date()

            except:
                return {
                    "status": False,
                    "message": "Invalid date format"
                }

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
        