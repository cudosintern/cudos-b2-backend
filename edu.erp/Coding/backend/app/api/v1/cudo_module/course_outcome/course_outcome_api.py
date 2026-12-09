from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, List, Dict
from datetime import date

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException
from app.api.v1.cudo_module.course_outcome.course_outcome_schema import SaveCourseOutcomeSchema, ImportCourseDataSchema
from app.db.models import CudosClo, CurriculumDeliveryMethod, IEMSAcademicBatch, IEMSemester, IEMSCourses

router = APIRouter()

# --- API: Get course IDs that have at least one CO record for a given semester ---
@router.get("/courses-with-co")
def get_courses_with_co(
    semester_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Return a list of crs_id values that have at least one CudosClo record
    for the given semester context. Used by the import modal to filter
    the course dropdown to only courses that actually have CO data."""
    try:
        sem = db.query(IEMSemester).filter(IEMSemester.semester_id == semester_id).first()
        if not sem:
            return returnException("Semester not found")

        rows = (
            db.query(CudosClo.crs_id)
            .filter(
                CudosClo.academic_batch_id == sem.academic_batch_id,
                CudosClo.semester_id == semester_id,
            )
            .distinct()
            .all()
        )
        crs_ids = [r[0] for r in rows if r[0] is not None]
        return returnSuccess(crs_ids)
    except Exception as e:
        return returnException(str(e))

# --- Static CO Code list ---
CO_CODES = ["CO1", "CO2", "CO3", "CO4", "CO5", "CO6", "CO7", "CO8", "CO9", "CO10"]


# --- Dropdown API 1: Fetch Curriculum ---
@router.get("/curriculum")
def get_curriculum(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        curricula = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.status == 1).order_by(IEMSAcademicBatch.academic_batch_code).all()
        data = [{"id": c.academic_batch_id, "name": c.academic_batch_code} for c in curricula]
        print(f"DEBUG: get_curriculum found {len(data)} items")
        return returnSuccess(data)
    except Exception as e:
        print(f"DEBUG ERROR: get_curriculum failed: {str(e)}")
        return returnException(str(e))


# --- Dropdown API 2: Fetch Semesters ---
@router.get("/semesters")
def get_semesters(
    academic_batch_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        print(f"DEBUG: get_semesters called with batch_id={academic_batch_id}")
        semesters = db.query(IEMSemester).filter(
            IEMSemester.academic_batch_id == academic_batch_id,
            IEMSemester.status == 1
        ).order_by(IEMSemester.semester).all()
        data = [
            {
                "id": s.semester_id, 
                "name": s.semester_desc if s.semester_desc else f"Semester {s.semester}",
                "semester_number": s.semester
            } 
            for s in semesters
        ]
        print(f"DEBUG: get_semesters returning {len(data)} items")
        return returnSuccess(data)
    except Exception as e:
        print(f"DEBUG ERROR: get_semesters failed: {str(e)}")
        return returnException(str(e))


# --- Dropdown API 3: Fetch Courses ---
@router.get("/courses")
def get_courses(
    semester_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        print(f"DEBUG: get_courses called with semester_id={semester_id}")
        sem = db.query(IEMSemester).filter(IEMSemester.semester_id == semester_id).first()
        if not sem:
            print(f"DEBUG: sem not found for id {semester_id}")
            return returnException("Semester not found")
            
        courses = db.query(IEMSCourses).filter(
            IEMSCourses.academic_batch_id == sem.academic_batch_id,
            IEMSCourses.semester == sem.semester,
            IEMSCourses.status == 1
        ).order_by(IEMSCourses.crs_code).all()
        data = [{"id": c.crs_id, "name": f"{c.crs_code} - {c.crs_title}"} for c in courses]
        print(f"DEBUG: get_courses returning {len(data)} items for batch {sem.academic_batch_id} sem {sem.semester}")
        return returnSuccess(data)
    except Exception as e:
        print(f"DEBUG ERROR: get_courses failed: {str(e)}")
        return returnException(str(e))


# --- API 1: Fetch CO Codes ---
@router.get("/co-codes")
def get_co_codes(current_user: dict = Depends(get_current_user)):
    try:
        return returnSuccess(CO_CODES)
    except Exception as e:
        return returnException(str(e))


# --- API 2: Fetch Bloom Levels (global master data) ---
@router.get("/bloom-levels")
def get_bloom_levels(
    org_id: Optional[int] = Header(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        result = db.execute(
            text(
                "SELECT bloom_id, level "
                "FROM cudos_bloom_level "
                # "WHERE status = 1"
            )
        )
        rows = result.fetchall()
        data = [{"id": row[0], "bloom_level_name": row[1]} for row in rows]
        return returnSuccess(data)
    except Exception as e:
        return returnException(str(e))


# --- API 3: Fetch Delivery Methods (global master data for UI display) ---
@router.get("/delivery-methods")
def get_delivery_methods(
    org_id: Optional[int] = Header(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        result = db.execute(
            text(
                "SELECT delivery_mtd_id, delivery_mtd_name "
                "FROM cudos_delivery_method "
                "WHERE status = 1"
            )
        )
        rows = result.fetchall()
        data = [{"id": row[0], "delivery_method_name": row[1]} for row in rows]
        return returnSuccess(data)
    except Exception as e:
        return returnException(str(e))


# --- Helper: Ensure delivery methods exist in curriculum-specific table ---
def _ensure_curriculum_delivery_methods(
    db: Session, crs_id: int, delivery_names: List[str], user_id: Optional[int]
) -> Dict[str, int]:
    """Look up or create entries in cudos_map_crclm_deliverymethod by name.
    Returns a mapping of delivery_method_name -> crclm_dm_id."""
    cleaned = list({name.strip() for name in delivery_names if name and name.strip()})
    if not cleaned:
        return {}

    # Find existing entries by name + crs_id
    rows = (
        db.query(CurriculumDeliveryMethod)
        .filter(
            CurriculumDeliveryMethod.crs_id == crs_id,
            CurriculumDeliveryMethod.delivery_mtd_name.in_(cleaned),
        )
        .all()
    )
    by_name = {row.delivery_mtd_name: row for row in rows if row.delivery_mtd_name}

    # Create any missing entries
    for name in cleaned:
        if name in by_name:
            continue
        new_row = CurriculumDeliveryMethod(
            crs_id=crs_id,
            delivery_mtd_name=name,
            created_by=user_id,
            created_date=date.today(),
        )
        db.add(new_row)
        db.flush()
        by_name[name] = new_row

    return {name: row.crclm_dm_id for name, row in by_name.items()}


# --- API 4: Create Course Outcome ---
@router.post("/save-co")
def save_course_outcome(
    request: SaveCourseOutcomeSchema,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        # === CREATE MODE ONLY ===
        new_clo = CudosClo(
            clo_code=request.co_code,
            clo_statement=request.co_statement,
            academic_batch_id=request.academic_batch_id,
            semester_id=request.semester_id,
            crs_id=request.crs_id,
            created_by=current_user.get("id"),
            create_date=date.today(),
        )
        db.add(new_clo)
        db.flush()

        clo_id = new_clo.clo_id

        # Insert bloom levels
        for bloom_id in request.bloom_levels:
            db.execute(
                text(
                    "INSERT INTO cudos_map_clo_bloom_level (clo_id, bloom_id) "
                    "VALUES (:clo_id, :bloom_id)"
                ),
                {"clo_id": clo_id, "bloom_id": bloom_id}
            )

        # Insert delivery methods
        dm_id_map = _ensure_curriculum_delivery_methods(
            db, crs_id=request.crs_id,
            delivery_names=request.delivery_methods,
            user_id=current_user.get("id")
        )
        for dm_name in request.delivery_methods:
            crclm_dm_id = dm_id_map.get(dm_name.strip())
            if crclm_dm_id:
                db.execute(
                    text(
                        "INSERT INTO cudos_map_clo_delivery_method (clo_id, delivery_method_id) "
                        "VALUES (:clo_id, :delivery_method_id)"
                    ),
                    {"clo_id": clo_id, "delivery_method_id": crclm_dm_id}
                )

        db.commit()
        return returnSuccess({"message": "Course Outcome saved successfully", "clo_id": clo_id})

    except Exception as e:
        db.rollback()
        return returnException(str(e))


# --- API 5: Update Course Outcome ---
@router.post("/edit-co")
def edit_course_outcome(
    request: SaveCourseOutcomeSchema,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        if not request.clo_id:
            return returnException("Course outcome ID (clo_id) is required for update")

        # === UPDATE MODE ===
        existing = db.query(CudosClo).filter(CudosClo.clo_id == request.clo_id).first()
        if not existing:
            return returnException("Course outcome not found")

        # Update the main CLO record
        existing.clo_code = request.co_code
        existing.clo_statement = request.co_statement
        existing.academic_batch_id = request.academic_batch_id
        existing.semester_id = request.semester_id
        existing.crs_id = request.crs_id

        clo_id = request.clo_id

        # Delete old bloom level mappings and re-insert
        db.execute(
            text("DELETE FROM cudos_map_clo_bloom_level WHERE clo_id = :clo_id"),
            {"clo_id": clo_id}
        )
        for bloom_id in request.bloom_levels:
            db.execute(
                text(
                    "INSERT INTO cudos_map_clo_bloom_level (clo_id, bloom_id) "
                    "VALUES (:clo_id, :bloom_id)"
                ),
                {"clo_id": clo_id, "bloom_id": bloom_id}
            )

        # Delete old delivery method mappings and re-insert
        db.execute(
            text("DELETE FROM cudos_map_clo_delivery_method WHERE clo_id = :clo_id"),
            {"clo_id": clo_id}
        )
        dm_id_map = _ensure_curriculum_delivery_methods(
            db, crs_id=request.crs_id,
            delivery_names=request.delivery_methods,
            user_id=current_user.get("id")
        )
        for dm_name in request.delivery_methods:
            crclm_dm_id = dm_id_map.get(dm_name.strip())
            if crclm_dm_id:
                db.execute(
                    text(
                        "INSERT INTO cudos_map_clo_delivery_method (clo_id, delivery_method_id) "
                        "VALUES (:clo_id, :delivery_method_id)"
                    ),
                    {"clo_id": clo_id, "delivery_method_id": crclm_dm_id}
                )

        db.commit()
        return returnSuccess({"message": "Course Outcome updated successfully", "clo_id": clo_id})

    except Exception as e:
        db.rollback()
        return returnException(str(e))

    except Exception as e:
        db.rollback()
        return returnException(str(e))


# --- API 5: Fetch Course Outcome List ---
@router.get("/list")
def get_course_outcome_list(
    academic_batch_id: int,
    semester_id: int,
    crs_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        # Fetch CLO records filtered by context using ORM
        clos = (
            db.query(CudosClo)
            .filter(
                CudosClo.academic_batch_id == academic_batch_id,
                CudosClo.semester_id == semester_id,
                CudosClo.crs_id == crs_id,
            )
            .all()
        )

        result = []
        for clo in clos:
            # Fetch associated bloom levels
            bloom_result = db.execute(
                text(
                    "SELECT bl.bloom_id, bl.level "
                    "FROM cudos_map_clo_bloom_level mcbl "
                    "JOIN cudos_bloom_level bl ON bl.bloom_id = mcbl.bloom_id "
                    "WHERE mcbl.clo_id = :clo_id"
                ),
                {"clo_id": clo.clo_id}
            )
            bloom_levels = [
                {"id": row[0], "bloom_level_name": row[1]}
                for row in bloom_result.fetchall()
            ]

            # Fetch associated delivery methods (join to curriculum-specific table)
            delivery_result = db.execute(
                text(
                    "SELECT dm.crclm_dm_id, dm.delivery_mtd_name, master.delivery_mtd_id "
                    "FROM cudos_map_clo_delivery_method mcdm "
                    "JOIN cudos_map_crclm_deliverymethod dm ON dm.crclm_dm_id = mcdm.delivery_method_id "
                    "LEFT JOIN cudos_delivery_method master ON master.delivery_mtd_name = dm.delivery_mtd_name "
                    "WHERE mcdm.clo_id = :clo_id"
                ),
                {"clo_id": clo.clo_id}
            )
            delivery_methods = [
                {"id": row[2] if row[2] is not None else row[0], "delivery_method_name": row[1]}
                for row in delivery_result.fetchall()
            ]

            result.append({
                "id": clo.clo_id,
                "co_code": clo.clo_code,
                "co_statement": clo.clo_statement,
                "bloom_levels": bloom_levels,
                "status": clo.status,
                "delivery_methods": delivery_methods,
            })

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))

# --- API 6: Delete Course Outcome ---
@router.delete("/delete/{clo_id}")
def delete_course_outcome(
    clo_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        # Check if exists
        record = db.query(CudosClo).filter(CudosClo.clo_id == clo_id).first()
        if not record:
            return returnException("Course outcome not found")

        # Delete mappings
        db.execute(
            text("DELETE FROM cudos_map_clo_bloom_level WHERE clo_id = :clo_id"),
            {"clo_id": clo_id}
        )
        db.execute(
            text("DELETE FROM cudos_map_clo_delivery_method WHERE clo_id = :clo_id"),
            {"clo_id": clo_id}
        )

        # Delete clo
        db.delete(record)
        db.commit()

        return returnSuccess({"message": "Course outcome deleted successfully"})

    except Exception as e:
        db.rollback()
        return returnException(str(e))


# --- API 7: Import Course Data ---
@router.post("/import-course-data")
def import_course_data(
    request: ImportCourseDataSchema,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        user_id = current_user.get("id")

        if request.import_cos:
            # 1. Fetch CO records from source course
            source_clos = db.query(CudosClo).filter(CudosClo.crs_id == request.source_course_id).all()
            
            # Fetch existing CO codes for target course to prevent duplicates
            target_clos = db.query(CudosClo).filter(CudosClo.crs_id == request.target_course_id).all()
            target_co_codes = {clo.clo_code for clo in target_clos if clo.clo_code}

            for s_clo in source_clos:
                if s_clo.clo_code in target_co_codes:
                    continue  # skip duplicate
                
                # Insert CudosClo
                new_clo = CudosClo(
                    clo_code=s_clo.clo_code,
                    clo_statement=s_clo.clo_statement,
                    academic_batch_id=request.academic_batch_id if request.academic_batch_id else s_clo.academic_batch_id,
                    semester_id=request.semester_id if request.semester_id else s_clo.semester_id,
                    crs_id=request.target_course_id,
                    created_by=user_id,
                    create_date=date.today(),
                )
                db.add(new_clo)
                db.flush()

                # copy bloom levels
                source_bloom = db.execute(
                    text(
                        "SELECT mcbl.bloom_id "
                        "FROM cudos_map_clo_bloom_level mcbl "
                        "JOIN cudos_bloom_level bl ON bl.bloom_id = mcbl.bloom_id "
                        "WHERE mcbl.clo_id = :clo_id AND bl.status = 1"
                    ),
                    {"clo_id": s_clo.clo_id}
                ).fetchall()
                for (b_id,) in source_bloom:
                    if b_id:
                        db.execute(
                            text("INSERT INTO cudos_map_clo_bloom_level (clo_id, bloom_id) VALUES (:clo_id, :bloom_id)"),
                            {"clo_id": new_clo.clo_id, "bloom_id": b_id}
                        )
                
                # copy delivery methods
                source_dm = db.execute(
                    text(
                        "SELECT dm.delivery_mtd_name "
                        "FROM cudos_map_clo_delivery_method mcdm "
                        "JOIN cudos_map_crclm_deliverymethod dm ON dm.crclm_dm_id = mcdm.delivery_method_id "
                        "JOIN cudos_delivery_method master ON master.delivery_mtd_name = dm.delivery_mtd_name "
                        "WHERE mcdm.clo_id = :clo_id AND master.status = 1"
                    ),
                    {"clo_id": s_clo.clo_id}
                ).fetchall()
                
                dm_names = [row[0] for row in source_dm if row[0]]
                if dm_names:
                    dm_id_map = _ensure_curriculum_delivery_methods(
                        db=db, crs_id=request.target_course_id,
                        delivery_names=dm_names, user_id=user_id
                    )
                    for dm_name in dm_names:
                        crclm_dm_id = dm_id_map.get(dm_name.strip())
                        if crclm_dm_id:
                            db.execute(
                                text(
                                    "INSERT INTO cudos_map_clo_delivery_method (clo_id, delivery_method_id) "
                                    "VALUES (:clo_id, :delivery_method_id)"
                                ),
                                {"clo_id": new_clo.clo_id, "delivery_method_id": crclm_dm_id}
                            )

        db.commit()
        return returnSuccess({"status": "success", "message": "Course data imported successfully"})

    except Exception as e:
        db.rollback()
        return returnException(str(e))

