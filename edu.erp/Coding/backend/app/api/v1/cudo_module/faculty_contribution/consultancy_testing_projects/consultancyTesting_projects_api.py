from fastapi import APIRouter, Depends
from fastapi import UploadFile, File, Form
from datetime import datetime
import os
import uuid
import shutil

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.db.models import (
    CudosConsultancyProjects,
    CudosFcStudInnovativeProjects,
    MasterTypeDetails,
    CudosUploadUserDataFiles
)

from .schema import (
    ConsultancyProjectCreate,
    InnovativeProjectCreate
)

router = APIRouter()

@router.get("/dropdowns")
def get_dropdowns(db: Session = Depends(get_db)):

    
    types = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.master_type_id == 18
    ).all()

    # LEVEL DROPDOWN
    levels = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.master_type_id == 37
    ).all()

    return {
        "types": [
            {
                "id": t.mt_details_id,
                "name": t.mt_details_name
            } for t in types
        ],

        "levels": [
            {
                "id": l.mt_details_id,
                "name": l.mt_details_name
            } for l in levels
        ]
    }

@router.post("/consultancy/save")
def save_consultancy(
    payload: ConsultancyProjectCreate,
    db: Session = Depends(get_db)
):

    obj = CudosConsultancyProjects(
        user_id=1,
        project_code=payload.project_code,
        project_title=payload.project_title,
        client=payload.client,
        user_role=payload.user_role,
        consultant=payload.consultant,
        co_consultant=payload.co_consultant,
        amount=payload.amount,
        abstract=payload.abstract,
        status=payload.status,
        year=payload.year,
        completion_year=payload.completion_year,
        created_by=1
    )

    db.add(obj)
    db.commit()

    return {
        "success": True,
        "message": "Consultancy Project Saved Successfully"
    }

@router.put("/consultancy/{id}")
def update_consultancy(id: int, payload: ConsultancyProjectCreate, db: Session = Depends(get_db)):

    obj = db.query(CudosConsultancyProjects).filter(
        CudosConsultancyProjects.c_id == id
    ).first()

    if not obj:
        return {"success": False, "message": "Not found"}

    obj.project_code = payload.project_code
    obj.project_title = payload.project_title
    obj.client = payload.client
    obj.user_role = payload.user_role
    obj.consultant = payload.consultant
    obj.co_consultant = payload.co_consultant
    obj.amount = payload.amount
    obj.abstract = payload.abstract
    obj.status = payload.status
    obj.year = payload.year
    obj.completion_year = payload.completion_year

    db.commit()

    return {"success": True, "message": "Updated successfully"}

@router.post("/innovative/save")
def save_innovative(
    payload: InnovativeProjectCreate,
    db: Session = Depends(get_db)
):

    obj = CudosFcStudInnovativeProjects(
        user_id=1,
        event_name=payload.event_name,
        date_of_event=payload.date_of_event,
        place_of_event=payload.place_of_event,
        website=payload.website,
        created_by=1
    )

    db.add(obj)
    db.commit()

    return {
        "success": True,
        "message": "Innovative Project Saved Successfully"
    }

@router.put("/innovative/{id}")
def update_innovative(
    id: int,
    payload: InnovativeProjectCreate,
    db: Session = Depends(get_db)
):

    obj = db.query(CudosFcStudInnovativeProjects).filter(
        CudosFcStudInnovativeProjects.fcsip_id == id
    ).first()

    if not obj:
        return {
            "success": False,
            "message": "Record not found"
        }

    obj.event_name = payload.event_name
    obj.date_of_event = payload.date_of_event
    obj.place_of_event = payload.place_of_event
    obj.website = payload.website

    db.commit()

    return {
        "success": True,
        "message": "Updated Successfully"
    }

@router.get("/consultancy/list")
def get_consultancy(db: Session = Depends(get_db)):

    data = db.query(CudosConsultancyProjects).all()

    return data

@router.get("/innovative/list")
def get_innovative(db: Session = Depends(get_db)):

    data = db.query(CudosFcStudInnovativeProjects).all()

    return data

@router.delete("/consultancy/{id}")
def delete_consultancy(id: int, db: Session = Depends(get_db)):

    obj = db.query(CudosConsultancyProjects).filter(
        CudosConsultancyProjects.c_id == id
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


@router.delete("/innovative/{id}")
def delete_innovative(id: int, db: Session = Depends(get_db)):

    obj = db.query(CudosFcStudInnovativeProjects).filter(
        CudosFcStudInnovativeProjects.fcsip_id == id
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

        upload_dir = "uploads/consultancy_testing_projects"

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
                    f"http://localhost:8000/uploads/consultancy_testing_projects/{d.file_name}",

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
            "uploads/consultancy_testing_projects",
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