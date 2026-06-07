from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    Form,
    HTTPException
)

import shutil
import uuid
import os

from datetime import datetime

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.db.models import (
    ProfessionalBodies,
    MasterTypeDetails,
    CudosUploadUserDataFiles
)

from .schema import (
    ProfessionalBodyCreate,
    ProfessionalBodyUpdate,
    ProfessionalBodyResponse
)

router = APIRouter()


# ============================================
# DROPDOWNS
# ============================================

@router.get("/dropdowns")
def get_dropdowns(
    db: Session = Depends(get_db)
):

    data = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.master_type_id == 51
    ).all()

    return {
        "data": [
            {
                "value": item.mt_details_name,
                "label": item.mt_details_name
            }
            for item in data
        ]
    }


# ============================================
# LIST
# ============================================

@router.get("/list")
def get_professional_bodies(
    db: Session = Depends(get_db)
):

    # TEMP STATIC USER
    user_id = 1

    data = db.query(ProfessionalBodies).filter(
        ProfessionalBodies.user_id == user_id
    ).order_by(
        ProfessionalBodies.prof_body_id.desc()
    ).all()

    return {
        "data": data
    }


# ============================================
# CREATE
# ============================================

@router.post("/create")
def create_professional_body(
    payload: ProfessionalBodyCreate,
    db: Session = Depends(get_db)
):

    # TEMP STATIC USER
    user_id = 1

    obj = ProfessionalBodies(
        user_id=user_id,
        organization_name=payload.organization_name,
        membership_no=payload.membership_no,
        membership_type=payload.membership_type,
        from_date=payload.from_date,
        to_date=payload.to_date,
        description=payload.description,
        created_by=user_id,
    )

    db.add(obj)

    db.commit()

    db.refresh(obj)

    return {
        "message": "Professional Body Created Successfully",
        "data": obj
    }


# ============================================
# UPDATE
# ============================================

@router.put("/update/{prof_body_id}")
def update_professional_body(
    prof_body_id: int,
    payload: ProfessionalBodyUpdate,
    db: Session = Depends(get_db)
):

    # TEMP STATIC USER
    user_id = 1

    obj = db.query(ProfessionalBodies).filter(
        ProfessionalBodies.prof_body_id == prof_body_id,
        ProfessionalBodies.user_id == user_id
    ).first()

    if not obj:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    obj.organization_name = payload.organization_name
    obj.membership_no = payload.membership_no
    obj.membership_type = payload.membership_type
    obj.from_date = payload.from_date
    obj.to_date = payload.to_date
    obj.description = payload.description
    obj.modified_by = user_id

    db.commit()

    db.refresh(obj)

    return {
        "message": "Updated Successfully",
        "data": obj
    }


# ============================================
# DELETE
# ============================================

@router.delete("/delete/{prof_body_id}")
def delete_professional_body(
    prof_body_id: int,
    db: Session = Depends(get_db)
):

    # TEMP STATIC USER
    user_id = 1

    obj = db.query(ProfessionalBodies).filter(
        ProfessionalBodies.prof_body_id == prof_body_id,
        ProfessionalBodies.user_id == user_id
    ).first()

    if not obj:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    db.delete(obj)

    db.commit()

    return {
        "message": "Deleted Successfully"
    }

@router.post("/upload")
def upload_professional_body_file(
    user_id: int = Form(...),
    professional_body_id: int = Form(...),
    description: str = Form(None),
    actual_date: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    try:

        upload_dir = "uploads/professional_bodies"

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

            table_ref_id=professional_body_id,

            tab_ref_id="professional_bodies",

            table_name="cudos_professional_bodies",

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

@router.get("/upload-list/{professional_body_id}")
def get_uploads(
    professional_body_id: int,
    db: Session = Depends(get_db)
):

    try:

        data = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.table_ref_id == professional_body_id,
            CudosUploadUserDataFiles.tab_ref_id == "professional_bodies"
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
                    f"http://localhost:8000/uploads/professional_bodies/{d.file_name}",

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
            f"uploads/professional_bodies/{row.file_name}"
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