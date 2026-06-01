from fastapi import APIRouter, Depends, Header, Query, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, text
from datetime import datetime, date
from typing import Optional, List
import io
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.db.models import *
from app.utils.http_return_helper import returnSuccess, returnException
from app.api.v1.cudo_module.attainment.cce_data_import.schema import AssessmentOccasionSchema, SchoolDropdownSchema, ProgramDropdownSchema, CurriculumDropdownSchema, TermDropdownSchema, CourseGridSchema, CCEOccasionRequest, CCEOccasionGridResponse, ImportMarksRequest


router = APIRouter()


@router.get("/schools")
def school_dropdown(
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

        result = [
            {"dept_id": item.dept_id, "dept_name": item.dept_name}
            for item in items
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))

@router.get("/programs")
def get_programs_for_dropdown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    dept_id: int = Query(..., description="Department ID is required")
):
    try:
        programs = (
            db.query(IEMProgram)
            .filter(IEMProgram.dept_id == dept_id, IEMProgram.status == 1)
            .order_by(IEMProgram.pgm_title)
            .all()
        )

        programs_list = [
            {
                "pgm_id": p.pgm_id,
                "pgm_title": p.pgm_title
            }
            for p in programs
        ]

        return returnSuccess(programs_list)

    except Exception as e:
        return returnException(str(e))



@router.get("/curriculum")
def get_curriculum_for_dropdown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    pgm_id: int = Query(..., description="Program ID is required")
):
    try:
        batches = (
            db.query(IEMSAcademicBatch)
            .filter(IEMSAcademicBatch.pgm_id == pgm_id, IEMSAcademicBatch.status == 1)
            .order_by(IEMSAcademicBatch.academic_batch_id.desc())
            .all()
        )

        result = [
            {
                "academic_batch_id": b.academic_batch_id,
                "academic_batch_code": b.academic_batch_code
            }
            for b in batches
        ]

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))


@router.get("/terms")
def get_terms_for_dropdown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    academic_batch_id: int = Query(..., description="Academic Batch (Curriculum) ID is required")
):
    try:
        terms = (
            db.query(IEMSemester)
            .filter(IEMSemester.academic_batch_id == academic_batch_id, IEMSemester.status == 1)
            .order_by(IEMSemester.semester)
            .all()
        )

        result = [
            {
                "semester_id": t.semester_id,
                "term_name": t.term_name
            }
            for t in terms
        ]

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))


def _compute_upload_status(crs_id: int, db: Session) -> str:
    """
    Computes the assessment upload status for a course by checking how many
    of its Active Assessment Occasions have at least one student marks record.
    Returns: 'Completed' | 'In-Progress' | 'Pending'
    """
    aos = db.query(IEMSAssessmentOccasions).filter(
        IEMSAssessmentOccasions.crs_id == crs_id,
        IEMSAssessmentOccasions.status == 1
    ).all()
    if not aos:
        return "Pending"
    ao_ids = [ao.ao_id for ao in aos]
    uploaded_ao_ids = db.query(
        CudosStudentAssessmentTotalmarks.ao_id
    ).filter(
        CudosStudentAssessmentTotalmarks.ao_id.in_(ao_ids)
    ).distinct().all()
    uploaded_count = len(uploaded_ao_ids)
    if uploaded_count == 0:
        return "Pending"
    elif uploaded_count < len(ao_ids):
        return "In-Progress"
    else:
        return "Completed"


@router.get("/courses")
def get_courses_by_term(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    semester_id: int = Query(..., description="Semester (Term) ID from IEMSemester is required")
):
    try:
        # Step 1: Verify the term exists
        sem = db.query(IEMSemester).filter(
            IEMSemester.semester_id == semester_id,
            IEMSemester.status == 1
        ).first()

        if not sem:
            return returnException("Term not found")

        # Step 2: Drive from mapping table using semester_id (FK/ID),
        # NOT IEMSCourses.semester (a number column that can be stale/wrong).
        courses = (
            db.query(
                IEMSCourses,
                IEMSCourseType,
                IEMSUsers,
                MasterTypeDetails.mt_details_name,
                MasterTypeDetails.mt_details_id.label("section_id")
            )
            .join(
                CudosMapCoursetoCourseInstructor,
                CudosMapCoursetoCourseInstructor.crs_id == IEMSCourses.crs_id
            )
            .outerjoin(
                IEMSCourseType,
                IEMSCourses.course_type_id == IEMSCourseType.course_type_id
            )
            .outerjoin(
                IEMSUsers,
                CudosMapCoursetoCourseInstructor.course_instructor_id == IEMSUsers.id
            )
            .outerjoin(
                MasterTypeDetails,
                CudosMapCoursetoCourseInstructor.section_id == MasterTypeDetails.mt_details_id
            )
            .filter(
                CudosMapCoursetoCourseInstructor.semester_id == semester_id,
                IEMSCourses.status == 1
            )
            .order_by(IEMSCourses.crs_order)
            .all()
        )

        result = []
        for index, (course, course_type, instructor, section_name, section_id_val) in enumerate(courses, start=1):

            # Format instructor name
            instructor_name = None
            if instructor:
                parts = [p for p in [getattr(instructor, attr, None) for attr in ['title', 'first_name', 'middle_name', 'last_name']] if p]
                instructor_name = " ".join(parts) if parts else getattr(instructor, 'username', getattr(instructor, 'user_full_name', "Unknown"))

            result.append({
                "crs_id": course.crs_id,
                "sl_no": index,
                "section_id": section_id_val,
                "section": section_name,
                "code": course.crs_code,
                "course_title": course.crs_title,
                "course_type": course_type.course_type_desc if course_type else "Core",
                "credits": course.total_credits or 0.0,
                "total_marks": course.total_marks or 0.0,
                "instructor": instructor_name,
                "mode": course.crs_mode or "Theory",
                "view_cce_details": "CCE Occasions",
                "manage_cce_marks": "Add/Modify CCE Marks",
                "upload_status": _compute_upload_status(course.crs_id, db),
                "consolidated_report": "View Report",
                "finalize_status": "View & Finalise CCE marks"
            })

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))


@router.get("/view-cce-occasions")
def view_cce_occasions(
    crs_id: int = Query(..., description="Course ID (crs_id) is required"),
    section_id: Optional[int] = Query(None, description="Section ID filter (optional)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Returns header context + CCE occasions list for a course.
    Powers the 'Manage CCE Occasions Marks' modal (Pic 3).

    Response:
    {
      "school", "program", "curriculum", "term", "course", "section",
      "no_of_occasions",
      "occasions": [
        { "sl_no", "ao_id", "ao_description", "ao_method",
          "assessment_type", "max_marks", "qpd_id", "import_cce_marks" }
      ]
    }
    """
    try:
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == crs_id).first()
        if not course:
            return returnException("Course not found")

        # ── Occasions query
        ao_q = (
            db.query(
                IEMSAssessmentOccasions,
                AOMethod.ao_method_name,
                MasterTypeDetails.mt_details_name.label("assessment_type"),
                QPDefinition.qpd_id.label("has_qp")
            )
            .outerjoin(AOMethod, IEMSAssessmentOccasions.ao_method_id == AOMethod.ao_method_id)
            .outerjoin(
                MasterTypeDetails,
                (IEMSAssessmentOccasions.ao_type_id == MasterTypeDetails.mt_details_id) &
                (MasterTypeDetails.master_type_id == 1)
            )
            .outerjoin(QPDefinition, IEMSAssessmentOccasions.qpd_id == QPDefinition.qpd_id)
            .filter(
                IEMSAssessmentOccasions.crs_id == crs_id,
                IEMSAssessmentOccasions.status == 1
            )
        )
        if section_id:
            ao_q = ao_q.filter(
                or_(
                    IEMSAssessmentOccasions.section_id == section_id,
                    IEMSAssessmentOccasions.section_id == None,
                    IEMSAssessmentOccasions.section_id == 0
                )
            )
        results = ao_q.order_by(IEMSAssessmentOccasions.ao_sl_no).all()

        # ── Resolve header from the first AO that has batch info
        school_name = "N/A"
        program_name = "N/A"
        curriculum_code = "N/A"
        term_name = "N/A"
        resolved_section = "All"

        ref_ao = next(
            (ao for ao, *_ in results if ao.academic_batch_id and ao.academic_batch_id != 0),
            results[0][0] if results else None
        )

        if ref_ao:
            batch = db.query(IEMSAcademicBatch).filter(
                IEMSAcademicBatch.academic_batch_id == ref_ao.academic_batch_id
            ).first() if ref_ao.academic_batch_id else None

            curriculum_code = batch.academic_batch_code if batch else "N/A"

            if batch and getattr(batch, 'pgm_id', None):
                program = db.query(IEMProgram).filter(IEMProgram.pgm_id == batch.pgm_id).first()
                if program:
                    program_name = program.pgm_title
                    if program.dept_id:
                        dept = db.query(IEMSDepartment).filter(
                            IEMSDepartment.dept_id == program.dept_id
                        ).first()
                        school_name = dept.dept_name if dept else "N/A"

            if ref_ao.semester_id and ref_ao.semester_id != 0:
                sem = db.query(IEMSemester).filter(
                    IEMSemester.semester_id == ref_ao.semester_id
                ).first()
                term_name = sem.term_name if sem else "N/A"

            eff_section = section_id or (
                ref_ao.section_id if ref_ao.section_id and ref_ao.section_id != 0 else None
            )
            if eff_section:
                sec_name = db.query(MasterTypeDetails.mt_details_name).filter(
                    MasterTypeDetails.mt_details_id == eff_section
                ).scalar()
                resolved_section = sec_name or "All"

        # ── Build occasions list
        result_list = []
        for index, (ao, method_name, type_name, qp_id) in enumerate(results, start=1):
            if ao.ao_type_id == 3:  # Rubrics
                has_rubrics = db.query(CudosAoRubricsCriteria).filter(
                    CudosAoRubricsCriteria.ao_id == ao.ao_id
                ).first()
                links = "Download | Import | View" if has_rubrics else "Rubrics not defined."
            elif qp_id:
                links = "Download | Import | View"
            else:
                links = "QP is not defined."

            result_list.append({
                "sl_no":               index,
                "ao_id":               ao.ao_id,
                "qpd_id":              ao.qpd_id,
                "section_id":          ao.section_id,
                "occasion_description": ao.ao_name,
                "occasion_method":     method_name or "Internal Assessment",
                "assessment_type":     type_name or "Individual",
                "cce_max_marks":       ao.max_marks,
                "import_cce_marks":    links
            })

        return returnSuccess({
            "school":          school_name,
            "program":         program_name,
            "curriculum":      curriculum_code,
            "term":            term_name,
            "course":          f"{course.crs_title} ({course.crs_code})",
            "section":         resolved_section,
            "no_of_occasions": len(result_list),
            "occasions":       result_list
        })

    except Exception as e:
        return returnException(str(e))


@router.get("/view-qp")
def view_qp(
    ao_id: int = Query(..., description="Assessment Occasion ID is required"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        # 1. Get AO and QP metadata
        ao_data = (
            db.query(IEMSAssessmentOccasions, QPDefinition, IEMSCourses)
            .join(QPDefinition, IEMSAssessmentOccasions.qpd_id == QPDefinition.qpd_id)
            .outerjoin(IEMSCourses, IEMSAssessmentOccasions.crs_id == IEMSCourses.crs_id)
            .filter(IEMSAssessmentOccasions.ao_id == ao_id)
            .first()
        )

        if not ao_data:
            return returnException("Question paper not found for this assessment")

        ao, qp, course = ao_data

        # 2. Get Sections (Units) and Questions
        units = (
            db.query(QPUnitDefinition)
            .filter(QPUnitDefinition.qpd_id == qp.qpd_id)
            .order_by(QPUnitDefinition.qpd_unitd_id)
            .all()
        )
        
        unitd_ids = [u.qpd_unitd_id for u in units] if units else [-1]

        questions = (
            db.query(QPMainQuestionDefinition)
            .filter(QPMainQuestionDefinition.qp_unitd_id.in_(unitd_ids))
            .order_by(QPMainQuestionDefinition.qp_mq_id, QPMainQuestionDefinition.qp_subq_code)
            .all()
        )
        
        q_ids = [q.qp_mq_id for q in questions] if questions else [-1]

        # Fetch all mappings for these questions
        mappings = (
            db.query(QPMappingDefinition)
            .filter(QPMappingDefinition.qp_mq_id.in_(q_ids))
            .all()
        )

        # 3. Process Sections and Questions
        sections_list = []
        global_q_no = 1
        for u in units:
            unit_questions = [q for q in questions if q.qp_unitd_id == u.qpd_unitd_id]
            questions_list = []
            
            for q in unit_questions:
                # Find CO and Level for this question
                # entity_id 11 = CO/CLO  |  entity_id 23 = Bloom Level
                # (matches how manage_cia_occasion/api.py stores mappings)
                q_mappings = [m for m in mappings if m.qp_mq_id == q.qp_mq_id]
                co_names = []
                level_names = []

                for m in q_mappings:
                    if m.entity_id == 11:  # CO / CLO
                        co_obj = db.query(CudosClo).filter(CudosClo.clo_id == m.actual_mapped_id).first()
                        if co_obj:
                            co_names.append(co_obj.clo_code or f"CO{co_obj.clo_id}")
                    elif m.entity_id == 23:  # Bloom Level
                        bloom_obj = db.query(BloomLevel).filter(BloomLevel.bloom_id == m.actual_mapped_id).first()
                        if bloom_obj:
                            level_names.append(bloom_obj.level)

                # Build question label: prefer mq_code+subq_code; fallback to content
                q_label = ((q.qp_mq_code or "") + (q.qp_subq_code or "")).strip()
                if not q_label:
                    q_label = q.qp_content or f"Q{global_q_no}"

                questions_list.append({
                    "q_no": str(global_q_no),
                    "question": q_label,
                    "co": ", ".join(co_names),
                    "level": ", ".join(level_names),
                    "pi_code": "",
                    "marks": float(q.qp_subq_marks or 0.0)
                })
                global_q_no += 1

            sections_list.append({
                "section_name": u.qp_unit_code or f"Section {u.qpd_unitd_id}",
                "section_marks": float(u.qp_utotal_marks or 0.0),
                "questions": questions_list
            })

        # 4. Calculate Distributions
        co_dist = {}
        level_dist = {}
        total_co_marks = 0.0
        total_level_marks = 0.0

        for m in mappings:
            if m.entity_id == 11:  # CO / CLO
                co_obj = db.query(CudosClo).filter(CudosClo.clo_id == m.actual_mapped_id).first()
                name = (co_obj.clo_code if co_obj else None) or f"CO{m.actual_mapped_id}"
                co_dist[name] = co_dist.get(name, 0.0) + float(m.mapped_marks or 0.0)
                total_co_marks += float(m.mapped_marks or 0.0)
            elif m.entity_id == 23:  # Bloom Level
                bloom_obj = db.query(BloomLevel).filter(BloomLevel.bloom_id == m.actual_mapped_id).first()
                name = (bloom_obj.level if bloom_obj else None) or f"L{m.actual_mapped_id}"
                level_dist[name] = level_dist.get(name, 0.0) + float(m.mapped_marks or 0.0)
                total_level_marks += float(m.mapped_marks or 0.0)

        co_distribution = [
            {
                "name": name, 
                "marks": float(marks), 
                "percentage": float((marks / total_co_marks * 100)) if total_co_marks > 0 else 0.0
            }
            for name, marks in co_dist.items()
        ]
        
        level_distribution = [
            {
                "name": name, 
                "marks": float(marks), 
                "percentage": float((marks / total_level_marks * 100)) if total_level_marks > 0 else 0.0
            }
            for name, marks in level_dist.items()
        ]

        # 5. Resolve curriculum, program, and term from AO record
        curriculum_code = "N/A"
        program_name = "N/A"
        term_name = "N/A"

        if ao.academic_batch_id:
            batch = db.query(IEMSAcademicBatch).filter(
                IEMSAcademicBatch.academic_batch_id == ao.academic_batch_id
            ).first()
            if batch:
                curriculum_code = batch.academic_batch_code or "N/A"
                if batch.pgm_id:
                    program = db.query(IEMProgram).filter(IEMProgram.pgm_id == batch.pgm_id).first()
                    if program:
                        program_name = program.pgm_title or "N/A"

            # NOTE: ao.semester_id stores the semester NUMBER (1,2,3…), not IEMSemester.semester_id
            # Match using academic_batch_id + IEMSemester.semester (the number column)
            if ao.semester_id and ao.semester_id != 0:
                sem = db.query(IEMSemester).filter(
                    IEMSemester.academic_batch_id == ao.academic_batch_id,
                    IEMSemester.semester == ao.semester_id
                ).first()
                if sem:
                    term_name = sem.term_name or "N/A"

        result = {
            "crs_title": course.crs_title if course else "N/A",
            "crs_code": course.crs_code if course else "N/A",
            "max_marks": float(ao.max_marks or 0.0),
            "duration": qp.qpd_timing or "N/A",
            "qp_title": qp.qpd_title or "N/A",
            "curriculum": curriculum_code,
            "program": program_name,
            "term": term_name,
            "sections": sections_list,
            "co_distribution": sorted(co_distribution, key=lambda x: x['name']),
            "level_distribution": sorted(level_distribution, key=lambda x: x['name'])
        }

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))


@router.get("/view-rubrics")
def view_rubrics(
    ao_id: int = Query(..., description="Assessment Occasion ID is required"),
    section_id: Optional[int] = Query(None, description="Section ID fallback if AO has no section"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        # 1. Fetch AO context details
        ao_data = (
            db.query(IEMSAssessmentOccasions, IEMSCourses, IEMSAcademicBatch, MasterTypeDetails.mt_details_name.label("section_name"))
            .outerjoin(IEMSCourses, IEMSAssessmentOccasions.crs_id == IEMSCourses.crs_id)
            .outerjoin(IEMSAcademicBatch, IEMSAssessmentOccasions.academic_batch_id == IEMSAcademicBatch.academic_batch_id)
            .outerjoin(MasterTypeDetails, IEMSAssessmentOccasions.section_id == MasterTypeDetails.mt_details_id)
            .filter(IEMSAssessmentOccasions.ao_id == ao_id)
            .first()
        )

        if not ao_data:
            return returnException("Assessment context not found")

        ao, course, batch, section_name = ao_data

        # If AO has no section set, use the section_id passed from the frontend
        if not section_name and section_id:
            section_name = db.query(MasterTypeDetails.mt_details_name).filter(
                MasterTypeDetails.mt_details_id == section_id
            ).scalar()

        # Resolve term: ao.semester_id stores the semester NUMBER, not IEMSemester.semester_id PK
        semester = None
        if ao.academic_batch_id and ao.semester_id and ao.semester_id != 0:
            semester = db.query(IEMSemester).filter(
                IEMSemester.academic_batch_id == ao.academic_batch_id,
                IEMSemester.semester == ao.semester_id
            ).first()

        # Resolve program name
        program_name = "N/A"
        if batch and batch.pgm_id:
            program = db.query(IEMProgram).filter(IEMProgram.pgm_id == batch.pgm_id).first()
            if program:
                program_name = program.pgm_title or "N/A"

        # 2. Resolve the correct ao_method_id from cudos_ao_method table.
        #    Rubrics are saved by the MTE module keyed to cudos_ao_method via
        #    (academic_batch_id, crs_id).  The ao.ao_method_id column on the AO
        #    row is NOT reliably populated, so we must query cudos_ao_method
        #    directly — exactly the same way mte_api.py::find_ao_method() does.
        resolved_ao_method_id = None
        if ao.academic_batch_id and ao.crs_id:
            try:
                resolved_ao_method_id = db.execute(
                    text(
                        "SELECT ao_method_id FROM cudos_ao_method "
                        "WHERE academic_batch_id = :ab AND crs_id = :crs "
                        "ORDER BY ao_method_id DESC LIMIT 1"
                    ),
                    {"ab": ao.academic_batch_id, "crs": ao.crs_id},
                ).scalar()
            except Exception:
                pass

        # Fallback: try the ao_method_id on the AO row itself (may be None)
        if not resolved_ao_method_id:
            resolved_ao_method_id = ao.ao_method_id

        # 3. Fetch Criteria linked through the resolved AO Method
        criteria = (
            db.query(CudosAoRubricsCriteria)
            .filter(CudosAoRubricsCriteria.ao_method_id == resolved_ao_method_id)
            .all()
        ) if resolved_ao_method_id else []

        # 4. Fetch Scales for all criteria of this method (linked via ao_method_id)
        scales = (
            db.query(CudosAoRubricsRange)
            .filter(CudosAoRubricsRange.ao_method_id == resolved_ao_method_id)
            .all()
        ) if resolved_ao_method_id else []

        # 4a. Fetch Descriptions for all criteria of this method
        descriptions = []
        if resolved_ao_method_id:
            try:
                descriptions = db.execute(
                    text(
                        "SELECT rubrics_range_id, rubrics_criteria_id, criteria_description "
                        "FROM cudos_ao_rubrics_criteria_desc "
                        "WHERE rubrics_criteria_id IN (SELECT rubrics_criteria_id FROM cudos_ao_rubrics_criteria WHERE ao_method_id = :ao)"
                    ),
                    {"ao": resolved_ao_method_id}
                ).mappings().all()
            except Exception:
                pass

        # 5. Fetch CO codes mapped to this AO via QPMappingDefinition (entity_id 11)
        #    Same join pattern used in manage_cia_occasion/api.py grid-data endpoint
        co_codes_for_ao = []
        if ao.qpd_id:
            co_rows = (
                db.query(CudosClo.clo_code)
                .join(QPMappingDefinition, CudosClo.clo_id == QPMappingDefinition.actual_mapped_id)
                .join(QPMainQuestionDefinition, QPMappingDefinition.qp_mq_id == QPMainQuestionDefinition.qp_mq_id)
                .join(QPUnitDefinition, QPMainQuestionDefinition.qp_unitd_id == QPUnitDefinition.qpd_unitd_id)
                .filter(
                    QPUnitDefinition.qpd_id == ao.qpd_id,
                    QPMappingDefinition.entity_id == 11
                )
                .distinct()
                .all()
            )
            co_codes_for_ao = [r[0] for r in co_rows if r[0]]

        co_code_str = ", ".join(co_codes_for_ao) if co_codes_for_ao else "N/A"

        # 6. Process criteria and scales
        criteria_list = []
        for index, cr in enumerate(criteria, start=1):

            # Find scales linked to this criteria or shared via method
            q_scales = [s for s in scales if s.rubrics_criteria_id == cr.rubrics_criteria_id]
            if not q_scales:
                # Fallback to general scales for the method if no criteria-specific ones exist
                q_scales = [s for s in scales if s.rubrics_criteria_id is None]

            criteria_list.append({
                "sl_no": index,
                "criteria": cr.criteria,
                "co_code": co_code_str,
                "scales": [
                    {
                        "name": s.criteria_range_name or "N/A",
                        "range": s.criteria_range,
                        "description": next(
                            (d["criteria_description"] for d in descriptions 
                             if d["rubrics_range_id"] == s.rubrics_range_id and d["rubrics_criteria_id"] == cr.rubrics_criteria_id), 
                            None
                        )
                    }
                    for s in q_scales
                ]
            })

        result = {
            "curriculum": batch.academic_batch_code if batch else "N/A",
            "program": program_name,
            "term": semester.term_name if semester else "N/A",
            "course": f"{course.crs_title} ({course.crs_code})" if course else "N/A",
            "section": section_name or "N/A",
            "ao": ao.ao_name,
            "criteria_list": criteria_list
        }

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))


@router.get("/manage-cce-marks")
def manage_cce_marks(
    course_id: int = Query(...),
    program_id: int = Query(...),
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    section_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    try:
        # 1. Fetch Header Information
        school_name = db.query(IEMSDepartment.dept_name).join(IEMProgram, IEMProgram.dept_id == IEMSDepartment.dept_id).filter(IEMProgram.pgm_id == program_id).scalar() or "N/A"
        program_name = db.query(IEMProgram.pgm_title).filter(IEMProgram.pgm_id == program_id).scalar() or "N/A"
        curriculum_code = db.query(IEMSAcademicBatch.academic_batch_code).filter(IEMSAcademicBatch.academic_batch_id == curriculum_id).scalar() or "N/A"
        term_name = db.query(IEMSemester.term_name).filter(IEMSemester.semester_id == term_id).scalar() or "N/A"
        
        course_obj = db.query(IEMSCourses).filter(IEMSCourses.crs_id == course_id).first()
        course_display = f"{course_obj.crs_title} ({course_obj.crs_code})" if course_obj else "N/A"
        
        section_name = None
        if section_id:
            section_name = db.query(MasterTypeDetails.mt_details_name).filter(MasterTypeDetails.mt_details_id == section_id).scalar()

        sem = db.query(IEMSemester).filter(IEMSemester.semester_id == term_id).first()
        semester_no = sem.semester if sem else term_id

        # 2. Query Occasions Grid Data
        query = (
            db.query(
                IEMSAssessmentOccasions,
                AOMethod.ao_method_name,
                MasterTypeDetails.mt_details_name.label("assessment_type"),
                QPDefinition.qpd_id.label("has_qp")
            )
            .outerjoin(AOMethod, IEMSAssessmentOccasions.ao_method_id == AOMethod.ao_method_id)
            .outerjoin(
                MasterTypeDetails,
                (IEMSAssessmentOccasions.ao_type_id == MasterTypeDetails.mt_details_id) &
                (MasterTypeDetails.master_type_id == 1)
            )
            .outerjoin(QPDefinition, IEMSAssessmentOccasions.qpd_id == QPDefinition.qpd_id)
            .filter(
                IEMSAssessmentOccasions.crs_id == course_id,
                IEMSAssessmentOccasions.academic_batch_id == curriculum_id,
                IEMSAssessmentOccasions.semester_id == semester_no,
                IEMSAssessmentOccasions.status == 1
            )
        )
        
        # Optionally filter by section_id if provided (handling 0/None as "all sections")
        if section_id:
            query = query.filter(
                or_(
                    IEMSAssessmentOccasions.section_id == section_id,
                    IEMSAssessmentOccasions.section_id == 0,
                    IEMSAssessmentOccasions.section_id == None
                )
            )

        results = query.order_by(IEMSAssessmentOccasions.ao_sl_no).all()

        data = []
        for index, (ao, method_name, type_name, qp_id) in enumerate(results, start=1):
            
            # logic for View QP status / Links mapped to 'Import CCE Marks' column
            view_qp_status = ""
            if ao.ao_type_id == 3: # Rubrics
                has_rubrics = db.query(CudosAoRubricsCriteria).filter(CudosAoRubricsCriteria.ao_id == ao.ao_id).first()
                if has_rubrics:
                    view_qp_status = "Download | Import | View | <Icon>"
                else:
                    view_qp_status = "Rubrics not defined ."
            elif qp_id:
                view_qp_status = "Download | Import | View | <Icon>"
            else:
                view_qp_status = "QP is not defined ."

            data.append({
                "sl_no":               index,
                "ao_id":               ao.ao_id,
                "qpd_id":              ao.qpd_id,
                "section_id":          ao.section_id,
                "occasion_description": ao.ao_name,
                "occasion_method":     method_name or "Internal Assessment",
                "assessment_type":     type_name or "Individual",
                "cce_max_marks":       float(ao.max_marks),
                "import_cce_marks":    view_qp_status
            })

        return returnSuccess({
            "school": school_name,
            "program": program_name,
            "curriculum": curriculum_code,
            "term": term_name,
            "course": course_display,
            "section": section_name or "N/A",
            "no_of_occasions": len(data),
            "occasions": data
        })

    except Exception as e:
        return returnException(str(e))


# ─────────────────────────────────────────────────────────────────────────────
# HELPER: fetch QP questions for an AO
# ─────────────────────────────────────────────────────────────────────────────
def _get_qp_questions(ao_id: int, db: Session):
    """
    Returns (ao, qp, questions) where questions is a list of
    QPMainQuestionDefinition rows ordered by section then question.
    Returns (None, None, []) if no QP is defined.
    """
    ao = db.query(IEMSAssessmentOccasions).filter(
        IEMSAssessmentOccasions.ao_id == ao_id
    ).first()
    if not ao or not ao.qpd_id:
        return ao, None, []

    qp = db.query(QPDefinition).filter(QPDefinition.qpd_id == ao.qpd_id).first()
    if not qp:
        return ao, None, []

    units = (
        db.query(QPUnitDefinition)
        .filter(QPUnitDefinition.qpd_id == qp.qpd_id)
        .order_by(QPUnitDefinition.qpd_unitd_id)
        .all()
    )
    unit_ids = [u.qpd_unitd_id for u in units] if units else [-1]
    questions = (
        db.query(QPMainQuestionDefinition)
        .filter(QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids))
        .order_by(QPMainQuestionDefinition.qp_unitd_id, QPMainQuestionDefinition.qp_mq_id)
        .all()
    )
    return ao, qp, questions


def _get_students_for_ao(ao_id: int, db: Session):
    """
    Returns a list of CudosSuStudentStakeholderDetails for the course/section
    linked to this assessment occasion.
    """
    ao = db.query(IEMSAssessmentOccasions).filter(
        IEMSAssessmentOccasions.ao_id == ao_id
    ).first()
    if not ao:
        return []

    query = db.query(CudosSuStudentStakeholderDetails).filter(
        CudosSuStudentStakeholderDetails.academic_batch_id == ao.academic_batch_id,
        CudosSuStudentStakeholderDetails.status_active == 1
    )
    if ao.section_id:
        query = query.filter(
            CudosSuStudentStakeholderDetails.section_id == ao.section_id
        )
    return query.order_by(
        CudosSuStudentStakeholderDetails.roll_number,
        CudosSuStudentStakeholderDetails.first_name
    ).all()


# ─────────────────────────────────────────────────────────────────────────────
# 1. GET /download-marks-template  → Download Excel template for marks entry
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/download-marks-template")
def download_marks_template(
    ao_id: int = Query(..., description="Assessment Occasion ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Generates and streams an Excel (.xlsx) template with:
     - Fixed columns: Roll No, Student Name, USN
     - One column per sub-question (e.g. 1a, 1b, 2a …)
     - A Total Marks column
     - Rows pre-filled with enrolled student data
    """
    try:
        ao, qp, questions = _get_qp_questions(ao_id, db)
        if ao is None:
            return returnException("Assessment occasion not found")

        # ── Metadata
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == ao.crs_id).first()
        course_title = f"{course.crs_title} ({course.crs_code})" if course else "N/A"
        ao_name = ao.ao_name or f"AO-{ao_id}"

        # ── Build question column headers
        q_headers = []
        for q in questions:
            label = f"{q.qp_mq_code or ''}{q.qp_subq_code or ''}".strip()
            max_m = float(q.qp_subq_marks or 0)
            q_headers.append({"label": label, "max": max_m, "qp_mq_id": q.qp_mq_id})

        # ── Fetch enrolled students
        students = _get_students_for_ao(ao_id, db)

        # ── Build workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Marks Template"

        # Styles
        header_fill = PatternFill("solid", fgColor="1E3A5F")
        sub_fill = PatternFill("solid", fgColor="2E6DA4")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        meta_font = Font(bold=True, size=11)
        center = Alignment(horizontal="center", vertical="center")
        thin = Side(border_style="thin", color="999999")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)

        total_cols = 3 + len(q_headers) + 1

        # ── Row 1: Course info
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=total_cols)
        ws["A1"] = f"Course: {course_title}  |  AO: {ao_name}  |  Max Marks: {ao.max_marks}"
        ws["A1"].font = meta_font
        ws["A1"].alignment = center

        # ── Row 2: Column headers
        fixed_cols = ["Roll No", "Student Name", "USN"]
        all_headers = (
            fixed_cols
            + [f"{h['label']}\n(Max: {h['max']})" for h in q_headers]
            + ["Total Marks"]
        )
        for col_idx, hdr in enumerate(all_headers, start=1):
            cell = ws.cell(row=2, column=col_idx, value=hdr)
            cell.font = header_font
            if col_idx <= 3:
                cell.fill = header_fill
            elif col_idx == len(all_headers):
                cell.fill = PatternFill("solid", fgColor="1E5F1E")
                cell.font = Font(bold=True, color="FFFFFF", size=11)
            else:
                cell.fill = sub_fill
            cell.alignment = center
            cell.border = border

        # ── Row 3+: Student data
        for row_idx, student in enumerate(students, start=3):
            name_parts = list(filter(None, [
                getattr(student, 'title', None),
                getattr(student, 'first_name', None),
                getattr(student, 'middle_name', None),
                getattr(student, 'last_name', None)
            ]))
            full_name = " ".join(name_parts) or "—"

            c1 = ws.cell(row=row_idx, column=1, value=student.roll_number or "")
            c1.border = border
            c2 = ws.cell(row=row_idx, column=2, value=full_name)
            c2.border = border
            c3 = ws.cell(row=row_idx, column=3, value=student.student_usn or "")
            c3.border = border

            for col_offset in range(len(q_headers)):
                c = ws.cell(row=row_idx, column=4 + col_offset, value="")
                c.border = border

            # Total Marks formula
            if q_headers:
                start_col_ltr = get_column_letter(4)
                end_col_ltr = get_column_letter(3 + len(q_headers))
                total_cell = ws.cell(
                    row=row_idx,
                    column=4 + len(q_headers),
                    value=f"=SUM({start_col_ltr}{row_idx}:{end_col_ltr}{row_idx})"
                )
            else:
                total_cell = ws.cell(row=row_idx, column=4, value="")
            total_cell.border = border
            total_cell.fill = PatternFill("solid", fgColor="E8F5E9")

        # ── Column widths
        ws.column_dimensions["A"].width = 12
        ws.column_dimensions["B"].width = 30
        ws.column_dimensions["C"].width = 16
        for i in range(len(q_headers) + 1):
            ws.column_dimensions[get_column_letter(4 + i)].width = 14

        ws.row_dimensions[2].height = 40

        # ── Stream response
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)

        safe_ao = ao_name.replace(" ", "_").replace("/", "-")
        filename = f"CCE_Marks_Template_{safe_ao}.xlsx"

        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'}
        )

    except Exception as e:
        return returnException(str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 2. GET /import-marks-data  → Fetch student marks grid for an AO
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/import-marks-data")
def import_marks_data(
    ao_id: int = Query(..., description="Assessment Occasion ID"),
    section_id: Optional[int] = Query(None, description="Section ID if filtered"),
    term_id: Optional[int] = Query(None, description="Term/Semester ID if filtered"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Returns the current state of marks entry for an assessment occasion.
    Fixes term display by prioritizing term_id (PK) from contextual filters.
    """
    try:
        ao, qp, questions = _get_qp_questions(ao_id, db)
        if ao is None:
            return returnException("Assessment occasion not found")

        # ── AO context details
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == ao.crs_id).first()
        batch = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == ao.academic_batch_id).first()
        
        # Semester/Term handling: priority (term_id param > AO record > batch fallback)
        final_sem_id = term_id or (ao.semester_id if (ao.semester_id and ao.semester_id != 0) else None)
        if not final_sem_id or final_sem_id == 0:
            if batch:
                first_sem = db.query(IEMSemester).filter(IEMSemester.academic_batch_id == batch.academic_batch_id).first()
                if first_sem:
                    final_sem_id = first_sem.semester_id

        sem = db.query(IEMSemester).filter(IEMSemester.semester_id == final_sem_id).first() if final_sem_id else None

        # Section handling: priority (section_id param > AO record)
        final_section_id = section_id or (ao.section_id if (ao.section_id and ao.section_id != 0) else None)
        section_name = None
        if final_section_id and final_section_id != 0:
            section_name = db.query(MasterTypeDetails.mt_details_name).filter(
                MasterTypeDetails.mt_details_id == final_section_id
            ).scalar()

        # Fetch School name via Program relationship
        school_name = "N/A"
        program_name = "N/A"
        if batch:
            program = db.query(IEMProgram).filter(IEMProgram.pgm_id == batch.pgm_id).first()
            if program:
                program_name = program.pgm_title
                school = db.query(IEMSDepartment).filter(IEMSDepartment.dept_id == program.dept_id).first()
                if school:
                    school_name = school.dept_name

        # ── Question headers
        q_headers = []
        for idx, q in enumerate(questions, start=1):
            mq_code = q.qp_mq_code or ""
            sq_code = q.qp_subq_code or ""
            label = f"{mq_code}{sq_code}".strip()
            if not label:
                label = f"Q{idx}"
            
            q_headers.append({
                "qp_mq_id": q.qp_mq_id,
                "label": label,
                "max_marks": float(q.qp_subq_marks or 0)
            })

        # ── Students
        students = _get_students_for_ao(ao_id, db)

        # ── Existing assessment records
        q_ids = [q.qp_mq_id for q in questions]
        existing_marks = (
            db.query(CudosStudentAssessment)
            .filter(CudosStudentAssessment.qp_mq_id.in_(q_ids))
            .all()
        ) if q_ids else []

        # Map: usn -> { qp_mq_id -> secured_marks }
        marks_map: dict = {}
        for m in existing_marks:
            if m.student_usn not in marks_map:
                marks_map[m.student_usn] = {}
            marks_map[m.student_usn][m.qp_mq_id] = m.secured_marks

        # ── Total marks from summary table
        total_map: dict = {}
        totals = (
            db.query(CudosStudentAssessmentTotalmarks)
            .filter(CudosStudentAssessmentTotalmarks.ao_id == ao_id)
            .all()
        )
        for t in totals:
            total_map[t.student_usn] = float(t.total_marks or 0)

        # ── Build student rows
        student_rows = []
        for idx, student in enumerate(students, start=1):
            name_parts = list(filter(None, [
                getattr(student, 'title', None),
                getattr(student, 'first_name', None),
                getattr(student, 'middle_name', None),
                getattr(student, 'last_name', None)
            ]))
            full_name = " ".join(name_parts) or "—"
            usn = student.student_usn or ""

            q_marks = {
                str(q["qp_mq_id"]): marks_map.get(usn, {}).get(q["qp_mq_id"])
                for q in q_headers
            }

            student_rows.append({
                "sl_no": idx,
                "roll_number": student.roll_number or "",
                "student_name": full_name,
                "student_usn": usn,
                "question_marks": q_marks,
                "total_marks": total_map.get(usn)
            })

        return returnSuccess({
            "ao_id": ao_id,
            "ao_name": ao.ao_name,
            "course": f"{course.crs_title} ({course.crs_code})" if course else "N/A",
            "school": school_name,
            "program": program_name,
            "curriculum": batch.academic_batch_code if batch else "N/A",
            "term": sem.term_name if sem else "N/A",
            "section": section_name or "All",
            "max_marks": float(ao.max_marks or 0),
            "qp_defined": qp is not None,
            "questions": q_headers,
            "students": student_rows,
            "upload_status": "pending" if not total_map else "uploaded"
        })

    except Exception as e:
        return returnException(str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 3. POST /upload-marks-excel  → Upload .xlsx and return a data preview
# ─────────────────────────────────────────────────────────────────────────────
@router.post("/upload-marks-excel")
async def upload_marks_excel(
    ao_id: int = Query(..., description="Assessment Occasion ID"),
    section_id: Optional[int] = Query(None, description="Section ID — pass from the UI context (overrides AO section if AO has none)"),
    file: UploadFile = File(..., description="Excel file (.xlsx or .xls)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Parses the uploaded Excel file and returns a preview of the marks data.
    Does NOT save to the database – call /accept-marks-excel to persist.
    Expected columns: Roll No | Student Name | USN | <Q1> | <Q2> … | Total Marks
    """
    try:
        fname = file.filename or ""
        if not (fname.endswith(".xlsx") or fname.endswith(".xls")):
            return returnException("Only .xlsx or .xls files are accepted")

        ao, qp, questions = _get_qp_questions(ao_id, db)
        if ao is None:
            return returnException("Assessment occasion not found")

        contents = await file.read()
        try:
            wb = openpyxl.load_workbook(io.BytesIO(contents), data_only=True)
        except Exception:
            return returnException("Could not read the Excel file. Please ensure it is a valid .xlsx file.")

        ws = wb.active
        rows = list(ws.iter_rows(values_only=True))

        if len(rows) < 2:
            return returnException("Excel file must have at least a header row and one data row")

        # ── Detect header row
        header_row_idx = None
        for i, row in enumerate(rows):
            row_vals = [str(v).strip().lower() if v else "" for v in row]
            if "roll no" in row_vals or "usn" in row_vals or "student name" in row_vals:
                header_row_idx = i
                break

        if header_row_idx is None:
            return returnException("Could not find header row with 'Roll No', 'Student Name', 'USN' columns")

        headers = [str(v).strip() if v is not None else "" for v in rows[header_row_idx]]
        col_map = {h.lower(): idx for idx, h in enumerate(headers)}

        roll_col = next((col_map[k] for k in col_map if "roll" in k), None)
        name_col = next((col_map[k] for k in col_map if "name" in k or "student" in k), None)
        usn_col = next((col_map[k] for k in col_map if "usn" in k or "reg" in k), None)
        total_col = next((col_map[k] for k in col_map if "total" in k), None)

        q_col_indices = [
            i for i, h in enumerate(headers)
            if i not in [roll_col, name_col, usn_col, total_col] and h != ""
        ]
        q_col_labels = [headers[i] for i in q_col_indices]

        # Build question lookup by label
        q_label_to_id: dict = {}
        for q in questions:
            lbl = f"{q.qp_mq_code or ''}{q.qp_subq_code or ''}".strip()
            q_label_to_id[lbl.lower()] = {
                "qp_mq_id": q.qp_mq_id,
                "max_marks": float(q.qp_subq_marks or 0)
            }

        preview_rows = []
        errors = []

        for r_idx, row in enumerate(rows[header_row_idx + 1:], start=header_row_idx + 2):
            if all(v is None or str(v).strip() == "" for v in row):
                continue

            roll = str(row[roll_col]).strip() if roll_col is not None and row[roll_col] is not None else ""
            name = str(row[name_col]).strip() if name_col is not None and row[name_col] is not None else ""
            usn = str(row[usn_col]).strip() if usn_col is not None and row[usn_col] is not None else ""

            q_marks: dict = {}
            row_errors = []
            total_computed = 0.0

            for col_idx, lbl in zip(q_col_indices, q_col_labels):
                raw_val = row[col_idx] if col_idx < len(row) else None
                clean_lbl = lbl.split("\n")[0].strip().split("(")[0].strip()

                try:
                    mark = float(raw_val) if raw_val not in (None, "", "—") else None
                except (ValueError, TypeError):
                    mark = None
                    row_errors.append(f"Invalid mark '{raw_val}' in column '{clean_lbl}'")

                matched = q_label_to_id.get(clean_lbl.lower())
                if matched:
                    if mark is not None and mark > matched["max_marks"]:
                        row_errors.append(
                            f"Marks {mark} exceeds max {matched['max_marks']} for {clean_lbl}"
                        )
                    q_marks[str(matched["qp_mq_id"])] = {
                        "label": clean_lbl,
                        "qp_mq_id": matched["qp_mq_id"],
                        "secured_marks": mark,
                        "max_marks": matched["max_marks"]
                    }
                    if mark is not None:
                        total_computed += mark

            if row_errors:
                errors.append({"row": r_idx, "usn": usn, "issues": row_errors})

            preview_rows.append({
                "roll_number": roll,
                "student_name": name,
                "student_usn": usn,
                "question_marks": q_marks,
                "total_marks": total_computed
            })

        return returnSuccess({
            "ao_id": ao_id,
            "ao_name": ao.ao_name,
            "filename": fname,
            "preview": preview_rows,
            "total_students_parsed": len(preview_rows),
            "validation_errors": errors,
            "ready_to_accept": len(errors) == 0
        })

    except Exception as e:
        return returnException(str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 4. POST /accept-marks-excel  → Persist uploaded marks data to the database
# ─────────────────────────────────────────────────────────────────────────────
@router.post("/accept-marks-excel")
async def accept_marks_excel(
    ao_id: int = Query(..., description="Assessment Occasion ID"),
    section_id: Optional[int] = Query(None, description="Section ID — pass from the UI context (overrides AO section if AO has none)"),
    file: UploadFile = File(..., description="Excel file (.xlsx or .xls) to import"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Parses the uploaded Excel file and saves marks into:
     - cudos_student_assessment  (per-question marks per student)
     - cudos_student_assessment_totalmarks  (total per student per AO)
    Existing records for this AO are replaced.
    section_id param takes priority over ao.section_id (which may be 0 for older AOs).
    """
    try:
        fname = file.filename or ""
        if not (fname.endswith(".xlsx") or fname.endswith(".xls")):
            return returnException("Only .xlsx or .xls files are accepted")

        ao, qp, questions = _get_qp_questions(ao_id, db)
        if ao is None:
            return returnException("Assessment occasion not found")
        if not questions:
            return returnException("No QP questions defined for this assessment occasion. Please define a QP first.")

        contents = await file.read()
        try:
            wb = openpyxl.load_workbook(io.BytesIO(contents), data_only=True)
        except Exception:
            return returnException("Could not read the Excel file. Please ensure it is a valid .xlsx file.")

        ws = wb.active
        rows = list(ws.iter_rows(values_only=True))

        if len(rows) < 2:
            return returnException("Excel file must have at least a header row and one data row")

        # ── Find header row
        header_row_idx = None
        for i, row in enumerate(rows):
            row_vals = [str(v).strip().lower() if v else "" for v in row]
            if "roll no" in row_vals or "usn" in row_vals or "student name" in row_vals:
                header_row_idx = i
                break

        if header_row_idx is None:
            return returnException("Could not find header row")

        headers = [str(v).strip() if v is not None else "" for v in rows[header_row_idx]]
        col_map = {h.lower(): idx for idx, h in enumerate(headers)}

        roll_col = next((col_map[k] for k in col_map if "roll" in k), None)
        name_col = next((col_map[k] for k in col_map if "name" in k or "student" in k), None)
        usn_col = next((col_map[k] for k in col_map if "usn" in k or "reg" in k), None)
        total_col = next((col_map[k] for k in col_map if "total" in k), None)

        q_col_indices = [
            i for i, h in enumerate(headers)
            if i not in [roll_col, name_col, usn_col, total_col] and h != ""
        ]
        q_col_labels = [headers[i] for i in q_col_indices]

        # Build question lookup
        q_label_to_info: dict = {}
        for q in questions:
            lbl = f"{q.qp_mq_code or ''}{q.qp_subq_code or ''}".strip()
            q_label_to_info[lbl.lower()] = {
                "qp_mq_id": q.qp_mq_id,
                "max_marks": float(q.qp_subq_marks or 0),
                "qp_mq_code": q.qp_mq_code,
                "qp_subq_code": q.qp_subq_code
            }

        # ── Curriculum name for context
        crclm_name = ""
        batch = db.query(IEMSAcademicBatch).filter(
            IEMSAcademicBatch.academic_batch_id == ao.academic_batch_id
        ).first()
        if batch:
            crclm_name = batch.academic_batch_code

        current_user_id = current_user.get("id") or current_user.get("user_id") or 1
        today = date.today()

        # ── Delete existing records for this AO
        # ASSUMPTION: QP questions (qp_mq_id) are NOT shared between different AOs.
        # Each QP (qpd_id) is linked to exactly one AO via iems_assessment_occasions.qpd_id,
        # so filtering by q_ids here effectively scopes the delete to this AO only.
        q_ids = [q.qp_mq_id for q in questions]
        db.query(CudosStudentAssessment).filter(
            CudosStudentAssessment.qp_mq_id.in_(q_ids)
        ).delete(synchronize_session=False)

        db.query(CudosStudentAssessmentTotalmarks).filter(
            CudosStudentAssessmentTotalmarks.ao_id == ao_id
        ).delete(synchronize_session=False)

        db.flush()

        # ── Parse and insert new records
        saved_count = 0
        skipped_count = 0

        for row in rows[header_row_idx + 1:]:
            if all(v is None or str(v).strip() == "" for v in row):
                continue

            roll = str(row[roll_col]).strip() if roll_col is not None and row[roll_col] is not None else ""
            name = str(row[name_col]).strip() if name_col is not None and row[name_col] is not None else ""
            usn = str(row[usn_col]).strip() if usn_col is not None and row[usn_col] is not None else ""

            if not usn and not roll:
                skipped_count += 1
                continue


            total_marks_for_student = 0.0
            # Choose section_id: explicit param > AO's stored value > None
            safe_section_id = (
                section_id if section_id and section_id != 0
                else (ao.section_id if ao.section_id and ao.section_id != 0 else None)
            )

            for col_idx, lbl in zip(q_col_indices, q_col_labels):
                clean_lbl = lbl.split("\n")[0].strip().split("(")[0].strip()
                raw_val = row[col_idx] if col_idx < len(row) else None

                try:
                    mark = float(raw_val) if raw_val not in (None, "", "—") else None
                except (ValueError, TypeError):
                    mark = None

                matched = q_label_to_info.get(clean_lbl.lower())
                if not matched:
                    continue

                if mark is not None:
                    mark = min(mark, matched["max_marks"])
                    total_marks_for_student += mark

                db.add(CudosStudentAssessment(
                    qp_mq_id=matched["qp_mq_id"],
                    section_id=safe_section_id,
                    roll_number=roll,
                    student_name=name,
                    student_usn=usn,
                    total_marks=matched["max_marks"],
                    qp_mq_code=matched["qp_mq_code"],
                    qp_subq_code=matched["qp_subq_code"],
                    secured_marks=mark,
                    status_flag=1,
                    crclm_name=crclm_name,
                    modified_by=current_user_id,
                    modify_date=datetime.now()
                ))

            db.add(CudosStudentAssessmentTotalmarks(
                crclm_id=None,
                term_id=None,
                crs_id=ao.crs_id,
                section_id=safe_section_id,
                ao_id=ao_id,
                qpd_type=ao.ao_type_id,
                qpd_id=ao.qpd_id,
                student_name=name,
                student_usn=usn,
                total_marks=total_marks_for_student,
                crclm_name=crclm_name,
                roll_number=roll,
                created_by=current_user_id,
                create_date=today,
                modified_by=current_user_id,
                modify_date=today
            ))
            saved_count += 1

        db.commit()

        return returnSuccess({
            "message": "CCE marks imported successfully.",
            "ao_id": ao_id,
            "students_saved": saved_count,
            "students_skipped": skipped_count
        })

    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.post("/discard-marks")
def discard_marks(
    ao_id: int = Query(..., description="Assessment Occasion ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Permanently deletes all saved marks (per-question and total summary)
    for the given assessment occasion.
    """
    try:
        # Get questions for this AO to find qp_mq_ids
        ao, qp, questions = _get_qp_questions(ao_id, db)
        if ao is None:
            return returnException("Assessment occasion not found")
            
        q_ids = [q.qp_mq_id for q in questions]
        
        # 1. Delete per-question marks
        if q_ids:
            db.query(CudosStudentAssessment).filter(
                CudosStudentAssessment.qp_mq_id.in_(q_ids)
            ).delete(synchronize_session=False)

        # 2. Delete summary total marks
        db.query(CudosStudentAssessmentTotalmarks).filter(
            CudosStudentAssessmentTotalmarks.ao_id == ao_id
        ).delete(synchronize_session=False)

        db.commit()
        return returnSuccess({"message": "CCE marks discarded successfully."})

    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.get("/view-marks")
def view_marks(
    ao_id: int = Query(..., description="Assessment Occasion ID"),
    section_id: Optional[int] = Query(None, description="Section ID if filtered"),
    term_id: Optional[int] = Query(None, description="Term/Semester ID if filtered"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Returns consolidated marks for viewing/printing.
    Fixes term display by prioritizing term_id (PK) from contextual filters.
    """
    try:
        ao, qp, questions = _get_qp_questions(ao_id, db)
        if ao is None:
            return returnException("Assessment occasion not found")

        # ── AO context details
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == ao.crs_id).first()
        batch = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == ao.academic_batch_id).first()
        
        # Semester/Term handling: priority (term_id param > AO record > batch fallback)
        final_sem_id = term_id or (ao.semester_id if (ao.semester_id and ao.semester_id != 0) else None)
        if not final_sem_id or final_sem_id == 0:
            if batch:
                first_sem = db.query(IEMSemester).filter(IEMSemester.academic_batch_id == batch.academic_batch_id).first()
                if first_sem:
                    final_sem_id = first_sem.semester_id

        sem = db.query(IEMSemester).filter(IEMSemester.semester_id == final_sem_id).first() if final_sem_id else None

        # Section handling: priority (section_id param > AO record)
        final_section_id = section_id or (ao.section_id if (ao.section_id and ao.section_id != 0) else None)
        section_name = None
        if final_section_id and final_section_id != 0:
            section_name = db.query(MasterTypeDetails.mt_details_name).filter(
                MasterTypeDetails.mt_details_id == final_section_id
            ).scalar()

        # Fetch School name via Program relationship
        school_name = "N/A"
        program_name = "N/A"
        if batch:
            program = db.query(IEMProgram).filter(IEMProgram.pgm_id == batch.pgm_id).first()
            if program:
                program_name = program.pgm_title
                school = db.query(IEMSDepartment).filter(IEMSDepartment.dept_id == program.dept_id).first()
                if school:
                    school_name = school.dept_name

        header = {
            "ao_id": ao_id,
            "ao_name": ao.ao_name,
            "school": school_name,
            "program": program_name,
            "course_code": course.crs_code if course else "N/A",
            "course_title": course.crs_title if course else "N/A",
            "curriculum": batch.academic_batch_code if batch else "N/A",
            "term": sem.term_name if sem else "N/A",
            "section": section_name or "All",
            "max_marks": float(ao.max_marks or 0),
        }

        # ── 3. QP → questions
        if not ao.qpd_id:
            return returnSuccess({
                "header": header,
                "columns": [],
                "students": [],
                "co_summary": [],
                "marks_entered": False,
                "message": "No Question Paper defined for this Assessment Occasion"
            })

        qp = db.query(QPDefinition).filter(
            QPDefinition.qpd_id == ao.qpd_id
        ).first()
        if not qp:
            return returnSuccess({
                "header": header,
                "columns": [],
                "students": [],
                "co_summary": [],
                "marks_entered": False,
                "message": "QP definition not found"
            })

        units = (
            db.query(QPUnitDefinition)
            .filter(QPUnitDefinition.qpd_id == qp.qpd_id)
            .order_by(QPUnitDefinition.qpd_unitd_id)
            .all()
        )
        unit_ids = [u.qpd_unitd_id for u in units] if units else [-1]

        questions = (
            db.query(QPMainQuestionDefinition)
            .filter(QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids))
            .order_by(
                QPMainQuestionDefinition.qp_unitd_id,
                QPMainQuestionDefinition.qp_mq_id
            )
            .all()
        )

        if not questions:
            return returnSuccess({
                "header": header,
                "columns": [],
                "students": [],
                "co_summary": [],
                "marks_entered": False,
                "message": "No questions defined in the QP"
            })

        q_ids = [q.qp_mq_id for q in questions]

        # ── 4. Fetch all CO + Bloom mappings for QP questions (bulk)
        all_mappings = (
            db.query(QPMappingDefinition)
            .filter(QPMappingDefinition.qp_mq_id.in_(q_ids))
            .all()
        )

        # Map: qp_mq_id → { "cos": [clo_id, ...], "levels": [mt_details_id, ...] }
        mapping_by_q: dict = {}
        for m in all_mappings:
            mapping_by_q.setdefault(m.qp_mq_id, {"cos": [], "levels": []})
            if m.entity_id == 1:   # CO
                mapping_by_q[m.qp_mq_id]["cos"].append(m.actual_mapped_id)
            elif m.entity_id == 23:  # Bloom Level
                mapping_by_q[m.qp_mq_id]["levels"].append(m.actual_mapped_id)

        # Resolve CO codes (bulk)
        all_co_ids = list({cid for v in mapping_by_q.values() for cid in v["cos"]})
        co_objs = (
            db.query(CudosClo)
            .filter(CudosClo.clo_id.in_(all_co_ids))
            .all()
        ) if all_co_ids else []
        co_map = {c.clo_id: c for c in co_objs}

        # Resolve Bloom Level names (bulk)
        all_level_ids = list({lid for v in mapping_by_q.values() for lid in v["levels"]})
        level_objs = (
            db.query(MasterTypeDetails)
            .filter(MasterTypeDetails.mt_details_id.in_(all_level_ids))
            .all()
        ) if all_level_ids else []
        level_map = {l.mt_details_id: l.mt_details_name for l in level_objs}

        # ── 5. Build columns list
        columns = []
        unit_map = {u.qpd_unitd_id: u for u in units}
        for q in questions:
            q_maps = mapping_by_q.get(q.qp_mq_id, {"cos": [], "levels": []})
            co_codes = [co_map[cid].clo_code for cid in q_maps["cos"] if cid in co_map]
            bloom_names = [level_map[lid] for lid in q_maps["levels"] if lid in level_map]

            unit = unit_map.get(q.qp_unitd_id)
            section_label = unit.qp_unit_code if unit else ""

            label = f"{q.qp_mq_code or ''}{q.qp_subq_code or ''}".strip()
            columns.append({
                "qp_mq_id": q.qp_mq_id,
                "section": section_label,
                "label": label,
                "max_marks": float(q.qp_subq_marks or 0),
                "co_code": ", ".join(co_codes) if co_codes else "—",
                "bloom_level": ", ".join(bloom_names) if bloom_names else "—",
                "co_ids": q_maps["cos"]
            })

        # ── 6. Fetch saved student marks
        saved_marks = (
            db.query(CudosStudentAssessment)
            .filter(CudosStudentAssessment.qp_mq_id.in_(q_ids))
            .all()
        )

        # Fetch total marks summary
        saved_totals = (
            db.query(CudosStudentAssessmentTotalmarks)
            .filter(CudosStudentAssessmentTotalmarks.ao_id == ao_id)
            .all()
        )

        marks_entered = len(saved_marks) > 0 or len(saved_totals) > 0

        # Build marks lookup: usn → { qp_mq_id → secured_marks }
        marks_by_usn: dict = {}
        for m in saved_marks:
            usn_key = m.student_usn or m.roll_number or ""
            marks_by_usn.setdefault(usn_key, {})
            marks_by_usn[usn_key][m.qp_mq_id] = m.secured_marks

        # Build total lookup: usn → total_marks
        total_by_usn: dict = {}
        for t in saved_totals:
            usn_key = t.student_usn or t.roll_number or ""
            total_by_usn[usn_key] = {
                "total_marks": float(t.total_marks or 0),
                "roll_number": t.roll_number,
                "student_name": t.student_name,
                "student_usn": t.student_usn
            }

        # ── 7. Build student rows
        # Priority: use saved_totals as the student list (since they were imported)
        # Fall back to enrolled students if no marks entered
        max_marks_total = float(ao.max_marks or 0)

        student_rows = []

        if saved_totals:
            # Students from saved data
            all_usns_seen = set()
            for idx, t in enumerate(
                sorted(saved_totals, key=lambda x: (x.roll_number or "", x.student_name or "")),
                start=1
            ):
                usn_key = t.student_usn or t.roll_number or ""
                if usn_key in all_usns_seen:
                    continue
                all_usns_seen.add(usn_key)

                q_marks_row = {}
                for col in columns:
                    qid = col["qp_mq_id"]
                    q_marks_row[str(qid)] = marks_by_usn.get(usn_key, {}).get(qid)

                total = float(t.total_marks or 0)
                percentage = round((total / max_marks_total * 100), 2) if max_marks_total > 0 else 0.0

                student_rows.append({
                    "sl_no": idx,
                    "roll_number": t.roll_number or "",
                    "student_name": t.student_name or "",
                    "student_usn": t.student_usn or "",
                    "marks": q_marks_row,
                    "total_marks": total,
                    "percentage": percentage
                })
        else:
            # No marks yet – still return enrolled students with NULLs
            enrolled = _get_students_for_ao(ao_id, db)
            for idx, student in enumerate(enrolled, start=1):
                name_parts = list(filter(None, [
                    getattr(student, "title", None),
                    getattr(student, "first_name", None),
                    getattr(student, "middle_name", None),
                    getattr(student, "last_name", None)
                ]))
                full_name = " ".join(name_parts) or "—"
                usn = student.student_usn or ""

                q_marks_row = {str(col["qp_mq_id"]): None for col in columns}

                student_rows.append({
                    "sl_no": idx,
                    "roll_number": student.roll_number or "",
                    "student_name": full_name,
                    "student_usn": usn,
                    "marks": q_marks_row,
                    "total_marks": None,
                    "percentage": None
                })

        # ── 8. CO-wise summary
        # For each CO, sum the max marks mapped and average secured marks
        co_summary_map: dict = {}  # co_id → { co_code, co_statement, max, secured_list }

        for col in columns:
            for co_id in col.get("co_ids", []):
                if co_id not in co_map:
                    continue
                co_obj = co_map[co_id]
                if co_id not in co_summary_map:
                    co_summary_map[co_id] = {
                        "co_code": co_obj.clo_code,
                        "co_statement": co_obj.clo_statement,
                        "max_marks_mapped": 0.0,
                        "secured_values": []
                    }
                co_summary_map[co_id]["max_marks_mapped"] += col["max_marks"]
                qid = col["qp_mq_id"]
                for row in student_rows:
                    val = row["marks"].get(str(qid))
                    if val is not None:
                        co_summary_map[co_id]["secured_values"].append(float(val))

        co_summary = []
        for co_id, data in sorted(co_summary_map.items(), key=lambda x: co_map[x[0]].clo_code or ""):
            vals = data["secured_values"]
            avg = round(sum(vals) / len(vals), 2) if vals else None
            co_summary.append({
                "co_code": data["co_code"],
                "co_statement": data["co_statement"],
                "max_marks_mapped": data["max_marks_mapped"],
                "avg_secured": avg
            })

        # Strip internal helper field before returning
        for col in columns:
            col.pop("co_ids", None)

        return returnSuccess({
            "header": header,
            "columns": columns,
            "students": student_rows,
            "co_summary": co_summary,
            "marks_entered": marks_entered,
            "total_students": len(student_rows)
        })

    except Exception as e:
        return returnException(str(e))


# ─────────────────────────────────────────────────────────────────────────────
# 6. GET /consolidated-report  →  "Consolidated Assessment Report" (Pic 2)
#
#  Triggered by clicking "View Report" on a course row in the course grid (Pic 1).
#  Returns a pivot table:
#    • Header    — School | Program | Curriculum | Term | Course | Section
#    • Occasions — each AO is a column-group;  each question is a sub-column
#    • Indicators (per sub-column) — Description, CO Mapping, PO Mapping, Bloom Level
#    • Student rows — Sl No | USN | Name | mark per question …
#    • Summary rows — N (attempted) | A (≥ threshold) | % (A/N × 100)
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/consolidated-report")
def consolidated_report(
    crs_id: int = Query(..., description="Course ID"),
    semester_id: Optional[int] = Query(None, description="Semester ID (used only for header display)"),
    academic_batch_id: Optional[int] = Query(None, description="Academic Batch ID (optional filter)"),
    section_id: Optional[int] = Query(None, description="Section ID (optional filter)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Returns the Consolidated CCE Assessment Report for a course.
    Fetches all AOs linked to this crs_id (matching view-cce-occasions behaviour).
    Response shape:
    {
      "header":   { school, program, curriculum, term, course, section },
      "occasions": [
        {
          "ao_id", "ao_name", "max_marks",
          "questions": [
            {
              "qp_mq_id", "label", "max_marks",
              "co_mapping":  ["CO1","CO2"],
              "po_mapping":  ["PO1","PO2"],
              "bloom_level": ["A1","L2",...]
            }
          ]
        }
      ],
      "students": [
        {
          "sl_no", "student_usn", "student_name",
          "marks": { "<qp_mq_id>": <secured_marks or null> }
        }
      ],
      "summary": {
        "<qp_mq_id>": {
          "attempted":        N,
          "above_threshold":  A,
          "percentage":       A/N*100
        }
      }
    }
    """
    try:
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == crs_id).first()
        if not course:
            return returnException("Course not found")

        # ── 1. Header context resolution
        sem = None
        if semester_id:
            sem = db.query(IEMSemester).filter(IEMSemester.semester_id == semester_id).first()

        batch = None
        if academic_batch_id:
            batch = db.query(IEMSAcademicBatch).filter(
                IEMSAcademicBatch.academic_batch_id == academic_batch_id
            ).first()
        elif sem and getattr(sem, 'academic_batch_id', None):
            batch = db.query(IEMSAcademicBatch).filter(
                IEMSAcademicBatch.academic_batch_id == sem.academic_batch_id
            ).first()

        program = None
        if batch and getattr(batch, 'pgm_id', None):
            program = db.query(IEMProgram).filter(IEMProgram.pgm_id == batch.pgm_id).first()
        if not program and getattr(course, 'program_id', None):
            program = db.query(IEMProgram).filter(IEMProgram.pgm_id == course.program_id).first()

        dept = None
        if program and getattr(program, 'dept_id', None):
            dept = db.query(IEMSDepartment).filter(IEMSDepartment.dept_id == program.dept_id).first()

        section_name = None
        if section_id:
            section_name = db.query(MasterTypeDetails.mt_details_name).filter(
                MasterTypeDetails.mt_details_id == section_id
            ).scalar()

        header = {
            "school":     dept.dept_name if dept else "N/A",
            "program":    program.pgm_title if program else "N/A",
            "curriculum": batch.academic_batch_code if batch else "N/A",
            "term":       sem.term_name if sem else "N/A",
            "course":     f"{course.crs_title} ({course.crs_code})",
            "section":    section_name or "All"
        }

        # ── 2. Fetch AOs — same filter as /view-cce-occasions
        #  Hard: crs_id + status=1
        #  semester_id / academic_batch_id are header-display only, NOT used to filter AOs
        ao_query = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.crs_id == crs_id,
            IEMSAssessmentOccasions.status == 1
        )

        if section_id:
            ao_query = ao_query.filter(
                or_(
                    IEMSAssessmentOccasions.section_id == section_id,
                    IEMSAssessmentOccasions.section_id == None,
                    IEMSAssessmentOccasions.section_id == 0
                )
            )

        aos = ao_query.order_by(IEMSAssessmentOccasions.ao_sl_no).all()


        if not aos:
            return returnSuccess({
                "header":    header,
                "occasions": [],
                "students":  [],
                "summary":   {},
                "message":   "No Assessment Occasions found for this course"
            })

        # ── 4. For each AO, resolve QP → questions → CO/PO/Bloom mappings
        # Collect all question IDs across all AOs for bulk DB queries
        all_q_ids: list = []
        ao_occasion_data: list = []          # one entry per AO

        for ao in aos:
            if not ao.qpd_id:
                ao_occasion_data.append({
                    "ao": ao, "qp": None, "questions": []
                })
                continue

            qp = db.query(QPDefinition).filter(QPDefinition.qpd_id == ao.qpd_id).first()
            if not qp:
                ao_occasion_data.append({"ao": ao, "qp": None, "questions": []})
                continue

            units = (
                db.query(QPUnitDefinition)
                .filter(QPUnitDefinition.qpd_id == qp.qpd_id)
                .order_by(QPUnitDefinition.qpd_unitd_id)
                .all()
            )
            unit_ids = [u.qpd_unitd_id for u in units] if units else [-1]
            questions = (
                db.query(QPMainQuestionDefinition)
                .filter(QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids))
                .order_by(
                    QPMainQuestionDefinition.qp_unitd_id,
                    QPMainQuestionDefinition.qp_mq_id
                )
                .all()
            )
            all_q_ids.extend(q.qp_mq_id for q in questions)
            ao_occasion_data.append({"ao": ao, "qp": qp, "questions": questions})

        # ── 5. Bulk-load CO/Bloom mappings
        all_mappings = (
            db.query(QPMappingDefinition)
            .filter(QPMappingDefinition.qp_mq_id.in_(all_q_ids))
            .all()
        ) if all_q_ids else []

        # Map: qp_mq_id → { "co_ids": [...], "level_ids": [...] }
        mapping_idx: dict = {}
        for m in all_mappings:
            mapping_idx.setdefault(m.qp_mq_id, {"co_ids": [], "level_ids": []})
            if m.entity_id == 1:
                mapping_idx[m.qp_mq_id]["co_ids"].append(m.actual_mapped_id)
            elif m.entity_id == 23:
                mapping_idx[m.qp_mq_id]["level_ids"].append(m.actual_mapped_id)

        # Bulk-load CO objects
        all_co_ids = list({cid for v in mapping_idx.values() for cid in v["co_ids"]})
        co_objs = (
            db.query(CudosClo).filter(CudosClo.clo_id.in_(all_co_ids)).all()
        ) if all_co_ids else []
        co_map = {c.clo_id: c for c in co_objs}   # clo_id → CudosClo

        # Bulk-load PO mappings for these COs
        po_by_co: dict = {}       # clo_id → [po_code, ...]
        if all_co_ids:
            clo_po_rows = (
                db.query(CudosCloPoMap, PO)
                .join(PO, CudosCloPoMap.po_id == PO.po_id)
                .filter(CudosCloPoMap.clo_id.in_(all_co_ids))
                .all()
            )
            for clo_po, po in clo_po_rows:
                po_by_co.setdefault(clo_po.clo_id, [])
                if po.po_code not in po_by_co[clo_po.clo_id]:
                    po_by_co[clo_po.clo_id].append(po.po_code)

        # Bulk-load Bloom Level names
        all_level_ids = list({lid for v in mapping_idx.values() for lid in v["level_ids"]})
        level_objs = (
            db.query(MasterTypeDetails)
            .filter(MasterTypeDetails.mt_details_id.in_(all_level_ids))
            .all()
        ) if all_level_ids else []
        level_map = {l.mt_details_id: l.mt_details_name for l in level_objs}

        # ── 6. Build occasions list (response shape)
        occasions_out: list = []
        q_id_to_ao_min_marks: dict = {}   # qp_mq_id → AO min_marks (for threshold)

        for entry in ao_occasion_data:
            ao = entry["ao"]
            questions = entry["questions"]
            q_out = []
            for q in questions:
                m_data = mapping_idx.get(q.qp_mq_id, {"co_ids": [], "level_ids": []})
                co_codes = sorted({co_map[cid].clo_code for cid in m_data["co_ids"] if cid in co_map})
                po_codes = sorted({code for cid in m_data["co_ids"] for code in po_by_co.get(cid, [])})
                bloom_names = sorted({level_map[lid] for lid in m_data["level_ids"] if lid in level_map})

                label = f"{q.qp_mq_code or ''}{q.qp_subq_code or ''}".strip()
                q_out.append({
                    "qp_mq_id":   q.qp_mq_id,
                    "label":      label,
                    "max_marks":  float(q.qp_subq_marks or 0),
                    "co_mapping": co_codes,
                    "po_mapping": po_codes,
                    "bloom_level": bloom_names
                })
                q_id_to_ao_min_marks[q.qp_mq_id] = float(ao.min_marks or 0)

            occasions_out.append({
                "ao_id":     ao.ao_id,
                "ao_name":   ao.ao_name,
                "max_marks": float(ao.max_marks or 0),
                "min_marks": float(ao.min_marks or 0),
                "questions": q_out
            })

        # ── 7. Fetch all saved marks for these questions
        saved_marks = (
            db.query(CudosStudentAssessment)
            .filter(CudosStudentAssessment.qp_mq_id.in_(all_q_ids))
            .all()
        ) if all_q_ids else []

        # marks_idx: usn → { qp_mq_id → secured_marks }
        marks_idx: dict = {}
        for m in saved_marks:
            key = m.student_usn or m.roll_number or ""
            marks_idx.setdefault(key, {})
            marks_idx[key][m.qp_mq_id] = m.secured_marks

        # ── 8. Determine student list from saved totals (rows imported)
        saved_totals = (
            db.query(CudosStudentAssessmentTotalmarks)
            .filter(
                CudosStudentAssessmentTotalmarks.crs_id == crs_id,
            )
            .all()
        )

        # Unique students ordered by roll number
        seen_usns: set = set()
        ordered_students: list = []
        for t in sorted(saved_totals, key=lambda x: (x.roll_number or "", x.student_name or "")):
            key = t.student_usn or t.roll_number or ""
            if key and key not in seen_usns:
                seen_usns.add(key)
                ordered_students.append({
                    "student_usn":  t.student_usn or "",
                    "student_name": t.student_name or "",
                    "roll_number":  t.roll_number or ""
                })

        # Fallback: if no saved totals, pull from enrolled students
        if not ordered_students:
            enrolled = _get_students_for_ao(aos[0].ao_id, db) if aos else []
            for student in enrolled:
                name_parts = list(filter(None, [
                    getattr(student, "title", None),
                    getattr(student, "first_name", None),
                    getattr(student, "middle_name", None),
                    getattr(student, "last_name", None),
                ]))
                ordered_students.append({
                    "student_usn":  student.student_usn or "",
                    "student_name": " ".join(name_parts) or "—",
                    "roll_number":  student.roll_number or ""
                })

        # ── 9. Build student rows
        student_rows = []
        for idx, student in enumerate(ordered_students, start=1):
            key = student["student_usn"] or student["roll_number"]
            q_marks = {}
            for occ in occasions_out:
                for col in occ["questions"]:
                    qid = col["qp_mq_id"]
                    q_marks[str(qid)] = marks_idx.get(key, {}).get(qid)

            student_rows.append({
                "sl_no":        idx,
                "student_usn":  student["student_usn"],
                "student_name": student["student_name"],
                "roll_number":  student["roll_number"],
                "marks":        q_marks
            })

        # ── 10. Summary rows per question column
        #   threshold = AO min_marks (per-question check: secured >= threshold)
        summary: dict = {}
        for occ in occasions_out:
            threshold_ao = occ["min_marks"]
            for col in occ["questions"]:
                qid = col["qp_mq_id"]
                q_max = col["max_marks"]
                # threshold as % of question max (use AO-level threshold scaled)
                q_threshold = threshold_ao  # use AO absolute min

                values = [
                    marks_idx.get(s["student_usn"] or s["roll_number"], {}).get(qid)
                    for s in ordered_students
                ]
                attempted = sum(1 for v in values if v is not None)
                above = sum(1 for v in values if v is not None and v >= q_threshold)
                pct = round((above / attempted * 100), 2) if attempted > 0 else 0.0

                summary[str(qid)] = {
                    "attempted":       attempted,
                    "above_threshold": above,
                    "percentage":      pct
                }

        return returnSuccess({
            "header":    header,
            "occasions": occasions_out,
            "students":  student_rows,
            "summary":   summary,
            "total_students": len(student_rows)
        })

    except Exception as e:
        return returnException(str(e))


# ─────────────────────────────────────────────────────────────────────────────
# VIEW & FINALISE CCE MARKS
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/view-finalise-cce-marks")
def view_finalise_cce_marks(
    crs_id: int        = Query(..., description="Course ID"),
    semester_id: int   = Query(..., description="Semester / Term ID"),
    section_id: Optional[int] = Query(None, description="Section ID (optional)"),
    db: Session        = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Consolidated Marks Report for EMS (Pic 2 / Pic 5).

    Returns:
    - header  : school / program / curriculum / term / course / section / file_name
    - is_finalised : bool — drives which button to show (CCE marks finalise vs Modify CCE Marks)
    - occasion_groups : [ { group_name, group_max, sub_occasions: [...], group_total_col } ]
    - students : [ { sl_no, student_usn, student_name, per_ao_marks, group_totals,
                     overall_total, final_cce_marks } ]
    """
    try:
        # ── Course
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == crs_id).first()
        if not course:
            return returnException("Course not found")

        # ── Semester
        sem = db.query(IEMSemester).filter(IEMSemester.semester_id == semester_id).first()

        # ── Academic batch from semester
        batch = None
        if sem and sem.academic_batch_id:
            batch = db.query(IEMSAcademicBatch).filter(
                IEMSAcademicBatch.academic_batch_id == sem.academic_batch_id
            ).first()

        # ── Program → Dept (school)
        program, dept = None, None
        if batch and getattr(batch, 'pgm_id', None):
            program = db.query(IEMProgram).filter(IEMProgram.pgm_id == batch.pgm_id).first()
            if program and program.dept_id:
                dept = db.query(IEMSDepartment).filter(
                    IEMSDepartment.dept_id == program.dept_id
                ).first()

        # ── Section name
        safe_sid = section_id if section_id and section_id != 0 else None
        section_name = "All"
        if safe_sid:
            section_name = db.query(MasterTypeDetails.mt_details_name).filter(
                MasterTypeDetails.mt_details_id == safe_sid
            ).scalar() or "All"

        # ── Instructor-section mapping — determines finalisation flag
        mcci_q = db.query(CudosMapCoursetoCourseInstructor).filter(
            CudosMapCoursetoCourseInstructor.crs_id == crs_id,
            CudosMapCoursetoCourseInstructor.semester_id == semester_id
        )
        if safe_sid:
            mcci_q = mcci_q.filter(CudosMapCoursetoCourseInstructor.section_id == safe_sid)
        mcci = mcci_q.first()

        is_finalised = bool(mcci and mcci.cia_finalise_flag)

        # ── File name (curriculum_course_CCE.xls convention)
        curriculum_code = batch.academic_batch_code if batch else "N/A"
        file_name = f"{curriculum_code}_{course.crs_code}_CCE_SEE.xls"

        header = {
            "school":      dept.dept_name if dept else "N/A",
            "program":     program.pgm_title if program else "N/A",
            "curriculum":  curriculum_code,
            "term":        sem.term_name if sem else "N/A",
            "course":      f"{course.crs_title} ({course.crs_code})",
            "section":     section_name,
            "file_name":   file_name,
            "is_finalised": is_finalised
        }

        # ── Assessment Occasions for this course
        ao_q = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.crs_id == crs_id,
            IEMSAssessmentOccasions.status == 1
        )
        if safe_sid:
            ao_q = ao_q.filter(
                or_(
                    IEMSAssessmentOccasions.section_id == safe_sid,
                    IEMSAssessmentOccasions.section_id == None,
                    IEMSAssessmentOccasions.section_id == 0
                )
            )
        aos = ao_q.order_by(IEMSAssessmentOccasions.ao_sl_no).all()

        if not aos:
            return returnSuccess({
                "header": header,
                "occasion_groups": [],
                "students": [],
                "message": "No Assessment Occasions found for this course"
            })

        # ── Group AOs by their main occasion type (using ao_method as group proxy)
        #    We use ao_method_name as the group label (e.g. "CCE Test", "CIA1")
        groups: dict = {}   # group_label → { max_marks, aos: [] }
        for ao in aos:
            method_name = db.query(AOMethod.ao_method_name).filter(
                AOMethod.ao_method_id == ao.ao_method_id
            ).scalar() or ao.ao_name
            if method_name not in groups:
                groups[method_name] = {"group_max": 0, "aos": []}
            groups[method_name]["aos"].append(ao)
            groups[method_name]["group_max"] += float(ao.max_marks or 0)

        # ── Total CCE max (sum of all AO max marks)
        total_cce_max = sum(g["group_max"] for g in groups.values())
        # CIE marks from course (reduction target)
        cie_max = float(course.cia_max_marks or course.total_marks or total_cce_max or 1)

        # ── Fetch all total marks rows for this course/section
        tm_q = db.query(CudosStudentAssessmentTotalmarks).filter(
            CudosStudentAssessmentTotalmarks.crs_id == crs_id
        )
        if safe_sid:
            tm_q = tm_q.filter(
                or_(
                    CudosStudentAssessmentTotalmarks.section_id == safe_sid,
                    CudosStudentAssessmentTotalmarks.section_id == None
                )
            )
        all_tm = tm_q.all()

        # Index: ao_id → usn → total_marks
        tm_idx: dict = {}
        for tm in all_tm:
            tm_idx.setdefault(tm.ao_id, {})[tm.student_usn] = float(tm.total_marks or 0)

        # ── Unique students (ordered by usn)
        all_usns_set = set()
        for ao_marks in tm_idx.values():
            all_usns_set.update(ao_marks.keys())

        # Also grab names from totalmarks table
        usn_to_name: dict = {}
        for tm in all_tm:
            usn_to_name[tm.student_usn] = tm.student_name or tm.student_usn

        students_usns = sorted(all_usns_set)

        # ── Build occasion_groups for response (column headers)
        occasion_groups = []
        for grp_name, grp_data in groups.items():
            sub_cols = []
            for ao in grp_data["aos"]:
                sub_cols.append({
                    "ao_id":    ao.ao_id,
                    "ao_name":  ao.ao_name,
                    "max_marks": float(ao.max_marks or 0)
                })
            occasion_groups.append({
                "group_name":  grp_name,
                "group_max":   grp_data["group_max"],
                "sub_occasions": sub_cols
            })

        # ── Build student rows
        student_rows = []
        for sl, usn in enumerate(students_usns, start=1):
            name = usn_to_name.get(usn, usn)
            ao_marks_map = {}    # ao_id (str) → marks
            group_totals = {}    # group_name → total

            for grp_name, grp_data in groups.items():
                g_total = 0.0
                for ao in grp_data["aos"]:
                    m = tm_idx.get(ao.ao_id, {}).get(usn)
                    ao_marks_map[str(ao.ao_id)] = m   # None = not attempted
                    if m is not None:
                        g_total += m
                group_totals[grp_name] = round(g_total, 2)

            overall_total = round(sum(group_totals.values()), 2)

            # Reduction formula: Final = (obtained / total_max) × cie_max
            if total_cce_max > 0:
                final_cce = round((overall_total / total_cce_max) * cie_max)
            else:
                final_cce = 0

            student_rows.append({
                "sl_no":         sl,
                "student_usn":   usn,
                "student_name":  name,
                "ao_marks":      ao_marks_map,
                "group_totals":  group_totals,
                "overall_total": overall_total,
                "final_cce_marks": final_cce
            })

        return returnSuccess({
            "header":          header,
            "occasion_groups": occasion_groups,
            "total_cce_max":   total_cce_max,
            "cie_max":         cie_max,
            "students":        student_rows,
            "total_students":  len(student_rows)
        })

    except Exception as e:
        return returnException(str(e))


@router.post("/finalise-cce-marks")
def finalise_cce_marks(
    crs_id: int       = Query(..., description="Course ID"),
    semester_id: int  = Query(..., description="Semester / Term ID"),
    section_id: Optional[int] = Query(None, description="Section ID (optional)"),
    db: Session       = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Finalises CCE marks for a course/section (Pic 3 → Pic 4).

    Sets cia_finalise_flag = True on cudos_map_courseto_course_instructor.
    Also updates crs_ovrl_cia_finalise_flag = 1 on iems_courses if ALL sections
    for this course are finalised.

    Once finalised, marks cannot be modified unless /modify-cce-marks is called.
    """
    try:
        safe_sid = section_id if section_id and section_id != 0 else None

        # Verify marks exist
        tm_q = db.query(CudosStudentAssessmentTotalmarks).filter(
            CudosStudentAssessmentTotalmarks.crs_id == crs_id
        )
        if safe_sid:
            tm_q = tm_q.filter(
                or_(
                    CudosStudentAssessmentTotalmarks.section_id == safe_sid,
                    CudosStudentAssessmentTotalmarks.section_id == None
                )
            )
        if not tm_q.first():
            return returnException(
                "No marks found for this course/section. "
                "Please import marks before finalising."
            )

        # Find the instructor-section mapping row
        mcci_q = db.query(CudosMapCoursetoCourseInstructor).filter(
            CudosMapCoursetoCourseInstructor.crs_id == crs_id,
            CudosMapCoursetoCourseInstructor.semester_id == semester_id
        )
        if safe_sid:
            mcci_q = mcci_q.filter(CudosMapCoursetoCourseInstructor.section_id == safe_sid)
        mcci = mcci_q.first()

        if not mcci:
            return returnException(
                "Course-Instructor mapping not found for this semester/section. "
                "Cannot finalise marks."
            )

        if mcci.cia_finalise_flag:
            return returnSuccess({
                "message": "CCE marks are already finalised for this section.",
                "is_finalised": True
            })

        # Set flag
        today = date.today()
        current_user_id = current_user.get("id") or current_user.get("uid") or current_user.get("user_id") or 1

        mcci.cia_finalise_flag = True
        mcci.cia_marks_finalise_flag = True
        mcci.modified_by = current_user_id
        mcci.modified_date = today

        # Check if ALL sections for this course are now finalised
        all_sections = db.query(CudosMapCoursetoCourseInstructor).filter(
            CudosMapCoursetoCourseInstructor.crs_id == crs_id,
            CudosMapCoursetoCourseInstructor.semester_id == semester_id
        ).all()

        all_finalised = all(
            (s.cia_finalise_flag or s.mcci_id == mcci.mcci_id)
            for s in all_sections
        )
        if all_finalised:
            course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == crs_id).first()
            if course:
                course.crs_ovrl_cia_finalise_flag = 1

        db.commit()

        return returnSuccess({
            "message": "CCE marks finalised.",
            "is_finalised": True,
            "all_sections_finalised": all_finalised
        })

    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.post("/modify-cce-marks")
def modify_cce_marks(
    crs_id: int       = Query(..., description="Course ID"),
    semester_id: int  = Query(..., description="Semester / Term ID"),
    section_id: Optional[int] = Query(None, description="Section ID (optional)"),
    db: Session       = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Rolls back CCE marks finalisation — allows marks to be re-imported/edited.

    Clears cia_finalise_flag = False and cia_marks_finalise_flag = False
    on cudos_map_courseto_course_instructor.
    Also resets crs_ovrl_cia_finalise_flag = 0 on iems_courses.
    """
    try:
        safe_sid = section_id if section_id and section_id != 0 else None
        current_user_id = current_user.get("id") or current_user.get("uid") or current_user.get("user_id") or 1
        today = date.today()

        mcci_q = db.query(CudosMapCoursetoCourseInstructor).filter(
            CudosMapCoursetoCourseInstructor.crs_id == crs_id,
            CudosMapCoursetoCourseInstructor.semester_id == semester_id
        )
        if safe_sid:
            mcci_q = mcci_q.filter(CudosMapCoursetoCourseInstructor.section_id == safe_sid)
        mcci = mcci_q.first()

        if not mcci:
            return returnException("Course-Instructor mapping not found.")

        if not mcci.cia_finalise_flag:
            return returnSuccess({
                "message": "CCE marks are not finalised — no rollback needed.",
                "is_finalised": False
            })

        # Rollback
        mcci.cia_finalise_flag = False
        mcci.cia_marks_finalise_flag = False
        mcci.modified_by = current_user_id
        mcci.modified_date = today

        # Reset course-level flag
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == crs_id).first()
        if course:
            course.crs_ovrl_cia_finalise_flag = 0

        db.commit()

        return returnSuccess({
            "message": "CCE marks finalisation rolled back successfully.",
            "is_finalised": False
        })

    except Exception as e:
        db.rollback()
        return returnException(str(e))
