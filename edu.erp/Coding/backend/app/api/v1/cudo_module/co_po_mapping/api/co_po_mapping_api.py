from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func, text

from app.core.database import get_db
from app.utils.http_return_helper import returnSuccess, returnException
from app.db.models import CudosClo, IEMSAcademicBatch, IEMSCourses, IEMSemester, CudosPerformanceIndicator, \
    CudosMeasure, CudosCloPoMap, CudosNotes, CudosEntity

router = APIRouter()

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

def _po_batch_column(db: Session) -> Optional[str]:
    if _has_column(db, "cudos_po", "academic_batch_id"):
        return "academic_batch_id"
    if _has_column(db, "cudos_po", "crclm_id"):
        return "crclm_id"
    return None

def _clo_status_column(db: Session) -> Optional[str]:
    if _has_column(db, "cudos_clo", "status"):
        return "status"
    if _has_column(db, "cudos_clo", "state_id"):
        return "state_id"
    return None

class CloPoQuery(BaseModel):
    academic_batch_id: Optional[int] = None
    crs_id: Optional[int] = None
    semester_id: Optional[int] = None

class CloPoMapItem(BaseModel):
    clo_id: int
    po_id: int
    academic_batch_id: Optional[int] = None
    crs_id: Optional[int] = None
    pi_id: Optional[int] = None
    msr_id: Optional[int] = None
    map_level: Optional[str] = None
    justification: Optional[str] = None
    created_by: Optional[int] = None

class CloPoMapPayload(BaseModel):
    action: Optional[str] = None
    mappings: List[CloPoMapItem]

class OverallJustificationPayload(BaseModel):
    notes: Optional[str] = None
    academic_batch_id: int
    semester_id: Optional[int] = None
    particular_id: Optional[int] = None
    entity_id: Optional[int] = None
    created_by: Optional[int] = None

@router.get("/get_academic_batch_dropdown")
def get_academic_batch_dropdown(db: Session = Depends(get_db)):
    try:
        results = db.query(
            IEMSAcademicBatch.academic_batch_id,
            IEMSAcademicBatch.academic_batch_code
        ).filter(
            IEMSAcademicBatch.status == 1
        ).all()

        dropdown_data = [
            {"value": row.academic_batch_id, "label": row.academic_batch_code}
            for row in results
        ]
        return returnSuccess(dropdown_data)
    except Exception as e:
        return returnException(str(e))


@router.get("/get_semester_dropdown")
def get_semester_dropdown(academic_batch_id: Optional[str] = None, db: Session = Depends(get_db)):
    try:
        query = db.query(IEMSemester).filter(IEMSemester.status == 1)
        
        if academic_batch_id not in (None, "", "NaN", "undefined", "null"):
            try:
                query = query.filter(IEMSemester.academic_batch_id == int(academic_batch_id))
            except ValueError:
                pass
                
        results = query.all()
        
        dropdown_data = [
            {
                "value": row.semester_id, 
                "label": getattr(row, 'term_name', getattr(row, 'semester_desc', f"Term {row.semester}"))
            } 
            for row in results 
        ]
        return returnSuccess(dropdown_data)
    except Exception as e:
        return returnException(str(e))

@router.get("/get_course_dropdown")
def get_course_dropdown(
    academic_batch_id: Optional[str] = None, 
    semester_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    try:
        query = db.query(IEMSCourses).filter(IEMSCourses.status == 1)
        
        if academic_batch_id not in (None, "", "null"):
            query = query.filter(IEMSCourses.academic_batch_id == int(academic_batch_id))
        
        if semester_id is not None:
            sem_record = db.query(IEMSemester).filter(IEMSemester.semester_id == semester_id).first()
            if sem_record and sem_record.semester is not None:
                query = query.filter(IEMSCourses.semester == sem_record.semester)
            else:
                return returnSuccess([])
                
        results = query.all()
        
        dropdown_data = [
            {
                "crs_id": row.crs_id,
                "crs_code": row.crs_code,
                "course": row.crs_acronym,
                "academic_batch_id": row.academic_batch_id,
            }
            for row in results
        ]
        return returnSuccess(dropdown_data)
    except Exception as e:
        return returnException(str(e))

def _po_status_column(db: Session) -> Optional[str]:
    if _has_column(db, "cudos_po", "status"):
        return "status"
    if _has_column(db, "cudos_po", "state_id"):
        return "state_id"
    return "status"

@router.post("/get_co_po")
def get_co_po(payload: CloPoQuery, db: Session = Depends(get_db)):
    try:
        clo_status_col = _clo_status_column(db)
        
        clo_sql = """
            SELECT clo_id, clo_code, clo_statement, crs_id, semester_id, academic_batch_id
            FROM cudos_clo
            WHERE 1 = 1
        """
        clo_params = {}
        if payload.academic_batch_id is not None:
            clo_sql += " AND academic_batch_id = :academic_batch_id"
            clo_params["academic_batch_id"] = payload.academic_batch_id
        if payload.crs_id is not None:
            clo_sql += " AND crs_id = :crs_id"
            clo_params["crs_id"] = payload.crs_id
        if payload.semester_id is not None:
            clo_sql += " AND semester_id = :semester_id"
            clo_params["semester_id"] = payload.semester_id
        if clo_status_col:
            clo_sql += f" AND COALESCE({clo_status_col}, 1) != 0"
        clo_sql += " ORDER BY clo_id"
        clos = db.execute(text(clo_sql), clo_params).mappings().all()

        batch_col = _po_batch_column(db)
        batch_select = batch_col if batch_col else "NULL"

        po_sql = f"""
            SELECT po_id, po_code, po_statement, {batch_select} AS academic_batch_id, state_id
            FROM cudos_po
            WHERE state_id = 1
        """
        po_params = {}
        if payload.academic_batch_id is not None and batch_col:
            po_sql += f" AND {batch_col} = :academic_batch_id"
            po_params["academic_batch_id"] = payload.academic_batch_id
        po_sql += " ORDER BY po_id"
        pos = db.execute(text(po_sql), po_params).mappings().all()

        data = {
            "filters": {
                "academic_batch_id": payload.academic_batch_id,
                "crs_id": payload.crs_id,
                "semester_id": payload.semester_id,
            },
            "cos": [
                {
                    "clo_id": c.get("clo_id"),
                    "clo_code": c.get("clo_code"),
                    "clo_statement": c.get("clo_statement"),
                    "crs_id": c.get("crs_id"),
                    "semester_id": c.get("semester_id"),
                    "academic_batch_id": c.get("academic_batch_id"),
                }
                for c in clos
            ],
            "pos": [
                {
                    "po_id": p.get("po_id"),
                    "po_code": p.get("po_code"),
                    "po_statement": p.get("po_statement"),
                    "academic_batch_id": p.get("academic_batch_id"),
                    "state_id": p.get("state_id"),
                }
                for p in pos
            ],
        }
        return returnSuccess(data)
    except Exception as e:
        return returnException(str(e))

class PoIdQuery(BaseModel):
    po_id: int

@router.post("/get_pi_measures")
def get_pi_measures(payload: PoIdQuery, db: Session = Depends(get_db)):
    try:
        pis = db.query(CudosPerformanceIndicator).filter(
            CudosPerformanceIndicator.po_id == payload.po_id
        ).all()

        result = {}
        for pi in pis:
            measures = db.query(CudosMeasure).filter(
                CudosMeasure.pi_id == pi.pi_id
            ).all()

            result_key = pi.pi_statement if pi.pi_statement else f"performance_indicator_{pi.pi_id}"

            result[result_key] = {
                "pi_id": pi.pi_id,
                "measures": {
                    m.msr_id: {
                        "msr_id": m.msr_id,
                        "msr_statement": m.msr_statement,
                        "pi_codes": m.pi_codes,
                    }
                    for m in measures
                },
            }

        return returnSuccess({
            "po_id": payload.po_id,
            "performance_indicators": result
        })
    except Exception as e:
        return returnException(str(e))

@router.get("/supporting_ids")
def get_supporting_ids(db: Session = Depends(get_db)):
    try:
        clo_ids = db.query(CudosClo).distinct().all()
        po_ids = db.execute(text("SELECT DISTINCT po_id FROM cudos_po")).mappings().all()
        pi_ids = db.query(CudosPerformanceIndicator).distinct().all()
        msr_ids = db.query(CudosMeasure).distinct().all()
        entity_ids = db.query(CudosEntity).distinct().all()

        data = [
            {
                "clo_ids": [c.clo_id for c in clo_ids],
                "po_ids": [p.get("po_id") for p in po_ids],
                "pi_ids": [pi.pi_id for pi in pi_ids],
                "msr_ids": [m.msr_id for m in msr_ids],
                "entity_ids": [e.entity_id for e in entity_ids],
            }

        ]
        return returnSuccess(data)
    except Exception as e:
        return returnException(str(e))

@router.post("/submit_clo_po_mappings")
def submit_clo_po_mappings(payload: CloPoMapPayload, db: Session = Depends(get_db)):
    try:
        created = 0
        updated = 0
        for item in payload.mappings:
            q = db.query(CudosCloPoMap).filter(
                CudosCloPoMap.clo_id == item.clo_id,
                CudosCloPoMap.po_id == item.po_id,
            )
            if item.academic_batch_id is not None:
                q = q.filter(CudosCloPoMap.academic_batch_id == item.academic_batch_id)
            if item.crs_id is not None:
                q = q.filter(CudosCloPoMap.crs_id == item.crs_id)
            if item.pi_id is not None:
                q = q.filter(CudosCloPoMap.pi_id == item.pi_id)
            if item.msr_id is not None:
                q = q.filter(CudosCloPoMap.msr_id == item.msr_id)

            existing = q.first()
            if existing:
                existing.map_level = item.map_level
                existing.justification = item.justification
                existing.modified_by = item.created_by
                existing.modify_date = func.current_date()
                db.add(existing)
                updated += 1
            else:
                new = CudosCloPoMap(
                    clo_id=item.clo_id,
                    po_id=item.po_id,
                    academic_batch_id=item.academic_batch_id,
                    crs_id=item.crs_id,
                    pi_id=item.pi_id,
                    msr_id=item.msr_id,
                    map_level=item.map_level,
                    justification=item.justification,
                    created_by=item.created_by,
                    create_date=func.current_date(),
                )
                db.add(new)
                created += 1

        db.commit()

        return returnSuccess({
            "action": payload.action,
            "created": created,
            "updated": updated,
        })
    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.post("/fetch_co_po_mappings")
def fetch_co_po_mappings(payload: CloPoQuery, db: Session = Depends(get_db)):
    try:
        q = db.query(CudosCloPoMap)
        if payload.academic_batch_id is not None:
            q = q.filter(CudosCloPoMap.academic_batch_id == payload.academic_batch_id)
        if payload.crs_id is not None:
            q = q.filter(CudosCloPoMap.crs_id == payload.crs_id)

        mappings = q.all()
        data = [
            {
                "clo_id": m.clo_id,
                "po_id": m.po_id,
                "academic_batch_id": m.academic_batch_id,
                "crs_id": m.crs_id,
                "pi_id": m.pi_id,
                "msr_id": m.msr_id,
                "map_level": m.map_level,
                "justification": m.justification,
            }
            for m in mappings
        ]
        return returnSuccess(data)
    except Exception as e:
        return returnException(str(e))


@router.post("/save_overall_justification")
def save_overall_justification(payload: OverallJustificationPayload, db: Session = Depends(get_db)):
    try:
        notes = CudosNotes(
            notes=payload.notes,
            academic_batch_id=payload.academic_batch_id,
            semester_id=payload.semester_id,
            particular_id=payload.particular_id,
            entity_id=payload.entity_id,
            created_by=payload.created_by
        )
        db.add(notes)
        db.commit()
        return returnSuccess(
            {"message": "Overall justification saved successfully", "notes_id": notes.notes_id, "notes": notes.notes})
    except Exception as e:
        db.rollback()
        return returnException(str(e))