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
from sqlalchemy import func

from app.core.database import get_db
from app.db.models import (
    MasterTypeDetails,
    IEMSUsers,
    CudosUserTextReferenceBook,
    CudosUploadUserDataFiles
)

from .schema import (
    BookPublishedCreate,
    BookPublishedUpdate
)

router = APIRouter()

@router.get("/dropdowns/{user_id}")
def get_dropdowns(user_id: int, db: Session = Depends(get_db)):

    # Fetch logged-in user
    user = db.query(IEMSUsers).filter(
        IEMSUsers.id == user_id
    ).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Fetch Authors
    authors_query = db.query(
        IEMSUsers.id.label("id"),
        func.concat(
            IEMSUsers.first_name,
            " ",
            IEMSUsers.last_name
        ).label("name")
    ).filter(
        IEMSUsers.base_dept_id == user.base_dept_id,
        IEMSUsers.status == 1
    ).all()

    authors = [
        {
            "id": author.id,
            "name": author.name
        }
        for author in authors_query
    ]

    # Fetch Book Types
    book_types_query = db.query(
        MasterTypeDetails.mt_details_id.label("id"),
        MasterTypeDetails.mt_details_name.label("name")
    ).filter(
        MasterTypeDetails.master_type_id == 24
    ).all()

    book_types = [
        {
            "id": item.id,
            "name": item.name
        }
        for item in book_types_query
    ]

    return {
        "authors": authors,
        "book_types": book_types
    }

@router.post("/save")
def save_book(
    payload: BookPublishedCreate,
    db: Session = Depends(get_db)
):

    book_type = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.mt_details_id == payload.type
    ).first()

    new_book = CudosUserTextReferenceBook(
        user_id=payload.author,
        book_no=payload.book_no,
        book_title=payload.book_title,
        author_id=payload.author,
        co_author=payload.co_authors,
        published_by=payload.publisher,
        printed_at=payload.published_in,
        isbn_no=payload.isbn,
        about_book=payload.about_book,
        book_type=payload.type,
        book_type_name=book_type.mt_details_name if book_type else "",

        # ADD THIS
        chapters="",

        no_of_chapters=payload.no_of_chapters,
        book_in_the_language=payload.languages,
        year_of_publication=payload.published_date,
        copright_year=payload.copyright_date,
        created_by=payload.author
    )

    db.add(new_book)
    db.commit()

    return {
        "message": "Book details saved successfully"
    }

@router.get("/list")
def get_books(db: Session = Depends(get_db)):

    books = db.query(
        CudosUserTextReferenceBook.text_ref_id.label("text_ref_id"),
        CudosUserTextReferenceBook.book_title.label("book_title"),
         CudosUserTextReferenceBook.book_type.label("book_type"),
        CudosUserTextReferenceBook.co_author.label("co_authors"),
        CudosUserTextReferenceBook.isbn_no.label("isbn"),
        CudosUserTextReferenceBook.book_in_the_language.label("languages"),
        CudosUserTextReferenceBook.published_by.label("publisher"),
        CudosUserTextReferenceBook.year_of_publication.label("published_year"),

        func.concat(
            IEMSUsers.first_name,
            " ",
            IEMSUsers.last_name
        ).label("author")

    ).join(
        IEMSUsers,
        IEMSUsers.id == CudosUserTextReferenceBook.author_id
    ).all()

    return [
        {
            "text_ref_id": item.text_ref_id,
            "book_title": item.book_title,
            "book_type": item.book_type,
            "co_authors": item.co_authors,
            "isbn": item.isbn,
            "languages": item.languages,
            "publisher": item.publisher,
            "published_year": item.published_year,
            "author": item.author
        }
        for item in books
    ]

@router.get("/{id}")
def get_single_book(id: int, db: Session = Depends(get_db)):

    data = db.query(
        CudosUserTextReferenceBook
    ).filter(
        CudosUserTextReferenceBook.text_ref_id == id
    ).first()

    if not data:
        raise HTTPException(status_code=404, detail="Record not found")

    return data

@router.put("/update/{id}")
def update_book(
    id: int,
    payload: BookPublishedUpdate,
    db: Session = Depends(get_db)
):

    book = db.query(CudosUserTextReferenceBook).filter(
        CudosUserTextReferenceBook.text_ref_id == id
    ).first()

    if not book:
        raise HTTPException(status_code=404, detail="Record not found")

    book_type = db.query(MasterTypeDetails).filter(
        MasterTypeDetails.mt_details_id == payload.type
    ).first()

    book.book_title = payload.book_title
    book.book_no = payload.book_no
    book.author_id = payload.author
    book.co_author = payload.co_authors
    book.published_by = payload.publisher
    book.printed_at = payload.published_in
    book.isbn_no = payload.isbn
    book.about_book = payload.about_book
    book.book_type = payload.type
    book.book_type_name = book_type.mt_details_name if book_type else ""
    book.chapters = ""
    book.no_of_chapters = payload.no_of_chapters
    book.book_in_the_language = payload.languages
    book.year_of_publication = payload.published_date
    book.copright_year = payload.copyright_date

    db.commit()

    return {
        "message": "Updated successfully"
    }

@router.delete("/delete/{id}")
def delete_book(id: int, db: Session = Depends(get_db)):

    book = db.query(CudosUserTextReferenceBook).filter(
        CudosUserTextReferenceBook.text_ref_id == id
    ).first()

    if not book:
        raise HTTPException(status_code=404, detail="Record not found")

    db.delete(book)
    db.commit()

    return {
        "message": "Deleted successfully"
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

        upload_dir = "uploads/book_published"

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
                    f"http://localhost:8000/uploads/book_published/{d.file_name}",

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
            "uploads/book_published",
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