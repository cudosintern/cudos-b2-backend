from fastapi import APIRouter, Depends, Depends, Form, UploadFile, File
from sqlalchemy.orm import Session
from datetime import datetime
import os
import shutil
import uuid

from app.core.database import get_db
from app.db.models import (
    CudosSponsoredProjects,
    MasterTypeDetails,
    CudosUploadUserDataFiles
)

from .schema import (
    SponsoredProjectCreate,
    SponsoredProjectUpdate
)

router = APIRouter()

@router.get("/dropdowns")
def get_dropdowns(db: Session = Depends(get_db)):
    try:
        project_type = db.query(
            MasterTypeDetails.mt_details_id,
            MasterTypeDetails.mt_details_name
        ).filter(
            MasterTypeDetails.master_type_id == 75
        ).all()

        status = db.query(
            MasterTypeDetails.mt_details_id,
            MasterTypeDetails.mt_details_name
        ).filter(
            MasterTypeDetails.master_type_id == 56
        ).all()

        return {
            "project_type": [
                {
                    "value": str(item.mt_details_id),
                    "label": item.mt_details_name or ""
                }
                for item in project_type
            ],
            "status": [
                {
                    "value": str(item.mt_details_id),
                    "label": item.mt_details_name or ""
                }
                for item in status
            ]
        }

    except Exception as e:
        return {
            "error": str(e)
        }

@router.post("/save")
def save_project(
    data: SponsoredProjectCreate,
    db: Session = Depends(get_db)
):

    status_row = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.mt_details_id == int(data.status)
    ).first()

    status_name = status_row.mt_details_name if status_row else ""

    obj = CudosSponsoredProjects(
        project_code="",
        user_id=1,
        project_title=data.project_title,
        spo_oganization=data.spo_oganization,
        collaborating_organization=data.collaborating_organization,
        investigator=data.investigator,
        co_investigator=data.co_investigator,
        amount=data.amount,
        sanc_dept=data.sanc_dept,
        project_type=data.project_type,
        year=data.year,
        duration=data.duration,
        abstract=data.abstract,

        # STORE ID
        status=int(data.status),

        # STORE NAME
        spo_status=status_name,

        created_by=1,
        created_date=datetime.now()
    )

    db.add(obj)
    db.commit()

    return {
        "success": True,
        "message": "Saved Successfully"
    }

@router.get("/list")
def get_projects(
    db: Session = Depends(get_db)
):

    data = db.query(CudosSponsoredProjects).all()

    return data

@router.put("/update/{s_id}")
def update_project(
    s_id: int,
    data: SponsoredProjectUpdate,
    db: Session = Depends(get_db)
):

    obj = db.query(CudosSponsoredProjects).filter(
        CudosSponsoredProjects.s_id == s_id
    ).first()

    if not obj:
        return {
            "success": False,
            "message": "Record not found"
        }

    status_row = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.mt_details_id == int(data.status)
    ).first()

    status_name = status_row.mt_details_name if status_row else ""

    obj.project_title = data.project_title
    obj.spo_oganization = data.spo_oganization
    obj.collaborating_organization = data.collaborating_organization
    obj.investigator = data.investigator
    obj.co_investigator = data.co_investigator
    obj.amount = data.amount
    obj.sanc_dept = data.sanc_dept
    obj.project_type = data.project_type
    obj.year = data.year
    obj.duration = data.duration
    obj.abstract = data.abstract

    # STORE ID
    obj.status = int(data.status)

    # STORE NAME
    obj.spo_status = status_name

    obj.modified_by = 1
    obj.modified_date = datetime.now()

    db.commit()

    return {
        "success": True,
        "message": "Updated Successfully"
    }

@router.delete("/delete/{s_id}")
def delete_project(
    s_id: int,
    db: Session = Depends(get_db)
):

    obj = db.query(CudosSponsoredProjects).filter(
        CudosSponsoredProjects.s_id == s_id
    ).first()

    if not obj:
        return {
            "success": False,
            "message": "Record not found"
        }

    db.delete(obj)
    db.commit()

    return {
        "success": True,
        "message": "Deleted Successfully"
    }

@router.post("/sponsored-project/upload")
def upload_sponsored_project_file(
    user_id: int = Form(...),
    project_id: int = Form(...),
    description: str = Form(None),
    actual_date: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:

        # ================= CREATE FOLDER =================

        upload_dir = "uploads/sponsored_projects"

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
            table_ref_id=project_id,
            tab_ref_id="sponsored_project",
            table_name="cudos_sponsored_projects",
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
# GET FILE LIST
# =========================================================

@router.get("/sponsored-project/upload-list/{project_id}")
def get_sponsored_project_uploads(
    project_id: int,
    db: Session = Depends(get_db)
):
    try:

        data = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.table_ref_id == project_id,
            CudosUploadUserDataFiles.tab_ref_id == "sponsored_project"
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
                    f"http://localhost:8000/uploads/sponsored_projects/{d.file_name}",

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
# DELETE FILE
# =========================================================

@router.delete("/sponsored-project/upload/{id}")
def delete_sponsored_project_upload(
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

        file_path = f"uploads/sponsored_projects/{row.file_name}"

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
# UPDATE DESCRIPTION / DATE
# =========================================================

@router.put("/sponsored-project/upload/update/{id}")
def update_sponsored_project_upload(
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
