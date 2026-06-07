from fastapi import APIRouter, Depends, HTTPException, Form, File, UploadFile
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import os
import shutil
import uuid

from app.core.database import get_db
from app.db.models import CoudosCourseCompleted, CudosUploadUserDataFiles
from app.api.v1.cudo_module.faculty_contribution.course_completed.schema import (
    CourseCreate, CourseUpdate, CourseResponse
)

router = APIRouter()

# =========================
# COURSE COMPLETED APIs
# =========================

@router.get("/", response_model=List[CourseResponse])
def get_courses(db: Session = Depends(get_db)):
    courses = db.query(CoudosCourseCompleted).all()

    result = []
    for c in courses:
        created_by = c.created_by if c.created_by is not None else 1
        created_date = c.created_date

        if created_date in [None, "0000-00-00"]:
            created_date = datetime.now()

        result.append({
            "id": c.course_id,
            "title": c.course_title,
            "from_date": c.from_date,
            "to_date": c.to_date,
            "duration": c.duration,
            "platform": c.platform,
            "created_by": created_by,
            "created_date": created_date,
        })

    return result


@router.post("/", response_model=CourseResponse)
def create_course(course: CourseCreate, db: Session = Depends(get_db)):
    new_course = CoudosCourseCompleted(
        course_title=course.title,
        from_date=course.from_date,
        to_date=course.to_date,
        duration=course.duration,
        platform=course.platform,
        created_by=1,
        created_date=datetime.now()
    )

    db.add(new_course)
    db.commit()
    db.refresh(new_course)

    return {
        "id": new_course.course_id,
        "title": new_course.course_title,
        "from_date": new_course.from_date,
        "to_date": new_course.to_date,
        "duration": new_course.duration,
        "platform": new_course.platform,
        "created_by": new_course.created_by,
        "created_date": new_course.created_date,
    }


@router.put("/{id}")
def update_course(id: int, course: CourseUpdate, db: Session = Depends(get_db)):
    existing = db.query(CoudosCourseCompleted).filter(
        CoudosCourseCompleted.course_id == id
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Course not found")

    existing.course_title = course.title
    existing.from_date = course.from_date
    existing.to_date = course.to_date
    existing.duration = course.duration
    existing.platform = course.platform

    db.commit()
    return {"message": "Updated"}


@router.delete("/{id}")
def delete_course(id: int, db: Session = Depends(get_db)):
    existing = db.query(CoudosCourseCompleted).filter(
        CoudosCourseCompleted.course_id == id
    ).first()

    if not existing:
        raise HTTPException(status_code=404, detail="Course not found")

    db.delete(existing)
    db.commit()
    return {"message": "Deleted"}


# =========================
# COURSE UPLOAD APIs (FIXED)
# =========================

@router.post("/course/upload")
def upload_course_file(
    user_id: int = Form(...),
    course_id: int = Form(...),
    description: str = Form(None),
    actual_date: str = Form(None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        upload_dir = "uploads/course"
        os.makedirs(upload_dir, exist_ok=True)

        filename = f"{uuid.uuid4().hex}_{file.filename}"
        file_path = os.path.join(upload_dir, filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        parsed_date = None
        if actual_date:
            try:
                parsed_date = datetime.strptime(actual_date, "%Y-%m-%d").date()
            except:
                return {"status": False, "message": "Invalid date format"}

        new_file = CudosUploadUserDataFiles(
            user_id=user_id,
            table_ref_id=course_id,
            tab_ref_id="course",
            table_name="cudos_course_completed",
            file_name=filename,
            actual_date=parsed_date,
            created_date=datetime.now(),
            created_by=user_id,
            description=description or ""
        )

        db.add(new_file)
        db.commit()

        return {"status": True, "message": "Uploaded Successfully"}

    except Exception as e:
        db.rollback()
        return {"status": False, "message": str(e)}


@router.get("/course/upload-list/{course_id}")
def get_course_upload_list(course_id: int, db: Session = Depends(get_db)):
    try:
        data = db.query(CudosUploadUserDataFiles).filter(
            CudosUploadUserDataFiles.table_ref_id == course_id,
            CudosUploadUserDataFiles.tab_ref_id == "course"
        ).all()

        result = []

        for d in data:
            result.append({
                "id": d.uload_id,
                "file_name": d.file_name.split("_", 1)[-1] if "_" in d.file_name else d.file_name,
                "file_url": f"http://localhost:8000/uploads/course/{d.file_name}",
                "description": d.description or "",
                "actual_date": d.actual_date.strftime("%Y-%m-%d") if d.actual_date else ""
            })

        return {
            "status": True,
            "data": result
        }

    except Exception as e:
        return {"status": False, "message": str(e)}

@router.delete("/course/upload/{id}")
def delete_course_upload(id: int, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosUploadUserDataFiles).filter(
            CudosUploadUserDataFiles.uload_id == id
        ).first()

        if not row:
            return {"status": False, "message": "Not found"}

        file_path = f"uploads/course/{row.file_name}"
        if os.path.exists(file_path):
            os.remove(file_path)

        db.delete(row)
        db.commit()

        return {"status": True, "message": "Deleted Successfully"}

    except Exception as e:
        db.rollback()
        return {"status": False, "message": str(e)}


@router.put("/course/upload/update/{id}")
def update_course_upload(
    id: int,
    description: str = Form(None),
    actual_date: str = Form(None),
    db: Session = Depends(get_db)
):
    try:
        row = db.query(CudosUploadUserDataFiles).filter(
            CudosUploadUserDataFiles.uload_id == id
        ).first()

        if not row:
            return {"status": False, "message": "Not found"}

        if description is not None:
            row.description = description

        if actual_date:
            try:
                row.actual_date = datetime.strptime(actual_date, "%Y-%m-%d").date()
            except:
                return {"status": False, "message": "Invalid date format"}

        db.commit()

        return {"status": True, "message": "Updated Successfully"}

    except Exception as e:
        db.rollback()
        return {"status": False, "message": str(e)}