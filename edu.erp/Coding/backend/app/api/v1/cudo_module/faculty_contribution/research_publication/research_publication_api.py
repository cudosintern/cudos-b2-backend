from fastapi import APIRouter, Depends, UploadFile, File, Form
import os
import shutil
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
from app.core.database import get_db
from .schema import (
    ResearchPublicationCreate,
    ResearchPublicationUpdate
)

from app.db.models import (
    CudosUserResearchJournalPublication,
    CudosUploadUserDataFiles
)

router = APIRouter()

@router.get("/dropdowns")
def get_dropdowns(db: Session = Depends(get_db)):

    # TYPE + FILTER TYPE BY
    types = db.execute(text("""
        SELECT
            mt_details_id,
            mt_details_name
        FROM cudos_master_type_details
        WHERE master_type_id = 11
        LIMIT 2
    """)).mappings().all()

    # LEVEL / STATE
    levels = db.execute(text("""
        SELECT
            mt_details_id,
            mt_details_name
        FROM cudos_master_type_details
        WHERE master_type_id = 21
    """)).mappings().all()

    # STATUS
    status = db.execute(text("""
        SELECT
            mt_details_id,
            mt_details_name
        FROM cudos_master_type_details
        WHERE master_type_id = 53
    """)).mappings().all()

    return {
        "types": list(types),
        "levels": list(levels),
        "status": list(status)
    }

@router.get("/list")
def get_publications(
    user_id: int,
    publication_type: int = None,
    db: Session = Depends(get_db)
):

    query = """
        SELECT
            rp.*,

            type_tbl.mt_details_name AS publication_type_name,
            level_tbl.mt_details_name AS publication_level_name,
            status_tbl.mt_details_name AS status_name

        FROM cudos_user_research_journal_publications rp

        LEFT JOIN cudos_master_type_details type_tbl
            ON type_tbl.mt_details_id = rp.publication_type

        LEFT JOIN cudos_master_type_details level_tbl
            ON level_tbl.mt_details_id = rp.publication_level

        LEFT JOIN cudos_master_type_details status_tbl
            ON status_tbl.mt_details_id = rp.status

        WHERE rp.user_id = :user_id
    """

    params = {
        "user_id": user_id
    }

    if publication_type:
        query += " AND rp.publication_type = :publication_type"
        params["publication_type"] = publication_type

    query += " ORDER BY rp.id DESC"

    result = db.execute(
        text(query),
        params
    ).mappings().all()

    return {
        "status": True,
        "data": list(result)
    }

@router.post("/save")
def save_publication(
    payload: ResearchPublicationCreate,
    db: Session = Depends(get_db)
):

    obj = CudosUserResearchJournalPublication(

        user_id=payload.user_id,
        title=payload.title,
        publication_title=payload.publication_title,
        publication_type=payload.publication_type,
        publication_level=payload.publication_level,
        co_authors=payload.co_authors,
        vol_no=payload.vol_no,
        issue_no=payload.issue_no,
        pages=payload.pages,
        page_no=payload.page_no,
        publication_date=payload.publication_date,
        issn=payload.issn,
        doi=payload.doi,
        publisher=payload.publisher,
        index_terms=payload.index_terms,
        abstract=payload.abstract,
        impact_factor=payload.impact_factor,
        snip=payload.snip,
        sjr=payload.sjr,
        conference_name=payload.conference_name,
        event_organizer_name=payload.event_organizer_name,
        publication_prize_won=payload.publication_prize_won,
        inst_affiliation_name=payload.inst_affiliation_name,
        status=payload.status,
        citation_count=payload.citation_count,
        hindex=payload.hindex,
        i10_index=payload.i10_index,
        publication_online=payload.publication_online,

        created_by=payload.user_id,
        created_date=datetime.now()
    )

    db.add(obj)
    db.commit()

    return {
        "status": True,
        "message": "Saved successfully"
    }

@router.put("/update/{id}")
def update_publication(
    id: int,
    payload: ResearchPublicationUpdate,
    db: Session = Depends(get_db)
):

    obj = db.query(
        CudosUserResearchJournalPublication
    ).filter(
        CudosUserResearchJournalPublication.id == id
    ).first()

    if not obj:
        return {
            "status": False,
            "message": "Record not found"
        }

    obj.title = payload.title
    obj.publication_title = payload.publication_title
    obj.publication_type = payload.publication_type
    obj.publication_level = payload.publication_level
    obj.co_authors = payload.co_authors
    obj.citation_count = payload.citation_count
    obj.vol_no = payload.vol_no
    obj.issue_no = payload.issue_no
    obj.pages = payload.pages
    obj.page_no = payload.page_no
    obj.publication_date = payload.publication_date
    obj.issn = payload.issn
    obj.doi = payload.doi
    obj.publisher = payload.publisher
    obj.index_terms = payload.index_terms
    obj.abstract = payload.abstract
    obj.impact_factor = payload.impact_factor
    obj.snip = payload.snip
    obj.sjr = payload.sjr
    obj.conference_name = payload.conference_name
    obj.event_organizer_name = payload.event_organizer_name
    obj.publication_prize_won = payload.publication_prize_won
    obj.inst_affiliation_name = payload.inst_affiliation_name
    obj.status = payload.status
    obj.hindex = payload.hindex
    obj.i10_index = payload.i10_index
    obj.publication_online = payload.publication_online

    obj.modified_by = payload.user_id
    obj.modified_date = datetime.now()

    db.commit()

    return {
        "status": True,
        "message": "Updated successfully"
    }

@router.delete("/delete/{id}")
def delete_publication(
    id: int,
    db: Session = Depends(get_db)
):

    obj = db.query(
        CudosUserResearchJournalPublication
    ).filter(
        CudosUserResearchJournalPublication.id == id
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
        "message": "Deleted successfully"
    }
    
@router.post("/upload")
async def upload_research_publication_file(
    file: UploadFile = File(...),
    user_id: int = Form(...),
    publication_id: int = Form(...),
    db: Session = Depends(get_db)
):
    try:

        upload_dir = "uploads/research_publication"

        os.makedirs(upload_dir, exist_ok=True)

        filename = f"{datetime.now().timestamp()}_{file.filename}"

        file_path = os.path.join(upload_dir, filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        row = CudosUploadUserDataFiles(
            user_id=user_id,
            tab_ref_id="research_publication",
            table_ref_id=publication_id,
            table_name="cudos_user_research_journal_publications",
            file_name=filename,
            actual_date=datetime.now().date(),
            created_by=user_id
        )

        db.add(row)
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

@router.get("/upload-list/{publication_id}")
def get_upload_list(
    publication_id: int,
    db: Session = Depends(get_db)
):
    try:

        data = db.query(
            CudosUploadUserDataFiles
        ).filter(
            CudosUploadUserDataFiles.table_ref_id == publication_id,
            CudosUploadUserDataFiles.tab_ref_id == "research_publication"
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
                    f"http://localhost:8000/uploads/research_publication/{d.file_name}",

                "description": d.description or "",

                "actual_date":
                    str(d.actual_date)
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
                "message": "Not found"
            }

        file_path = (
            f"uploads/research_publication/{row.file_name}"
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
                "message": "Not found"
            }

        if description is not None:
            row.description = description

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

@router.post("/bulk-save")
def bulk_save_publications(
    payload: list[dict],
    db: Session = Depends(get_db)
):

    try:

        for row in payload:

            obj = CudosUserResearchJournalPublication(

                user_id=row.get("user_id"),

                title=row.get("title", ""),

                publication_title=row.get("publication_title", ""),

                publication_type=row.get("publication_type"),

                publication_level=row.get("publication_level"),

                co_authors=row.get("co_authors") or "",

                page_no=row.get("page_no") or "",

                pages=row.get("page_no") or "",

                publication_date=row.get("publication_date"),

                publisher=row.get("publisher") or "",

                citation_count=row.get("citation_count") or "",

                hindex=int(row.get("hindex") or 0),

                i10_index=int(row.get("i10_index") or 0),

                snip=row.get("snip") or "",

                doi=row.get("doi") or "",

                issn=row.get("issn") or "",

                publication_online=row.get("publication_online") or "",

                index_terms=row.get("index_terms") or "",

                vol_no=row.get("vol_no") or "",

                issue_no=row.get("issue_no") or "",

                sjr=row.get("sjr") or "",

                impact_factor=row.get("impact_factor") or "",

                conference_name=row.get("conference_name") or "",

                event_organizer_name=row.get("event_organizer_name") or "",

                publication_prize_won=row.get("publication_prize_won") or "",

                inst_affiliation_name=row.get("inst_affiliation_name") or "",

                abstract=row.get("abstract") or "",

                status=row.get("status"),

                amount=0,

                amt_utilized=0,

                proj_outcome=0,

                created_by=row.get("user_id"),

                created_date=datetime.now()
            )

            db.add(obj)

        db.commit()

        return {
            "status": True,
            "message": "Bulk data inserted successfully"
        }

    except Exception as e:

        db.rollback()

        return {
            "status": False,
            "message": str(e)
        }