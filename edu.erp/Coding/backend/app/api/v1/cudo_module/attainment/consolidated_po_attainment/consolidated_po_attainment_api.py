from fastapi import APIRouter, Depends, Header, Query, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, text
from typing import Optional, List, Dict, Any

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.db.models import *
from app.utils.http_return_helper import returnSuccess, returnException
from app.api.v1.cudo_module.attainment.consolidated_po_attainment.schema import (
    BootstrapResponseSchema,
    FirstYearDependencyResponse,
    TermResponseItem,
    DirectAttainmentResponseSchema,
    DrillDownResponseSchema,
    PerformanceLevelItemSchema,
    ExportRequestSchema
)
from app.api.v1.cudo_module.attainment.consolidated_po_attainment.export_service import ConsolidatedPOExportService

router = APIRouter()

def _check_use_tier_ii(db: Session) -> bool:
    """
    Checks if we should run TIER-II calculations by looking at cudos_tier_ii_po_direct_attainment.
    If no records exist, falls back to TIER-I.
    """
    try:
        count = db.execute(text("SELECT COUNT(*) FROM cudos_tier_ii_po_direct_attainment")).scalar()
        return count > 0
    except Exception:
        return False

@router.get("/bootstrap", response_model=Dict[str, Any])
def get_bootstrap_data(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        # 1. Read PO attainment type configuration
        config_row = db.query(CudosOrgConfig).filter(CudosOrgConfig.config == 'PO_ATTAINMENT_TYPE').first()
        po_type = config_row.value if config_row else "BOTH"

        # 2. Query all active programs
        programs = db.query(IEMProgram).filter(IEMProgram.status == 1).order_by(IEMProgram.pgm_title).all()
        programs_list = [
            {"pgm_id": p.pgm_id, "pgm_title": p.pgm_title}
            for p in programs
        ]

        # 3. Query all active curriculums (batches)
        curriculums = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.status == 1).order_by(IEMSAcademicBatch.academic_batch_code).all()

        # 4. Group curriculums by programs
        grouped_dict = {}
        for p in programs:
            grouped_dict[p.pgm_id] = {
                "pgm_id": p.pgm_id,
                "pgm_title": p.pgm_title,
                "curriculums": []
            }

        for c in curriculums:
            if c.pgm_id in grouped_dict:
                grouped_dict[c.pgm_id]["curriculums"].append({
                    "academic_batch_id": c.academic_batch_id,
                    "academic_batch_code": c.academic_batch_code
                })

        # Remove empty programs
        grouped_list = [v for v in grouped_dict.values() if len(v["curriculums"]) > 0]

        result = {
            "programs": programs_list,
            "curriculumsGrouped": grouped_list,
            "poAttainmentType": po_type,
            "labels": {
                "avg_secured_marks": "Avg SO/PO Attainment %",
                "threshold_method": "SO/PO Attainment %",
                "weighted_average": "Average - Map Level Weighted Attainment %",
                "relative_weighted": "Average - Map Level Weighted * Mapped Value %"
            }
        }
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/first-year-dependency", response_model=Dict[str, Any])
def get_first_year_dependency(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    crclm_id: int = Query(..., description="Branch Curriculum ID is required")
):
    try:
        curriculum = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == crclm_id).first()
        if not curriculum:
            return returnException("Curriculum not found")

        start_year = curriculum.start_year

        # Ensure first_year_flag is mapped on IEMSAcademicBatch dynamically
        if not hasattr(IEMSAcademicBatch, "first_year_flag"):
            from sqlalchemy import Column, Integer
            IEMSAcademicBatch.first_year_flag = Column("first_year_flag", Integer, nullable=True)

        # Lookup matching first-year undergraduate curriculums (pgmtype_id = 233)
        fy_curriculums = (
            db.query(IEMSAcademicBatch)
            .join(IEMProgram, IEMSAcademicBatch.pgm_id == IEMProgram.pgm_id)
            .filter(
                IEMSAcademicBatch.start_year == start_year,
                IEMSAcademicBatch.first_year_flag == 1,
                IEMProgram.pgmtype_id == 233,
                IEMSAcademicBatch.status == 1
            )
            .all()
        )

        has_fy = len(fy_curriculums) > 0
        result = {
            "hasFirstYearCurriculum": has_fy,
            "firstYearCurriculums": [
                {
                    "academic_batch_id": fy.academic_batch_id,
                    "academic_batch_code": fy.academic_batch_code
                }
                for fy in fy_curriculums
            ]
        }
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/terms", response_model=Dict[str, Any])
def get_terms(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    crclm_id: int = Query(...),
    first_year_crclm: Optional[int] = Query(0)
):
    try:
        user_id = current_user.get("user_id")
        
        # Check if the user is a restricted Course Owner
        is_restricted = False
        allowed_semesters = []
        if user_id:
            owner_rows = db.query(CudosCourseCloOwner).filter(
                CudosCourseCloOwner.academic_batch_id == crclm_id,
                CudosCourseCloOwner.clo_owner_id == user_id
            ).all()
            if owner_rows:
                is_restricted = True
                allowed_semesters = [r.semester_id for r in owner_rows]

        if first_year_crclm and first_year_crclm > 0:
            # First-year consolidated loading based on TIER version
            use_tier_ii = _check_use_tier_ii(db)
            table_name = "cudos_tier_ii_po_direct_attainment" if use_tier_ii else "cudos_tier1_po_direct_attainment"

            sql = f"""
                SELECT DISTINCT s.semester_id AS crclm_term_id, s.term_name
                FROM iems_semester s
                LEFT JOIN {table_name} t ON s.semester_id = t.crclm_term_id AND t.crclm_id IN (:branch_id, :fy_id)
                WHERE s.academic_batch_id = :branch_id AND s.status = 1
                ORDER BY s.term_name
            """
            result_set = db.execute(text(sql), {"branch_id": crclm_id, "fy_id": first_year_crclm}).fetchall()
            terms_list = []
            for row in result_set:
                if is_restricted and row.crclm_term_id not in allowed_semesters:
                    continue
                terms_list.append({"crclm_term_id": row.crclm_term_id, "term_name": row.term_name})
        else:
            # Normal term loading
            query = db.query(IEMSemester).filter(IEMSemester.academic_batch_id == crclm_id, IEMSemester.status == 1)
            if is_restricted:
                query = query.filter(IEMSemester.semester_id.in_(allowed_semesters))
                
            semesters = query.order_by(IEMSemester.term_name).all()
            terms_list = [
                {"crclm_term_id": s.semester_id, "term_name": s.term_name}
                for s in semesters
            ]

        return returnSuccess(terms_list)
    except Exception as e:
        return returnException(str(e))


@router.get("/direct", response_model=Dict[str, Any])
def get_direct_attainment(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    crclm_id: int = Query(...),
    first_year_crclm: Optional[int] = Query(0),
    term_ids: List[str] = Query(...),
    core_crs_id: Optional[int] = Query(0)
):
    try:
        # Parse term_ids which could be passed as List[str] (e.g., ["55,56"] or ["55", "56"])
        resolved_term_ids = []
        for tid in term_ids:
            if "," in str(tid):
                resolved_term_ids.extend([int(x.strip()) for x in str(tid).split(",") if x.strip().isdigit()])
            else:
                if str(tid).strip().isdigit():
                    resolved_term_ids.append(int(str(tid).strip()))

        if not resolved_term_ids:
            return returnException("Term is not selected")
        # Determine organization tier type
        use_tier_ii = _check_use_tier_ii(db)
        procedure_name = "cudos_getTierIIPOAttainmentLevelConsolidated" if use_tier_ii else "cudos_getTier1POAttainmentLevelConsolidated"

        # Format parameters
        term_ids_str = ",".join(map(str, resolved_term_ids))
        core_flag = 1 if core_crs_id == 1 else 0

        # Execute Stored Procedure
        sql = f"CALL {procedure_name}(:branch_id, :term_ids, :core_flag, :fy_id)"
        result_set = db.execute(
            text(sql),
            {
                "branch_id": crclm_id,
                "term_ids": term_ids_str,
                "core_flag": core_flag,
                "fy_id": first_year_crclm or 0
            }
        ).fetchall()

        # Read config value to filter methods
        config_id = 8 if (first_year_crclm and first_year_crclm > 0) else 6
        config_row = db.query(CudosOrgConfig).filter(CudosOrgConfig.org_config_id == config_id).first()
        config_value = config_row.value if config_row else "ALL"

        methods = [
            {"id": "avg_secured_marks", "label": "Avg SO/PO Attainment %", "enabled": False},
            {"id": "threshold_method", "label": "SO/PO Attainment %", "enabled": False},
            {"id": "weighted_average", "label": "Average - Map Level Weighted Attainment %", "enabled": False},
            {"id": "relative_weighted", "label": "Average - Map Level Weighted * Mapped Value %", "enabled": False}
        ]

        if config_value == "ALL":
            for m in methods:
                m["enabled"] = True
        else:
            enabled_ids = [val.strip() for val in config_value.split(",")]
            # Map index number to methods
            mapping = {"1": "avg_secured_marks", "2": "threshold_method", "3": "weighted_average", "4": "relative_weighted"}
            for k, v in mapping.items():
                if k in enabled_ids:
                    for m in methods:
                        if m["id"] == v:
                            m["enabled"] = True

        # Fetch performance levels to map numerical levels
        perf_levels = db.query(CudosPerformanceLevelPO).filter(CudosPerformanceLevelPO.academic_batch_id == crclm_id).all()

        def get_performance_alias(po_id: int, val: Optional[float]) -> str:
            if val is None:
                return "View Level"
            po_levels = [pl for pl in perf_levels if pl.po_id == po_id]
            for pl in po_levels:
                if pl.start_range is not None and pl.end_range is not None:
                    if pl.start_range <= val <= pl.end_range:
                        return pl.performance_level_name_alias or pl.performance_level_name or "View Level"
            return "View Level"

        rows = []
        chart_series = []
        for row in result_set:
            # Map columns safely depending on Tier returned fields
            row_dict = dict(row._mapping)
            po_id = row_dict.get("po_id")

            # Resolve attainment levels and map to descriptor aliases
            threshold_lvl = row_dict.get("threshold_po_attainment_level")
            wtd_lvl = row_dict.get("hml_wtd_avg_attainment_level")
            mul_lvl = row_dict.get("hml_wtd_avg_mul_attainment_level")

            row_processed = {
                "po_id": po_id,
                "po_reference": row_dict.get("po_reference"),
                "po_statement": row_dict.get("po_statement"),
                "po_minthreshhold": row_dict.get("po_minthreshhold"),
                
                # Calculations
                "average_po_direct_attainment": row_dict.get("average_po_direct_attainment"),
                "average_po_attainment_level": row_dict.get("average_po_attainment_level"),
                
                "threshold_po_direct_attainment": row_dict.get("threshold_po_direct_attainment"),
                "threshold_po_attainment_level": threshold_lvl,
                "threshold_po_performance_level": get_performance_alias(po_id, threshold_lvl),
                
                "hml_weighted_average_da": row_dict.get("hml_weighted_average_da"),
                "hml_wtd_avg_attainment_level": wtd_lvl,
                "hml_wtd_avg_performance_level": get_performance_alias(po_id, wtd_lvl),
                
                "hml_weighted_multiply_maplevel_da": row_dict.get("hml_weighted_multiply_maplevel_da"),
                "hml_wtd_avg_mul_attainment_level": mul_lvl,
                "hml_wtd_avg_mul_performance_level": get_performance_alias(po_id, mul_lvl)
            }
            rows.append(row_processed)

        # Build chart series payloads
        result = {
            "orgConfigValue": config_value,
            "enabledMethods": [m for m in methods if m["enabled"]],
            "rows": rows,
            "chartSeries": chart_series,
            "notes": []
        }
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/direct/drilldown", response_model=Dict[str, Any])
def get_direct_drilldown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    crclm_id: int = Query(...),
    first_year_crclm: Optional[int] = Query(0),
    term_ids: List[str] = Query(...),
    core_crs_id: Optional[int] = Query(0),
    po_id: int = Query(...),
    method: str = Query(...)
):
    try:
        # Parse term_ids which could be passed as List[str] (e.g., ["55,56"] or ["55", "56"])
        resolved_term_ids = []
        for tid in term_ids:
            if "," in str(tid):
                resolved_term_ids.extend([int(x.strip()) for x in str(tid).split(",") if x.strip().isdigit()])
            else:
                if str(tid).strip().isdigit():
                    resolved_term_ids.append(int(str(tid).strip()))

        if not resolved_term_ids:
            return returnException("Term is not selected")
        use_tier_ii = _check_use_tier_ii(db)
        procedure_name = "cudos_getConsolidatedTieriiDrillDownForPO" if use_tier_ii else "cudos_getConsolidatedTier1DrillDownForPO"

        term_ids_str = ",".join(map(str, resolved_term_ids))
        core_flag = 1 if core_crs_id == 1 else 0

        sql = f"CALL {procedure_name}(:crclm_id, :fy_id, :term_ids, :core_flag, :po_id)"
        result_set = db.execute(
            text(sql),
            {
                "crclm_id": crclm_id,
                "fy_id": first_year_crclm or 0,
                "term_ids": term_ids_str,
                "core_flag": core_flag,
                "po_id": po_id
            }
        ).fetchall()

        # Resolve selected PO details
        po_details = db.query(PO).filter(PO.po_id == po_id).first()
        po_info = {
            "po_reference": po_details.po_reference if po_details else "",
            "po_statement": po_details.po_statement if po_details else ""
        }

        method_mappings = {
            "attainment_level": "direct_attainment",
            "average_po_attainment_level": "average_po_direct_attainment",
            "threshold_po_attainment_level": "threshold_po_direct_attainment",
            "hml_wtd_avg_attainment_level": "hml_weighted_average_da",
            "hml_wtd_avg_mul_attainment_level": "hml_weighted_multiply_maplevel_da"
        }

        rows = []
        for row in result_set:
            row_dict = dict(row._mapping)
            for lvl_key, da_key in method_mappings.items():
                if lvl_key in row_dict:
                    lvl_val = row_dict[lvl_key]
                    
                    # Determine if level is zero
                    is_zero = False
                    if lvl_val is None:
                        is_zero = True
                    else:
                        try:
                            f_val = float(lvl_val)
                            if f_val == 0:
                                is_zero = True
                        except (ValueError, TypeError):
                            str_val = str(lvl_val).strip()
                            if str_val in ["0", "0.0", "0.00", "0.000"]:
                                is_zero = True
                    
                    # Update row_dict values dynamically
                    if is_zero:
                        row_dict[lvl_key] = "0.00"
                        if da_key in row_dict:
                            row_dict[da_key] = "-"
                    else:
                        try:
                            row_dict[lvl_key] = f"{float(lvl_val):.2f}"
                        except (ValueError, TypeError):
                            row_dict[lvl_key] = str(lvl_val)
                            
                        if da_key in row_dict:
                            da_val = row_dict[da_key]
                            if da_val is not None:
                                try:
                                    row_dict[da_key] = f"{float(da_val):.2f}"
                                except (ValueError, TypeError):
                                    row_dict[da_key] = str(da_val)
            rows.append(row_dict)

        result = {
            "po": po_info,
            "rows": rows,
            "chartSeries": []
        }
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/performance-levels", response_model=Dict[str, Any])
def get_performance_levels(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    po_id: int = Query(...)
):
    try:
        levels = (
            db.query(CudosPerformanceLevelPO)
            .filter(CudosPerformanceLevelPO.po_id == po_id)
            .order_by(CudosPerformanceLevelPO.performance_level_value)
            .all()
        )

        result_list = [
            {
                "performance_level_name_alias": item.performance_level_name_alias or item.performance_level_name,
                "performance_level_value": item.performance_level_value,
                "start_range": item.start_range,
                "conditional_opr": item.conditional_opr,
                "end_range": item.end_range,
                "description": item.description
            }
            for item in levels
        ]
        return returnSuccess(result_list)
    except Exception as e:
        return returnException(str(e))


@router.post("/export")
def export_report(
    payload: ExportRequestSchema,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        service = ConsolidatedPOExportService(db)
        filters = {
            "crclm_id": payload.crclm_id,
            "first_year_crclm": payload.first_year_crclm,
            "term_ids": payload.term_ids,
            "core_crs_id": payload.core_crs_id
        }
        return service.generate_export(
            export_type=payload.export_type or "pdf",
            filters=filters,
            chart_image_base64=payload.chart_image,
            active_tab=payload.active_tab
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
