from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, List
from datetime import date

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException
from app.db.models import IEMSAcademicBatch, CudosPoPeoMap
from pydantic import BaseModel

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


def _resolve_mapping_batch_id(db: Session, academic_batch_id: Optional[int]) -> Optional[int]:
    if academic_batch_id is None:
        return None

    batch = db.query(IEMSAcademicBatch).filter(
        IEMSAcademicBatch.academic_batch_id == academic_batch_id
    ).first()
    if batch and batch.import_ref_crclm_id:
        return batch.import_ref_crclm_id
    return academic_batch_id


class PoPeoMapItem(BaseModel):
    pp_id: Optional[int] = None
    peo_id: int
    po_id: int
    academic_batch_id: Optional[int] = None
    crclm_id: Optional[int] = None
    map_level: Optional[str] = None
    justification: Optional[str] = None


class PoPeoMapDelete(BaseModel):
    pp_id: int


@router.get("/po_list")
def po_list(
        academic_batch_id: Optional[int] = None,
        crclm_id: Optional[int] = None,
        atype_id: Optional[int] = None,
        db: Session = Depends(get_db),
        current_user: dict = Depends(get_current_user),
        org_id: Optional[int] = Header(None)
):
    try:
        effective_batch_id = academic_batch_id if academic_batch_id is not None else crclm_id
        has_academic_batch = _has_column(db, "cudos_po", "academic_batch_id")
        has_crclm_id = _has_column(db, "cudos_po", "crclm_id")
        has_atype_id = _has_column(db, "cudos_po", "atype_id")

        batch_col = "academic_batch_id" if has_academic_batch else ("crclm_id" if has_crclm_id else None)
        batch_select = batch_col if batch_col else "NULL"
        atype_select = "atype_id" if has_atype_id else "NULL"

        sql = f"""
            SELECT
                po_id,
                po_code,
                po_reference,
                pso_flag,
                po_statement,
                po_type_id,
                {batch_select} AS academic_batch_id,
                state_id,
                create_date,
                created_by,
                modify_date,
                modified_by,
                po_minthreshhold,
                po_studentthreshhold,
                justify,
                import_ref_po_id,
                direct_attainment,
                indirect_attainment,
                extra_curricular,
                {atype_select} AS atype_id
            FROM cudos_po
            WHERE state_id != 0
        """

        params = {}
        if effective_batch_id is not None and batch_col:
            sql += f" AND {batch_col} = :batch_id"
            params["batch_id"] = effective_batch_id
        if atype_id is not None and has_atype_id:
            sql += " AND atype_id = :atype_id"
            params["atype_id"] = atype_id

        sql += " ORDER BY po_id"
        rows = db.execute(text(sql), params).mappings().all()

        result = []
        for row in rows:
            result.append({
                "po_id": row.get("po_id"),
                "po_code": row.get("po_code"),
                "po_reference": row.get("po_reference"),
                "pso_flag": row.get("pso_flag"),
                "po_statement": row.get("po_statement"),
                "po_type_id": row.get("po_type_id"),
                "academic_batch_id": row.get("academic_batch_id"),
                "state_id": row.get("state_id"),
                "create_date": row.get("create_date").strftime("%Y-%m-%d %H:%M:%S") if row.get("create_date") else None,
                "created_by": row.get("created_by"),
                "modify_date": row.get("modify_date").strftime("%Y-%m-%d %H:%M:%S") if row.get("modify_date") else None,
                "modified_by": row.get("modified_by"),
                "po_minthreshhold": row.get("po_minthreshhold"),
                "po_studentthreshhold": row.get("po_studentthreshhold"),
                "justify": row.get("justify"),
                "import_ref_po_id": row.get("import_ref_po_id"),
                "direct_attainment": row.get("direct_attainment"),
                "indirect_attainment": row.get("indirect_attainment"),
                "extra_curricular": row.get("extra_curricular"),
                "atype_id": row.get("atype_id"),
            })

        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/peo_list")
def peo_list(
        academic_batch_id: Optional[int] = None,
        crclm_id: Optional[int] = None,
        state_id: Optional[int] = None,
        peo_type_id: Optional[int] = None,
        db: Session = Depends(get_db),
        current_user: dict = Depends(get_current_user),
        org_id: Optional[int] = Header(None)
):
    try:
        effective_batch_id = academic_batch_id if academic_batch_id is not None else crclm_id

        has_academic_batch = _has_column(db, "cudos_peo", "academic_batch_id")
        has_crclm_id = _has_column(db, "cudos_peo", "crclm_id")

        batch_col = "academic_batch_id" if has_academic_batch else ("crclm_id" if has_crclm_id else None)
        batch_select = batch_col if batch_col else "NULL"

        sql = f"""
            SELECT
                peo_id,
                peo_reference,
                peo_statement,
                peo_type_id,
                state_id,
                {batch_select} AS academic_batch_id,
                created_date,
                created_by,
                modify_date,
                modified_by,
                import_ref_peo_id
            FROM cudos_peo
            WHERE 1 = 1
        """

        params = {}
        if effective_batch_id is not None and batch_col:
            sql += f" AND {batch_col} = :batch_id"
            params["batch_id"] = effective_batch_id
        if state_id is not None:
            sql += " AND state_id = :state_id"
            params["state_id"] = state_id
        if peo_type_id is not None:
            sql += " AND peo_type_id = :peo_type_id"
            params["peo_type_id"] = peo_type_id

        sql += " ORDER BY peo_id"
        items = db.execute(text(sql), params).mappings().all()

        result = []
        for peo in items:
            result.append({
                "peo_id": peo.get("peo_id"),
                "peo_reference": peo.get("peo_reference"),
                "peo_statement": peo.get("peo_statement"),
                "peo_type_id": peo.get("peo_type_id"),
                "state_id": peo.get("state_id"),
                "academic_batch_id": peo.get("academic_batch_id"),
                "created_date": peo.get("created_date").strftime("%Y-%m-%d") if peo.get("created_date") else None,
                "created_by": peo.get("created_by"),
                "modify_date": peo.get("modify_date").strftime("%Y-%m-%d") if peo.get("modify_date") else None,
                "modified_by": peo.get("modified_by"),
                "import_ref_peo_id": peo.get("import_ref_peo_id")
            })

        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.post("/save_po_peo_map")
def save_po_peo_map(
        request: List[PoPeoMapItem],
        db: Session = Depends(get_db),
        current_user: dict = Depends(get_current_user),
        org_id: Optional[int] = Header(None)
):
    try:
        user_id = current_user.get("user_id")
        has_batch_col = _has_column(db, "cudos_po_peo_map", "academic_batch_id")
        has_crclm_col = _has_column(db, "cudos_po_peo_map", "crclm_id")
        batch_col = "academic_batch_id" if has_batch_col else ("crclm_id" if has_crclm_col else None)

        for item in request:
            effective_batch_id = item.academic_batch_id if item.academic_batch_id is not None else item.crclm_id
            mapping_batch_id = _resolve_mapping_batch_id(db, effective_batch_id)
            today = date.today().isoformat()

            if item.pp_id:
                set_clauses = [
                    "peo_id = :peo_id", "po_id = :po_id",
                    "map_level = :map_level", "justification = :justification",
                    "modified_by = :modified_by", "modified_date = :modified_date",
                ]
                params = {
                    "peo_id": item.peo_id, "po_id": item.po_id,
                    "map_level": item.map_level, "justification": item.justification,
                    "modified_by": user_id, "modified_date": today,
                    "pp_id": item.pp_id,
                }
                if batch_col and mapping_batch_id is not None:
                    set_clauses.append(f"{batch_col} = :batch_id")
                    params["batch_id"] = mapping_batch_id
                db.execute(text(f"UPDATE cudos_po_peo_map SET {', '.join(set_clauses)} WHERE pp_id = :pp_id"), params)
            else:
                cols = ["peo_id", "po_id", "map_level", "justification",
                        "created_by", "created_date", "modified_by", "modified_date"]
                vals = [":peo_id", ":po_id", ":map_level", ":justification",
                        ":created_by", ":created_date", ":modified_by", ":modified_date"]
                params = {
                    "peo_id": item.peo_id, "po_id": item.po_id,
                    "map_level": item.map_level, "justification": item.justification,
                    "created_by": user_id, "created_date": today,
                    "modified_by": user_id, "modified_date": today,
                }
                if batch_col and mapping_batch_id is not None:
                    cols.append(batch_col)
                    vals.append(":batch_id")
                    params["batch_id"] = mapping_batch_id
                db.execute(text(f"INSERT INTO cudos_po_peo_map ({', '.join(cols)}) VALUES ({', '.join(vals)})"), params)

        db.commit()
        return returnSuccess("Saved successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.post("/delete_po_peo_map")
def delete_po_peo_map(
        request: PoPeoMapDelete,
        db: Session = Depends(get_db),
        current_user: dict = Depends(get_current_user),
        org_id: Optional[int] = Header(None)
):
    try:
        result = db.execute(
            text("DELETE FROM cudos_po_peo_map WHERE pp_id = :pp_id"),
            {"pp_id": request.pp_id}
        )
        if result.rowcount == 0:
            return returnException("Mapping not found")
        db.commit()
        return returnSuccess("Deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.get("/get_po_peo_map")
def get_po_peo_map(
        academic_batch_id: Optional[int] = None,
        crclm_id: Optional[int] = None,
        po_id: Optional[int] = None,
        peo_id: Optional[int] = None,
        db: Session = Depends(get_db),
        current_user: dict = Depends(get_current_user),
        org_id: Optional[int] = Header(None)
):
    try:
        effective_batch_id = academic_batch_id if academic_batch_id is not None else crclm_id
        mapping_batch_id = _resolve_mapping_batch_id(db, effective_batch_id)

        has_batch_col = _has_column(db, "cudos_po_peo_map", "academic_batch_id")
        has_crclm_col = _has_column(db, "cudos_po_peo_map", "crclm_id")
        batch_col = "academic_batch_id" if has_batch_col else ("crclm_id" if has_crclm_col else None)
        batch_select = batch_col if batch_col else "NULL"

        sql = f"""
            SELECT pp_id, peo_id, po_id,
                   {batch_select} AS academic_batch_id,
                   map_level, justification
            FROM cudos_po_peo_map
            WHERE 1 = 1
        """
        params: dict = {}
        if mapping_batch_id is not None and batch_col:
            sql += f" AND {batch_col} = :batch_id"
            params["batch_id"] = mapping_batch_id
        if po_id is not None:
            sql += " AND po_id = :po_id"
            params["po_id"] = po_id
        if peo_id is not None:
            sql += " AND peo_id = :peo_id"
            params["peo_id"] = peo_id
        sql += " ORDER BY pp_id"

        rows = db.execute(text(sql), params).mappings().all()
        result = [
            {
                "pp_id": row.get("pp_id"),
                "po_id": row.get("po_id"),
                "peo_id": row.get("peo_id"),
                "academic_batch_id": row.get("academic_batch_id"),
                "map_level": row.get("map_level"),
                "justification": row.get("justification"),
            }
            for row in rows
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))
