from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel
from typing import Optional, List, Any
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import date

from app.core.database import get_db
from app.utils.http_return_helper import returnSuccess, returnException
from app.db.models import IEMSAcademicBatch, IEMSUsers
from app.api.v1.cudo_module.program_outcome.model.po_type_model import PoType

router = APIRouter()

class AttendeeItem(BaseModel):
    attendees_name: str
    attendees_notes: Optional[str] = None

class AcademicBatchPayload(BaseModel):
    academic_batch_id: int

class PeoCreate(BaseModel):
    peo_reference: Optional[str] = None
    peo_statement: str
    po_type_id: Optional[int] = None
    state_id: int
    academic_batch_id: int
    created_by: Optional[int] = None
    attendees: Optional[List[AttendeeItem]] = None

class PeoUpdate(BaseModel):
    peo_reference: Optional[str] = None
    peo_statement: Optional[str] = None
    po_type_id: Optional[int] = None
    state_id: Optional[int] = None
    academic_batch_id: Optional[int] = None
    modified_by: Optional[int] = None
    attendees: Optional[List[AttendeeItem]] = None

class IdPayload(BaseModel):
    id: int

def _has_column(db: Session, table_name: str, column_name: str) -> bool:
    row = db.execute(
        text(
            """
            SELECT 1
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = :table_name
              AND COLUMN_NAME = :column_name
            LIMIT 1
            """
        ),
        {"table_name": table_name, "column_name": column_name},
    ).first()
    return row is not None

def _peo_batch_column(db: Session) -> Optional[str]:
    if _has_column(db, "cudos_peo", "academic_batch_id"):
        return "academic_batch_id"
    return None

@router.get("/get_academic_batch_dropdown")
def get_academic_batch_dropdown(db: Session = Depends(get_db)):
    try:
        results = db.query(
            IEMSAcademicBatch.academic_batch_id,
            IEMSAcademicBatch.academic_batch_code
        ).filter(IEMSAcademicBatch.status == 1).all()
        
        dropdown_data = [
            {
                "value": row.academic_batch_id,
                "label": row.academic_batch_code
            }
            for row in results
        ]
        return returnSuccess(dropdown_data)
    except Exception as e:
        return returnException(str(e))

@router.post("/get_peos_by_academic_batch")
def get_peos_by_academic_batch(payload: AcademicBatchPayload, db: Session = Depends(get_db)):
    try:
        batch = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == payload.academic_batch_id).first()
        if not batch:
            return returnException("Academic Batch not found")

        batch_col = _peo_batch_column(db)
        batch_filter = f"AND {batch_col} = :batch_id" if batch_col else ""
        peos = db.execute(
            text(
                f"""
                SELECT peo_id, peo_reference, peo_statement, peo_type_id, state_id
                FROM cudos_peo
                WHERE state_id != 0
                {batch_filter}
                ORDER BY peo_id
                """
            ),
            {"batch_id": payload.academic_batch_id},
        ).mappings().all()
        
        attendees = db.execute(
            text(
                """
                SELECT attendees_name, attendees_notes
                FROM cudos_attendees_notes
                WHERE academic_batch_id = :batch_id
                """
            ),
            {"batch_id": payload.academic_batch_id},
        ).mappings().all()

        data = {
            "academic_batch_id": batch.academic_batch_id,
            "academic_batch_desc": getattr(batch, 'academic_batch_desc', ''),
            "attendees": [
                {
                    "attendees_name": a.get("attendees_name"),
                    "attendees_notes": a.get("attendees_notes")
                }
                for a in attendees
            ],
            "peos": [
                {
                    "peo_id": p.get("peo_id"),
                    "peo_reference": p.get("peo_reference"),
                    "peo_statement": p.get("peo_statement"),
                    "po_type_id": p.get("peo_type_id"),
                    "state_id": p.get("state_id"),
                    "attendees": [
                        {
                            "attendees_name": a.get("attendees_name"),
                            "attendees_notes": a.get("attendees_notes")
                        }
                        for a in attendees
                    ]
                }
                for p in peos
            ]
        }
        return returnSuccess(data)
    except Exception as e:
        return returnException(str(e))

@router.post("/create_peo")
def create_peo(request: PeoCreate, db: Session = Depends(get_db)):
    try:
        batch = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == request.academic_batch_id).first()
        if not batch:
            return returnException("Academic Batch not found")

        if request.po_type_id:
            po_type = db.query(PoType).filter(PoType.po_type_id == request.po_type_id).first()
            if not po_type:
                return returnException("PO Type not found")

        batch_col = _peo_batch_column(db)
        effective_batch_id = request.academic_batch_id if request.academic_batch_id else None 

        columns = [
            "peo_reference", "peo_statement", "peo_type_id", "state_id",
            "created_date", "created_by", "modify_date", "modified_by", "import_ref_peo_id"
        ]
        values = [
            ":peo_reference", ":peo_statement", ":peo_type_id", ":state_id",
            ":created_date", ":created_by", ":modify_date", ":modified_by", ":import_ref_peo_id"
        ]

        if batch_col and effective_batch_id is not None:
            columns.insert(4, batch_col)
            values.insert(4, ":batch_id")

        result = db.execute(
            text(
                f"""
                INSERT INTO cudos_peo ({", ".join(columns)})
                VALUES ({", ".join(values)})
                """
            ),
            {
                "peo_reference": request.peo_reference,
                "peo_statement": request.peo_statement.strip(),
                "peo_type_id": request.po_type_id,
                "state_id": request.state_id,
                "batch_id": effective_batch_id,
                "created_date": date.today(),
                "created_by": request.created_by,
                "modify_date": None,
                "modified_by": None,
                "import_ref_peo_id": None,
            },
        )

        peo_id = result.lastrowid

        if request.attendees:
            for attendee in request.attendees:
                try:
                    db.execute(
                        text(
                            """
                            INSERT INTO cudos_attendees_notes (academic_batch_id, attendees_name, attendees_notes, created_by, created_date)
                            VALUES (:batch_id, :name, :notes, :created_by, :created_date)
                            """
                        ),
                        {
                            "batch_id": request.academic_batch_id,
                            "name": attendee.attendees_name,
                            "notes": attendee.attendees_notes,
                            "created_by": request.created_by,
                            "created_date": date.today(),
                        },
                    )
                except Exception as e:
                    db.rollback()
                    return returnException(f"Error inserting attendee: {str(e)}")

        db.commit()
        return returnSuccess({"peo_id": peo_id}, message="PEO created successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error creating PEO: {str(e)}")


@router.put("/update_peo/{peo_id}")
def update_peo(peo_id: int, request: PeoUpdate, db: Session = Depends(get_db)):
    try:
        existing = db.execute(
            text("SELECT peo_id FROM cudos_peo WHERE peo_id = :peo_id"),
            {"peo_id": peo_id},
        ).mappings().first()
        if not existing:
            return returnException("PEO not found")

        if request.po_type_id is not None:
            po_type = db.query(PoType).filter(PoType.po_type_id == request.po_type_id).first()
            if not po_type:
                return returnException("PO Type not found")

        if request.academic_batch_id is not None:
            batch = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == request.academic_batch_id).first()
            if not batch:
                return returnException("Academic Batch not found")

        batch_col = _peo_batch_column(db)
        existing_peo = db.execute(
            text(f"SELECT {batch_col} FROM cudos_peo WHERE peo_id = :peo_id"),
            {"peo_id": peo_id}
        ).mappings().first()
        
        existing_batch_id = existing_peo.get(batch_col) if existing_peo else None

        update_data = request.dict(exclude_unset=True)
        assignments = []
        params: dict[str, Any] = {"peo_id": peo_id, "modify_date": date.today()}

        for field, value in update_data.items():
            if field in {"academic_batch_id", "attendees"}:
                continue
            db_field = "peo_type_id" if field == "po_type_id" else field
            assignments.append(f"{db_field} = :{field}")
            params[field] = value.strip() if field == "peo_statement" and value is not None else value

        effective_batch_id = update_data.get("academic_batch_id")
        if batch_col and effective_batch_id is not None:
            assignments.append(f"{batch_col} = :batch_id")
            params["batch_id"] = effective_batch_id

        assignments.append("modify_date = :modify_date")
        assignments.append("modified_by = :modified_by")
        params["modified_by"] = request.modified_by

        db.execute(
            text(f"UPDATE cudos_peo SET {', '.join(assignments)} WHERE peo_id = :peo_id"),
            params,
        )

        if request.attendees is not None:
            batch_id_to_refresh = request.academic_batch_id if request.academic_batch_id is not None else existing_batch_id
            
            if batch_id_to_refresh:
                try:
                    db.execute(
                        text("DELETE FROM cudos_attendees_notes WHERE academic_batch_id = :batch_id"),
                        {"batch_id": batch_id_to_refresh},
                    )
                    
                    if request.attendees:
                        for attendee in request.attendees:
                            db.execute(
                                text(
                                    """
                                    INSERT INTO cudos_attendees_notes (academic_batch_id, attendees_name, attendees_notes, created_by, created_date)
                                    VALUES (:batch_id, :name, :notes, :created_by, :created_date)
                                    """
                                ),
                                {
                                    "batch_id": batch_id_to_refresh,
                                    "name": attendee.attendees_name,
                                    "notes": attendee.attendees_notes,
                                    "created_by": request.modified_by,
                                    "created_date": date.today(),
                                },
                            )
                except Exception as e:
                    db.rollback()
                    return returnException(f"Error refreshing attendees: {str(e)}")

        db.commit()
        return returnSuccess(None, message="PEO updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating PEO: {str(e)}")


@router.delete("/delete_peo/{peo_id}")
def delete_peo(peo_id: int, db: Session = Depends(get_db)):
    try:
        existing = db.execute(
            text("SELECT peo_id FROM cudos_peo WHERE peo_id = :peo_id"),
            {"peo_id": peo_id},
        ).mappings().first()
        if not existing:
            return returnException("PEO not found")
        db.execute(
            text("UPDATE cudos_peo SET state_id = 0 WHERE peo_id = :peo_id"),
            {"peo_id": peo_id},
        )
        db.commit()
        return returnSuccess(None, message="Deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.get("/get_users_dropdown")
def get_users_dropdown(db: Session = Depends(get_db)):
    try:
        results = db.query(IEMSUsers.id, IEMSUsers.first_name, IEMSUsers.last_name).all()
        dropdown = [{"value": r.id, "label": f"{r.first_name or ''} {r.last_name or ''}".strip()} for r in results]
        return returnSuccess(dropdown)
    except Exception as e:
        return returnException(str(e))

@router.get("/get_po_types")
def get_po_types(db: Session = Depends(get_db)):
    try:
        results = db.query(PoType.po_type_id, PoType.po_type_name).all()
        dropdown = [{"value": r.po_type_id, "label": r.po_type_name} for r in results]
        return returnSuccess(dropdown)
    except Exception as e:
        return returnException(str(e))