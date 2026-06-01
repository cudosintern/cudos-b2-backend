from fastapi import APIRouter, Depends, Header, Query, UploadFile, File, Form
from fastapi.responses import FileResponse
import os
import shutil
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from datetime import datetime
from typing import Optional, List
import datetime as dt

from app.core.database import get_db, Base
from app.utils.auth_helper import get_current_user
from app.db.models import *
from app.utils.http_return_helper import returnSuccess, returnException
from app.api.v1.cudo_module.manage_cia_qp_and_rubrics.manage_cia_schema import (
    QPCreateRequest,
    QPUpdateRequest,
    AOCreateUpdateRequest,
)
from app.api.v1.cudo_module.manage_cia_qp_and_rubrics.import_qp_schema import ImportQPRequest


router = APIRouter()


@router.get("/departments")
def departments_dropdown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    org_id: Optional[int] = Header(None)
):
    try:
        query = db.query(IEMSDepartment)
        if org_id is not None:
            query = query.filter(or_(IEMSDepartment.org_id == org_id, IEMSDepartment.org_id == None))
        query = query.filter(IEMSDepartment.status == 1)
        items = query.order_by(IEMSDepartment.dept_name).all()
        result = [{"id": item.dept_id, "name": item.dept_name} for item in items]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/programs")
def programs_dropdown(
    dept_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    org_id: Optional[int] = Header(None)
):
    try:
        query = db.query(IEMProgram)
        if org_id is not None:
             query = query.filter(or_(IEMProgram.org_id == org_id, IEMProgram.org_id == None))
        if dept_id:
            query = query.filter(IEMProgram.dept_id == dept_id)
        query = query.filter(IEMProgram.status == 1)
        items = query.order_by(IEMProgram.pgm_title).all()
        result = [{"id": item.pgm_id, "name": item.pgm_title} for item in items]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/curriculums")
def curriculums_dropdown(
    pgm_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    org_id: Optional[int] = Header(None)
):
    try:
        query = db.query(IEMSAcademicBatch)
        if org_id is not None:
            query = query.filter(or_(IEMSAcademicBatch.org_id == org_id, IEMSAcademicBatch.org_id == None))
        if pgm_id:
            query = query.filter(IEMSAcademicBatch.pgm_id == pgm_id)
        query = query.filter(IEMSAcademicBatch.status == 1)
        items = query.order_by(IEMSAcademicBatch.academic_batch_code).all()
        result = [{"id": item.academic_batch_id, "name": item.academic_batch_code} for item in items]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/terms")
def terms_dropdown(
    academic_batch_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    org_id: Optional[int] = Header(None)
):
    try:
        query = db.query(IEMSemester)
        if academic_batch_id:
            query = query.filter(IEMSemester.academic_batch_id == academic_batch_id)
        items = query.order_by(IEMSemester.semester).all()
        result = [
            {
                "id": item.semester_id,
                "name": item.semester_desc if item.semester_desc else f"Semester {item.semester}",
                "semester_number": item.semester
            }
            for item in items
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/course-dropdown")
def get_course_dropdown(
    semester_id: int = Query(..., description="Semester ID (PK) is required"),
    db: Session = Depends(get_db)
):
    try:
        sem = db.query(IEMSemester).filter(IEMSemester.semester_id == semester_id, IEMSemester.status == 1).first()
        if not sem:
            return returnException("Term not found")

        courses = (
            db.query(IEMSCourses)
            .filter(
                IEMSCourses.academic_batch_id == sem.academic_batch_id,
                IEMSCourses.semester == sem.semester,
                IEMSCourses.status == 1
            )
            .order_by(IEMSCourses.crs_code)
            .all()
        )

        result = [
            {
                "id": c.crs_id,
                "name": f"{c.crs_code} - {c.crs_title}"
            }
            for c in courses
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


# ─── 2. Fetch AO Dropdowns ────────────────────────────────────────────────────
@router.get("/ao-dropdowns")
def get_ao_dropdowns(
    crs_id: Optional[int] = Query(None),
    academic_batch_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        # AO Method (AOMethod)
        methods = db.query(AOMethod).all()
        method_data = [{"id": m.ao_method_id, "name": m.ao_method_name} for m in methods]

        # AO Type (MasterTypeDetails where master_type_id=14)
        ao_types = db.query(MasterTypeDetails).filter(MasterTypeDetails.master_type_id == 14).all()
        ao_type_data = [{"id": t.mt_details_id, "name": t.mt_details_name} for t in ao_types]

        # Course Outcomes (CudosClo)
        clos = db.query(CudosClo).filter(CudosClo.status == 1)
        if crs_id:
            clos = clos.filter(CudosClo.crs_id == crs_id)
        if academic_batch_id:
            clos = clos.filter(CudosClo.academic_batch_id == academic_batch_id)
        clo_data = [{"id": c.clo_id, "name": c.clo_code, "statement": c.clo_statement} for c in clos.all()]

        # Bloom Levels (BloomLevel)
        blooms = db.query(BloomLevel).all()
        bloom_data = [{"id": b.bloom_id, "name": f"L{b.bloom_id} - {b.level}"} for b in blooms]

        return returnSuccess({
            "ao_methods": method_data,
            "ao_types": ao_type_data,
            "course_outcomes": clo_data,
            "bloom_levels": bloom_data
        })
    except Exception as e:
        return returnException(str(e))


# ─── 3. Fetch Course Details (Manage CIA) ─────────────────────────────────────
@router.get("/course-details")
def get_course_details(
    course_id: int,
    semester_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == course_id).first()
        if not course:
            return returnException("Course not found")

        # Get instances of this course for the selected term
        mappings = (
            db.query(CudosMapCoursetoCourseInstructor, IEMSUsers, MasterTypeDetails.mt_details_name)
            .select_from(CudosMapCoursetoCourseInstructor)
            .outerjoin(IEMSUsers, CudosMapCoursetoCourseInstructor.course_instructor_id == IEMSUsers.id)
            .outerjoin(MasterTypeDetails, CudosMapCoursetoCourseInstructor.section_id == MasterTypeDetails.mt_details_id)
            .filter(
                CudosMapCoursetoCourseInstructor.crs_id == course_id,
                CudosMapCoursetoCourseInstructor.semester_id == semester_id
            )
            .all()
        )

        result = []
        for mapping, user, section_name in mappings:
            instructor_name = f"{user.first_name} {user.last_name}" if user else "Not Assigned"
            
            # Fetch assessment occasions for this specific course+term+section
            occasions = db.query(IEMSAssessmentOccasions).filter(
                IEMSAssessmentOccasions.crs_id == course_id,
                IEMSAssessmentOccasions.semester_id == course.semester,
                IEMSAssessmentOccasions.section_id == mapping.section_id,
                IEMSAssessmentOccasions.status == 1
            ).all()

            result.append({
                "crs_id": course.crs_id,
                "crs_code": course.crs_code,
                "crs_title": course.crs_title,
                "section_id": mapping.section_id,
                "section_name": section_name,
                "instructor_name": instructor_name,
                "academic_batch_id": course.academic_batch_id,
                "semester_number": course.semester,
                "assessment_occasions": [
                    {
                        "ao_id": ao.ao_id,
                        "ao_name": ao.ao_name,
                        "ao_method_id": ao.ao_method_id,
                        "qpd_id": ao.qpd_id
                    } for ao in occasions
                ]
            })

        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/list-cia-qp")
def get_cia_qp_list_grid(
    course_id: int = Query(..., description="Course ID is required"),
    semester_id: int = Query(..., description="Semester ID is required"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        # ── Step 1: Validate course ───────────────────────────────────────────
        course = db.query(IEMSCourses).filter(
            IEMSCourses.crs_id == course_id,
            IEMSCourses.status == 1
        ).first()
        if not course:
            return returnException("Course not found")

        # ── Step 2: Build section → instructor lookup ──────────────────────────
        # CudosMapCoursetoCourseInstructor.semester_id = semester PK (correct FK)
        instructor_mappings = (
            db.query(CudosMapCoursetoCourseInstructor, IEMSUsers, MasterTypeDetails)
            .select_from(CudosMapCoursetoCourseInstructor)
            .outerjoin(
                IEMSUsers,
                CudosMapCoursetoCourseInstructor.course_instructor_id == IEMSUsers.id
            )
            .outerjoin(
                MasterTypeDetails,
                CudosMapCoursetoCourseInstructor.section_id == MasterTypeDetails.mt_details_id
            )
            .filter(
                CudosMapCoursetoCourseInstructor.crs_id == course_id,
                CudosMapCoursetoCourseInstructor.semester_id == semester_id
            )
            .all()
        )

        # Build section_id → {section_name, course_owner}
        section_info: dict = {}
        default_info: dict = {}   # fallback when AO.section_id = 0 / null
        for mapping, user, section_mtd in instructor_mappings:
            parts = [p for p in [
                getattr(user, 'title', None),
                getattr(user, 'first_name', None),
                getattr(user, 'middle_name', None),
                getattr(user, 'last_name', None),
            ] if p] if user else []
            instructor_name = " ".join(parts) if parts else (
                getattr(user, 'username', None) if user else "N/A"
            )
            section_name = section_mtd.mt_details_name if section_mtd else (
                f"Section {mapping.section_id}" if mapping.section_id else "Default"
            )
            entry = {"section_name": section_name, "course_owner": instructor_name}
            if mapping.section_id and mapping.section_id not in section_info:
                section_info[mapping.section_id] = entry
            # Always store first mapping as fallback for section_id=0/null AOs
            if not default_info:
                default_info = entry

        # ── Step 3: Fetch assessment occasions by crs_id only ─────────────────
        # Note: IEMSAssessmentOccasions.semester_id stores the ordinal (1,2,3),
        # NOT the PK — so we don't filter by semester_id here.
        occasions = (
            db.query(IEMSAssessmentOccasions, AOMethod)
            .select_from(IEMSAssessmentOccasions)
            .outerjoin(AOMethod, IEMSAssessmentOccasions.ao_method_id == AOMethod.ao_method_id)
            .filter(
                IEMSAssessmentOccasions.crs_id == course_id,
                IEMSAssessmentOccasions.status == 1
            )
            .order_by(IEMSAssessmentOccasions.section_id, IEMSAssessmentOccasions.ao_sl_no)
            .all()
        )

        if not occasions:
            return returnSuccess([])

        # ── Step 4: Bulk marks check ──────────────────────────────────────────
        ao_ids = [ao.ao_id for ao, _ in occasions]
        marked_ao_ids = set(
            row[0] for row in
            db.query(CudosStudentAssessmentTotalmarks.ao_id)
            .filter(CudosStudentAssessmentTotalmarks.ao_id.in_(ao_ids))
            .distinct()
            .all()
        )

        # ── Step 5: Build grid rows ───────────────────────────────────────────
        grid_data = []
        for sl_no, (ao, method) in enumerate(occasions, start=1):
            method_name = method.ao_method_name if method else "Individual"
            has_marks = ao.ao_id in marked_ao_ids

            # Resolve section/instructor — fall back when section_id=0 or null
            if ao.section_id and ao.section_id in section_info:
                info = section_info[ao.section_id]
            else:
                info = default_info  # covers section_id=0 / None (single-section courses)

            section_name = info.get("section_name", "Default") if info else "Default"
            course_owner = info.get("course_owner", "N/A") if info else "N/A"

            is_rubric = "rubric" in method_name.lower()
            is_qp = not is_rubric and method_name not in ("Individual",)

            # Manage QP column
            if is_rubric:
                manage_cce_qp = "Edit Rubrics"
            elif is_qp:
                manage_cce_qp = "Add / Edit QP"
            else:
                manage_cce_qp = "Not Linked to QP"

            # View QP column
            if ao.qpd_id:
                view_qp = "View Rubrics" if is_rubric else "View CCE QP"
            else:
                view_qp = "QP not defined"

            # Import from other curriculum
            if is_rubric:
                import_from_other = "Import CCE Rubrics"
            elif is_qp:
                import_from_other = "Marks Uploaded" if has_marks else "Import CCE QP"
            else:
                import_from_other = "--"

            # Import standard template
            if is_qp and not is_rubric:
                import_std = "Marks Uploaded" if has_marks else "Import Standard QP Template"
            else:
                import_std = "--"

            grid_data.append({
                "si_no": sl_no,
                "ao_id": ao.ao_id,
                "qpd_id": ao.qpd_id,
                "section_name": section_name,
                "section_id": ao.section_id,
                "assessment_occasion_name": ao.ao_name,
                "assessment_type": method_name,
                "ao_method_id": ao.ao_method_id,
                "ao_type_id": ao.ao_type_id,
                "max_marks": ao.max_marks,
                "course_mode": getattr(course, 'crs_mode', None) or "Theory",
                "course_owner": course_owner,
                "ao_type_id": ao.ao_type_id,
                "max_marks": ao.max_marks,
                "course_mode": getattr(course, 'crs_mode', None) or "Theory",
                "course_owner": course_owner,
                "manage_cce_qp": manage_cce_qp,
                "import_cce_qp_from_other": import_from_other,
                "view_qp": view_qp,
                "import_cce_qp_std": import_std,
                "can_delete": not has_marks,
                "academic_batch_id": ao.academic_batch_id,
                "semester_id": semester_id,
                "crs_id": course_id,
                "crs_code": course.crs_code,
            })

        return returnSuccess(grid_data)

    except Exception as e:
        return returnException(str(e))





# --- 4. Save/Update Assessment Occasion --------------------------------------



@router.post("/ao")
def create_or_update_ao(
    payload: AOCreateUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        now = datetime.now()

        if payload.ao_id:
            ao = db.query(IEMSAssessmentOccasions).filter(IEMSAssessmentOccasions.ao_id == payload.ao_id).first()
            if not ao:
                return returnException("Assessment Occasion not found")

            ao.ao_name = payload.ao_name
            ao.ao_sl_no = payload.ao_sl_no
            ao.ao_method_id = payload.ao_method_id
            ao.ao_type_id = payload.ao_type_id
            ao.max_marks = payload.max_marks
            ao.min_marks = payload.min_marks or 0
            ao.weightage = payload.weightage or "0"
            ao.crs_code = payload.crs_code
            ao.crs_id = payload.crs_id
            ao.academic_batch_id = payload.academic_batch_id
            ao.semester_id = payload.semester_id
            ao.section_id = payload.section_id
            ao.cia_occasion = payload.cia_occasion or "CIA"
            ao.bestof = payload.bestof or False
            ao.direct_method = payload.direct_method or 1
            ao.status = payload.status or 1
            ao.modified_by = payload.created_by or 1
            ao.modify_date = now

            db.commit()
            return returnSuccess({"ao_id": ao.ao_id})

        else:
            new_ao = IEMSAssessmentOccasions(
                ao_name=payload.ao_name,
                ao_sl_no=payload.ao_sl_no,
                ao_method_id=payload.ao_method_id,
                ao_type_id=payload.ao_type_id,
                max_marks=payload.max_marks,
                min_marks=payload.min_marks or 0,
                weightage=payload.weightage or "0",
                crs_code=payload.crs_code,
                crs_id=payload.crs_id,
                academic_batch_id=payload.academic_batch_id,
                semester_id=payload.semester_id,
                section_id=payload.section_id,
                cia_occasion=payload.cia_occasion or "CIA",
                bestof=payload.bestof or False,
                direct_method=payload.direct_method or 1,
                status=payload.status or 1,
                created_by=payload.created_by or 1,
                modified_by=payload.created_by or 1,
                create_date=now,
                modify_date=now,
            )
            db.add(new_ao)
            db.commit()
            db.refresh(new_ao)
            return returnSuccess({"ao_id": new_ao.ao_id})

    except Exception as e:
        db.rollback()
        return returnException(str(e))


# --- 5. Save/Update QP Definition ---------------------------------------------
@router.post("/qp")
def create_qp(payload: QPCreateRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        today = datetime.now().date()

        # Validation 1: QP already exists
        existing_qp = db.query(QPDefinition).filter(
            QPDefinition.crs_id == payload.crs_id,
            QPDefinition.academic_batch_id == payload.academic_batch_id,
            QPDefinition.semester_id == payload.semester_id,
            QPDefinition.qpd_type == payload.qpd_type,
        ).first()
        if existing_qp:
            return returnException("A Question Paper already exists for this course and assessment type")

        # Validation 2: Bloom-CLO mapping check
        for unit in payload.units:
            for mq in unit.main_questions:
                for mapping in mq.mappings:
                    if mapping.entity_id == 3 and mapping.actual_mapped_id:
                        bloom_mapped = db.query(CudosMapCloBloomLevel).filter(
                            CudosMapCloBloomLevel.bloom_id == mapping.actual_mapped_id
                        ).first()
                        if not bloom_mapped:
                            return returnException("Bloom Level ID has no CLO mapping.")

        new_qp = QPDefinition(
            qpd_type=payload.qpd_type,
            cia_model_qp=payload.cia_model_qp or 0,
            academic_batch_id=payload.academic_batch_id,
            semester_id=payload.semester_id,
            crs_id=payload.crs_id,
            qpd_title=payload.qpd_title,
            qpd_timing=payload.qpd_timing,
            qpd_gt_marks=payload.qpd_gt_marks,
            qpd_max_marks=payload.qpd_max_marks,
            qpd_notes=payload.qpd_notes,
            qpd_num_units=payload.qpd_num_units,
            rubrics_flag=payload.rubrics_flag or False,
            ao_method_id=payload.ao_method_id,
            created_by=payload.created_by or 1,
            created_date=today,
            modified_by=payload.created_by or 1,
            modified_date=today,
        )
        db.add(new_qp)
        db.flush()
        qpd_id = new_qp.qpd_id

        for unit in payload.units:
            new_unit = QPUnitDefinition(
                qpd_id=qpd_id,
                qp_unit_code=unit.qp_unit_code,
                qp_total_unitquestion=unit.qp_total_unitquestion,
                qp_attempt_unitquestion=unit.qp_attempt_unitquestion,
                qp_utotal_marks=unit.qp_utotal_marks,
                FM=unit.FM or 0,
                created_by=payload.created_by or 1,
                created_date=today,
                modified_by=payload.created_by or 1,
                modified_date=today,
            )
            db.add(new_unit)
            db.flush()
            unitd_id = new_unit.qpd_unitd_id

            for mq in unit.main_questions:
                new_mq = QPMainQuestionDefinition(
                    qp_unitd_id=unitd_id,
                    qp_mq_flag=mq.qp_mq_flag,
                    qp_mq_code=mq.qp_mq_code,
                    qp_subq_code=mq.qp_subq_code,
                    qp_content=mq.qp_content,
                    qp_subq_marks=mq.qp_subq_marks,
                    created_by=payload.created_by or 1,
                    created_date=today,
                    modified_by=payload.created_by or 1,
                    modified_date=today,
                )
                db.add(new_mq)
                db.flush()
                mq_id = new_mq.qp_mq_id

                for mapping in mq.mappings:
                    new_map = QPMappingDefinition(
                        qp_mq_id=mq_id,
                        entity_id=mapping.entity_id,
                        actual_mapped_id=mapping.actual_mapped_id,
                        mapped_marks=mapping.mapped_marks,
                        mapped_percentage=mapping.mapped_percentage,
                        created_by=payload.created_by or 1,
                        created_date=today,
                        modified_by=payload.created_by or 1,
                        modified_date=today,
                    )
                    db.add(new_map)

        db.commit()
        return returnSuccess({"qpd_id": qpd_id})

    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.put("/qp/{qp_id}")
def update_qp(qp_id: int, payload: QPUpdateRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        today = datetime.now().date()
        qp = db.query(QPDefinition).filter(QPDefinition.qpd_id == qp_id).first()
        if not qp:
            return returnException("Question Paper not found")

        # Validation: Marks already uploaded
        marks_exist = db.query(CudosStudentAssessment).join(
            QPMainQuestionDefinition, CudosStudentAssessment.qp_mq_id == QPMainQuestionDefinition.qp_mq_id
        ).join(
            QPUnitDefinition, QPMainQuestionDefinition.qp_unitd_id == QPUnitDefinition.qpd_unitd_id
        ).filter(QPUnitDefinition.qpd_id == qp_id).first() is not None

        if marks_exist:
            return returnException("Cannot update QP. Marks have already been uploaded.")

        # Update Master Fields
        if payload.qpd_title is not None: qp.qpd_title = payload.qpd_title
        if payload.qpd_timing is not None: qp.qpd_timing = payload.qpd_timing
        if payload.qpd_gt_marks is not None: qp.qpd_gt_marks = payload.qpd_gt_marks
        if payload.qpd_max_marks is not None: qp.qpd_max_marks = payload.qpd_max_marks
        if payload.qpd_notes is not None: qp.qpd_notes = payload.qpd_notes
        if payload.qpd_num_units is not None: qp.qpd_num_units = payload.qpd_num_units
        qp.modified_by = payload.modified_by or 1
        qp.modified_date = today

        # Delete existing Units/Questions/Mappings and replace
        existing_units = db.query(QPUnitDefinition).filter(QPUnitDefinition.qpd_id == qp_id).all()
        for unit in existing_units:
            mqs = db.query(QPMainQuestionDefinition).filter(QPMainQuestionDefinition.qp_unitd_id == unit.qpd_unitd_id).all()
            for mq in mqs:
                db.query(QPMappingDefinition).filter(QPMappingDefinition.qp_mq_id == mq.qp_mq_id).delete()
            db.query(QPMainQuestionDefinition).filter(QPMainQuestionDefinition.qp_unitd_id == unit.qpd_unitd_id).delete()
            db.delete(unit)
        db.flush()

        # Re-insert new structure
        for unit in payload.units:
            new_unit = QPUnitDefinition(
                qpd_id=qp_id, qp_unit_code=unit.qp_unit_code,
                qp_total_unitquestion=unit.qp_total_unitquestion,
                qp_attempt_unitquestion=unit.qp_attempt_unitquestion,
                qp_utotal_marks=unit.qp_utotal_marks,
                FM=unit.FM or 0,
                created_by=payload.modified_by or 1, created_date=today,
                modified_by=payload.modified_by or 1, modified_date=today,
            )
            db.add(new_unit)
            db.flush()
            unitd_id = new_unit.qpd_unitd_id

            for mq in unit.main_questions:
                new_mq = QPMainQuestionDefinition(
                    qp_unitd_id=unitd_id, qp_mq_flag=mq.qp_mq_flag,
                    qp_mq_code=mq.qp_mq_code, qp_subq_code=mq.qp_subq_code,
                    qp_content=mq.qp_content, qp_subq_marks=mq.qp_subq_marks,
                    created_by=payload.modified_by or 1, created_date=today,
                    modified_by=payload.modified_by or 1, modified_date=today,
                )
                db.add(new_mq)
                db.flush()
                mq_id = new_mq.qp_mq_id

                for mapping in mq.mappings:
                    new_map = QPMappingDefinition(
                        qp_mq_id=mq_id, entity_id=mapping.entity_id,
                        actual_mapped_id=mapping.actual_mapped_id,
                        mapped_marks=mapping.mapped_marks,
                        mapped_percentage=mapping.mapped_percentage,
                        created_by=payload.modified_by or 1, created_date=today,
                        modified_by=payload.modified_by or 1, modified_date=today,
                    )
                    db.add(new_map)

        db.commit()
        return returnSuccess({"qpd_id": qp_id})

    except Exception as e:
        db.rollback()
        return returnException(str(e))


# --- 6. Import QP API ---------------------------------------------------------
@router.post("/import-qp")
async def import_qp(payload: ImportQPRequest, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        today = datetime.now().date()

        # Validation: Check if QP already exists for this context
        existing_qp = db.query(QPDefinition).filter(
            QPDefinition.crs_id == payload.crs_id,
            QPDefinition.academic_batch_id == payload.academic_batch_id,
            QPDefinition.semester_id == payload.semester_id,
            QPDefinition.qpd_type == payload.qpd_type,
        ).first()
        if existing_qp:
            return returnException(f"A Question Paper already exists for this course and assessment type")

        # Insert into QPDefinition
        new_qp = QPDefinition(
            qpd_type=payload.qpd_type,
            cia_model_qp=payload.cia_model_qp or 0,
            academic_batch_id=payload.academic_batch_id,
            semester_id=payload.semester_id,
            crs_id=payload.crs_id,
            qpd_title=payload.qpd_title,
            qpd_timing=payload.qpd_timing[:8] if payload.qpd_timing else None,
            qpd_gt_marks=payload.qpd_gt_marks,
            qpd_max_marks=payload.qpd_max_marks,
            qpd_notes=payload.qpd_notes,
            qpd_num_units=payload.qpd_num_units,
            rubrics_flag=payload.rubrics_flag or False,
            ao_method_id=payload.ao_method_id,
            created_by=payload.created_by or 1,
            created_date=today,
            modified_by=payload.created_by or 1,
            modified_date=today,
        )
        db.add(new_qp)
        db.flush()
        qpd_id = new_qp.qpd_id

        # Insert Units, Questions, and Mappings
        for unit in payload.units:
            new_unit = QPUnitDefinition(
                qpd_id=qpd_id,
                qp_unit_code=unit.unit_no,
                qp_total_unitquestion=unit.qp_total_unitquestion,
                qp_attempt_unitquestion=unit.qp_attempt_unitquestion,
                qp_utotal_marks=unit.qp_utotal_marks,
                FM=unit.FM or 0,
                created_by=payload.created_by or 1,
                created_date=today,
                modified_by=payload.created_by or 1,
                modified_date=today,
            )
            db.add(new_unit)
            db.flush()
            unitd_id = new_unit.qpd_unitd_id

            for mq in unit.questions:
                new_mq = QPMainQuestionDefinition(
                    qp_unitd_id=unitd_id,
                    qp_mq_flag=mq.qp_mq_flag,
                    qp_mq_code=mq.question_no,
                    qp_subq_code=mq.qp_subq_code,
                    qp_content=mq.question_text,
                    qp_subq_marks=mq.marks,
                    created_by=payload.created_by or 1,
                    created_date=today,
                    modified_by=payload.created_by or 1,
                    modified_date=today,
                )
                db.add(new_mq)
                db.flush()
                mq_id = new_mq.qp_mq_id

                for mapping in mq.mappings:
                    new_map = QPMappingDefinition(
                        qp_mq_id=mq_id,
                        entity_id=mapping.entity_id,
                        actual_mapped_id=mapping.actual_mapped_id,
                        mapped_marks=mapping.mapped_marks,
                        mapped_percentage=mapping.mapped_percentage,
                        created_by=payload.created_by or 1,
                        created_date=today,
                        modified_by=payload.created_by or 1,
                        modified_date=today,
                    )
                    db.add(new_map)

        # Update target Assessment Occasion
        ao = db.query(IEMSAssessmentOccasions).filter(IEMSAssessmentOccasions.ao_id == payload.ao_id).first()
        if ao:
            ao.qpd_id = qpd_id
            ao.modify_date = datetime.now()

        db.commit()
        return returnSuccess({"qpd_id": qpd_id})

    except Exception as e:
        db.rollback()
        return returnException(str(e))


# --- 7. View QP API ----------------------------------------------------------
@router.get("/view-qp/{qpd_id}")
def get_view_qp(qpd_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        qp = db.query(QPDefinition).filter(QPDefinition.qpd_id == qpd_id).first()
        if not qp:
            return returnException("Question Paper not found")

        units = db.query(QPUnitDefinition).filter(QPUnitDefinition.qpd_id == qpd_id).all()
        unit_data = []
        for u in units:
            mqs = db.query(QPMainQuestionDefinition).filter(QPMainQuestionDefinition.qp_unitd_id == u.qpd_unitd_id).all()
            mq_list = []
            for mq in mqs:
                maps = db.query(QPMappingDefinition).filter(QPMappingDefinition.qp_mq_id == mq.qp_mq_id).all()
                mq_list.append({
                    "qp_mq_id": mq.qp_mq_id,
                    "qp_mq_code": mq.qp_mq_code,
                    "qp_content": mq.qp_content,
                    "qp_subq_marks": mq.qp_subq_marks,
                    "mappings": [{"entity_id": m.entity_id, "actual_mapped_id": m.actual_mapped_id, "mapped_marks": m.mapped_marks} for m in maps]
                })
            unit_data.append({
                "qp_unitd_id": u.qpd_unitd_id,
                "qp_unit_code": u.qp_unit_code,
                "main_questions": mq_list
            })

        return returnSuccess({
            "qpd_id": qp.qpd_id,
            "qpd_title": qp.qpd_title,
            "units": unit_data
        })
    except Exception as e:
        return returnException(str(e))


# --- 8. Delete QP API --------------------------------------------------------
@router.delete("/qp/{qpd_id}")
def delete_qp_api(qpd_id: int, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    try:
        # Validation: Marks already uploaded
        marks_exist = db.query(CudosStudentAssessment).join(
            QPMainQuestionDefinition, CudosStudentAssessment.qp_mq_id == QPMainQuestionDefinition.qp_mq_id
        ).join(
            QPUnitDefinition, QPMainQuestionDefinition.qp_unitd_id == QPUnitDefinition.qpd_unitd_id
        ).filter(QPUnitDefinition.qpd_id == qpd_id).first() is not None

        if marks_exist:
            return returnException("Cannot delete QP. Marks have already been uploaded.")

        # Update related AOs to remove qpd_id link
        db.query(IEMSAssessmentOccasions).filter(IEMSAssessmentOccasions.qpd_id == qpd_id).update({"qpd_id": None})

        # Delete QP data
        db.query(QPDefinition).filter(QPDefinition.qpd_id == qpd_id).delete()
        db.commit()
        return returnSuccess("Question Paper deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


# --- 9. File Management APIs --------------------------------------------------
UPLOAD_DIR = os.path.join("uploads", "qp")
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@router.post("/upload-qp-file")
async def upload_qp_file(
    file: UploadFile = File(...),
    academic_batch_id: Optional[int] = Form(None),
    semester_id: Optional[int] = Form(None),
    crs_id: Optional[int] = Form(None),
    qpd_type: Optional[int] = Form(None),
    section_id: Optional[int] = Form(None),
    ao_id: Optional[int] = Form(None),
    qpd_id: Optional[int] = Form(None),
    upload_by: Optional[int] = Form(None),
    db: Session = Depends(get_db)
):
    file_path = ""
    try:
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        unique_filename = f"{timestamp}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        new_upload = QPUpload(
            academic_batch_id=academic_batch_id,
            semester_id=semester_id,
            crs_id=crs_id,
            qpd_type=qpd_type,
            section_id=section_id,
            ao_id=ao_id,
            qpd_id=qpd_id,
            file_name=unique_filename,
            upload_by=upload_by or 1,
            uplaod_date=dt.date.today()
        )
        db.add(new_upload)
        db.commit()
        return returnSuccess({"doc_id": new_upload.doc_id, "file_name": unique_filename})
    except Exception as e:
        db.rollback()
        if file_path and os.path.exists(file_path): os.remove(file_path)
        return returnException(str(e))

@router.get("/view-qp-file/{doc_id}")
async def view_qp_file(doc_id: int, db: Session = Depends(get_db)):
    try:
        record = db.query(QPUpload).filter(QPUpload.doc_id == doc_id).first()
        if not record: return returnException("File record not found")
        file_path = os.path.join(UPLOAD_DIR, record.file_name)
        if not os.path.exists(file_path): return returnException("Physical file not found")
        return FileResponse(path=file_path, filename=record.file_name)
    except Exception as e: return returnException(str(e))

@router.delete("/delete-qp-file/{doc_id}")
async def delete_qp_file(doc_id: int, db: Session = Depends(get_db)):
    try:
        record = db.query(QPUpload).filter(QPUpload.doc_id == doc_id).first()
        if not record: return returnException("File record not found")
        file_path = os.path.join(UPLOAD_DIR, record.file_name)
        db.delete(record)
        db.commit()
        if os.path.exists(file_path): os.remove(file_path)
        return returnSuccess("File deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))

