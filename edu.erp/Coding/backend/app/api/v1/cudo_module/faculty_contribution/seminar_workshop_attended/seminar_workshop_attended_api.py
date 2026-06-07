from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form,
)
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.db.models import (
    UserTrainingWorkshopConferenceAttended,
    MasterTypeDetails,
    CudosUploadUserDataFiles,
)

from .schema import (
    SeminarWorkshopCreate,
    SeminarWorkshopUpdate,
)

from datetime import datetime
import shutil
import uuid
import os

router = APIRouter()


# ==========================
# DROPDOWNS
# ==========================
@router.get("/dropdowns")
def get_dropdowns(db: Session = Depends(get_db)):

    def get_master(master_id: int):

        data = (
            db.query(MasterTypeDetails)
            .filter(
                MasterTypeDetails.master_type_id == master_id
            )
            .all()
        )

        return [
            {
                "value": item.mt_details_id,
                "label": item.mt_details_name,
            }
            for item in data
        ]

    return {
        "types": get_master(25),
        "levels": get_master(21),
        "roles": get_master(38),
        "invites": get_master(39),
    }


# ==========================
# LIST
# ==========================
@router.get("/list")
def get_list(db: Session = Depends(get_db)):

    data = db.query(
        UserTrainingWorkshopConferenceAttended
    ).all()

    result = []

    for item in data:

        type_name = db.query(MasterTypeDetails).filter(
            MasterTypeDetails.mt_details_id == item.training_type
        ).first()

        level_name = db.query(MasterTypeDetails).filter(
            MasterTypeDetails.mt_details_id == item.level
        ).first()

        role_name = db.query(MasterTypeDetails).filter(
            MasterTypeDetails.mt_details_id == item.user_role
        ).first()

        invited_name = db.query(MasterTypeDetails).filter(
            MasterTypeDetails.mt_details_id == item.invited
        ).first()

        result.append({

            "twca_id": item.twca_id,

            "program_title": item.program_title,

            "training_type": item.training_type,
            "training_type_label":
                type_name.mt_details_name if type_name else "",

            "level": item.level,
            "level_label":
                level_name.mt_details_name if level_name else "",

            "user_role": item.user_role,
            "user_role_label":
                role_name.mt_details_name if role_name else "",

            "user_role_specify":
                item.user_role_specify or "",

            "invited": item.invited,
            "invited_label":
                invited_name.mt_details_name if invited_name else "",

            "event_organizer": item.event_organizer,

            "venue": item.venue,

            "from_date": item.from_date,

            "to_date": item.to_date,

            "highlight": item.highlight,
        })

    return result


# ==========================
# CREATE
# ==========================
@router.post("/create")
def create_data(
    payload: SeminarWorkshopCreate,
    db: Session = Depends(get_db),
):

    # ================= ROLE NAME =================

    role_name = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.mt_details_id == payload.user_role
    ).first()

    obj = UserTrainingWorkshopConferenceAttended(

        user_id=1,

        program_title=payload.program_title,

        training_type=payload.training_type,

        level=payload.level,

        user_role=payload.user_role,

        # SAVE ROLE NAME
        user_role_specify=
            role_name.mt_details_name if role_name else "",

        invited=payload.invited,

        event_organizer=payload.event_organizer,

        venue=payload.venue,

        from_date=payload.from_date,

        to_date=payload.to_date,

        highlight=payload.highlight,

        attended_conducted_type=1,
    )

    db.add(obj)

    db.commit()

    return {
        "message": "Created Successfully"
    }


# ==========================
# UPDATE
# ==========================
@router.put("/update/{id}")
def update_data(
    id: int,
    payload: SeminarWorkshopUpdate,
    db: Session = Depends(get_db),
):

    obj = db.query(
        UserTrainingWorkshopConferenceAttended
    ).filter(
        UserTrainingWorkshopConferenceAttended.twca_id == id
    ).first()

    if not obj:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    # ================= ROLE NAME =================

    role_name = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.mt_details_id == payload.user_role
    ).first()

    obj.program_title = payload.program_title

    obj.training_type = payload.training_type

    obj.level = payload.level

    obj.user_role = payload.user_role

    # UPDATE ROLE NAME
    obj.user_role_specify = (
        role_name.mt_details_name if role_name else ""
    )

    obj.invited = payload.invited

    obj.event_organizer = payload.event_organizer

    obj.venue = payload.venue

    obj.from_date = payload.from_date

    obj.to_date = payload.to_date

    obj.highlight = payload.highlight

    db.commit()

    return {
        "message": "Updated Successfully"
    }


# ==========================
# DELETE
# ==========================
@router.delete("/delete/{id}")
def delete_data(
    id: int,
    db: Session = Depends(get_db)
):

    obj = db.query(
        UserTrainingWorkshopConferenceAttended
    ).filter(
        UserTrainingWorkshopConferenceAttended.twca_id == id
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


# =========================================================
# UPLOAD FILE
# =========================================================
@router.post("/upload")
def upload_seminar_workshop_file(
    user_id: int = Form(...),
    twca_id: int = Form(...),
    description: str = Form(None),
    actual_date: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    try:

        # ================= CREATE FOLDER =================

        upload_dir = "uploads/seminar_workshop_attended"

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

            table_ref_id=twca_id,

            tab_ref_id="seminar_workshop_attended",

            table_name="cudos_user_training_workshop_conference_attended",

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
# GET UPLOAD LIST
# =========================================================
@router.get("/upload-list/{twca_id}")
def get_uploads(
    twca_id: int,
    db: Session = Depends(get_db)
):

    try:

        data = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.table_ref_id == twca_id,
            CudosUploadUserDataFiles.tab_ref_id ==
            "seminar_workshop_attended"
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
                    f"http://localhost:8000/uploads/seminar_workshop_attended/{d.file_name}",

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
# DELETE UPLOAD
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

        # ================= DELETE FILE =================

        file_path = (
            f"uploads/seminar_workshop_attended/{row.file_name}"
        )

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
# UPDATE FILE DESCRIPTION / DATE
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

        # ================= DESCRIPTION =================

        if description is not None:
            row.description = description

        # ================= DATE =================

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