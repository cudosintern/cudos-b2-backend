from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, func, or_, text
from sqlalchemy.orm import Session
from datetime import date

from app.core.database import get_db
from app.db.models import (
    CudosAttainmentLevelCourse,
    CudosClo,
    CudosMapCoursetoCourseInstructor,
    CudosStudentAssessment,
    IEMSAssessmentOccasions,
    IEMSAcademicBatch,
    IEMSCourses,
    IEMSemester,
    QPDefinition,
    QPMainQuestionDefinition,
    QPMappingDefinition,
    QPUnitDefinition,
    MasterTypeDetails,
)
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnException, returnSuccess
from app.api.v1.cudo_module.attainment.co_section_attainment.schema import (
    CalculateAttainmentRequest,
    CoIdRequest,
    ExportAttainmentRequest,
)

router = APIRouter()


def _course_label(course: IEMSCourses) -> str:
    if course.crs_code and course.crs_title:
        return f"{course.crs_code} - {course.crs_title}"
    return course.crs_title or course.crs_code or str(course.crs_id)


def _course_levels(db: Session, course_id: int, term_id: Optional[int] = None):
    query = db.query(CudosAttainmentLevelCourse).filter(
        CudosAttainmentLevelCourse.crs_id == course_id
    )
    if term_id:
        query = query.filter(CudosAttainmentLevelCourse.semester_id == term_id)

    levels = query.order_by(CudosAttainmentLevelCourse.attainment_level_value).all()
    return [
        {
            "name": level.attainment_level_name or level.attainment_level_name_alias or "",
            "value": int(level.attainment_level_value or 0),
            "direct_percentage": float(level.cia_direct_percentage or 0),
            "target_percentage": float(level.cia_target_percentage or 0),
        }
        for level in levels
    ]


def _level_for_percentage(levels: list[dict], percentage: float) -> float:
    chosen = 0.0
    for level in levels:
        if percentage >= float(level["target_percentage"] or 0):
            chosen = float(level["value"] or 0)
    return chosen


def _course_co_ids(db: Session, course_id: int) -> list[int]:
    return [
        int(row.clo_id)
        for row in (
            db.query(CudosClo.clo_id)
            .filter(CudosClo.crs_id == course_id)
            .order_by(CudosClo.clo_code, CudosClo.clo_id)
            .all()
        )
    ]


def _strict_co_map_by_question(
    db: Session,
    qpd_ids: list[int],
    co_ids: Optional[list[int]] = None,
) -> list[dict]:
    if not qpd_ids:
        return []
    query = (
        db.query(
            QPDefinition.qpd_id.label("qpd_id"),
            QPMainQuestionDefinition.qp_mq_id.label("qp_mq_id"),
            QPMainQuestionDefinition.qp_mq_code.label("qp_mq_code"),
            QPMainQuestionDefinition.qp_subq_code.label("qp_subq_code"),
            QPMainQuestionDefinition.qp_content.label("qp_content"),
            QPMainQuestionDefinition.qp_subq_marks.label("qp_subq_marks"),
            QPMappingDefinition.actual_mapped_id.label("co_id"),
            QPMappingDefinition.mapped_marks.label("mapped_marks"),
        )
        .join(QPUnitDefinition, QPUnitDefinition.qpd_id == QPDefinition.qpd_id)
        .join(QPMainQuestionDefinition, QPMainQuestionDefinition.qp_unitd_id == QPUnitDefinition.qpd_unitd_id)
        .join(QPMappingDefinition, and_(
            QPMappingDefinition.qp_mq_id == QPMainQuestionDefinition.qp_mq_id,
            QPMappingDefinition.entity_id == 11,
        ))
        .filter(QPDefinition.qpd_id.in_(qpd_ids), QPDefinition.qpd_type == 3)
    )
    if co_ids:
        query = query.filter(QPMappingDefinition.actual_mapped_id.in_(co_ids))

    rows = query.order_by(
        QPDefinition.qpd_id,
        QPMainQuestionDefinition.qp_mq_id,
        QPMappingDefinition.actual_mapped_id,
    ).all()
    return [
        {
            "qpd_id": row.qpd_id,
            "qp_mq_id": row.qp_mq_id,
            "qp_mq_code": row.qp_mq_code,
            "qp_subq_code": row.qp_subq_code,
            "qp_content": row.qp_content,
            "qp_subq_marks": float(row.qp_subq_marks or 0),
            "co_id": row.co_id,
            "mapped_marks": float(row.mapped_marks or 0),
        }
        for row in rows
    ]


def _fallback_co_map_by_course(
    db: Session,
    course_id: int,
    section_id: Optional[int] = None,
    co_ids: Optional[list[int]] = None,
    require_student_data: bool = False,
) -> list[dict]:
    mapped_co_ids = co_ids or _course_co_ids(db, course_id)
    if not mapped_co_ids:
        return []

    query = (
        db.query(
            QPMainQuestionDefinition.qp_mq_id.label("qp_mq_id"),
            QPMainQuestionDefinition.qp_mq_code.label("qp_mq_code"),
            QPMainQuestionDefinition.qp_subq_code.label("qp_subq_code"),
            QPMainQuestionDefinition.qp_content.label("qp_content"),
            QPMainQuestionDefinition.qp_subq_marks.label("qp_subq_marks"),
            QPMappingDefinition.actual_mapped_id.label("co_id"),
            QPMappingDefinition.mapped_marks.label("mapped_marks"),
        )
        .join(
            QPMappingDefinition,
            QPMappingDefinition.qp_mq_id == QPMainQuestionDefinition.qp_mq_id,
        )
        .join(
            CudosClo,
            CudosClo.clo_id == QPMappingDefinition.actual_mapped_id,
        )
        .filter(
            CudosClo.crs_id == course_id,
            QPMappingDefinition.actual_mapped_id.in_(mapped_co_ids),
        )
    )

    if require_student_data:
        query = query.join(
            CudosStudentAssessment,
            and_(
                CudosStudentAssessment.qp_mq_id == QPMainQuestionDefinition.qp_mq_id,
                CudosStudentAssessment.status_flag == 1,
                CudosStudentAssessment.student_usn.isnot(None),
                or_(
                    CudosStudentAssessment.section_id == section_id,
                    CudosStudentAssessment.section_id == None,
                    CudosStudentAssessment.section_id == 0,
                ),
            ),
        )

    rows = query.distinct().order_by(
        QPMainQuestionDefinition.qp_mq_id,
        QPMappingDefinition.actual_mapped_id,
    ).all()

    return [
        {
            "qpd_id": None,
            "qp_mq_id": row.qp_mq_id,
            "qp_mq_code": row.qp_mq_code,
            "qp_subq_code": row.qp_subq_code,
            "qp_content": row.qp_content,
            "qp_subq_marks": float(row.qp_subq_marks or 0),
            "co_id": row.co_id,
            "mapped_marks": float(row.mapped_marks or 0),
        }
        for row in rows
    ]


def _student_rows_for_questions(
    db: Session,
    question_ids: list[int],
    section_id: int,
) -> list:
    if not question_ids:
        return []
    return (
        db.query(
            CudosStudentAssessment.student_usn.label("student_usn"),
            CudosStudentAssessment.qp_mq_id.label("qp_mq_id"),
            CudosStudentAssessment.secured_marks.label("secured_marks"),
            CudosStudentAssessment.section_id.label("section_id"),
        )
        .filter(
            CudosStudentAssessment.qp_mq_id.in_(question_ids),
            CudosStudentAssessment.status_flag == 1,
            CudosStudentAssessment.student_usn.isnot(None),
            or_(
                CudosStudentAssessment.section_id == section_id,
                CudosStudentAssessment.section_id == None,
                CudosStudentAssessment.section_id == 0,
            ),
        )
        .all()
    )


def _current_user_id(current_user: dict) -> int:
    return int(
        current_user.get("id")
        or current_user.get("uid")
        or current_user.get("user_id")
        or 1
    )


def _selected_occasion_context(db: Session, payload: CalculateAttainmentRequest):
    selected_ao_ids = [int(ao_id) for ao_id in (payload.occasion_ids or []) if ao_id is not None]
    return (
        db.query(IEMSAssessmentOccasions)
        .filter(
            IEMSAssessmentOccasions.ao_id.in_(selected_ao_ids),
            IEMSAssessmentOccasions.crs_id == payload.course_id,
            IEMSAssessmentOccasions.status == 1,
            or_(
                IEMSAssessmentOccasions.section_id == payload.section_id,
                IEMSAssessmentOccasions.section_id == None,
                IEMSAssessmentOccasions.section_id == 0,
            ),
        )
        .order_by(IEMSAssessmentOccasions.ao_sl_no)
        .all()
    )


def _finalized_rows(db: Session, curriculum_id: int, term_id: int, course_id: int, section_id: int):
    return db.execute(
        text(
            """
            SELECT
                oa.clo_id AS co_id,
                COALESCE(clo.clo_code, CONCAT('CO', oa.clo_id)) AS co_code,
                clo.clo_statement AS co_statement,
                oa.threshold_clo_da_attainment AS threshold_attainment,
                oa.average_clo_da_attainment AS average_attainment,
                oa.attainment_level AS attainment_level,
                oa.individual_da_percentage AS weighted_threshold_attainment
            FROM cudos_tier_ii_section_clo_overall_cia_attainment oa
            JOIN cudos_clo clo ON clo.clo_id = oa.clo_id
            WHERE oa.academic_batch_id = :curriculum_id
              AND oa.semester_id = :term_id
              AND oa.crs_id = :course_id
              AND oa.section_id = :section_id
            ORDER BY clo.clo_code, oa.clo_id
            """
        ),
        {
            "curriculum_id": curriculum_id,
            "term_id": term_id,
            "course_id": course_id,
            "section_id": section_id,
        },
    ).mappings().all()


@router.get("/curricula")
def get_curricula(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        batches = (
            db.query(IEMSAcademicBatch)
            .filter(IEMSAcademicBatch.status == 1)
            .order_by(IEMSAcademicBatch.academic_batch_id.desc())
            .all()
        )
        return returnSuccess([
            {"id": item.academic_batch_id, "name": item.academic_batch_code}
            for item in batches
        ])
    except Exception as e:
        return returnException(str(e))


@router.get("/initial")
def get_initial(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        batches = (
            db.query(IEMSAcademicBatch)
            .filter(IEMSAcademicBatch.status == 1)
            .order_by(IEMSAcademicBatch.academic_batch_id.desc())
            .all()
        )
        curriculums = [
            {"id": item.academic_batch_id, "name": item.academic_batch_code}
            for item in batches
        ]
        return returnSuccess({"curriculums": curriculums}, "CIA initial data loaded.")
    except Exception as e:
        return returnException(str(e))


@router.get("/terms")
def get_terms(
    curriculum_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        terms = (
            db.query(IEMSemester)
            .filter(
                IEMSemester.academic_batch_id == curriculum_id,
                IEMSemester.status == 1,
            )
            .order_by(IEMSemester.semester)
            .all()
        )
        return returnSuccess([
            {"id": item.semester_id, "name": item.term_name or item.semester_desc or str(item.semester)}
            for item in terms
        ])
    except Exception as e:
        return returnException(str(e))


@router.get("/courses")
def get_courses(
    term_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        courses = (
            db.query(IEMSCourses)
            .join(
                CudosMapCoursetoCourseInstructor,
                CudosMapCoursetoCourseInstructor.crs_id == IEMSCourses.crs_id,
            )
            .filter(
                CudosMapCoursetoCourseInstructor.semester_id == term_id,
                IEMSCourses.status == 1,
            )
            .distinct()
            .order_by(IEMSCourses.crs_order)
            .all()
        )
        return returnSuccess([
            {"id": item.crs_id, "name": _course_label(item), "course_code": item.crs_code}
            for item in courses
        ])
    except Exception as e:
        return returnException(str(e))


@router.get("/sections")
def get_sections(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    course_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        sections = (
            db.query(
                CudosMapCoursetoCourseInstructor.section_id,
                MasterTypeDetails.mt_details_name,
            )
            .outerjoin(
                MasterTypeDetails,
                CudosMapCoursetoCourseInstructor.section_id == MasterTypeDetails.mt_details_id,
            )
            .filter(
                CudosMapCoursetoCourseInstructor.academic_batch_id == curriculum_id,
                CudosMapCoursetoCourseInstructor.semester_id == term_id,
                CudosMapCoursetoCourseInstructor.crs_id == course_id,
            )
            .distinct()
            .order_by(MasterTypeDetails.mt_details_name)
            .all()
        )
        return returnSuccess([
            {"id": section_id, "name": section_name or "All"}
            for section_id, section_name in sections
            if section_id
        ])
    except Exception as e:
        return returnException(str(e))


@router.get("/occasions")
def get_occasions(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    crs_id: int = Query(...),
    section_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        occasions = (
            db.query(IEMSAssessmentOccasions)
            .filter(
                IEMSAssessmentOccasions.academic_batch_id == curriculum_id,
                IEMSAssessmentOccasions.semester_id == term_id,
                IEMSAssessmentOccasions.crs_id == crs_id,
                IEMSAssessmentOccasions.status == 1,
                or_(
                    IEMSAssessmentOccasions.section_id == section_id,
                    IEMSAssessmentOccasions.section_id == None,
                    IEMSAssessmentOccasions.section_id == 0,
                ),
            )
            .order_by(IEMSAssessmentOccasions.ao_sl_no)
            .all()
        )
        return returnSuccess([
            {"id": item.ao_id, "name": item.ao_name or item.cia_occasion}
            for item in occasions
        ])
    except Exception as e:
        return returnException(str(e))


@router.get("/course-levels")
def get_course_levels(
    course_id: int = Query(...),
    term_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        return returnSuccess(_course_levels(db, course_id, term_id))
    except Exception as e:
        return returnException(str(e))


@router.post("/calculate")
def calculate_attainment(
    payload: CalculateAttainmentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        assessment_type = (payload.assessment_type or "CIA").upper()
        if assessment_type != "CIA":
            return returnException("Only CIA assessment type is supported for this endpoint.")

        selected_ao_ids = [int(ao_id) for ao_id in (payload.occasion_ids or []) if ao_id is not None]
        if not selected_ao_ids:
            return returnSuccess({
                "status": "blocked",
                "co_calculation_type": 3,
                "levels": [],
                "co_attainment": [],
                "course_attainment": 0.0,
                "course_attainment_after_weightage": 0.0,
                "workflow_co_attainment": [],
                "workflow_course_attainment": 0.0,
                "workflow_course_attainment_after_weightage": 0.0,
                "finalize_allowed": False,
                "blocking_messages": ["Select at least one occasion."],
            })

        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == payload.course_id).first()
        if not course:
            return returnException("Course not found")

        section = db.query(MasterTypeDetails).filter(MasterTypeDetails.mt_details_id == payload.section_id).first()
        if not section:
            return returnException("Section not found")

        course_levels = _course_levels(db, payload.course_id, None)
        level_rows = course_levels or []

        occasion_rows = (
            db.query(
                IEMSAssessmentOccasions.ao_id.label("ao_id"),
                IEMSAssessmentOccasions.ao_name.label("ao_name"),
                IEMSAssessmentOccasions.ao_sl_no.label("ao_sl_no"),
                IEMSAssessmentOccasions.qpd_id.label("qpd_id"),
            )
            .filter(
                IEMSAssessmentOccasions.ao_id.in_(selected_ao_ids),
                IEMSAssessmentOccasions.crs_id == payload.course_id,
                IEMSAssessmentOccasions.status == 1,
                or_(
                    IEMSAssessmentOccasions.section_id == payload.section_id,
                    IEMSAssessmentOccasions.section_id == None,
                    IEMSAssessmentOccasions.section_id == 0,
                ),
            )
            .order_by(IEMSAssessmentOccasions.ao_sl_no)
            .all()
        )

        if not occasion_rows:
            return returnException("No valid occasions found for the selected criteria.")

        available_ao_ids = {
            row.ao_id
            for row in (
                db.query(IEMSAssessmentOccasions.ao_id)
                .filter(
                    IEMSAssessmentOccasions.crs_id == payload.course_id,
                    IEMSAssessmentOccasions.status == 1,
                    or_(
                        IEMSAssessmentOccasions.section_id == payload.section_id,
                        IEMSAssessmentOccasions.section_id == None,
                        IEMSAssessmentOccasions.section_id == 0,
                    ),
                )
                .all()
            )
        }
        selected_set = set(selected_ao_ids)
        selected_all = bool(available_ao_ids) and selected_set == available_ao_ids
        course_co_ids = _course_co_ids(db, payload.course_id)

        qpd_ids = [int(row.qpd_id) for row in occasion_rows if row.qpd_id]
        if not qpd_ids:
            return returnSuccess({
                "status": "blocked",
                "co_calculation_type": 3,
                "levels": course_levels,
                "co_attainment": [],
                "course_attainment": 0.0,
                "course_attainment_after_weightage": 0.0,
                "workflow_co_attainment": [],
                "workflow_course_attainment": 0.0,
                "workflow_course_attainment_after_weightage": 0.0,
                "finalize_allowed": False,
                "blocking_messages": ["No finalized CIA question paper data found for the selected occasions."],
            })

        strict_question_map_rows = _strict_co_map_by_question(db, qpd_ids, course_co_ids)
        question_map_rows = strict_question_map_rows
        mapping_mode = "strict"

        if not question_map_rows and selected_all:
            question_map_rows = _fallback_co_map_by_course(
                db,
                payload.course_id,
                payload.section_id,
                course_co_ids,
                require_student_data=True,
            )
            mapping_mode = "course_fallback"

        if not question_map_rows:
            if selected_all:
                blocking_message = (
                    "No CO mappings could be connected to the selected CIA data. "
                    "The selected occasions have question papers, but mapped main questions are not linked "
                    "through qp_unitd_id and no course-level student question mappings were found for this section."
                )
            else:
                blocking_message = (
                    "No CO mappings found for the selected occasions. "
                    "The occasion-to-question-paper linkage depends on qp_unitd_id, and because it is missing "
                    "the fallback can only be used when all CIA occasions for the course are selected."
                )
            return returnSuccess({
                "status": "blocked",
                "co_calculation_type": 3,
                "levels": course_levels,
                "co_attainment": [],
                "course_attainment": 0.0,
                "course_attainment_after_weightage": 0.0,
                "workflow_co_attainment": [],
                "workflow_course_attainment": 0.0,
                "workflow_course_attainment_after_weightage": 0.0,
                "finalize_allowed": False,
                "blocking_messages": [blocking_message],
            })

        co_rows = (
            db.query(CudosClo)
            .filter(CudosClo.crs_id == payload.course_id)
            .order_by(CudosClo.clo_code, CudosClo.clo_id)
            .all()
        )

        # Keep only COs actually mapped in the selected CIA papers, but preserve course order.
        mapped_co_ids = {int(row["co_id"]) for row in question_map_rows}
        co_rows = [co for co in co_rows if co.clo_id in mapped_co_ids]
        if not co_rows:
            co_rows = (
                db.query(CudosClo)
                .filter(CudosClo.crs_id == payload.course_id)
                .order_by(CudosClo.clo_code, CudosClo.clo_id)
                .all()
            )

        question_ids = sorted({int(row["qp_mq_id"]) for row in question_map_rows})
        student_rows = _student_rows_for_questions(db, question_ids, payload.section_id)
        if not student_rows:
            if mapping_mode == "course_fallback":
                blocking_message = (
                    "Course-level CO mappings were found, but no student assessment marks exist for the mapped "
                    "questions in the selected section, so CIA attainment cannot be calculated."
                )
            else:
                blocking_message = (
                    "CO mappings were found for the selected occasions, but no student assessment marks exist "
                    "for the mapped questions in the selected section."
                )
            return returnSuccess({
                "status": "blocked",
                "co_calculation_type": 3,
                "levels": course_levels,
                "co_attainment": [],
                "course_attainment": 0.0,
                "course_attainment_after_weightage": 0.0,
                "workflow_co_attainment": [],
                "workflow_course_attainment": 0.0,
                "workflow_course_attainment_after_weightage": 0.0,
                "finalize_allowed": False,
                "blocking_messages": [blocking_message],
            })

        # Aggregate question-level marks into CO-level student totals.
        per_co_student: dict[int, dict[str, dict[str, float]]] = {}
        for row in question_map_rows:
            per_co_student.setdefault(int(row["co_id"]), {})

        question_to_co = {}
        for row in question_map_rows:
            question_to_co.setdefault(int(row["qp_mq_id"]), []).append(
                (int(row["co_id"]), float(row["mapped_marks"] or 0))
            )

        for row in student_rows:
            co_pairs = question_to_co.get(int(row.qp_mq_id), [])
            if not co_pairs:
                continue
            for co_id, mapped_marks in co_pairs:
                co_bucket = per_co_student.setdefault(co_id, {})
                student_bucket = co_bucket.setdefault(str(row.student_usn), {"secured": 0.0, "mapped": 0.0})
                student_bucket["secured"] += float(row.secured_marks or 0)
                student_bucket["mapped"] += mapped_marks

        # Build CO attainment response.
        co_lookup = {int(co.clo_id): co for co in co_rows}
        co_attainment = []
        workflow_co_attainment = []
        threshold_target = float(course.cia_course_minthreshhold or 50)
        course_weightage = float(course.cia_weightage or 0)

        for co_id in sorted(co_lookup):
            co = co_lookup[co_id]
            students = per_co_student.get(co_id, {})
            student_percentages = []
            threshold_hits = 0

            for student_usn, totals in students.items():
                mapped = float(totals.get("mapped") or 0)
                secured = float(totals.get("secured") or 0)
                if mapped <= 0:
                    continue
                percentage = (secured * 100.0) / mapped
                student_percentages.append(percentage)
                if percentage >= threshold_target:
                    threshold_hits += 1

            student_count = len(student_percentages)
            average_attainment = round(sum(student_percentages) / student_count, 2) if student_count else 0.0
            threshold_attainment = round((threshold_hits * 100.0) / student_count, 2) if student_count else 0.0
            attainment_level = _level_for_percentage(level_rows, threshold_attainment)
            weighted_threshold_attainment = round(threshold_attainment * course_weightage / 100.0, 2)

            co_row = {
                "co_id": co_id,
                "co_code": co.clo_code or f"CO{co_id}",
                "co_statement": co.clo_statement or "",
                "threshold_attainment": threshold_attainment,
                "average_attainment": average_attainment,
                "attainment_level": attainment_level,
                "weighted_threshold_attainment": weighted_threshold_attainment,
            }
            co_attainment.append(co_row)
            workflow_co_attainment.append({
                "co_id": co_id,
                "co_code": co_row["co_code"],
                "threshold_attainment": threshold_attainment,
                "average_attainment": average_attainment,
                "attainment_level": attainment_level,
            })

        count = len(co_attainment)
        course_attainment = round(sum(item["threshold_attainment"] for item in co_attainment) / count, 2) if count else 0.0
        course_attainment_after_weightage = round(sum(item["weighted_threshold_attainment"] for item in co_attainment) / count, 2) if count else 0.0

        blocking_messages = []
        if mapping_mode == "course_fallback":
            blocking_messages.append(
                "CIA CO attainment was calculated using course-level CO/question mappings because the occasion question-paper linkage through qp_unitd_id is unavailable."
            )
        if not selected_all:
            blocking_messages.append("Select all Occasions to Finalize COs Attainment(IA)")
        if not co_attainment:
            blocking_messages.append("No COs were available for attainment calculation.")

        finalize_allowed = bool(co_attainment) and not any(
            message.startswith("CIA CO attainment was calculated using course-level")
            or message == "Select all Occasions to Finalize COs Attainment(IA)"
            for message in blocking_messages
        )

        return returnSuccess({
            "status": "ready" if co_attainment else "blocked",
            "co_calculation_type": 3,
            "levels": course_levels,
            "co_attainment": co_attainment,
            "course_attainment": course_attainment,
            "course_attainment_after_weightage": course_attainment_after_weightage,
            "workflow_co_attainment": workflow_co_attainment,
            "workflow_course_attainment": course_attainment,
            "workflow_course_attainment_after_weightage": course_attainment_after_weightage,
            "finalize_allowed": finalize_allowed,
            "blocking_messages": blocking_messages,
        })
    except Exception as e:
        return returnException(str(e))


@router.post("/finalize")
def finalize_attainment(
    payload: CalculateAttainmentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        calculation_response = calculate_attainment(payload, db, current_user)
        if not isinstance(calculation_response, dict):
            return calculation_response

        calculation = calculation_response.get("data") or {}
        if not calculation.get("finalize_allowed"):
            messages = calculation.get("blocking_messages") or ["CO attainment cannot be finalized for the selected criteria."]
            return returnException(" ".join(messages))

        occasions = _selected_occasion_context(db, payload)
        if not occasions:
            return returnException("No valid occasions found for finalization.")

        academic_batch_id = int(occasions[0].academic_batch_id or 0)
        semester_id = int(occasions[0].semester_id or 0)
        if not academic_batch_id or not semester_id:
            return returnException("Selected occasions do not have curriculum or term information.")

        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == payload.course_id).first()
        if not course:
            return returnException("Course not found")

        user_id = _current_user_id(current_user)
        today = date.today()
        co_rows = calculation.get("co_attainment") or []

        db.execute(
            text(
                """
                DELETE FROM cudos_tier_ii_section_clo_overall_cia_attainment
                WHERE academic_batch_id = :academic_batch_id
                  AND semester_id = :semester_id
                  AND crs_id = :course_id
                  AND section_id = :section_id
                  AND assess_type = 3
                """
            ),
            {
                "academic_batch_id": academic_batch_id,
                "semester_id": semester_id,
                "course_id": payload.course_id,
                "section_id": payload.section_id,
            },
        )

        for row in co_rows:
            db.execute(
                text(
                    """
                    INSERT INTO cudos_tier_ii_section_clo_overall_cia_attainment
                    (
                        assess_type,
                        ao_id,
                        academic_batch_id,
                        semester_id,
                        crs_id,
                        section_id,
                        clo_id,
                        individual_weightage,
                        individual_da_percentage,
                        average_clo_da_attainment,
                        threshold_clo_da_attainment,
                        attainment_level,
                        created_by,
                        created_date,
                        modified_by,
                        modified_date
                    )
                    VALUES
                    (
                        3,
                        NULL,
                        :academic_batch_id,
                        :semester_id,
                        :course_id,
                        :section_id,
                        :co_id,
                        :individual_weightage,
                        :individual_da_percentage,
                        :average_attainment,
                        :threshold_attainment,
                        :attainment_level,
                        :user_id,
                        :today,
                        :user_id,
                        :today
                    )
                    """
                ),
                {
                    "academic_batch_id": academic_batch_id,
                    "semester_id": semester_id,
                    "course_id": payload.course_id,
                    "section_id": payload.section_id,
                    "co_id": row.get("co_id"),
                    "individual_weightage": int(course.cia_weightage or 0),
                    "individual_da_percentage": row.get("weighted_threshold_attainment") or 0,
                    "average_attainment": row.get("average_attainment") or 0,
                    "threshold_attainment": row.get("threshold_attainment") or 0,
                    "attainment_level": row.get("attainment_level") or 0,
                    "user_id": user_id,
                    "today": today,
                },
            )

        mapping = (
            db.query(CudosMapCoursetoCourseInstructor)
            .filter(
                CudosMapCoursetoCourseInstructor.crs_id == payload.course_id,
                CudosMapCoursetoCourseInstructor.semester_id == semester_id,
                CudosMapCoursetoCourseInstructor.section_id == payload.section_id,
            )
            .first()
        )
        if mapping:
            mapping.cia_finalise_flag = True
            mapping.modified_by = user_id
            mapping.modified_date = today

        section_mappings = (
            db.query(CudosMapCoursetoCourseInstructor)
            .filter(
                CudosMapCoursetoCourseInstructor.crs_id == payload.course_id,
                CudosMapCoursetoCourseInstructor.semester_id == semester_id,
            )
            .all()
        )
        if section_mappings and all(item.cia_finalise_flag or item.section_id == payload.section_id for item in section_mappings):
            course.crs_ovrl_cia_finalise_flag = 1
            course.modify_date = today

        db.commit()

        return returnSuccess({
            "message": "CO Attainment finalized successfully.",
            "is_finalized": True,
            "course_id": payload.course_id,
            "section_id": payload.section_id,
            "co_count": len(co_rows),
        })
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.post("/export")
def export_attainment(
    payload: ExportAttainmentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        export_type = (payload.export_type or "").lower()
        if export_type not in {"pdf", "doc"}:
            return returnException("Export type must be pdf or doc.")

        calculation_response = calculate_attainment(payload, db, current_user)
        if not isinstance(calculation_response, dict):
            return calculation_response

        calculation = calculation_response.get("data") or {}
        occasions = _selected_occasion_context(db, payload)
        if not occasions:
            return returnException("No valid occasions found for export.")

        academic_batch_id = int(occasions[0].academic_batch_id or 0)
        semester_id = int(occasions[0].semester_id or 0)
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == payload.course_id).first()
        batch = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == academic_batch_id).first()
        term = db.query(IEMSemester).filter(IEMSemester.semester_id == semester_id).first()
        section = db.query(MasterTypeDetails).filter(MasterTypeDetails.mt_details_id == payload.section_id).first()
        finalized_rows = _finalized_rows(db, academic_batch_id, semester_id, payload.course_id, payload.section_id)

        finalized_data = [
            {
                "co_id": row["co_id"],
                "co_code": row["co_code"],
                "co_statement": row["co_statement"] or "",
                "threshold_attainment": float(row["threshold_attainment"] or 0),
                "average_attainment": float(row["average_attainment"] or 0),
                "attainment_level": float(row["attainment_level"] or 0),
                "weighted_threshold_attainment": float(row["weighted_threshold_attainment"] or 0),
            }
            for row in finalized_rows
        ]

        return returnSuccess({
            "message": f"{export_type.upper()} export data prepared successfully.",
            "export_type": export_type,
            "filters": {
                "curriculum_id": academic_batch_id,
                "curriculum_name": batch.academic_batch_code if batch else "",
                "term_id": semester_id,
                "term_name": term.term_name if term else "",
                "course_id": payload.course_id,
                "course_name": _course_label(course) if course else "",
                "section_id": payload.section_id,
                "section_name": section.mt_details_name if section else "",
                "occasion_ids": [occasion.ao_id for occasion in occasions],
                "occasion_names": [occasion.ao_name for occasion in occasions],
            },
            "levels": calculation.get("levels") or [],
            "calculated": {
                "co_attainment": calculation.get("co_attainment") or [],
                "course_attainment": calculation.get("course_attainment") or 0,
                "course_attainment_after_weightage": calculation.get("course_attainment_after_weightage") or 0,
            },
            "finalized": {
                "co_attainment": finalized_data,
                "is_finalized": bool(finalized_data),
            },
            "notes": {
                "threshold_formula": "For Threshold based Attainment % = (x / y) * 100",
                "average_formula": "For Average based Attainment % = (x / y) * 100",
            },
        })
    except Exception as e:
        return returnException(str(e))


@router.get("/finalized")
def get_finalized_attainment(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    course_id: int = Query(...),
    section_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        rows = db.execute(
            text(
                """
                SELECT
                    oa.clo_id AS co_id,
                    COALESCE(clo.clo_code, CONCAT('CO', oa.clo_id)) AS co_code,
                    clo.clo_statement AS co_statement,
                    oa.threshold_clo_da_attainment AS threshold_attainment,
                    oa.average_clo_da_attainment AS average_attainment,
                    oa.attainment_level AS attainment_level,
                    oa.individual_da_percentage AS weighted_threshold_attainment
                FROM cudos_tier_ii_section_clo_overall_cia_attainment oa
                JOIN cudos_clo clo ON clo.clo_id = oa.clo_id
                WHERE oa.academic_batch_id = :curriculum_id
                  AND oa.semester_id = :term_id
                  AND oa.crs_id = :course_id
                  AND oa.section_id = :section_id
                ORDER BY clo.clo_code, oa.clo_id
                """
            ),
            {
                "curriculum_id": curriculum_id,
                "term_id": term_id,
                "course_id": course_id,
                "section_id": section_id,
            },
        ).mappings().all()

        co_attainment = [
            {
                "co_id": row["co_id"],
                "co_code": row["co_code"],
                "co_statement": row["co_statement"] or "",
                "threshold_attainment": float(row["threshold_attainment"] or 0),
                "average_attainment": float(row["average_attainment"] or 0),
                "attainment_level": float(row["attainment_level"] or 0),
                "weighted_threshold_attainment": float(row["weighted_threshold_attainment"] or 0),
            }
            for row in rows
        ]

        count = len(co_attainment)
        course_attainment = (
            sum(item["threshold_attainment"] for item in co_attainment) / count
            if count else 0
        )
        course_attainment_after_weightage = (
            sum(item["weighted_threshold_attainment"] for item in co_attainment) / count
            if count else 0
        )

        return returnSuccess({
            "status": "CO Attainment is Finalized" if co_attainment else "CO Attainment is not Finalized",
            "levels": _course_levels(db, course_id, term_id),
            "co_attainment": co_attainment,
            "course_attainment": round(course_attainment, 2),
            "course_attainment_after_weightage": round(course_attainment_after_weightage, 2),
            "is_finalized": bool(co_attainment),
        })
    except Exception as e:
        return returnException(str(e))


@router.post("/questions")
def get_co_questions(
    payload: CoIdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        co = db.query(CudosClo).filter(CudosClo.clo_id == payload.co_id).first()
        if not co:
            return returnException("CO not found")

        occasion_rows = (
            db.query(
                IEMSAssessmentOccasions.ao_id.label("ao_id"),
                IEMSAssessmentOccasions.ao_name.label("ao_name"),
                IEMSAssessmentOccasions.ao_sl_no.label("ao_sl_no"),
                IEMSAssessmentOccasions.qpd_id.label("qpd_id"),
            )
            .filter(
                IEMSAssessmentOccasions.academic_batch_id == co.academic_batch_id,
                IEMSAssessmentOccasions.semester_id == co.semester_id,
                IEMSAssessmentOccasions.crs_id == co.crs_id,
                IEMSAssessmentOccasions.status == 1,
            )
            .order_by(IEMSAssessmentOccasions.ao_sl_no)
            .all()
        )
        qpd_ids = [int(row.qpd_id) for row in occasion_rows if row.qpd_id]

        rows = (
            db.query(
                IEMSAssessmentOccasions.ao_id.label("ao_id"),
                IEMSAssessmentOccasions.ao_name.label("ao_name"),
                IEMSAssessmentOccasions.ao_sl_no.label("ao_sl_no"),
                QPMainQuestionDefinition.qp_mq_id.label("qp_mq_id"),
                QPMainQuestionDefinition.qp_mq_code.label("qp_mq_code"),
                QPMainQuestionDefinition.qp_subq_code.label("qp_subq_code"),
                QPMainQuestionDefinition.qp_content.label("qp_content"),
                QPMainQuestionDefinition.qp_subq_marks.label("qp_subq_marks"),
            )
            .join(QPDefinition, QPDefinition.qpd_id == IEMSAssessmentOccasions.qpd_id)
            .join(QPUnitDefinition, QPUnitDefinition.qpd_id == QPDefinition.qpd_id)
            .join(QPMainQuestionDefinition, QPMainQuestionDefinition.qp_unitd_id == QPUnitDefinition.qpd_unitd_id)
            .join(
                QPMappingDefinition,
                and_(
                    QPMappingDefinition.qp_mq_id == QPMainQuestionDefinition.qp_mq_id,
                    QPMappingDefinition.entity_id == 11,
                    QPMappingDefinition.actual_mapped_id == payload.co_id,
                ),
            )
            .outerjoin(
                CudosStudentAssessment,
                CudosStudentAssessment.qp_mq_id == QPMainQuestionDefinition.qp_mq_id,
            )
            .filter(
                IEMSAssessmentOccasions.academic_batch_id == co.academic_batch_id,
                IEMSAssessmentOccasions.semester_id == co.semester_id,
                IEMSAssessmentOccasions.crs_id == co.crs_id,
                IEMSAssessmentOccasions.status == 1,
                QPDefinition.qpd_type == 3,
            )
            .group_by(
                IEMSAssessmentOccasions.ao_id,
                IEMSAssessmentOccasions.ao_name,
                IEMSAssessmentOccasions.ao_sl_no,
                QPMainQuestionDefinition.qp_mq_id,
                QPMainQuestionDefinition.qp_mq_code,
                QPMainQuestionDefinition.qp_subq_code,
                QPMainQuestionDefinition.qp_content,
                QPMainQuestionDefinition.qp_subq_marks,
            )
            .order_by(IEMSAssessmentOccasions.ao_sl_no, QPMainQuestionDefinition.qp_mq_id, QPMainQuestionDefinition.qp_subq_code)
            .all()
        )

        blocking_message = None
        questions = []
        for row in rows:
            question_no = f"{row.qp_mq_code or ''}{row.qp_subq_code or ''}".strip()
            if not question_no:
                question_no = str(row.qp_mq_id)
            questions.append({
                "assessment": f"IA- {row.ao_name or 'Assessment'}",
                "question_no": question_no,
                "question_content": row.qp_content or "",
                "marks": float(row.qp_subq_marks or 0),
            })

        if not questions:
            fallback_rows = _fallback_co_map_by_course(
                db,
                co.crs_id,
                None,
                [int(co.clo_id)],
                require_student_data=False,
            )
            seen_questions = set()
            for row in fallback_rows:
                question_id = int(row["qp_mq_id"])
                if question_id in seen_questions:
                    continue
                seen_questions.add(question_id)

                question_no = f'{row["qp_mq_code"] or ""}{row["qp_subq_code"] or ""}'.strip()
                if not question_no:
                    question_no = str(question_id)

                questions.append({
                    "assessment": "IA- Course CIA",
                    "question_no": question_no,
                    "question_content": row["qp_content"] or "",
                    "marks": float(row["qp_subq_marks"] or 0),
                })

            if questions and qpd_ids:
                blocking_message = (
                    "Question-to-occasion linkage is unavailable because the mapped main questions are not connected "
                    "to the selected CIA papers through qp_unitd_id. Showing real course-level CIA mapped questions."
                )
            elif not questions:
                blocking_message = (
                    "No mapped CIA questions were found for this CO. The CO exists, but there are no usable question "
                    "mappings linked through occasions or through course-level CO/question mapping data."
                )

        return returnSuccess({
            "co_id": co.clo_id,
            "co_code": co.clo_code or f"CO{co.clo_id}",
            "co_statement": co.clo_statement or "",
            "questions": questions,
            "blocking_message": blocking_message,
        })
    except Exception as e:
        return returnException(str(e))


@router.post("/drilldown")
def get_co_drilldown(
    payload: CoIdRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        co = db.query(CudosClo).filter(CudosClo.clo_id == payload.co_id).first()
        if not co:
            return returnException("CO not found")

        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == co.crs_id).first()
        batch = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == co.academic_batch_id).first()
        term = db.query(IEMSemester).filter(IEMSemester.semester_id == co.semester_id).first()
        level_rows = _course_levels(db, co.crs_id, co.semester_id)
        occasions = (
            db.query(
                IEMSAssessmentOccasions.ao_id.label("ao_id"),
                IEMSAssessmentOccasions.ao_name.label("ao_name"),
                IEMSAssessmentOccasions.ao_sl_no.label("ao_sl_no"),
                IEMSAssessmentOccasions.qpd_id.label("qpd_id"),
            )
            .join(QPDefinition, QPDefinition.qpd_id == IEMSAssessmentOccasions.qpd_id)
            .filter(
                IEMSAssessmentOccasions.academic_batch_id == co.academic_batch_id,
                IEMSAssessmentOccasions.semester_id == co.semester_id,
                IEMSAssessmentOccasions.crs_id == co.crs_id,
                IEMSAssessmentOccasions.status == 1,
                QPDefinition.qpd_type == 3,
            )
            .order_by(IEMSAssessmentOccasions.ao_sl_no)
            .all()
        )
        qpd_ids = [int(row.qpd_id) for row in occasions if row.qpd_id]
        strict_map_rows = _strict_co_map_by_question(db, qpd_ids, [int(co.clo_id)])
        if not strict_map_rows:
            fallback_rows = _fallback_co_map_by_course(
                db,
                co.crs_id,
                None,
                [int(co.clo_id)],
                require_student_data=False,
            )
            if fallback_rows:
                return returnSuccess({
                    "co_id": co.clo_id,
                    "co_code": co.clo_code or f"CO{co.clo_id}",
                    "co_statement": co.clo_statement or "",
                    "curriculum_name": batch.academic_batch_code if batch else "",
                    "term_name": term.term_name if term else "",
                    "course_name": _course_label(course) if course else "",
                    "ia_weightage": float(course.cia_weightage or 0) if course else 0.0,
                    "rows": [],
                    "total_attainment_percentage": 0.0,
                    "total_attainment_level": 0.0,
                    "blocking_message": (
                        "Occasion-wise drilldown cannot be calculated because the mapped CIA questions are not linked "
                        "to assessment occasions through qp_unitd_id. Course-level CO/question mappings exist, but "
                        "they cannot be assigned safely to individual occasions."
                    ),
                })

            return returnSuccess({
                "co_id": co.clo_id,
                "co_code": co.clo_code or f"CO{co.clo_id}",
                "co_statement": co.clo_statement or "",
                "curriculum_name": batch.academic_batch_code if batch else "",
                "term_name": term.term_name if term else "",
                "course_name": _course_label(course) if course else "",
                "ia_weightage": float(course.cia_weightage or 0) if course else 0.0,
                "rows": [],
                "total_attainment_percentage": 0.0,
                "total_attainment_level": 0.0,
                "blocking_message": (
                    "Occasion-wise drilldown cannot be calculated because no usable CIA question mappings were found "
                    "for this CO through either occasion-linked QP data or course-level CO/question mapping data."
                ),
            })

        student_rows = (
            db.query(
                IEMSAssessmentOccasions.ao_id.label("ao_id"),
                IEMSAssessmentOccasions.ao_name.label("ao_name"),
                IEMSAssessmentOccasions.ao_sl_no.label("ao_sl_no"),
                IEMSAssessmentOccasions.max_marks.label("ao_max_marks"),
                IEMSAssessmentOccasions.section_id.label("section_id"),
                CudosStudentAssessment.student_usn.label("student_usn"),
                func.sum(func.coalesce(CudosStudentAssessment.secured_marks, 0)).label("secured_marks"),
                func.sum(func.coalesce(QPMappingDefinition.mapped_marks, 0)).label("mapped_marks"),
            )
            .join(QPDefinition, QPDefinition.qpd_id == IEMSAssessmentOccasions.qpd_id)
            .join(QPUnitDefinition, QPUnitDefinition.qpd_id == QPDefinition.qpd_id)
            .join(QPMainQuestionDefinition, QPMainQuestionDefinition.qp_unitd_id == QPUnitDefinition.qpd_unitd_id)
            .join(
                QPMappingDefinition,
                and_(
                    QPMappingDefinition.qp_mq_id == QPMainQuestionDefinition.qp_mq_id,
                    QPMappingDefinition.entity_id == 11,
                    QPMappingDefinition.actual_mapped_id == payload.co_id,
                ),
            )
            .join(
                CudosStudentAssessment,
                and_(
                    CudosStudentAssessment.qp_mq_id == QPMainQuestionDefinition.qp_mq_id,
                    or_(
                        IEMSAssessmentOccasions.section_id == None,
                        IEMSAssessmentOccasions.section_id == 0,
                        CudosStudentAssessment.section_id == IEMSAssessmentOccasions.section_id,
                    ),
                ),
            )
            .filter(
                IEMSAssessmentOccasions.academic_batch_id == co.academic_batch_id,
                IEMSAssessmentOccasions.semester_id == co.semester_id,
                IEMSAssessmentOccasions.crs_id == co.crs_id,
                IEMSAssessmentOccasions.status == 1,
                QPDefinition.qpd_type == 3,
                CudosStudentAssessment.status_flag == 1,
                CudosStudentAssessment.student_usn.isnot(None),
            )
            .group_by(
                IEMSAssessmentOccasions.ao_id,
                IEMSAssessmentOccasions.ao_name,
                IEMSAssessmentOccasions.ao_sl_no,
                IEMSAssessmentOccasions.max_marks,
                IEMSAssessmentOccasions.section_id,
                CudosStudentAssessment.student_usn,
            )
            .order_by(IEMSAssessmentOccasions.ao_sl_no, CudosStudentAssessment.student_usn)
            .all()
        )

        if not student_rows:
            return returnSuccess({
                "co_id": co.clo_id,
                "co_code": co.clo_code or f"CO{co.clo_id}",
                "co_statement": co.clo_statement or "",
                "curriculum_name": batch.academic_batch_code if batch else "",
                "term_name": term.term_name if term else "",
                "course_name": _course_label(course) if course else "",
                "ia_weightage": float(course.cia_weightage or 0) if course else 0.0,
                "rows": [],
                "total_attainment_percentage": 0.0,
                "total_attainment_level": 0.0,
                "blocking_message": (
                    "Occasion-wise drilldown cannot be calculated because no student assessment marks were found for "
                    "the CO-mapped CIA questions linked to this course."
                ),
            })

        by_occasion: dict[int, dict] = {}
        for row in student_rows:
            if not row.mapped_marks:
                continue
            student_pct = (float(row.secured_marks or 0) * 100.0) / float(row.mapped_marks or 1)
            occasion = by_occasion.setdefault(
                int(row.ao_id),
                {
                    "ao_name": row.ao_name or "",
                    "ao_sl_no": row.ao_sl_no or "",
                    "students": [],
                },
            )
            occasion["students"].append(student_pct)

        rows = []
        percentages = []
        levels = []
        for idx, occasion in enumerate(occasions, start=1):
            data = by_occasion.get(int(occasion.ao_id), {"ao_name": occasion.ao_name or "", "students": []})
            avg_pct = round(sum(data["students"]) / len(data["students"]), 2) if data["students"] else 0.0
            level = round(_level_for_percentage(level_rows, avg_pct), 2)
            percentages.append(avg_pct)
            levels.append(level)
            rows.append({
                "sl_no": idx,
                "co_code": co.clo_code or f"CO{co.clo_id}",
                "occasion": data["ao_name"] or f"AO {occasion.ao_id}",
                "actual_attainment_percentage": avg_pct,
                "actual_attainment_level": level,
            })

        total_attainment_percentage = round(sum(percentages) / len(percentages), 2) if percentages else 0.0
        total_attainment_level = round(sum(levels) / len(levels), 2) if levels else 0.0

        return returnSuccess({
            "co_id": co.clo_id,
            "co_code": co.clo_code or f"CO{co.clo_id}",
            "co_statement": co.clo_statement or "",
            "curriculum_name": batch.academic_batch_code if batch else "",
            "term_name": term.term_name if term else "",
            "course_name": _course_label(course) if course else "",
            "ia_weightage": float(course.cia_weightage or 0) if course else 0.0,
            "rows": rows,
            "total_attainment_percentage": total_attainment_percentage,
            "total_attainment_level": total_attainment_level,
            "blocking_message": None,
        })
    except Exception as e:
        return returnException(str(e))
