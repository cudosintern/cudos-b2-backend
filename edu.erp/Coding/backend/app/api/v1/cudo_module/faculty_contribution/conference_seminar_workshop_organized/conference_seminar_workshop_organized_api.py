from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
import os
import uuid
import shutil

from app.core.database import get_db

from app.db.models import (
    MasterTypeDetails,
    UserTrainingWorkshopConference,
    UserTrainingTypeRole,
    CudosUploadUserDataFiles
)

from .schema import ConferenceSeminarSchema

router = APIRouter()

# =========================================================
# DROPDOWNS
# =========================================================

@router.get("/dropdowns")
def get_dropdowns(db: Session = Depends(get_db)):

    # Conference / Seminar / Workshop / Training
    types = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.master_type_id == 25
    ).all()

    # State / National / International / Institute
    levels = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.master_type_id == 21
    ).all()

    return {
        "types": [
            {
                "id": item.mt_details_id,
                "name": item.mt_details_name
            }
            for item in types
        ],

        "levels": [
            {
                "id": item.mt_details_id,
                "name": item.mt_details_name
            }
            for item in levels
        ]
    }

# =========================================================
# SAVE
# =========================================================

@router.post("/save")
def save_conference_seminar(
    payload: ConferenceSeminarSchema,
    db: Session = Depends(get_db)
):

    obj = UserTrainingWorkshopConference(

        user_id=payload.user_id,

        program_title=payload.program_title,

        user_role=payload.your_role,

        event_organizer=payload.event_organizer,

        collaboration=payload.collaboration,

        no_of_participants=payload.no_of_participants,

        venue=payload.venue,

        fees=payload.amount,

        hours=payload.duration_hours,

        minute=payload.duration_minutes,

        from_date=payload.start_date,

        to_date=payload.end_date,

        objective=payload.highlights,

        sponsored_by=payload.sponsored_by,

        level=payload.level,

        created_by=payload.created_by,

        created_date=datetime.now()
    )

    db.add(obj)

    db.commit()

    db.refresh(obj)

    # SECOND TABLE INSERT

    role_obj = UserTrainingTypeRole(

        user_id=payload.user_id,

        twc_id=obj.twc_id,

        training_type=payload.type,

        role=75,

        created_by=payload.created_by,

        created_date=datetime.now()
    )

    db.add(role_obj)

    db.commit()

    return {
        "status": True,
        "message": "Saved Successfully"
    }

# =========================================================
# LIST
# =========================================================

@router.get("/list")
def get_list(db: Session = Depends(get_db)):

    level_alias = MasterTypeDetails.__table__.alias("level_alias")
    type_alias = MasterTypeDetails.__table__.alias("type_alias")

    data = db.query(
        UserTrainingWorkshopConference,
        level_alias.c.mt_details_name.label("level_name"),
        type_alias.c.mt_details_name.label("type_name"),
        UserTrainingTypeRole.training_type.label("type")
    ).join(
        level_alias,
        level_alias.c.mt_details_id ==
        UserTrainingWorkshopConference.level
    ).outerjoin(
        UserTrainingTypeRole,
        UserTrainingTypeRole.twc_id ==
        UserTrainingWorkshopConference.twc_id
    ).outerjoin(
        type_alias,
        type_alias.c.mt_details_id ==
        UserTrainingTypeRole.training_type
    ).order_by(
        desc(UserTrainingWorkshopConference.twc_id)
    ).all()

    result = []

    for item, level_name, type_name, type_id in data:

        result.append({

            "id": item.twc_id,

            "program_title": item.program_title,

            "type": type_id,

            "type_name": type_name,

            "event_organizer": item.event_organizer,

            "collaboration": item.collaboration,

            "start_date": item.from_date,

            "end_date": item.to_date,

            "sponsored_by": item.sponsored_by,

            "your_role": item.user_role,

            "level": item.level,

            "level_name": level_name,

            "venue": item.venue,

            "amount": item.fees,

            "duration_hours": item.hours,

            "duration_minutes": item.minute,

            "no_of_participants": item.no_of_participants,

            "highlights": item.objective
        })

    return result

# =========================================================
# UPDATE
# =========================================================

@router.put("/update/{twc_id}")
def update_conference_seminar(
    twc_id: int,
    payload: ConferenceSeminarSchema,
    db: Session = Depends(get_db)
):

    obj = db.query(UserTrainingWorkshopConference).filter(
        UserTrainingWorkshopConference.twc_id == twc_id
    ).first()

    if not obj:
        return {
            "status": False,
            "message": "Record not found"
        }

    obj.program_title = payload.program_title

    obj.user_role = payload.your_role

    obj.event_organizer = payload.event_organizer

    obj.collaboration = payload.collaboration

    obj.no_of_participants = payload.no_of_participants

    obj.venue = payload.venue

    obj.fees = payload.amount

    obj.hours = payload.duration_hours

    obj.minute = payload.duration_minutes

    obj.from_date = payload.start_date

    obj.to_date = payload.end_date

    obj.objective = payload.highlights

    obj.sponsored_by = payload.sponsored_by

    obj.level = payload.level

    obj.modified_by = payload.modified_by

    obj.modified_date = datetime.now()

    # UPDATE CHILD TABLE

    role_obj = db.query(UserTrainingTypeRole).filter(
        UserTrainingTypeRole.twc_id == twc_id
    ).first()

    if role_obj:
        role_obj.training_type = payload.type
        role_obj.modified_by = payload.modified_by
        role_obj.modified_date = datetime.now()

    db.commit()

    return {
        "status": True,
        "message": "Updated Successfully"
    }

# =========================================================
# DELETE
# =========================================================

@router.delete("/delete/{twc_id}")
def delete_conference_seminar(
    twc_id: int,
    db: Session = Depends(get_db)
):

    obj = db.query(UserTrainingWorkshopConference).filter(
        UserTrainingWorkshopConference.twc_id == twc_id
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
        "message": "Deleted Successfully"
    }

# =========================================================
# UPLOAD FILE
# =========================================================

@router.post("/upload")
def upload_conference_seminar_file(
    user_id: int = Form(...),
    twc_id: int = Form(...),
    description: str = Form(None),
    actual_date: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:

        # ================= CREATE FOLDER =================

        upload_dir = "uploads/conference_seminar"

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

            table_ref_id=twc_id,

            tab_ref_id="conference_seminar",

            table_name="user_training_workshop_conference",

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

@router.get("/upload-list/{twc_id}")
def get_conference_seminar_uploads(
    twc_id: int,
    db: Session = Depends(get_db)
):
    try:

        data = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.table_ref_id == twc_id,
            CudosUploadUserDataFiles.tab_ref_id == "conference_seminar"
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
                    f"http://localhost:8000/uploads/conference_seminar/{d.file_name}",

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
def delete_conference_seminar_upload(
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

        file_path = f"uploads/conference_seminar/{row.file_name}"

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
def update_conference_seminar_upload(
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