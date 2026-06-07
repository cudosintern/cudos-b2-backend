from fastapi import APIRouter, Depends, UploadFile, File, Form
import shutil
import uuid
import os
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
from app.core.database import get_db
from app.db.models import (
    ResearchProjects,
    MasterTypeDetails,
    CudosUploadUserDataFiles,
)
from .schema import (
    ResearchProjectCreate,
    ResearchProjectUpdate
)

router = APIRouter()

# =========================================
# DROPDOWNS
# =========================================
@router.get("/dropdowns")
def get_dropdowns(db: Session = Depends(get_db)):

    roles = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.master_type_id == 40,
    ).all()

    status = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.master_type_id == 18,
    ).all()

    return {
        "roles": [
            {
                "value": r.mt_details_id,
                "label": r.mt_details_name
            }
            for r in roles
        ],

        "status": [
            {
                "value": s.mt_details_id,
                "label": s.mt_details_name
            }
            for s in status
        ]
    }


# =========================================
# LIST
# =========================================
@router.get("/list")
def get_research_projects(
    db: Session = Depends(get_db)
):

    data = db.query(ResearchProjects).all()

    result = []

    for row in data:

        role_name = db.query(MasterTypeDetails).filter(
            MasterTypeDetails.mt_details_id == row.user_role
        ).first()

        status_name = db.query(MasterTypeDetails).filter(
            MasterTypeDetails.mt_details_id == row.status
        ).first()

        result.append({
            "id": row.research_id,

            "project_title": row.program_title,

            # ROLE
            "role": role_name.mt_details_name if role_name else "",
            "role_id": row.user_role,

            "sanctioned_date": row.sanctioned_date,

            "duration": row.duration,

            "collaboration": row.collabration,

            "team_members": row.team_members,

            # STATUS
            "status": status_name.mt_details_name if status_name else "",
            "status_id": row.status,

            "quantum_amount": row.amount,

            "funding_agency": row.funding_agency,

            "amount_utilized": row.amt_utilized,

            "outcome_project": row.proj_outcome,
        })

    return {
        "data": result
    }


# =========================================
# CREATE
# =========================================
@router.post("/create")
def create_research_project(
    payload: ResearchProjectCreate,
    db: Session = Depends(get_db)
):

    obj = ResearchProjects(
        user_id=1,

        program_title=payload.project_title,

        user_role=payload.role,

        sanctioned_date=payload.sanctioned_date,

        duration=payload.duration or 0,

        collabration=payload.collaboration,

        team_members=payload.team_members,

        status=payload.status,

        amount=payload.quantum_amount or 0,

        funding_agency=payload.funding_agency,

        amt_utilized=payload.amount_utilized or 0,

        proj_outcome=payload.outcome_project,

        created_by=1
    )

    db.add(obj)

    db.commit()

    db.refresh(obj)

    return {
        "message": "Research Project Created Successfully"
    }


# =========================================
# UPDATE
# =========================================
@router.put("/update/{research_id}")
def update_research_project(
    research_id: int,
    payload: ResearchProjectUpdate,
    db: Session = Depends(get_db)
):

    obj = db.query(ResearchProjects).filter(
        ResearchProjects.research_id == research_id
    ).first()

    if not obj:
        raise HTTPException(
            status_code=404,
            detail="Research Project not found"
        )

    obj.program_title = payload.project_title

    obj.user_role = payload.role

    obj.sanctioned_date = payload.sanctioned_date

    obj.duration = payload.duration

    obj.collabration = payload.collaboration

    obj.team_members = payload.team_members

    obj.status = payload.status

    obj.amount = payload.quantum_amount

    obj.funding_agency = payload.funding_agency

    obj.amt_utilized = payload.amount_utilized

    obj.proj_outcome = payload.outcome_project

    obj.modified_by = 1

    db.commit()

    return {
        "message": "Research Project Updated Successfully"
    }


# =========================================
# DELETE
# =========================================
@router.delete("/delete/{research_id}")
def delete_research_project(
    research_id: int,
    db: Session = Depends(get_db)
):

    obj = db.query(ResearchProjects).filter(
        ResearchProjects.research_id == research_id
    ).first()

    if not obj:
        raise HTTPException(
            status_code=404,
            detail="Research Project not found"
        )

    db.delete(obj)

    db.commit()

    return {
        "message": "Research Project Deleted Successfully"
    }

@router.post("/upload")
def upload_research_project_file(
    user_id: int = Form(...),
    research_id: int = Form(...),
    description: str = Form(None),
    actual_date: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    try:

        upload_dir = "uploads/research_projects"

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

            table_ref_id=research_id,

            tab_ref_id="research_projects",

            table_name="cudos_research_projects",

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
# GET UPLOADS
# =========================================================
@router.get("/upload-list/{research_id}")
def get_uploads(
    research_id: int,
    db: Session = Depends(get_db)
):

    try:

        data = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.table_ref_id == research_id,
            CudosUploadUserDataFiles.tab_ref_id == "research_projects"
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
                    f"http://localhost:8000/uploads/research_projects/{d.file_name}",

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
            f"uploads/research_projects/{row.file_name}"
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


# =========================================================
# UPDATE FILE
# =========================================================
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