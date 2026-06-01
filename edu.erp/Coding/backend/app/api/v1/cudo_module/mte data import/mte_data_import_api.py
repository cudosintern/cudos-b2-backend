from fastapi import APIRouter, Depends, Header, Query
from collections import defaultdict
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import Optional
from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException
from app.db.models import *
from .mte_data_import_schema import APIResponse, MarksInputData, SaveMarksInputData
from datetime import datetime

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
                "term_name": t.semester_desc or t.semester_code or f"Semester {t.semester_id}"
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
        # Step 1: Get semester details (academic_batch_id + semester number)
        sem = db.query(IEMSemester).filter(
            IEMSemester.semester_id == semester_id,
            IEMSemester.status == 1
        ).first()

        if not sem:
            return returnException("Term not found")

        # Step 2: Fetch courses for this batch + semester
        courses = (
            db.query(
                IEMSCourses,
                IEMSCourseType,
                IEMSUsers,
                MasterTypeDetails.mt_details_name,
                MasterTypeDetails.mt_details_id.label("section_id")
            )
            .outerjoin(
                IEMSCourseType,
                IEMSCourses.course_type_id == IEMSCourseType.course_type_id
            )
            .outerjoin(
                CudosMapCoursetoCourseInstructor,
                (CudosMapCoursetoCourseInstructor.crs_id == IEMSCourses.crs_id) &
                (CudosMapCoursetoCourseInstructor.semester_id == sem.semester_id)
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
                IEMSCourses.academic_batch_id == sem.academic_batch_id,
                IEMSCourses.semester == sem.semester,
                IEMSCourses.status == 1
            )
            .order_by(IEMSCourses.crs_order)
            .all()
        )

        result = []
        for index, (course, course_type, instructor, section_name, section_id) in enumerate(courses, start=1):
            
            # Format instructor name
            instructor_name = None
            if instructor:
                parts = []
                if getattr(instructor, 'title', None):
                    parts.append(instructor.title)
                if getattr(instructor, 'first_name', None):
                    parts.append(instructor.first_name)
                if getattr(instructor, 'middle_name', None):
                    parts.append(instructor.middle_name)
                if getattr(instructor, 'last_name', None):
                    parts.append(instructor.last_name)
                
                if parts:
                    instructor_name = " ".join(parts)
                else:
                    # Fallback if names are somehow empty
                    instructor_name = getattr(instructor, 'username', getattr(instructor, 'user_full_name', "Unknown"))

            result.append({
                "crs_id": course.crs_id,
                "sl_no": index,
                "section_id": section_id,
                "section": section_name, 
                "code": course.crs_code,
                "course_title": course.crs_title,
                "course_type": course_type.course_type_desc if course_type else "Core",
                "credits": course.total_credits or 0.0,
                "total_marks": course.total_marks or 0.0,
                "instructor": instructor_name,
                "mode": course.crs_mode or "Theory",
                "view_mte_details": "MTE Occasions",
                "manage_mte_marks": "Add/Modify MTE Marks",
                "upload_status": _compute_upload_status(course.crs_id, db)
            })

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))

# ─────────────────────────────────────────────────────────────────────────────
# FIX 2: GET /course-status
# Added: crs_id (for frontend lookup map key)
# Fixed: status string "In Progress" → "In-Progress" to match frontend badge
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/course-status", response_model=APIResponse)
def get_course_status(db: Session = Depends(get_db)):
    try:
        # Total students per (pgm_id, academic_batch_id, semester)
        total_students_qs = db.query(
            CudosSuStudentStakeholderDetails.pgm_id,
            CudosSuStudentStakeholderDetails.academic_batch_id,
            CudosSuStudentStakeholderDetails.semester,
            func.count(CudosSuStudentStakeholderDetails.student_usn).label('total')
        ).group_by(
            CudosSuStudentStakeholderDetails.pgm_id,
            CudosSuStudentStakeholderDetails.academic_batch_id,
            CudosSuStudentStakeholderDetails.semester
        ).all()

        total_students_map = {
            (ts.pgm_id, ts.academic_batch_id, ts.semester): ts.total for ts in total_students_qs
        }

        # Assessed students per course
        assessed_qs = db.query(
            QPDefinition.crs_id,
            func.count(func.distinct(CudosStudentAssessment.student_usn)).label('assessed')
        ).join(
            QPUnitDefinition, QPDefinition.qpd_id == QPUnitDefinition.qpd_id
        ).join(
            QPMainQuestionDefinition, QPUnitDefinition.qpd_unitd_id == QPMainQuestionDefinition.qp_unitd_id
        ).join(
            CudosStudentAssessment, QPMainQuestionDefinition.qp_mq_id == CudosStudentAssessment.qp_mq_id
        ).group_by(
            QPDefinition.crs_id
        ).all()

        assessed_map = {aq.crs_id: aq.assessed for aq in assessed_qs}

        courses = db.query(IEMSCourses).all()
        if not courses:
            return APIResponse(status=True, message="Course status fetched successfully", data=[])

        data = []
        for course in courses:
            total    = total_students_map.get((course.program_id, course.academic_batch_id, course.semester), 0)
            assessed = assessed_map.get(course.crs_id, 0)

            if assessed == 0:
                status = "Pending"
            elif assessed >= total and total > 0:
                status = "Completed"
            else:
                # FIX: was "In Progress" (with space) — frontend badge expects "In-Progress"
                status = "In-Progress"

            data.append({
                "course_id":   course.crs_id,
                # FIX: added crs_id so frontend statusMap lookup key matches
                "crs_id":      course.crs_id,
                "course_name": course.crs_title,
                "course_code": course.crs_code,
                "status":      status,
                # Added for frontend's count-based fallback deriveStatus()
                "marks_entered":  assessed,
                "total_students": total,
            })

        return APIResponse(status=True, message="Course status fetched successfully", data=data)
    except Exception as e:
        return JSONResponse(status_code=200, content={"status": False, "message": f"Failed to fetch course status: {str(e)}"})


# ─────────────────────────────────────────────────────────────────────────────
# FIX 3: GET /qp-view
# Added to each QP item:
#   crs_id        — from QPDefinition.crs_id (for course-based filtering)
#   ao_id         — from IEMSAssessmentOccasions.ao_id  (linked via qpd_id)
#   description   — from IEMSAssessmentOccasions.ao_name
#   type          — "QP" (hardcoded; Rubrics are handled separately)
#   max_marks     — from IEMSAssessmentOccasions.max_marks (occasion level)
#   duration      — from QPDefinition.qpd_timing
#   course_title  — from IEMSCourses.crs_title (joined via crs_id)
#   course_code   — from IEMSCourses.crs_code
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/qp-view", response_model=APIResponse)
def get_qp_view(db: Session = Depends(get_db)):
    try:
        qps = db.query(QPDefinition).all()
        if not qps:
            return APIResponse(status=True, message="QP fetched successfully", data=[])

        units     = db.query(QPUnitDefinition).all()
        questions = db.query(QPMainQuestionDefinition).all()
        mappings  = db.query(QPMappingDefinition).all()
        clos   = {
            row.clo_id: row.clo_code or f"CO{row.clo_id}"
            for row in db.query(CudosClo.clo_id, CudosClo.clo_code).all()
        }
        blooms = {b.bloom_id: f"L{b.bloom_id}" for b in db.query(BloomLevel).all()}

        # Occasion lookup: qpd_id → IEMSAssessmentOccasions (MTE flagged preferred)
        all_aos       = db.query(IEMSAssessmentOccasions).all()
        ao_by_qpd     = {}
        for ao in all_aos:
            if ao.qpd_id and ao.qpd_id not in ao_by_qpd:
                ao_by_qpd[ao.qpd_id] = ao
            # Prefer the MTE-flagged occasion if multiple exist for same QP
            if ao.qpd_id and ao.mte_flag:
                ao_by_qpd[ao.qpd_id] = ao

        # Course lookup: crs_id → IEMSCourses
        all_courses   = db.query(IEMSCourses).all()
        course_by_id  = {c.crs_id: c for c in all_courses}

        # Group mappings by question
        # entity_id 11 = CO/CLO  |  entity_id 23 = Bloom Level  |  entity_id 2 = PI Code
        mq_mappings = defaultdict(lambda: {"co": [], "bloom": [], "pi": []})
        for m in mappings:
            if not m.qp_mq_id:
                continue
            if m.entity_id == 11 and m.actual_mapped_id in clos:
                mq_mappings[m.qp_mq_id]["co"].append(clos[m.actual_mapped_id])
            elif m.entity_id == 2:
                mq_mappings[m.qp_mq_id]["pi"].append(str(m.actual_mapped_id))
            elif m.entity_id == 23 and m.actual_mapped_id in blooms:
                mq_mappings[m.qp_mq_id]["bloom"].append(blooms[m.actual_mapped_id])

        # Group questions by unit
        questions_by_unit = defaultdict(list)
        for q in questions:
            if q.qp_unitd_id:
                q_maps = mq_mappings[q.qp_mq_id]
                questions_by_unit[q.qp_unitd_id].append({
                    "question_id":   q.qp_mq_id,
                    "question_no":   f"{q.qp_mq_code or ''}{q.qp_subq_code or ''}".strip() or None,
                    "question_text": q.qp_content,
                    "max_marks":     float(q.qp_subq_marks) if q.qp_subq_marks is not None else 0.0,
                    "co_mappings":   list(set(q_maps["co"])),
                    "bloom_levels":  list(set(q_maps["bloom"])),
                    "pi_codes":      list(set(q_maps["pi"])),
                })

        # Group units by qpd
        units_by_qpd = defaultdict(list)
        for u in units:
            if u.qpd_id:
                units_by_qpd[u.qpd_id].append({
                    "unit_id":   u.qpd_unitd_id,
                    "unit_name": u.qp_unit_code,
                    "questions": questions_by_unit.get(u.qpd_unitd_id, []),
                })

        data = []
        for qp in qps:
            ao     = ao_by_qpd.get(qp.qpd_id)
            course = course_by_id.get(qp.crs_id) if qp.crs_id else None

            data.append({
                "qp_id":        qp.qpd_id,
                # FIX: added crs_id so frontend can filter occasions per course
                "crs_id":       qp.crs_id,
                # FIX: occasion-level fields required by frontend Occasions Modal
                "ao_id":        ao.ao_id   if ao else None,
                "description":  ao.ao_name if ao else f"QP-{qp.qpd_id}",
                "type":         "QP",
                "max_marks":    float(ao.max_marks) if ao else float(qp.qpd_max_marks or 0),
                # FIX: QP-level metadata for the QP Details modal
                "duration":     float(qp.qpd_timing or 0) if qp.qpd_timing and str(qp.qpd_timing).replace('.','',1).isdigit() else 0,
                "course_title": course.crs_title if course else "",
                "course_code":  course.crs_code  if course else "",
                # Existing nested structure preserved unchanged
                "units":        units_by_qpd.get(qp.qpd_id, []),
            })

        return APIResponse(status=True, message="QP fetched successfully", data=data)
    except Exception as e:
        return JSONResponse(status_code=200, content={"status": False, "message": f"Failed to fetch QP data: {str(e)}"})


# POST /marks — unchanged
@router.post("/marks", response_model=APIResponse)
def save_marks(payload: MarksInputData, db: Session = Depends(get_db)):
    try:
        student = db.query(CudosSuStudentStakeholderDetails).filter(
            CudosSuStudentStakeholderDetails.ssd_id == payload.student_id
        ).first()

        if not student:
            return JSONResponse(
                status_code=200,
                content={"status": False, "message": f"Student with ID {payload.student_id} not found"}
            )

        student_usn  = student.student_usn
        student_name = f"{student.first_name or ''} {student.last_name or ''}".strip()

        question = db.query(QPMainQuestionDefinition).filter(
            QPMainQuestionDefinition.qp_mq_id == payload.question_id
        ).first()

        if not question:
            return JSONResponse(
                status_code=200,
                content={"status": False, "message": f"Question with ID {payload.question_id} not found"}
            )

        question_max_marks = float(question.qp_subq_marks) if question.qp_subq_marks is not None else 0.0

        if payload.obtained_marks > question_max_marks:
            return JSONResponse(
                status_code=200,
                content={
                    "status": False,
                    "message": f"Obtained marks cannot exceed maximum marks for this question (max: {question_max_marks})"
                }
            )

        unit = db.query(QPUnitDefinition).filter(
            QPUnitDefinition.qpd_unitd_id == question.qp_unitd_id
        ).first()

        if unit:
            all_units      = db.query(QPUnitDefinition).filter(QPUnitDefinition.qpd_id == unit.qpd_id).all()
            all_unit_ids   = [u.qpd_unitd_id for u in all_units]
            all_questions  = db.query(QPMainQuestionDefinition).filter(
                QPMainQuestionDefinition.qp_unitd_id.in_(all_unit_ids)
            ).all()
            all_question_ids = [q.qp_mq_id for q in all_questions]
            total_qp_max   = sum(float(q.qp_subq_marks or 0) for q in all_questions)

            existing_marks = db.query(CudosStudentAssessment).filter(
                CudosStudentAssessment.student_usn == student_usn,
                CudosStudentAssessment.qp_mq_id.in_(all_question_ids)
            ).all()

            current_total  = sum(
                float(m.secured_marks or 0) for m in existing_marks
                if m.qp_mq_id != payload.question_id
            )
            projected_total = current_total + payload.obtained_marks

            if projected_total > total_qp_max:
                return JSONResponse(
                    status_code=200,
                    content={
                        "status": False,
                        "message": f"Total obtained marks exceed allowed QP marks (max: {total_qp_max}, projected total: {projected_total})"
                    }
                )

        existing = db.query(CudosStudentAssessment).filter(
            CudosStudentAssessment.student_usn == student_usn,
            CudosStudentAssessment.qp_mq_id == payload.question_id
        ).first()

        if existing:
            existing.secured_marks = payload.obtained_marks
            existing.modified_by   = payload.student_id
            existing.modify_date   = datetime.now()
            db.commit()
            return APIResponse(status=True, message="Marks updated successfully", data=[])
        else:
            db.add(CudosStudentAssessment(
                qp_mq_id=payload.question_id,
                student_usn=student_usn,
                student_name=student_name,
                secured_marks=payload.obtained_marks,
                status_flag=1,
                modified_by=payload.student_id,
                modify_date=datetime.now()
            ))
            db.commit()
            return APIResponse(status=True, message="Marks saved successfully", data=[])

    except Exception as e:
        db.rollback()
        return JSONResponse(status_code=200, content={"status": False, "message": "Failed to save marks"})


# POST /save-marks — unchanged
@router.post("/save-marks", response_model=APIResponse)
def save_marks_upsert(payload: SaveMarksInputData, db: Session = Depends(get_db)):
    try:
        student = db.query(CudosSuStudentStakeholderDetails).filter(
            CudosSuStudentStakeholderDetails.ssd_id == payload.student_id
        ).first()

        if not student:
            return JSONResponse(
                status_code=200,
                content={"status": False, "message": f"Student with ID {payload.student_id} not found"}
            )

        student_usn  = student.student_usn
        student_name = f"{student.first_name or ''} {student.last_name or ''}".strip()

        question = db.query(QPMainQuestionDefinition).filter(
            QPMainQuestionDefinition.qp_mq_id == payload.question_id
        ).first()

        if not question:
            return JSONResponse(
                status_code=200,
                content={"status": False, "message": f"Question with ID {payload.question_id} not found"}
            )

        question_max_marks = float(question.qp_subq_marks) if question.qp_subq_marks is not None else 0.0

        if payload.obtained_marks > question_max_marks:
            return JSONResponse(
                status_code=200,
                content={
                    "status": False,
                    "message": f"Obtained marks cannot exceed maximum marks for this question (max: {question_max_marks})"
                }
            )

        existing = db.query(CudosStudentAssessment).filter(
            CudosStudentAssessment.student_usn == student_usn,
            CudosStudentAssessment.qp_mq_id == payload.question_id
        ).first()

        if existing:
            existing.secured_marks = payload.obtained_marks
            existing.modify_date   = datetime.now()
            db.commit()
            return APIResponse(status=True, message="Marks updated successfully", data=[])
        else:
            db.add(CudosStudentAssessment(
                qp_mq_id=payload.question_id,
                student_usn=student_usn,
                student_name=student_name,
                secured_marks=payload.obtained_marks,
                status_flag=1,
                modify_date=datetime.now()
            ))
            db.commit()
            return APIResponse(status=True, message="Marks saved successfully", data=[])

    except Exception as e:
        db.rollback()
        return JSONResponse(status_code=200, content={"status": False, "message": "Failed to save marks"})


# GET /calculate-marks — unchanged
@router.get("/calculate-marks", response_model=APIResponse)
def calculate_marks(
    student_id: int,
    qp_id: int,
    db: Session = Depends(get_db)
):
    """
    Calculate occasion marks, total CIA marks, and final marks for a student.
    """
    try:
        student = db.query(CudosSuStudentStakeholderDetails).filter(
            CudosSuStudentStakeholderDetails.ssd_id == student_id
        ).first()

        if not student:
            return JSONResponse(
                status_code=200,
                content={"status": False, "message": f"Student with ID {student_id} not found"}
            )

        student_usn = student.student_usn
        units       = db.query(QPUnitDefinition).filter(QPUnitDefinition.qpd_id == qp_id).all()

        if not units:
            return JSONResponse(
                status_code=200,
                content={"status": False, "message": f"No units found for QP ID {qp_id}"}
            )

        unit_ids      = [u.qpd_unitd_id for u in units]
        all_questions = db.query(QPMainQuestionDefinition).filter(
            QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids)
        ).all()
        question_ids  = [q.qp_mq_id for q in all_questions]
        total_qp_max  = sum(float(q.qp_subq_marks or 0) for q in all_questions)

        qp_marks = db.query(CudosStudentAssessment).filter(
            CudosStudentAssessment.student_usn == student_usn,
            CudosStudentAssessment.qp_mq_id.in_(question_ids)
        ).all()

        question_max_map = {q.qp_mq_id: float(q.qp_subq_marks or 0) for q in all_questions}
        for mark in qp_marks:
            max_allowed = question_max_map.get(mark.qp_mq_id, 0)
            if mark.secured_marks is not None and float(mark.secured_marks) > max_allowed:
                return JSONResponse(
                    status_code=200,
                    content={"status": False, "message": "Invalid marks data: a question mark exceeds its maximum"}
                )

        occasion_marks    = sum(float(m.secured_marks or 0) for m in qp_marks)
        all_student_marks = db.query(CudosStudentAssessment).filter(
            CudosStudentAssessment.student_usn == student_usn
        ).all()
        total_cia = sum(float(m.secured_marks or 0) for m in all_student_marks)

        final_marks = 0.0
        ao = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.qpd_id == qp_id
        ).first()

        if ao and total_qp_max > 0:
            final_marks = round((occasion_marks / total_qp_max) * float(ao.max_marks), 2)

        return APIResponse(
            status=True,
            message="Calculation completed successfully",
            data=[{
                "occasion_marks": occasion_marks,
                "total_cia":      total_cia,
                "final_marks":    final_marks
            }]
        )

    except Exception as e:
        return JSONResponse(status_code=200, content={"status": False, "message": "Calculation failed"})


# ─────────────────────────────────────────────────────────────────────────────
# FIX 4: GET /attainment-data
# Added:
#   usn           → student_usn (renamed field — frontend reads "student_usn" now)
#   student_name  → from CudosStudentAssessment.student_name
#   secured_marks → alias for obtained_marks (legacy alias)
#   qp_id         → traced via qp_mq_id → QPMainQuestionDefinition → QPUnitDefinition
#                   → QPDefinition.qpd_id
#   ao_id         → from IEMSAssessmentOccasions (linked via qpd_id)
#   question_no   → composed from qp_mq_code + qp_subq_code
#   bloom_level   → from QPMappingDefinition (entity_id == 3)
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/attainment-data", response_model=APIResponse)
def get_attainment_data(db: Session = Depends(get_db)):
    """
    Fetch student marks data for CO/PO attainment and import review.
    """
    try:
        assessments = db.query(CudosStudentAssessment).all()
        if not assessments:
            return APIResponse(status=True, message="Attainment data fetched successfully", data=[])

        all_mq_ids = list({a.qp_mq_id for a in assessments if a.qp_mq_id})

        # ── Build question metadata map ───────────────────────────────────────
        questions   = db.query(QPMainQuestionDefinition).filter(
            QPMainQuestionDefinition.qp_mq_id.in_(all_mq_ids)
        ).all()

        question_meta = {}
        for q in questions:
            question_meta[q.qp_mq_id] = {
                "max_marks":   float(q.qp_subq_marks) if q.qp_subq_marks is not None else 0.0,
                "question_no": f"{q.qp_mq_code or ''}{q.qp_subq_code or ''}".strip() or str(q.qp_mq_id),
                "unit_id":     q.qp_unitd_id,
            }

        # ── Build unit → QPDefinition (qp_id) map ────────────────────────────
        unit_ids   = list({q["unit_id"] for q in question_meta.values() if q["unit_id"]})
        units_qs   = db.query(QPUnitDefinition).filter(
            QPUnitDefinition.qpd_unitd_id.in_(unit_ids)
        ).all()
        unit_to_qpd = {u.qpd_unitd_id: u.qpd_id for u in units_qs}

        # ── Build qp_id → ao_id map via IEMSAssessmentOccasions ──────────────
        all_qpd_ids  = list(set(unit_to_qpd.values()))
        occasions_qs = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.qpd_id.in_(all_qpd_ids)
        ).all() if all_qpd_ids else []
        qpd_to_ao = {}
        for ao in occasions_qs:
            if ao.qpd_id not in qpd_to_ao:
                qpd_to_ao[ao.qpd_id] = ao.ao_id
            if ao.mte_flag:                    # prefer MTE occasion
                qpd_to_ao[ao.qpd_id] = ao.ao_id

        # ── Build CO mapping: qp_mq_id → primary CO code ─────────────────────
        co_mappings = db.query(QPMappingDefinition).filter(
            QPMappingDefinition.qp_mq_id.in_(all_mq_ids),
            QPMappingDefinition.entity_id == 1
        ).all()
        clos = {
            row.clo_id: row.clo_code or f"CO{row.clo_id}"
            for row in db.query(CudosClo.clo_id, CudosClo.clo_code).all()
        }
        question_co_map = {}
        for m in co_mappings:
            if m.qp_mq_id not in question_co_map and m.actual_mapped_id in clos:
                question_co_map[m.qp_mq_id] = {
                    "co_id":   m.actual_mapped_id,
                    "co_code": clos[m.actual_mapped_id],
                }

        # ── Build Bloom level mapping: qp_mq_id → bloom label ────────────────
        bloom_mappings = db.query(QPMappingDefinition).filter(
            QPMappingDefinition.qp_mq_id.in_(all_mq_ids),
            QPMappingDefinition.entity_id == 3
        ).all()
        blooms = {b.bloom_id: f"L{b.bloom_id}" for b in db.query(BloomLevel).all()}
        question_bloom_map = {}
        for m in bloom_mappings:
            if m.qp_mq_id not in question_bloom_map and m.actual_mapped_id in blooms:
                question_bloom_map[m.qp_mq_id] = blooms[m.actual_mapped_id]

        # ── Build response ────────────────────────────────────────────────────
        data = []
        for a in assessments:
            if not a.qp_mq_id:
                continue

            meta        = question_meta.get(a.qp_mq_id, {})
            unit_id     = meta.get("unit_id")
            qpd_id      = unit_to_qpd.get(unit_id) if unit_id else None
            ao_id       = qpd_to_ao.get(qpd_id) if qpd_id else None
            co_info     = question_co_map.get(a.qp_mq_id, {})
            bloom_level = question_bloom_map.get(a.qp_mq_id, "NA")
            obtained    = float(a.secured_marks) if a.secured_marks is not None else None

            data.append({
                # FIX: frontend reads "student_usn" directly
                "student_usn":  a.student_usn,
                # FIX: added student_name (was missing — caused name to show as USN)
                "student_name": a.student_name or a.student_usn or "",
                "question_id":  a.qp_mq_id,
                # FIX: added question_no for proper column display
                "question_no":  meta.get("question_no"),
                "obtained_marks": obtained,
                # Alias kept for any legacy consumer
                "secured_marks":  obtained,
                "max_marks":    meta.get("max_marks", 0.0),
                # FIX: added qp_id for occasion-level filtering on review page
                "qp_id":        qpd_id,
                # FIX: added ao_id for occasion-level filtering on review page
                "ao_id":        ao_id,
                # FIX: co_id kept as integer, plus co_code string for display
                "co_id":        co_info.get("co_id"),
                "co_code":      co_info.get("co_code"),
                # FIX: added bloom_level (was missing — showed "NA" always)
                "bloom_level":  bloom_level,
            })

        return APIResponse(status=True, message="Attainment data fetched successfully", data=data)

    except Exception as e:
        return JSONResponse(status_code=200, content={"status": False, "message": f"Failed to fetch attainment data: {str(e)}"})


# ─────────────────────────────────────────────────────────────────────────────
# GET /occasions
# Returns MTE assessment occasions for a specific course from
# iems_assessment_occasions, with per-occasion upload status.
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/occasions", response_model=APIResponse)
def get_occasions_for_course(
    crs_id: int = Query(..., description="Course ID (iems_courses.crs_id)"),
    academic_batch_id: Optional[int] = Query(None, description="Optional academic batch filter"),
    semester_id: Optional[int] = Query(None, description="Optional semester filter"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Fetch MTE assessment occasions for a given course.
    Each occasion includes its assessment type (QP or Rubrics),
    max marks, whether a QP is defined, and upload status.
    """
    try:
        # ── Build base query ──────────────────────────────────────────────
        query = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.crs_id == crs_id,
            IEMSAssessmentOccasions.status == 1,
        )

        if academic_batch_id is not None:
            query = query.filter(IEMSAssessmentOccasions.academic_batch_id == academic_batch_id)
        if semester_id is not None:
            query = query.filter(IEMSAssessmentOccasions.semester_id == semester_id)

        # Prefer MTE-flagged occasions; if none exist, return all for the course
        mte_occasions = query.filter(IEMSAssessmentOccasions.mte_flag == True).order_by(
            IEMSAssessmentOccasions.ao_sl_no
        ).all()

        if not mte_occasions:
            mte_occasions = query.order_by(IEMSAssessmentOccasions.ao_sl_no).all()

        if not mte_occasions:
            return APIResponse(status=True, message="No occasions found for this course", data=[])

        # ── Determine upload status per occasion ──────────────────────────
        ao_ids = [ao.ao_id for ao in mte_occasions]
        uploaded_ao_ids_rows = (
            db.query(CudosStudentAssessmentTotalmarks.ao_id)
            .filter(CudosStudentAssessmentTotalmarks.ao_id.in_(ao_ids))
            .distinct()
            .all()
        )
        uploaded_ao_set = {row.ao_id for row in uploaded_ao_ids_rows}

        # ── Build response ────────────────────────────────────────────────
        data = []
        for idx, ao in enumerate(mte_occasions, start=1):
            # Assessment type: QP if a qpd_id is linked, else Rubrics
            has_qp = ao.qpd_id is not None and ao.qpd_id > 0
            assessment_type = "QP" if has_qp else "Rubrics"

            # Per-occasion upload status
            if ao.ao_id in uploaded_ao_set:
                upload_status = "Completed"
            else:
                upload_status = "Pending"

            data.append({
                "ao_id":           ao.ao_id,
                "sl_no":           idx,
                "description":     ao.ao_name,
                "assessment_type": assessment_type,
                "max_marks":       float(ao.max_marks) if ao.max_marks is not None else 0.0,
                "qpd_id":          ao.qpd_id,
                "qp_defined":      has_qp,
                "upload_status":   upload_status,
                # Fields used by frontend MteOccasion type
                "occasion_id":     str(ao.ao_id),
                "type":            assessment_type,
                "maxMarks":        float(ao.max_marks) if ao.max_marks is not None else 0.0,
                "crs_id":          ao.crs_id,
                "course_id":       ao.crs_id,
                "qp_id":           ao.qpd_id,
            })

        return APIResponse(status=True, message="Occasions fetched successfully", data=data)

    except Exception as e:
        return JSONResponse(
            status_code=200,
            content={"status": False, "message": f"Failed to fetch occasions: {str(e)}"}
        )


# ─────────────────────────────────────────────────────────────────────────────
# GET /occasion-qp-details
# Returns the full Question Paper structure for a single assessment occasion,
# including question-level CO, Bloom, and PI mappings.
# Used by the "View QP" modal (QPDetailsModal.tsx).
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/occasion-qp-details", response_model=APIResponse)
def get_occasion_qp_details(
    ao_id: int = Query(..., description="Assessment Occasion ID (iems_assessment_occasions.ao_id)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Fetch the detailed Question Paper for a specific MTE occasion.
    Returns questions with CO mappings, Bloom levels, PI codes,
    plus QP metadata (duration, max marks, course info).
    """
    try:
        # ── 1. Look up the occasion ──────────────────────────────────────
        ao = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.ao_id == ao_id
        ).first()

        if not ao:
            return APIResponse(status=True, message="Occasion not found", data=[])

        if not ao.qpd_id:
            return APIResponse(status=True, message="No QP defined for this occasion", data=[])

        # ── 2. Fetch the QPDefinition ────────────────────────────────────
        qp = db.query(QPDefinition).filter(
            QPDefinition.qpd_id == ao.qpd_id
        ).first()

        if not qp:
            return APIResponse(status=True, message="QP definition not found", data=[])

        # ── 3. Fetch course info ─────────────────────────────────────────
        course = None
        if qp.crs_id:
            course = db.query(IEMSCourses).filter(
                IEMSCourses.crs_id == qp.crs_id
            ).first()

        # ── 4. Fetch units for this QP ───────────────────────────────────
        units = db.query(QPUnitDefinition).filter(
            QPUnitDefinition.qpd_id == qp.qpd_id
        ).order_by(QPUnitDefinition.qpd_unitd_id).all()

        if not units:
            return APIResponse(
                status=True,
                message="QP has no units/sections",
                data=[{
                    "qp_id":        qp.qpd_id,
                    "ao_id":        ao.ao_id,
                    "duration":     float(qp.qpd_timing or 0) if qp.qpd_timing and str(qp.qpd_timing).replace('.', '', 1).isdigit() else 0,
                    "max_marks":    float(ao.max_marks) if ao.max_marks else float(qp.qpd_max_marks or 0),
                    "course_title": course.crs_title if course else "",
                    "course_code":  course.crs_code if course else "",
                    "units":        [],
                }]
            )

        unit_ids = [u.qpd_unitd_id for u in units]

        # ── 5. Fetch all questions for these units ───────────────────────
        questions = db.query(QPMainQuestionDefinition).filter(
            QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids)
        ).order_by(QPMainQuestionDefinition.qp_mq_id).all()

        all_mq_ids = [q.qp_mq_id for q in questions]

        # ── 6. Fetch all mappings for these questions ────────────────────
        mappings = []
        if all_mq_ids:
            mappings = db.query(QPMappingDefinition).filter(
                QPMappingDefinition.qp_mq_id.in_(all_mq_ids)
            ).all()

        # ── 7. Build lookup maps ─────────────────────────────────────────
        # CO/CLO lookup
        clos = {
            row.clo_id: row.clo_code or f"CO{row.clo_id}"
            for row in db.query(CudosClo.clo_id, CudosClo.clo_code).all()
        }

        # Bloom level lookup
        blooms = {}
        for b in db.query(BloomLevel).all():
            blooms[b.bloom_id] = b.level or f"L{b.bloom_id}"

        # Group mappings by question
        # entity_id: 11 = CO/CLO, 23 = Bloom Level, 2 = PI Code
        mq_mappings = defaultdict(lambda: {"co": [], "bloom": [], "pi": []})
        for m in mappings:
            if not m.qp_mq_id:
                continue
            if m.entity_id == 11 and m.actual_mapped_id in clos:
                mq_mappings[m.qp_mq_id]["co"].append(clos[m.actual_mapped_id])
            elif m.entity_id == 2:
                # PI code — look up the measure/PI label
                pi_label = f"P{m.actual_mapped_id}"
                mq_mappings[m.qp_mq_id]["pi"].append(pi_label)
            elif m.entity_id == 23 and m.actual_mapped_id in blooms:
                mq_mappings[m.qp_mq_id]["bloom"].append(blooms[m.actual_mapped_id])

        # ── 8. Build questions by unit ───────────────────────────────────
        questions_by_unit = defaultdict(list)
        for q in questions:
            if q.qp_unitd_id:
                q_maps = mq_mappings[q.qp_mq_id]
                questions_by_unit[q.qp_unitd_id].append({
                    "question_id":   q.qp_mq_id,
                    "question_no":   f"{q.qp_mq_code or ''}{q.qp_subq_code or ''}".strip() or None,
                    "question_text": q.qp_content,
                    "max_marks":     float(q.qp_subq_marks) if q.qp_subq_marks is not None else 0.0,
                    "co_mappings":   sorted(set(q_maps["co"])),
                    "bloom_levels":  sorted(set(q_maps["bloom"])),
                    "pi_codes":      sorted(set(q_maps["pi"])),
                })

        # ── 9. Build units list ──────────────────────────────────────────
        units_data = []
        for u in units:
            units_data.append({
                "unit_id":   u.qpd_unitd_id,
                "unit_name": u.qp_unit_code,
                "questions": questions_by_unit.get(u.qpd_unitd_id, []),
            })

        # ── 10. Build final response ────────────────────────────────────
        duration_raw = qp.qpd_timing
        duration = 0
        if duration_raw:
            dur_str = str(duration_raw).strip()
            if dur_str.replace('.', '', 1).isdigit():
                duration = float(dur_str)

        qp_data = {
            "qp_id":        qp.qpd_id,
            "ao_id":        ao.ao_id,
            "duration":     duration,
            "max_marks":    float(ao.max_marks) if ao.max_marks else float(qp.qpd_max_marks or 0),
            "course_title": course.crs_title if course else "",
            "course_code":  course.crs_code if course else "",
            "description":  ao.ao_name,
            "crs_id":       qp.crs_id,
            "units":        units_data,
        }

        return APIResponse(status=True, message="QP details fetched successfully", data=[qp_data])

    except Exception as e:
        return JSONResponse(
            status_code=200,
            content={"status": False, "message": f"Failed to fetch QP details: {str(e)}"}
        )


# ─────────────────────────────────────────────────────────────────────────────
# GET /download-template
#
# Generates and streams an Excel (.xlsx) template pre-filled with the
# enrolled students for a given occasion (ao_id).
# Columns: student_usn | student_name | 1(max) | 2(max) … | total_marks(max)
#
# The user downloads this, fills in the marks, then uploads via /import-marks.
# ─────────────────────────────────────────────────────────────────────────────
from fastapi.responses import StreamingResponse
import io

@router.get("/download-template")
def download_marks_template(
    ao_id: int = Query(..., description="Assessment Occasion ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Download an Excel template pre-filled with enrolled students and
    question columns (with max marks) for the given MTE occasion.
    """
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        # ── 1. Load the occasion ────────────────────────────────────────
        ao = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.ao_id == ao_id
        ).first()
        if not ao:
            return JSONResponse(status_code=200, content={"status": False, "message": "Occasion not found"})

        # ── 2. Load questions for this occasion's QP ────────────────────
        questions = []
        if ao.qpd_id:
            units = db.query(QPUnitDefinition).filter(
                QPUnitDefinition.qpd_id == ao.qpd_id
            ).order_by(QPUnitDefinition.qpd_unitd_id).all()

            if units:
                unit_ids = [u.qpd_unitd_id for u in units]
                qs = db.query(QPMainQuestionDefinition).filter(
                    QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids)
                ).order_by(QPMainQuestionDefinition.qp_mq_id).all()
                questions = qs

        # ── 3. Load enrolled students ───────────────────────────────────
        students_q = db.query(CudosSuStudentStakeholderDetails).filter(
            CudosSuStudentStakeholderDetails.status_active == 1
        )
        if ao.academic_batch_id:
            students_q = students_q.filter(
                CudosSuStudentStakeholderDetails.academic_batch_id == ao.academic_batch_id
            )
        students = students_q.order_by(
            CudosSuStudentStakeholderDetails.student_usn
        ).all()

        # ── 4. Build Excel workbook ─────────────────────────────────────
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "MTE Marks"

        # Styles
        header_font   = Font(bold=True, color="FFFFFF", size=11)
        header_fill   = PatternFill("solid", fgColor="2E75B6")
        locked_fill   = PatternFill("solid", fgColor="D9E1F2")
        center_align  = Alignment(horizontal="center", vertical="center", wrap_text=True)
        thin_border   = Border(
            left=Side(style="thin"), right=Side(style="thin"),
            top=Side(style="thin"), bottom=Side(style="thin"),
        )

        # ── Build header row ──────────────────────────────────────────
        headers = ["student_usn", "student_name"]
        q_max_map = {}  # col_index → max_marks
        for i, q in enumerate(questions, start=1):
            max_m = float(q.qp_subq_marks) if q.qp_subq_marks is not None else 0.0
            label = f"{i}({max_m:.2f})"
            headers.append(label)
            q_max_map[len(headers) - 1] = max_m  # 0-based col index within headers

        total_max = sum(q_max_map.values())
        headers.append(f"total_marks({total_max:.2f})")

        for col_idx, h in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col_idx, value=h)
            cell.font        = header_font
            cell.fill        = header_fill
            cell.alignment   = center_align
            cell.border      = thin_border
            ws.column_dimensions[cell.column_letter].width = max(18, len(h) + 4)

        # ── Fill student rows ──────────────────────────────────────────
        for row_idx, std in enumerate(students, start=2):
            full_name = f"{std.first_name or ''} {std.last_name or ''}".strip()
            row_data  = [std.student_usn or "", full_name]

            # Pre-load existing marks for this student & occasion (if any)
            existing_map = {}
            if ao.qpd_id and questions:
                all_mq_ids = [q.qp_mq_id for q in questions]
                ex_records = db.query(CudosStudentAssessment).filter(
                    CudosStudentAssessment.student_usn == std.student_usn,
                    CudosStudentAssessment.qp_mq_id.in_(all_mq_ids),
                ).all()
                existing_map = {r.qp_mq_id: r.secured_marks for r in ex_records}

            for q in questions:
                val = existing_map.get(q.qp_mq_id)
                row_data.append(float(val) if val is not None else None)

            # total_marks formula
            if len(questions) > 0:
                q_start_col = 3                     # column C (1-indexed)
                q_end_col   = 2 + len(questions)    # last question column
                sc = ws.cell(row=row_idx, column=q_start_col).column_letter
                ec = ws.cell(row=row_idx, column=q_end_col).column_letter
                row_data.append(f"=SUM({sc}{row_idx}:{ec}{row_idx})")
            else:
                row_data.append(0)

            for col_idx, val in enumerate(row_data, start=1):
                cell = ws.cell(row=row_idx, column=col_idx, value=val)
                cell.border    = thin_border
                cell.alignment = Alignment(vertical="center")
                # Shade the locked columns (USN, Name, total_marks)
                if col_idx <= 2 or col_idx == len(headers):
                    cell.fill = locked_fill

        ws.row_dimensions[1].height = 30
        ws.freeze_panes = "C2"  # Freeze USN + Name columns

        # ── Stream the file ────────────────────────────────────────────
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        safe_name = (ao.ao_name or f"occasion_{ao_id}").replace("/", "_").replace("\\", "_")
        filename  = f"mte_{safe_name}_{ao_id}.xlsx"

        return StreamingResponse(
            buffer,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename=\"{filename}\""},
        )

    except ImportError:
        return JSONResponse(
            status_code=500,
            content={"status": False, "message": "openpyxl library not installed on server."}
        )
    except Exception as e:
        return JSONResponse(status_code=200, content={"status": False, "message": f"Failed to generate template: {str(e)}"})


# ─────────────────────────────────────────────────────────────────────────────
# POST /import-marks
#
# Accepts an uploaded XLS/XLSX file (matching the /download-template format),
# parses each student row, and upserts marks into cudos_student_assessment.
# Also updates / creates a total-marks record in cudos_student_assessment_totalmarks.
# ─────────────────────────────────────────────────────────────────────────────
from fastapi import UploadFile, File, Form

@router.post("/import-marks", response_model=APIResponse)
async def import_marks_from_file(
    ao_id: int = Form(..., description="Assessment Occasion ID"),
    file: UploadFile = File(..., description="Excel file (.xlsx / .xls)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Parse and save student marks from an uploaded Excel file.
    The file format must match the template produced by GET /download-template.
    """
    try:
        import openpyxl

        # ── 1. Load occasion ────────────────────────────────────────────
        ao = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.ao_id == ao_id
        ).first()
        if not ao:
            return JSONResponse(status_code=200, content={"status": False, "message": "Occasion not found"})

        if not ao.qpd_id:
            return JSONResponse(status_code=200, content={"status": False, "message": "No QP defined for this occasion"})

        # ── 2. Load QP questions in order ──────────────────────────────
        units = db.query(QPUnitDefinition).filter(
            QPUnitDefinition.qpd_id == ao.qpd_id
        ).order_by(QPUnitDefinition.qpd_unitd_id).all()

        if not units:
            return JSONResponse(status_code=200, content={"status": False, "message": "QP has no questions defined"})

        unit_ids  = [u.qpd_unitd_id for u in units]
        questions = db.query(QPMainQuestionDefinition).filter(
            QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids)
        ).order_by(QPMainQuestionDefinition.qp_mq_id).all()

        num_questions = len(questions)
        if num_questions == 0:
            return JSONResponse(status_code=200, content={"status": False, "message": "No questions found for this QP"})

        # ── 3. Parse the uploaded file ──────────────────────────────────
        contents = await file.read()
        wb = openpyxl.load_workbook(filename=io.BytesIO(contents), data_only=True)
        ws = wb.active

        rows = list(ws.iter_rows(values_only=True))
        if len(rows) < 2:
            return JSONResponse(status_code=200, content={"status": False, "message": "File has no data rows"})

        header_row = rows[0]
        # Columns: [0]=student_usn, [1]=student_name, [2..num_q+1]=marks, last=total_marks
        # We read exactly num_questions question columns starting at index 2
        data_rows = rows[1:]

        saved_count   = 0
        skipped_count = 0
        errors        = []

        qp_def = db.query(QPDefinition).filter(QPDefinition.qpd_id == ao.qpd_id).first()

        for row_num, row in enumerate(data_rows, start=2):
            if not row or not row[0]:
                continue

            student_usn  = str(row[0]).strip() if row[0] else None
            student_name = str(row[1]).strip() if len(row) > 1 and row[1] else ""

            if not student_usn:
                continue

            # Validate student exists
            student = db.query(CudosSuStudentStakeholderDetails).filter(
                CudosSuStudentStakeholderDetails.student_usn == student_usn,
                CudosSuStudentStakeholderDetails.status_active == 1,
            ).first()
            if not student:
                errors.append(f"Row {row_num}: Student USN '{student_usn}' not found — skipped")
                skipped_count += 1
                continue

            total_student_marks = 0.0
            student_saved = True

            for q_idx, q in enumerate(questions):
                col_idx = 2 + q_idx  # 0-based index in the header row
                raw_val = row[col_idx] if col_idx < len(row) else None

                if raw_val is None or raw_val == "":
                    continue  # skip blank cells

                try:
                    mark_value = float(raw_val)
                except (ValueError, TypeError):
                    errors.append(f"Row {row_num}, Q{q_idx+1}: Invalid mark value '{raw_val}' — skipped")
                    student_saved = False
                    continue

                q_max = float(q.qp_subq_marks) if q.qp_subq_marks is not None else 0.0
                if mark_value < 0:
                    errors.append(f"Row {row_num}, Q{q_idx+1}: Negative marks not allowed — skipped")
                    student_saved = False
                    continue
                if mark_value > q_max:
                    errors.append(f"Row {row_num}, Q{q_idx+1}: Marks {mark_value} exceed max {q_max} — clamped")
                    mark_value = q_max

                total_student_marks += mark_value

                # UPSERT into cudos_student_assessment
                existing = db.query(CudosStudentAssessment).filter(
                    CudosStudentAssessment.student_usn == student_usn,
                    CudosStudentAssessment.qp_mq_id == q.qp_mq_id,
                ).first()

                if existing:
                    existing.secured_marks = mark_value
                    existing.total_marks   = q_max
                    existing.student_name  = student_name
                    existing.modified_by   = 1
                    existing.modify_date   = datetime.now()
                else:
                    new_record = CudosStudentAssessment(
                        qp_mq_id      = q.qp_mq_id,
                        student_usn   = student_usn,
                        student_name  = student_name,
                        secured_marks = mark_value,
                        total_marks   = q_max,
                        qp_mq_code    = q.qp_mq_code,
                        qp_subq_code  = q.qp_subq_code,
                        status_flag   = 1,
                        modified_by   = 1,
                        modify_date   = datetime.now(),
                    )
                    db.add(new_record)

                saved_count += 1

            # UPSERT into cudos_student_assessment_totalmarks
            if student_saved and qp_def:
                total_rec = db.query(CudosStudentAssessmentTotalmarks).filter(
                    CudosStudentAssessmentTotalmarks.student_usn == student_usn,
                    CudosStudentAssessmentTotalmarks.ao_id == ao_id,
                    CudosStudentAssessmentTotalmarks.qpd_id == ao.qpd_id,
                ).first()

                if total_rec:
                    total_rec.total_marks  = total_student_marks
                    total_rec.modified_by  = 1
                    total_rec.modify_date  = datetime.now().date()
                else:
                    new_total = CudosStudentAssessmentTotalmarks(
                        crs_id       = ao.crs_id,
                        ao_id        = ao_id,
                        qpd_id       = ao.qpd_id,
                        student_usn  = student_usn,
                        student_name = student_name,
                        total_marks  = total_student_marks,
                        created_by   = 1,
                        create_date  = datetime.now().date(),
                        modified_by  = 1,
                        modify_date  = datetime.now().date(),
                    )
                    db.add(new_total)

        db.commit()

        msg = f"Import complete: {saved_count} mark records saved."
        if skipped_count:
            msg += f" {skipped_count} students skipped."
        if errors:
            msg += f" {len(errors)} warnings."

        return APIResponse(
            status=True,
            message=msg,
            data=errors if errors else [],
        )

    except ImportError:
        return JSONResponse(
            status_code=500,
            content={"status": False, "message": "openpyxl library not installed on server."}
        )
    except Exception as e:
        db.rollback()
        return JSONResponse(status_code=200, content={"status": False, "message": f"Failed to import marks: {str(e)}"})


# ─────────────────────────────────────────────────────────────────────────────
# GET /view-marks
#
# Returns all imported student marks for a given occasion (ao_id).
# Each row in the response contains: student_usn, student_name,
# one entry per question (question_no, max_marks, secured_marks),
# and the total marks.
# Used by the "View" action on the Manage MTE Marks page (Image 5).
# ─────────────────────────────────────────────────────────────────────────────
@router.get("/view-marks", response_model=APIResponse)
def view_imported_marks(
    ao_id: int = Query(..., description="Assessment Occasion ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Fetch all student marks imported for a given MTE occasion.
    Returns a structured list: one row per student with per-question marks.
    """
    try:
        # ── 1. Load occasion ────────────────────────────────────────────
        ao = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.ao_id == ao_id
        ).first()
        if not ao:
            return APIResponse(status=True, message="Occasion not found", data=[])

        # ── 2. Load questions in order ──────────────────────────────────
        questions = []
        if ao.qpd_id:
            units = db.query(QPUnitDefinition).filter(
                QPUnitDefinition.qpd_id == ao.qpd_id
            ).order_by(QPUnitDefinition.qpd_unitd_id).all()
            if units:
                unit_ids  = [u.qpd_unitd_id for u in units]
                questions = db.query(QPMainQuestionDefinition).filter(
                    QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids)
                ).order_by(QPMainQuestionDefinition.qp_mq_id).all()

        mq_ids = [q.qp_mq_id for q in questions]

        # Build question meta lookup: qp_mq_id → { question_no, max_marks }
        q_meta = {}
        for i, q in enumerate(questions, start=1):
            q_meta[q.qp_mq_id] = {
                "question_no": f"{q.qp_mq_code or ''}{q.qp_subq_code or ''}".strip() or str(i),
                "seq_no":      i,
                "max_marks":   float(q.qp_subq_marks) if q.qp_subq_marks is not None else 0.0,
            }

        # ── 3. Load all assessment records for these questions ──────────
        if not mq_ids:
            return APIResponse(status=True, message="No questions defined for this occasion", data=[])

        assessment_rows = db.query(CudosStudentAssessment).filter(
            CudosStudentAssessment.qp_mq_id.in_(mq_ids)
        ).order_by(
            CudosStudentAssessment.student_usn,
            CudosStudentAssessment.qp_mq_id,
        ).all()

        # ── 4. Load total marks records for cross-reference ─────────────
        total_rows = db.query(CudosStudentAssessmentTotalmarks).filter(
            CudosStudentAssessmentTotalmarks.ao_id == ao_id,
        ).all()
        total_by_usn = {r.student_usn: float(r.total_marks or 0) for r in total_rows}

        # ── 5. Group marks by student ───────────────────────────────────
        student_marks: dict = {}
        for rec in assessment_rows:
            usn = rec.student_usn or ""
            if usn not in student_marks:
                student_marks[usn] = {
                    "student_usn":  usn,
                    "student_name": rec.student_name or usn,
                    "marks":        {},
                }
            student_marks[usn]["marks"][rec.qp_mq_id] = float(rec.secured_marks) if rec.secured_marks is not None else None

        # ── 6. Build structured response rows ───────────────────────────
        data = []
        for usn, sdata in student_marks.items():
            question_list = []
            computed_total = 0.0
            for q in questions:
                val = sdata["marks"].get(q.qp_mq_id)
                meta = q_meta[q.qp_mq_id]
                question_list.append({
                    "qp_mq_id":    q.qp_mq_id,
                    "question_no": meta["question_no"],
                    "seq_no":      meta["seq_no"],
                    "max_marks":   meta["max_marks"],
                    "secured_marks": val,
                })
                if val is not None:
                    computed_total += val

            data.append({
                "student_usn":   usn,
                "student_name":  sdata["student_name"],
                "total_marks":   total_by_usn.get(usn, computed_total),
                "ao_id":         ao_id,
                "questions":     question_list,
            })

        # Sort by USN
        data.sort(key=lambda x: x["student_usn"])

        return APIResponse(
            status=True,
            message=f"View marks fetched successfully. {len(data)} student(s) found.",
            data=data,
        )

    except Exception as e:
        return JSONResponse(
            status_code=200,
            content={"status": False, "message": f"Failed to fetch view marks: {str(e)}"}
        )


# ─────────────────────────────────────────────────────────────────────────────
# POST /upload-mte-excel
#
# Mirrors CCE's /upload-marks-excel pattern.
# Accepts an XLSX file, parses it SERVER-SIDE (solving the frontend's client-
# side CSV-only limitation), validates marks, and returns the full preview
# data WITHOUT writing to the database.
#
# Frontend shows: Upload → preview table → Accept / Cancel
# ─────────────────────────────────────────────────────────────────────────────
@router.post("/upload-mte-excel", response_model=APIResponse)
async def upload_mte_excel(
    ao_id: int = Form(..., description="Assessment Occasion ID"),
    file: UploadFile = File(..., description="Excel file (.xlsx / .xls)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Parse an uploaded Excel marks file for a specific MTE occasion.
    Returns preview data (students + per-question marks + validation remarks)
    WITHOUT persisting to database. Frontend should call /accept-mte-marks to save.
    """
    try:
        import openpyxl

        # ── 1. Load occasion + QP questions ─────────────────────────────
        ao = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.ao_id == ao_id
        ).first()
        if not ao:
            return JSONResponse(status_code=200, content={"status": False, "message": "Occasion not found"})

        if not ao.qpd_id:
            return JSONResponse(status_code=200, content={"status": False, "message": "No QP defined for this occasion"})

        units = db.query(QPUnitDefinition).filter(
            QPUnitDefinition.qpd_id == ao.qpd_id
        ).order_by(QPUnitDefinition.qpd_unitd_id).all()

        if not units:
            return JSONResponse(status_code=200, content={"status": False, "message": "QP has no questions defined"})

        unit_ids  = [u.qpd_unitd_id for u in units]
        questions = db.query(QPMainQuestionDefinition).filter(
            QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids)
        ).order_by(QPMainQuestionDefinition.qp_mq_id).all()

        if not questions:
            return JSONResponse(status_code=200, content={"status": False, "message": "No questions found for this QP"})

        # Build question list with max marks and CO/Bloom info
        # Fetch CO mappings for question labels
        all_mq_ids = [q.qp_mq_id for q in questions]
        co_mappings_rows = db.query(QPMappingDefinition).filter(
            QPMappingDefinition.qp_mq_id.in_(all_mq_ids),
            QPMappingDefinition.entity_id == 11,
        ).all()
        clos = {
            row.clo_id: row.clo_code or f"CO{row.clo_id}"
            for row in db.query(CudosClo.clo_id, CudosClo.clo_code).all()
        }
        bloom_mappings_rows = db.query(QPMappingDefinition).filter(
            QPMappingDefinition.qp_mq_id.in_(all_mq_ids),
            QPMappingDefinition.entity_id == 23,
        ).all()
        blooms = {b.bloom_id: b.level or f"L{b.bloom_id}" for b in db.query(BloomLevel).all()}

        # Per-question: co_codes list, bloom_level
        q_co_map   = defaultdict(list)
        q_bloom_map = {}
        for m in co_mappings_rows:
            if m.qp_mq_id and m.actual_mapped_id in clos:
                q_co_map[m.qp_mq_id].append(clos[m.actual_mapped_id])
        for m in bloom_mappings_rows:
            if m.qp_mq_id and m.actual_mapped_id in blooms and m.qp_mq_id not in q_bloom_map:
                q_bloom_map[m.qp_mq_id] = blooms[m.actual_mapped_id]

        question_meta = []
        for i, q in enumerate(questions, start=1):
            max_m = float(q.qp_subq_marks) if q.qp_subq_marks is not None else 0.0
            label = f"{i}({max_m:.2f})"
            question_meta.append({
                "key":         label,
                "question_no": i,
                "qp_mq_id":   q.qp_mq_id,
                "max_marks":  max_m,
                "cos":        sorted(set(q_co_map.get(q.qp_mq_id, []))),
                "bloom_level": q_bloom_map.get(q.qp_mq_id, "NA"),
            })

        # ── 2. Parse the Excel file ──────────────────────────────────────
        contents = await file.read()
        wb = openpyxl.load_workbook(filename=io.BytesIO(contents), data_only=True)
        ws = wb.active
        rows = list(ws.iter_rows(values_only=True))

        if len(rows) < 2:
            return JSONResponse(status_code=200, content={"status": False, "message": "File has no data rows"})

        data_rows = rows[1:]  # skip header

        # ── 3. Validate & build preview rows ─────────────────────────────
        preview_students = []
        all_remarks      = []

        for row_num, row in enumerate(data_rows, start=2):
            if not row or not row[0]:
                continue

            student_usn  = str(row[0]).strip() if row[0] else None
            student_name = str(row[1]).strip() if len(row) > 1 and row[1] else ""

            if not student_usn:
                continue

            # Check student exists (best-effort, no status_active filter to avoid
            # blocking valid students whose status may differ between environments)
            student_db = db.query(CudosSuStudentStakeholderDetails).filter(
                CudosSuStudentStakeholderDetails.student_usn == student_usn,
            ).first()

            row_remarks = []
            if not student_db:
                # Keep as a per-row remark (shows as red in the table)
                # but do NOT add to all_remarks so we don't block the import
                row_remarks.append(f"USN '{student_usn}' not found in system")

            marks_dict: dict = {}
            # Only parse question-mark columns (index 2 … 2+num_questions-1).
            # Skip the last column which is the auto-calculated total_marks.
            for q_idx, qm in enumerate(question_meta):
                col_idx = 2 + q_idx
                raw_val = row[col_idx] if col_idx < len(row) else None

                if raw_val is None or raw_val == "":
                    marks_dict[qm["key"]] = None
                    # Don't flag missing marks as errors in preview —
                    # user may leave blanks for questions not attempted
                    continue

                try:
                    mark_value = float(raw_val)
                except (ValueError, TypeError):
                    marks_dict[qm["key"]] = None
                    row_remarks.append(f"{qm['key']}: invalid value '{raw_val}'")
                    continue

                if mark_value < 0:
                    row_remarks.append(f"{qm['key']}: negative mark ({mark_value})")
                    mark_value = 0.0
                elif mark_value > qm["max_marks"]:
                    row_remarks.append(f"{qm['key']}: {mark_value} exceeds max {qm['max_marks']:.2f} — will be clamped")
                    mark_value = qm["max_marks"]

                marks_dict[qm["key"]] = mark_value

            preview_students.append({
                "usn":     student_usn,
                "name":    student_name if student_name else (
                    f"{student_db.first_name or ''} {student_db.last_name or ''}".strip() if student_db else student_usn
                ),
                "marks":   marks_dict,
                # Only marks-level errors (negative, exceed max) go into all_remarks
                # USN-not-found stays as a row-level remark only
                "remarks": "; ".join(row_remarks) if row_remarks else None,
            })

            # Only push marks-level errors to global remarks (not USN lookup warnings)
            marks_errors = [r for r in row_remarks if "not found in system" not in r]
            if marks_errors:
                all_remarks.extend([f"Row {row_num} ({student_usn}) — {r}" for r in marks_errors])

        return APIResponse(
            status=True,
            message=f"File parsed. {len(preview_students)} students found. {len(all_remarks)} remark(s).",
            data=[{
                "ao_id":     ao_id,
                "questions": question_meta,
                "students":  preview_students,
                "remarks":   all_remarks,
                "file_name": file.filename,
            }]
        )

    except ImportError:
        return JSONResponse(
            status_code=500,
            content={"status": False, "message": "openpyxl library not installed on server."}
        )
    except Exception as e:
        return JSONResponse(status_code=200, content={"status": False, "message": f"Failed to parse Excel: {str(e)}"})


# ─────────────────────────────────────────────────────────────────────────────
# POST /accept-mte-marks
#
# Mirrors CCE's /accept-marks-excel pattern.
# Receives the preview payload (students + marks) that was returned by
# /upload-mte-excel, then persists everything to the database.
# This is the "Accept .xls" button action in Image 4.
# ─────────────────────────────────────────────────────────────────────────────
from pydantic import BaseModel as _BaseModel
from typing import Dict as _Dict, List as _List, Optional as _Optional

class AcceptMarksStudentRow(_BaseModel):
    usn:     str
    name:    _Optional[str] = None
    marks:   _Dict[str, _Optional[float]] = {}

class AcceptMteMarksPayload(_BaseModel):
    ao_id:    int
    students: _List[AcceptMarksStudentRow]

@router.post("/accept-mte-marks", response_model=APIResponse)
def accept_mte_marks(
    payload: AcceptMteMarksPayload,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Persist parsed student marks from the upload preview to the database.
    Called when the user clicks 'Accept .xls' after reviewing the preview.
    Performs UPSERT on cudos_student_assessment and cudos_student_assessment_totalmarks.
    """
    try:
        ao = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.ao_id == payload.ao_id
        ).first()
        if not ao:
            return JSONResponse(status_code=200, content={"status": False, "message": "Occasion not found"})

        if not ao.qpd_id:
            return JSONResponse(status_code=200, content={"status": False, "message": "No QP for this occasion"})

        # Load questions in same order as download template
        units = db.query(QPUnitDefinition).filter(
            QPUnitDefinition.qpd_id == ao.qpd_id
        ).order_by(QPUnitDefinition.qpd_unitd_id).all()
        unit_ids  = [u.qpd_unitd_id for u in units]
        questions = db.query(QPMainQuestionDefinition).filter(
            QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids)
        ).order_by(QPMainQuestionDefinition.qp_mq_id).all()

        # Build key → question lookup (key = "1(25.00)", "2(25.00)" etc.)
        key_to_q: dict = {}
        for i, q in enumerate(questions, start=1):
            max_m = float(q.qp_subq_marks) if q.qp_subq_marks is not None else 0.0
            key   = f"{i}({max_m:.2f})"
            key_to_q[key] = q

        saved_count = 0
        errors      = []

        for srow in payload.students:
            usn          = srow.usn.strip()
            student_name = srow.name or usn
            total_marks  = 0.0

            for key, mark_value in srow.marks.items():
                if mark_value is None:
                    continue

                q = key_to_q.get(key)
                if not q:
                    # Try to match by sequential position prefix e.g. "1(...)"
                    pos_str = key.split("(")[0]
                    for k, qobj in key_to_q.items():
                        if k.split("(")[0] == pos_str:
                            q = qobj
                            break

                if not q:
                    errors.append(f"Question key '{key}' not found — skipped")
                    continue

                q_max       = float(q.qp_subq_marks) if q.qp_subq_marks is not None else 0.0
                mark_value  = min(max(float(mark_value), 0.0), q_max)
                total_marks += mark_value

                existing = db.query(CudosStudentAssessment).filter(
                    CudosStudentAssessment.student_usn == usn,
                    CudosStudentAssessment.qp_mq_id == q.qp_mq_id,
                ).first()

                if existing:
                    existing.secured_marks = mark_value
                    existing.total_marks   = q_max
                    existing.student_name  = student_name
                    existing.modified_by   = 1
                    existing.modify_date   = datetime.now()
                else:
                    db.add(CudosStudentAssessment(
                        qp_mq_id      = q.qp_mq_id,
                        student_usn   = usn,
                        student_name  = student_name,
                        secured_marks = mark_value,
                        total_marks   = q_max,
                        qp_mq_code    = q.qp_mq_code,
                        qp_subq_code  = q.qp_subq_code,
                        status_flag   = 1,
                        modified_by   = 1,
                        modify_date   = datetime.now(),
                    ))
                saved_count += 1

            # Upsert total marks
            total_rec = db.query(CudosStudentAssessmentTotalmarks).filter(
                CudosStudentAssessmentTotalmarks.student_usn == usn,
                CudosStudentAssessmentTotalmarks.ao_id == payload.ao_id,
                CudosStudentAssessmentTotalmarks.qpd_id == ao.qpd_id,
            ).first()
            if total_rec:
                total_rec.total_marks = total_marks
                total_rec.modified_by = 1
                total_rec.modify_date = datetime.now().date()
            else:
                db.add(CudosStudentAssessmentTotalmarks(
                    crs_id       = ao.crs_id,
                    ao_id        = payload.ao_id,
                    qpd_id       = ao.qpd_id,
                    student_usn  = usn,
                    student_name = student_name,
                    total_marks  = total_marks,
                    created_by   = 1,
                    create_date  = datetime.now().date(),
                    modified_by  = 1,
                    modify_date  = datetime.now().date(),
                ))

        db.commit()
        msg = f"Marks accepted and saved. {saved_count} record(s) written."
        if errors:
            msg += f" {len(errors)} skipped."
        return APIResponse(status=True, message=msg, data=errors if errors else [])

    except Exception as e:
        db.rollback()
        return JSONResponse(status_code=200, content={"status": False, "message": f"Failed to accept marks: {str(e)}"})


# ─────────────────────────────────────────────────────────────────────────────
# POST /discard-mte-marks
#
# Mirrors CCE's /discard-marks pattern.
# Called when the user clicks "Cancel" after reviewing the upload preview.
# Since no data was written during /upload-mte-excel, this is mostly a
# no-op confirmation endpoint — the frontend uses it to signal explicit
# cancellation and resets its local state.
# Optionally, if any partial records exist (from a previous partial accept),
# this can clean them up.
# ─────────────────────────────────────────────────────────────────────────────
class DiscardMarksPayload(_BaseModel):
    ao_id: int

@router.post("/discard-mte-marks", response_model=APIResponse)
def discard_mte_marks(
    payload: DiscardMarksPayload,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """
    Called when the user cancels the upload preview.
    Confirms the discard action — no DB records are modified
    since /upload-mte-excel is a preview-only endpoint.
    """
    try:
        ao = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.ao_id == payload.ao_id
        ).first()
        if not ao:
            return JSONResponse(status_code=200, content={"status": False, "message": "Occasion not found"})

        return APIResponse(
            status=True,
            message="Upload discarded. You can upload a new file.",
            data=[]
        )

    except Exception as e:
        return JSONResponse(status_code=200, content={"status": False, "message": f"Discard failed: {str(e)}"})


