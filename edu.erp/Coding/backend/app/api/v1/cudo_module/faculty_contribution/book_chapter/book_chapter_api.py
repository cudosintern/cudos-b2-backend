from sqlalchemy.orm import Session
from app.core.database import get_db
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from datetime import datetime
import os
import shutil
import uuid

from app.db.models import (
    CudosBookChapter,
    CudosUploadUserDataFiles
)

from .schema import BookChapterCreate, BookChapterUpdate

router = APIRouter()


# CREATE
@router.post("/save")
def save_book_chapter(payload: BookChapterCreate, db: Session = Depends(get_db)):

    new_row = CudosBookChapter(
        user_id=payload.user_id,
        book_title=payload.book_title,
        chapter_title=payload.chapter_title,
        authors=payload.authors,
        editor=payload.editor,
        isbn_no=payload.isbn_no,
        description=payload.description,
        publisher_details=payload.publisher_details,
        year=payload.year,
        created_by=payload.user_id
    )

    db.add(new_row)
    db.commit()

    return {"message": "Book chapter saved successfully"}


# LIST
@router.get("/list/{user_id}")
def list_book_chapter(user_id: int, db: Session = Depends(get_db)):

    data = db.query(CudosBookChapter).filter(
        CudosBookChapter.user_id == user_id
    ).all()

    return data


# GET SINGLE
@router.get("/{id}")
def get_one(id: int, db: Session = Depends(get_db)):

    row = db.query(CudosBookChapter).filter(
        CudosBookChapter.bc_id == id
    ).first()

    if not row:
        raise HTTPException(status_code=404, detail="Not found")

    return row


# UPDATE
@router.put("/update/{id}")
def update_book_chapter(id: int, payload: BookChapterUpdate, db: Session = Depends(get_db)):

    row = db.query(CudosBookChapter).filter(
        CudosBookChapter.bc_id == id
    ).first()

    if not row:
        raise HTTPException(status_code=404, detail="Not found")

    row.book_title = payload.book_title
    row.chapter_title = payload.chapter_title
    row.authors = payload.authors
    row.editor = payload.editor
    row.isbn_no = payload.isbn_no
    row.description = payload.description
    row.publisher_details = payload.publisher_details
    row.year = payload.year

    db.commit()

    return {"message": "Updated successfully"}


# DELETE
@router.delete("/delete/{id}")
def delete_book_chapter(id: int, db: Session = Depends(get_db)):

    row = db.query(CudosBookChapter).filter(
        CudosBookChapter.bc_id == id
    ).first()

    if not row:
        raise HTTPException(status_code=404, detail="Not found")

    db.delete(row)
    db.commit()

    return {"message": "Deleted successfully"}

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

        upload_dir = "uploads/book_chapter"

        os.makedirs(upload_dir, exist_ok=True)

        filename = f"{uuid.uuid4().hex}_{file.filename}"

        file_path = os.path.join(upload_dir, filename)

        # SAVE FILE
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        parsed_date = None

        if actual_date and actual_date.strip() != "":
            parsed_date = datetime.strptime(
                actual_date.strip(),
                "%Y-%m-%d"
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


# ================= GET UPLOADED FILES =================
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
                    f"http://localhost:8000/uploads/book_chapter/{d.file_name}",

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


# ================= UPDATE FILE =================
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


# ================= DELETE FILE =================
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
            "uploads/book_chapter",
            obj.file_name
        )

        # DELETE PHYSICAL FILE
        if os.path.exists(file_path):
            os.remove(file_path)

        # DELETE DB RECORD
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