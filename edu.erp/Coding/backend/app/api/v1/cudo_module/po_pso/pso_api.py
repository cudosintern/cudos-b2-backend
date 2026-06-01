from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException
from app.db.models import IEMSAcademicBatch

from app.api.v1.cudo_module.program_outcome.model.po_type_model import PoType

router = APIRouter()

class AcademicBatchPayload(BaseModel):
    academic_batch_id: int


class POCreate(BaseModel):
    po_code: str = Field(..., max_length=10)
    po_statement: str = Field(..., max_length=2000)
    po_reference: Optional[str] = Field(None, max_length=10)
    po_type_id: Optional[int]
    academic_batch_id: int
    # keep legacy field for compatibility
    state_id: Optional[int]
    pso_flag: int
    po_minthreshhold: Optional[int]
    po_studentthreshhold: Optional[int]
    justify: Optional[str] = Field(None, max_length=1000)
    import_ref_po_id: Optional[int]
    direct_attainment: Optional[int]
    indirect_attainment: Optional[int]
    extra_curricular: Optional[int]
    created_by: Optional[int] = None


class POUpdate(BaseModel):
    po_code: Optional[str] = Field(None, max_length=10)
    po_statement: Optional[str] = Field(None, max_length=2000)
    po_reference: Optional[str] = Field(None, max_length=10)
    po_type_id: Optional[int] = None
    academic_batch_id: Optional[int] = None
    state_id: Optional[int] = None
    pso_flag: Optional[int] = None
    po_minthreshhold: Optional[int] = None
    po_studentthreshhold: Optional[int] = None
    justify: Optional[str] = Field(None, max_length=1000)
    import_ref_po_id: Optional[int] = None
    direct_attainment: Optional[int] = None
    indirect_attainment: Optional[int] = None
    extra_curricular: Optional[int] = None
    modified_by: Optional[int] = None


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
    return None


@router.post("/po")
def create_po_pso(
    request: POCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    org_id: Optional[int] = Header(None),
):
    try:
        user_id = current_user.get("user_id")
        is_pso_flag = bool(request.pso_flag) if getattr(request, 'pso_flag', None) is not None else False

        batch_col = _po_batch_column(db)
        effective_batch_id = request.academic_batch_id if request.academic_batch_id is not None else None

        columns = [
            "po_code", "po_reference", "pso_flag", "po_statement", "po_type_id",
            "state_id", "create_date", "created_by", "modify_date", "modified_by",
            "po_minthreshhold", "po_studentthreshhold", "justify", "import_ref_po_id",
            "direct_attainment", "indirect_attainment", "extra_curricular"
        ]
        values = [
            ":po_code", ":po_reference", ":pso_flag", ":po_statement", ":po_type_id",
            ":state_id", "now()", ":created_by", "now()", ":modified_by",
            ":po_minthreshhold", ":po_studentthreshhold", ":justify", ":import_ref_po_id",
            ":direct_attainment", ":indirect_attainment", ":extra_curricular"
        ]

        if batch_col and effective_batch_id is not None:
            columns.insert(5, batch_col)
            values.insert(5, ":batch_id")

        params = {
            "po_code": request.po_code.strip(),
            "po_reference": request.po_reference.strip() if request.po_reference else None,
            "pso_flag": int(is_pso_flag),
            "po_statement": request.po_statement.strip(),
            "po_type_id": request.po_type_id,
            "batch_id": effective_batch_id,
            "state_id": request.state_id,
            "created_by": user_id,
            "modified_by": user_id,
            "po_minthreshhold": request.po_minthreshhold,
            "po_studentthreshhold": request.po_studentthreshhold,
            "justify": request.justify,
            "import_ref_po_id": request.import_ref_po_id,
            "direct_attainment": request.direct_attainment,
            "indirect_attainment": request.indirect_attainment,
            "extra_curricular": request.extra_curricular,
        }

        sql = f"""
            INSERT INTO cudos_po ({", ".join(columns)})
            VALUES ({", ".join(values)})
        """
        result = db.execute(text(sql), params)
        db.commit()
        return returnSuccess({"po_id": result.lastrowid, "created_by": user_id})
    except Exception as e:
        db.rollback()
        return returnException(f"Error creating PO: {str(e)}")





@router.get("/po/{po_id}")
def get_po_pso(po_id: int, db: Session = Depends(get_db), org_id: Optional[int] = Header(None)):
    try:
        batch_col = _po_batch_column(db)
        batch_select = batch_col if batch_col else "NULL"

        po = db.execute(
            text(
                f"""
                SELECT
                    po_id,
                    po_code,
                    po_statement,
                    po_reference,
                    pso_flag,
                    po_type_id,
                    {batch_select} AS academic_batch_id,
                    state_id,
                    po_minthreshhold,
                    po_studentthreshhold,
                    justify,
                    import_ref_po_id,
                    direct_attainment,
                    indirect_attainment,
                    extra_curricular,
                    created_by,
                    create_date,
                    modified_by,
                    modify_date
                FROM cudos_po
                WHERE po_id = :po_id
                """
            ),
            {"po_id": po_id},
        ).mappings().first()

        #if not po or po.get("state_id") == 0:
         
        if not po:   
            raise HTTPException(status_code=404, detail="PO not found")
        data = {
            "po_code": po.get("po_code"),
            "po_statement": po.get("po_statement"),
            "po_reference": po.get("po_reference"),
            "pso_flag": po.get("pso_flag"),
            "po_type_id": po.get("po_type_id"),
            "academic_batch_id": po.get("academic_batch_id"),
            "state_id": po.get("state_id"),
            "po_minthreshhold": po.get("po_minthreshhold"),
            "po_studentthreshhold": po.get("po_studentthreshhold"),
            "justify": po.get("justify"),
            "import_ref_po_id": po.get("import_ref_po_id"),
            "direct_attainment": po.get("direct_attainment"),
            "indirect_attainment": po.get("indirect_attainment"),
            "extra_curricular": po.get("extra_curricular"),
            "created_by": po.get("created_by"),
            "create_date": po.get("create_date"),
            "modified_by": po.get("modified_by"),
            "modify_date": po.get("modify_date"),
            "po_id": po.get("po_id")
        }
        return returnSuccess(data)
    except HTTPException:
        raise
    except Exception as e:
        return returnException(f"Error fetching PO: {str(e)}")


@router.put("/po/{po_id}")
def update_po_pso(
    po_id: int,
    request: POUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    org_id: Optional[int] = Header(None),
):
    try:
        user_id = current_user.get("user_id")
        existing = db.execute(
            text("SELECT po_id, state_id FROM cudos_po WHERE po_id = :po_id"),
            {"po_id": po_id},
        ).mappings().first()
        #if not existing or existing.get("state_id") == 0:
        if not existing:
            raise HTTPException(status_code=404, detail="PO not found")

        batch_col = _po_batch_column(db)
        update_data = request.dict(exclude_unset=True)
        assignments = []
        params = {"po_id": po_id, "modified_by": user_id}

        for field, value in update_data.items():
            if field in {"academic_batch_id"}:
                continue
            assignments.append(f"{field} = :{field}")
            params[field] = value

        effective_batch_id = update_data.get("academic_batch_id", update_data.get("academic_batch_id"))
        if batch_col and effective_batch_id is not None:
            assignments.append(f"{batch_col} = :batch_id")
            params["batch_id"] = effective_batch_id

        assignments.append("modified_by = :modified_by")
        assignments.append("modify_date = now()")

        if assignments:
            db.execute(
                text(f"UPDATE cudos_po SET {', '.join(assignments)} WHERE po_id = :po_id"),
                params,
            )

        db.commit()
        return returnSuccess({"po_id": po_id})
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating PO: {str(e)}")


# @router.get("/get_academic_batch_dropdown")
# def get_academic_batch_dropdown(db: Session = Depends(get_db)):
#     try:
#         results = db.query(IEMSAcademicBatch.academic_batch_id, IEMSAcademicBatch.academic_batch_desc).filter(IEMSAcademicBatch.status == 1).all()
#         dropdown_data = [{"value": row.academic_batch_id, "label": row.academic_batch_desc} for row in results]
#         return returnSuccess(dropdown_data)
#     except Exception as e:
#         return returnException(str(e))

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

@router.get("/get_po_type_dropdown")
def get_po_type_dropdown(db: Session = Depends(get_db)):
    try:
        results = db.query(PoType.po_type_id, PoType.po_type_name, PoType.status).all()
        dropdown_data = [{"value": row.po_type_id, "label": row.po_type_name, "status": row.status} for row in results]
        return returnSuccess(dropdown_data)
    except Exception as e:
        return returnException(str(e))

@router.get("/get_accreditation_types")
def get_accreditation_types(db: Session = Depends(get_db)):
    try:
        results = db.execute(text("SELECT atype_id, atype_name, atype_description FROM cudos_accreditation_type")).mappings().all()
        dropdown_data = [{"value": row["atype_id"], "label": row["atype_name"], "description": row.get("atype_description")} for row in results]
        return returnSuccess(dropdown_data)
    except Exception as e:
        return returnException(str(e))

@router.post("/get_knowledge_profiles")
def get_knowledge_profiles(payload: AcademicBatchPayload, db: Session = Depends(get_db)):
    try:
        # Fetch knowledge profiles via academic batch -> curriculum -> program
        results = db.execute(
            text(
                """
                SELECT kp.pkp_id, kp.pkp_attr_code, kp.pkp_attr_description
                FROM cudos_pgm_knowledge_profiles kp
                JOIN iems_program p ON p.pgm_id = kp.pgm_id
                #JOIN cudos_curriculum c ON c.program_id = p.pgm_id
                JOIN iems_academic_batch ab ON ab.pgm_id = p.pgm_id
                WHERE ab.academic_batch_id = :batch_id

                """
            ),
            {"batch_id": payload.academic_batch_id}
        ).mappings().all()
        
        dropdown_data = [{"value": row["pkp_id"], "label": f"{row['pkp_attr_code']}"} for row in results]
        return returnSuccess(dropdown_data)
    except Exception as e:
        return returnException(str(e))


@router.delete("/po/{po_id}")
def delete_po_pso(
    po_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    org_id: Optional[int] = Header(None),
):
    try:
        existing = db.execute(
            text("SELECT po_id, state_id FROM cudos_po WHERE po_id = :po_id"),
            {"po_id": po_id},
        ).mappings().first()
        #if not existing or existing.get("state_id") == 0:
        if not existing:

            raise HTTPException(status_code=404, detail="PO not found")
        db.execute(
            text("UPDATE cudos_po SET state_id = 0, modify_date = now() WHERE po_id = :po_id"),
            {"po_id": po_id},
        )
        db.commit()
        return returnSuccess(None, message="Deleted successfully")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(f"Error deleting PO: {str(e)}")
    
    
    
    
@router.post("/get_po_pso_by_academic_batch")
def get_po_pso_by_academic_batch(payload: AcademicBatchPayload, db: Session = Depends(get_db)):
    try:
        ab = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == payload.academic_batch_id).first()
        if not ab:
            return returnException("Academic batch not found")

        batch_col = _po_batch_column(db)
        batch_filter = f"AND {batch_col} = :batch_id" if batch_col else ""
        po_pso = db.execute(
            text(
                f"""
                SELECT po_id,po_code, po_reference, po_statement, pso_flag, state_id
                FROM cudos_po
                WHERE state_id != 0
                {batch_filter}
                ORDER BY po_id
                """
            ),
            {"batch_id": payload.academic_batch_id},
        ).mappings().all()

        data = {
            "academic_batch_id": ab.academic_batch_id,
            "academic_batch_code": getattr(ab, 'academic_batch_code', None),
            "academic_batch_desc": getattr(ab, 'academic_batch_desc', None),
            "po_pso": [
                {
                    "po_id": po.get("po_id"),
                    "po_code": po.get("po_code"),
                    "po_reference": po.get("po_reference"),
                    "po_statement": po.get("po_statement"),
                    "pso_flag": po.get("pso_flag"),
                    "state_id": po.get("state_id")
                }
                for po in po_pso
            ]
        }
        return returnSuccess(data)
    except Exception as e:
        return returnException(str(e))
    
    
@router.get("/po")
def list_all_po_pso(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    org_id: Optional[int] = Header(None),
):
    try:
        batch_col = _po_batch_column(db)
        batch_select = batch_col if batch_col else "NULL"
        items = db.execute(
            text(
                f"""
                SELECT
                    po_id,
                    {batch_select} AS academic_batch_id,
                    po_code,
                    po_statement,
                    po_reference,
                    po_type_id,
                    state_id,
                    pso_flag,
                    created_by,
                    modified_by
                FROM cudos_po
                ORDER BY po_id
                LIMIT :limit OFFSET :skip
                """
            ),
            {"limit": limit, "skip": skip},
        ).mappings().all()
        data = [
            {
                "po_id": i.get("po_id"),
                "academic_batch_id": i.get("academic_batch_id"),
                "po_code": i.get("po_code"),
                "po_statement": i.get("po_statement"),
                "po_reference": i.get("po_reference"),
                "po_type_id": i.get("po_type_id"),
                "state_id": i.get("state_id"),
                "pso_flag": i.get("pso_flag"),
                "created_by": i.get("created_by"),
                "modified_by": i.get("modified_by")
            }
            for i in items
        ]
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error listing POs: {str(e)}")