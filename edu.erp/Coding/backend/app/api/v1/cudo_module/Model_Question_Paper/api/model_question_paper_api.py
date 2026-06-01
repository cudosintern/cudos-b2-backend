from datetime import date
from decimal import Decimal
from typing import Any, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session

from app.api.v1.cudo_module.Model_Question_Paper.schema.model_question_paper_schema import (
    CreateFrameworkRequest,
    ImportModelQPRequest,
    QuestionPayload,
    UpdateFrameworkRequest,
)
from app.core.database import get_db
from app.utils.auth_helper import get_current_user


router = APIRouter(
    tags=["Model Question Paper"],
    dependencies=[Depends(get_current_user)],
)


ENTITY_NAME_CLO = "clo"
ENTITY_NAME_BLOOM = "bloom's_level"
ENTITY_NAME_PI_CODE = "pi_codes"


def _success(data: Any = None, message: str = "Completed"):
    return {"success": True, "status": True, "message": message, "data": data, "errors": []}


def _error(message: str, status_code: int = 400, errors: Optional[list[dict[str, Any]]] = None):
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "status": False,
            "message": message,
            "data": None,
            "errors": errors or [],
        },
    )


def _rows_to_dicts(rows):
    return [dict(row._mapping) for row in rows]


def _get_entity_ids(db: Session) -> dict[str, int]:
    rows = db.execute(
        text(
            """
            SELECT entity_name, entity_id
            FROM cudos_entity
            WHERE entity_name IN (:clo_name, :bloom_name, :pi_name)
            """
        ),
        {
            "clo_name": ENTITY_NAME_CLO,
            "bloom_name": ENTITY_NAME_BLOOM,
            "pi_name": ENTITY_NAME_PI_CODE,
        },
    ).fetchall()
    entity_ids = {row.entity_name: row.entity_id for row in rows}
    return {
        "clo": entity_ids.get(ENTITY_NAME_CLO, 11),
        "bloom": entity_ids.get(ENTITY_NAME_BLOOM, 23),
        "pi_code": entity_ids.get(ENTITY_NAME_PI_CODE, 22),
    }


def _validate_duration(value: str) -> bool:
    parts = value.split(":")
    if len(parts) != 2:
        return False
    try:
        hours = int(parts[0])
        minutes = int(parts[1])
    except ValueError:
        return False
    return hours >= 0 and 0 <= minutes <= 59


def _normalize_number(value: Any) -> float:
    if value is None:
        return 0.0
    if isinstance(value, Decimal):
        return float(value)
    return float(value)


def _validate_framework_payload(
    title: str,
    total_duration: str,
    max_marks: float,
    grand_total: float,
    sections: list[dict[str, Any]],
):
    errors: list[dict[str, Any]] = []
    if not title.strip():
        errors.append({"field": "title", "message": "Question Paper Title is required"})
    elif len(title.strip()) > 100:
        errors.append({"field": "title", "message": "Question Paper Title must be at most 100 characters"})

    if not _validate_duration(total_duration):
        errors.append({"field": "total_duration", "message": "Total Duration must be in HH:MM format"})

    if max_marks <= 0:
        errors.append({"field": "max_marks", "message": "Maximum Marks must be greater than 0"})

    if grand_total < max_marks:
        errors.append({"field": "grand_total", "message": "Grand Total must be greater than or equal to Maximum Marks"})

    if not sections:
        errors.append({"field": "sections", "message": "At least one section is required"})
    else:
        total_section_marks = 0.0
        for index, section in enumerate(sections):
            prefix = f"sections[{index}]"
            if not str(section.get("section_name", "")).strip():
                errors.append({"field": f"{prefix}.section_name", "message": "Section name is required"})
            if int(section.get("no_of_questions") or 0) < 1:
                errors.append({"field": f"{prefix}.no_of_questions", "message": "No. of questions must be at least 1"})
            section_marks = _normalize_number(section.get("max_marks"))
            if section_marks <= 0:
                errors.append({"field": f"{prefix}.max_marks", "message": "Section max marks must be greater than 0"})
            total_section_marks += section_marks

        if total_section_marks > grand_total:
            errors.append({"field": "sections", "message": "Sum of section max marks must not exceed Grand Total"})

    return errors


def _get_question_count(db: Session, qpd_id: int) -> int:
    count = db.execute(
        text(
            """
            SELECT COUNT(*)
            FROM cudos_qp_mainquestion_definition mq
            INNER JOIN cudos_qp_unit_definition qu ON qu.qpd_unitd_id = mq.qp_unitd_id
            WHERE qu.qpd_id = :qpd_id
            """
        ),
        {"qpd_id": qpd_id},
    ).scalar()
    return int(count or 0)


def _get_qp_header(db: Session, qpd_id: int):
    row = db.execute(
        text(
            """
            SELECT
                q.qpd_id,
                q.qpf_id,
                q.academic_batch_id,
                q.semester_id,
                q.crs_id,
                q.qpd_title,
                q.qpd_timing,
                q.qpd_gt_marks,
                q.qpd_max_marks,
                q.qpd_notes,
                q.qpd_num_units,
                q.qpd_type,
                q.ao_method_id,
                c.crs_code AS course_code,
                c.crs_title AS course_title,
                ab.academic_batch_code,
                sem.term_name,
                sem.semester,
                p.pgm_id AS program_id,
                TRIM(
                    CONCAT(
                        p.pgm_title,
                        CASE
                            WHEN COALESCE(NULLIF(TRIM(p.pgm_specialization), ''), '') = '' THEN ''
                            ELSE CONCAT(' - ', p.pgm_specialization)
                        END
                    )
                ) AS program_name
            FROM cudos_qp_definition q
            INNER JOIN iems_courses c ON c.crs_id = q.crs_id
            LEFT JOIN iems_academic_batch ab ON ab.academic_batch_id = q.academic_batch_id
            LEFT JOIN iems_semester sem ON sem.semester_id = q.semester_id
            LEFT JOIN iems_program p ON p.pgm_id = c.program_id
            WHERE q.qpd_id = :qpd_id
            """
        ),
        {"qpd_id": qpd_id},
    ).first()
    return dict(row._mapping) if row else None


def _get_section_rows(db: Session, qpd_id: int):
    return _rows_to_dicts(
        db.execute(
            text(
                """
                SELECT
                    qpd_unitd_id,
                    qpd_id,
                    qp_unit_code,
                    qp_total_unitquestion,
                    qp_attempt_unitquestion,
                    qp_utotal_marks,
                    FM
                FROM cudos_qp_unit_definition
                WHERE qpd_id = :qpd_id
                ORDER BY COALESCE(FM, 999999), qpd_unitd_id
                """
            ),
            {"qpd_id": qpd_id},
        ).fetchall()
    )


def _get_questions_and_mappings(db: Session, qpd_id: int):
    questions = _rows_to_dicts(
        db.execute(
            text(
                """
                SELECT
                    mq.qp_mq_id,
                    mq.qp_unitd_id,
                    mq.qp_mq_code,
                    mq.qp_subq_code,
                    mq.qp_content,
                    mq.qp_subq_marks
                FROM cudos_qp_mainquestion_definition mq
                INNER JOIN cudos_qp_unit_definition qu ON qu.qpd_unitd_id = mq.qp_unitd_id
                WHERE qu.qpd_id = :qpd_id
                ORDER BY COALESCE(qu.FM, 999999), mq.qp_mq_id
                """
            ),
            {"qpd_id": qpd_id},
        ).fetchall()
    )

    mappings = _rows_to_dicts(
        db.execute(
            text(
                """
                SELECT
                    m.qp_map_id,
                    m.qp_mq_id,
                    m.entity_id,
                    m.actual_mapped_id,
                    m.mapped_marks,
                    c.clo_code,
                    b.level AS bloom_level_code,
                    msr.pi_codes,
                    msr.msr_statement,
                    pi.pi_statement
                FROM cudos_qp_mapping_definition m
                INNER JOIN cudos_qp_mainquestion_definition mq ON mq.qp_mq_id = m.qp_mq_id
                INNER JOIN cudos_qp_unit_definition qu ON qu.qpd_unitd_id = mq.qp_unitd_id
                LEFT JOIN cudos_clo c ON c.clo_id = m.actual_mapped_id AND m.entity_id = :clo_entity
                LEFT JOIN cudos_bloom_level b ON b.bloom_id = m.actual_mapped_id AND m.entity_id = :bloom_entity
                LEFT JOIN cudos_measures msr ON msr.msr_id = m.actual_mapped_id AND m.entity_id = :pi_entity
                LEFT JOIN cudos_performance_indicator pi ON pi.pi_id = msr.pi_id
                WHERE qu.qpd_id = :qpd_id
                ORDER BY m.qp_map_id
                """
            ),
            {
                "qpd_id": qpd_id,
                "clo_entity": _get_entity_ids(db)["clo"],
                "bloom_entity": _get_entity_ids(db)["bloom"],
                "pi_entity": _get_entity_ids(db)["pi_code"],
            },
        ).fetchall()
    )

    return questions, mappings


def _compose_qp_payload(db: Session, qpd_id: int):
    header = _get_qp_header(db, qpd_id)
    if not header:
        return None

    entity_ids = _get_entity_ids(db)
    sections = _get_section_rows(db, qpd_id)
    questions, mappings = _get_questions_and_mappings(db, qpd_id)

    mapping_by_question: dict[int, dict[str, Any]] = {}
    for mapping in mappings:
        grouped = mapping_by_question.setdefault(
            mapping["qp_mq_id"],
            {"cos": [], "co_ids": [], "bloom": None, "pi_code": None},
        )
        if mapping["entity_id"] == entity_ids["clo"]:
            if mapping["actual_mapped_id"] not in grouped["co_ids"]:
                grouped["co_ids"].append(mapping["actual_mapped_id"])
                grouped["cos"].append(
                    {
                        "co_id": mapping["actual_mapped_id"],
                        "co_code": mapping["clo_code"],
                        "marks": _normalize_number(mapping["mapped_marks"]),
                    }
                )
        elif mapping["entity_id"] == entity_ids["bloom"]:
            grouped["bloom"] = {
                "bloom_level_id": mapping["actual_mapped_id"],
                "level_code": mapping["bloom_level_code"],
            }
        elif mapping["entity_id"] == entity_ids["pi_code"]:
            grouped["pi_code"] = {
                "pi_code_id": mapping["actual_mapped_id"],
                "pi_code": mapping["pi_codes"] or mapping["msr_statement"],
                "pi_statement": mapping["pi_statement"],
            }

    questions_by_section: dict[int, list[dict[str, Any]]] = {}
    for question in questions:
        qid = question["qp_mq_id"]
        grouped = mapping_by_question.get(qid, {"cos": [], "co_ids": [], "bloom": None, "pi_code": None})
        item = {
            "question_id": qid,
            "qp_unit_id": question["qp_unitd_id"],
            "question_number": question["qp_mq_code"],
            "question_text": question["qp_content"],
            "marks": _normalize_number(question["qp_subq_marks"]),
            "co_ids": grouped["co_ids"],
            "cos": grouped["cos"],
            "bloom_level_id": grouped["bloom"]["bloom_level_id"] if grouped["bloom"] else None,
            "bloom_level": grouped["bloom"]["level_code"] if grouped["bloom"] else None,
            "pi_code_id": grouped["pi_code"]["pi_code_id"] if grouped["pi_code"] else None,
            "pi_code": grouped["pi_code"]["pi_code"] if grouped["pi_code"] else None,
            "pi_statement": grouped["pi_code"]["pi_statement"] if grouped["pi_code"] else None,
        }
        questions_by_section.setdefault(question["qp_unitd_id"], []).append(item)

    section_payload = []
    for section in sections:
        section_questions = questions_by_section.get(section["qpd_unitd_id"], [])
        section_payload.append(
            {
                "id": section["qpd_unitd_id"],
                "section_name": section["qp_unit_code"],
                "no_of_questions": section["qp_total_unitquestion"],
                "attempt_questions": section["qp_attempt_unitquestion"],
                "max_marks": _normalize_number(section["qp_utotal_marks"]),
                "sort_order": section["FM"],
                "section_total_marks": round(sum(question["marks"] for question in section_questions), 2),
                "questions": section_questions,
            }
        )

    analysis = _compute_analysis_from_sections(section_payload, _normalize_number(header.get("qpd_gt_marks")))
    header["qp_status"] = "INITIATED" if _get_question_count(db, qpd_id) > 0 else "PENDING"

    return {
        "qp_definition": {
            "qpd_id": header["qpd_id"],
            "qpf_id": header["qpf_id"],
            "course_id": header["crs_id"],
            "course_code": header["course_code"],
            "course_title": header["course_title"],
            "curriculum_id": header["academic_batch_id"],
            "curriculum_name": header["academic_batch_code"],
            "semester_id": header["semester_id"],
            "term_name": header["term_name"],
            "semester": header["semester"],
            "program_id": header["program_id"],
            "program_name": header["program_name"],
            "title": header["qpd_title"],
            "total_duration": header["qpd_timing"],
            "max_marks": _normalize_number(header["qpd_max_marks"]),
            "grand_total": _normalize_number(header["qpd_gt_marks"]),
            "note": header["qpd_notes"],
            "status": header["qp_status"],
        },
        "sections": section_payload,
        "co_distribution": analysis["co_distribution"],
        "bloom_distribution": analysis["bloom_distribution"],
        "question_bloom_matrix": analysis["question_bloom_matrix"],
    }


def _compute_analysis_from_sections(sections: list[dict[str, Any]], grand_total: float):
    co_totals: dict[str, dict[str, Any]] = {}
    bloom_totals: dict[str, dict[str, Any]] = {}
    bloom_levels = set()
    matrix = []

    safe_total = grand_total if grand_total > 0 else 0.0

    for section in sections:
        for question in section["questions"]:
            marks = _normalize_number(question["marks"])
            matrix_row = {"q_number": question["question_number"]}
            if question["bloom_level"]:
                level = question["bloom_level"]
                bloom_levels.add(level)
                bloom_bucket = bloom_totals.setdefault(level, {"level_code": level, "marks": 0.0})
                bloom_bucket["marks"] += marks
                matrix_row[level] = marks
            for co in question["cos"]:
                co_code = co.get("co_code") or f"CO-{co.get('co_id')}"
                co_bucket = co_totals.setdefault(
                    co_code,
                    {
                        "co_id": co.get("co_id"),
                        "co_code": co_code,
                        "marks": 0.0,
                    },
                )
                co_bucket["marks"] += marks
            matrix.append(matrix_row)

    ordered_levels = sorted(bloom_levels)
    for row in matrix:
        for level in ordered_levels:
            row.setdefault(level, 0)

    co_distribution = []
    for item in sorted(co_totals.values(), key=lambda value: value["co_code"]):
        percent = round((item["marks"] / safe_total) * 100, 2) if safe_total else 0
        co_distribution.append({**item, "marks": round(item["marks"], 2), "percent": percent})

    bloom_distribution = []
    for item in sorted(bloom_totals.values(), key=lambda value: value["level_code"]):
        percent = round((item["marks"] / safe_total) * 100, 2) if safe_total else 0
        bloom_distribution.append({**item, "marks": round(item["marks"], 2), "percent": percent})

    return {
        "co_distribution": co_distribution,
        "bloom_distribution": bloom_distribution,
        "question_bloom_matrix": matrix,
    }


def _build_framework_sections(db: Session, framework_id: int):
    framework_sections = _rows_to_dicts(
        db.execute(
            text(
                """
                SELECT
                    qpf_unit_id,
                    qpf_unit_code,
                    qpf_num_mquestions,
                    qpf_utotal_marks
                FROM cudos_qpf_unit
                WHERE qpf_id = :framework_id
                ORDER BY qpf_unit_id
                """
            ),
            {"framework_id": framework_id},
        ).fetchall()
    )
    return [
        {
            "section_name": item["qpf_unit_code"],
            "no_of_questions": int(item["qpf_num_mquestions"] or 1),
            "max_marks": _normalize_number(item["qpf_utotal_marks"]),
        }
        for item in framework_sections
    ]


def _section_used_marks(db: Session, qp_unit_id: int, exclude_question_id: Optional[int] = None):
    query = """
        SELECT COALESCE(SUM(qp_subq_marks), 0)
        FROM cudos_qp_mainquestion_definition
        WHERE qp_unitd_id = :qp_unit_id
    """
    params = {"qp_unit_id": qp_unit_id}
    if exclude_question_id:
        query += " AND qp_mq_id <> :exclude_question_id"
        params["exclude_question_id"] = exclude_question_id
    return _normalize_number(db.execute(text(query), params).scalar())


def _get_unit_row(db: Session, qp_unit_id: int):
    row = db.execute(
        text(
            """
            SELECT qpd_unitd_id, qpd_id, qp_utotal_marks
            FROM cudos_qp_unit_definition
            WHERE qpd_unitd_id = :qp_unit_id
            """
        ),
        {"qp_unit_id": qp_unit_id},
    ).first()
    return dict(row._mapping) if row else None


def _get_course_context(
    db: Session,
    course_id: int,
    curriculum_id: int,
    semester_id: int,
):
    course = db.execute(
        text(
            """
            SELECT
                c.crs_id,
                c.crs_code,
                c.crs_title,
                COALESCE(c.total_marks, c.cia_max_marks + c.see_max_marks, c.see_max_marks) AS total_marks,
                TRIM(
                    CONCAT(
                        p.pgm_title,
                        CASE
                            WHEN COALESCE(NULLIF(TRIM(p.pgm_specialization), ''), '') = '' THEN ''
                            ELSE CONCAT(' - ', p.pgm_specialization)
                        END
                    )
                ) AS program_name,
                p.pgm_id AS program_id,
                ab.academic_batch_code,
                sem.term_name,
                sem.semester
            FROM iems_courses c
            LEFT JOIN iems_program p ON p.pgm_id = c.program_id
            LEFT JOIN iems_academic_batch ab ON ab.academic_batch_id = c.academic_batch_id
            LEFT JOIN iems_semester sem ON sem.semester_id = :semester_id
            WHERE c.crs_id = :course_id
              AND c.academic_batch_id = :curriculum_id
            """
        ),
        {"course_id": course_id, "curriculum_id": curriculum_id, "semester_id": semester_id},
    ).first()
    if not course:
        return None

    qpd = db.execute(
        text(
            """
            SELECT qpd_id
            FROM cudos_qp_definition
            WHERE crs_id = :course_id
              AND academic_batch_id = :curriculum_id
              AND semester_id = :semester_id
            ORDER BY qpd_id DESC
            LIMIT 1
            """
        ),
        {"course_id": course_id, "curriculum_id": curriculum_id, "semester_id": semester_id},
    ).scalar()

    return {**dict(course._mapping), "qpd_id": qpd}


def _metadata_payload(db: Session, course_id: int, curriculum_id: int, semester_id: int):
    cos = _rows_to_dicts(
        db.execute(
            text(
                """
                SELECT clo_id AS id, clo_code AS code, clo_statement AS name
                FROM cudos_clo
                WHERE crs_id = :course_id
                  AND academic_batch_id = :curriculum_id
                  AND semester_id = :semester_id
                ORDER BY clo_code
                """
            ),
            {"course_id": course_id, "curriculum_id": curriculum_id, "semester_id": semester_id},
        ).fetchall()
    )
    bloom_levels = _rows_to_dicts(
        db.execute(
            text(
                """
                SELECT bloom_id AS id, level AS code, CONCAT(level, ' - ', learning) AS name
                FROM cudos_bloom_level
                ORDER BY level
                """
            )
        ).fetchall()
    )
    pi_codes = _rows_to_dicts(
        db.execute(
            text(
                """
                SELECT
                    msr_id AS id,
                    COALESCE(NULLIF(TRIM(pi_codes), ''), CONCAT('PI-', msr_id)) AS code,
                    msr_statement AS name
                FROM cudos_measures
                ORDER BY COALESCE(NULLIF(TRIM(pi_codes), ''), CONCAT('PI-', msr_id))
                """
            )
        ).fetchall()
    )
    return {"cos": cos, "bloom_levels": bloom_levels, "pi_codes": pi_codes}


@router.get("/filters/schools")
def get_school_filters(db: Session = Depends(get_db)):
    try:
        rows = db.execute(
            text(
                """
                SELECT DISTINCT s.school_id AS id, s.school_name AS name
                FROM iems_school s
                INNER JOIN iems_department d ON d.school_id = s.school_id AND d.status = 1
                INNER JOIN iems_program p ON p.dept_id = d.dept_id AND p.status = 1
                INNER JOIN iems_academic_batch ab ON ab.pgm_id = p.pgm_id AND ab.status = 1
                WHERE s.status = 1
                ORDER BY s.school_name
                """
            )
        ).fetchall()
        return _success(_rows_to_dicts(rows))
    except Exception as exc:
        return _error(f"Error fetching schools: {str(exc)}", 500)


@router.get("/filters/programs")
def get_program_filters(school_id: int = Query(...), db: Session = Depends(get_db)):
    try:
        rows = db.execute(
            text(
                """
                SELECT DISTINCT
                    p.pgm_id AS id,
                    TRIM(
                        CONCAT(
                            p.pgm_title,
                            CASE
                                WHEN COALESCE(NULLIF(TRIM(p.pgm_specialization), ''), '') = '' THEN ''
                                ELSE CONCAT(' - ', p.pgm_specialization)
                            END
                        )
                    ) AS name
                FROM iems_program p
                INNER JOIN iems_department d ON d.dept_id = p.dept_id AND d.status = 1
                INNER JOIN iems_academic_batch ab ON ab.pgm_id = p.pgm_id AND ab.status = 1
                WHERE p.status = 1
                  AND d.school_id = :school_id
                ORDER BY name
                """
            ),
            {"school_id": school_id},
        ).fetchall()
        return _success(_rows_to_dicts(rows))
    except Exception as exc:
        return _error(f"Error fetching programs: {str(exc)}", 500)


@router.get("/filters/curriculums")
def get_curriculum_filters(program_id: int = Query(...), db: Session = Depends(get_db)):
    try:
        rows = db.execute(
            text(
                """
                SELECT DISTINCT
                    ab.academic_batch_id,
                    ab.academic_batch_code,
                    CONCAT(p.pgm_title, ' ', ab.start_year, '-', ab.end_year) AS curriculum_name
                FROM iems_academic_batch ab
                INNER JOIN iems_program p ON p.pgm_id = ab.pgm_id AND p.status = 1
                WHERE ab.status = 1
                  AND ab.pgm_id = :program_id
                ORDER BY ab.start_year DESC, ab.end_year DESC, ab.academic_batch_id DESC
                """
            ),
            {"program_id": program_id},
        ).fetchall()
        return _success(_rows_to_dicts(rows))
    except Exception as exc:
        return _error(f"Error fetching curriculums: {str(exc)}", 500)


@router.get("/filters/terms")
def get_term_filters(academic_batch_id: int = Query(...), db: Session = Depends(get_db)):
    try:
        rows = db.execute(
            text(
                """
                SELECT
                    semester_id,
                    semester,
                    term_name,
                    CONCAT(COALESCE(CAST(semester AS CHAR), ''), ' - ', COALESCE(term_name, semester_desc)) AS display_name
                FROM iems_semester
                WHERE academic_batch_id = :academic_batch_id
                  AND status = 1
                ORDER BY semester
                """
            ),
            {"academic_batch_id": academic_batch_id},
        ).fetchall()
        return _success(_rows_to_dicts(rows))
    except Exception as exc:
        return _error(f"Error fetching terms: {str(exc)}", 500)


@router.get("/list")
def get_model_question_paper_list(
    school_id: int = Query(...),
    program_id: int = Query(...),
    academic_batch_id: int = Query(...),
    semester_id: int = Query(...),
    search: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    try:
        params = {
            "school_id": school_id,
            "program_id": program_id,
            "academic_batch_id": academic_batch_id,
            "semester_id": semester_id,
            "search": f"%{search.strip()}%" if search and search.strip() else None,
            "limit": limit,
            "offset": offset,
        }
        base_from = """
            FROM iems_courses c
            INNER JOIN iems_academic_batch ab ON ab.academic_batch_id = c.academic_batch_id AND ab.status = 1
            INNER JOIN iems_program p ON p.pgm_id = c.program_id AND p.status = 1
            INNER JOIN iems_department d ON d.dept_id = p.dept_id AND d.status = 1
            INNER JOIN iems_semester sem ON sem.academic_batch_id = c.academic_batch_id
                AND sem.semester = c.semester
                AND sem.semester_id = :semester_id
                AND sem.status = 1
            LEFT JOIN (
                SELECT q.crs_id, q.academic_batch_id, q.semester_id, MAX(q.qpd_id) AS qpd_id
                FROM cudos_qp_definition q
                GROUP BY q.crs_id, q.academic_batch_id, q.semester_id
            ) latest_qp
                ON latest_qp.crs_id = c.crs_id
               AND latest_qp.academic_batch_id = c.academic_batch_id
               AND latest_qp.semester_id = sem.semester_id
            LEFT JOIN cudos_qp_definition qp ON qp.qpd_id = latest_qp.qpd_id
            LEFT JOIN (
                SELECT
                    qu.qpd_id,
                    COUNT(mq.qp_mq_id) AS question_count
                FROM cudos_qp_unit_definition qu
                LEFT JOIN cudos_qp_mainquestion_definition mq ON mq.qp_unitd_id = qu.qpd_unitd_id
                GROUP BY qu.qpd_id
            ) qc ON qc.qpd_id = qp.qpd_id
            LEFT JOIN (
                SELECT
                    cf.crs_id,
                    GROUP_CONCAT(
                        DISTINCT COALESCE(
                            NULLIF(TRIM(emp.emp_full_name), ''),
                            TRIM(CONCAT_WS(' ',
                                NULLIF(TRIM(emp.title), ''),
                                NULLIF(TRIM(emp.emp_first_name), ''),
                                NULLIF(TRIM(emp.emp_middle_name), ''),
                                NULLIF(TRIM(emp.emp_last_name), '')
                            ))
                        )
                        ORDER BY emp.emp_full_name SEPARATOR ', '
                    ) AS course_owner
                FROM iems_crs_faculty cf
                INNER JOIN tms_employee emp ON emp.tms_emp_id = cf.faculty_id AND emp.status = 1
                GROUP BY cf.crs_id
            ) faculty ON faculty.crs_id = c.crs_id
            LEFT JOIN (
                SELECT qpd_id, MAX(file_name) AS file_name
                FROM cudos_qp_upload
                GROUP BY qpd_id
            ) upload ON upload.qpd_id = qp.qpd_id
            WHERE c.status = 1
              AND d.school_id = :school_id
              AND c.program_id = :program_id
              AND c.academic_batch_id = :academic_batch_id
              AND (
                    :search IS NULL
                    OR c.crs_code LIKE :search
                    OR c.crs_title LIKE :search
                    OR faculty.course_owner LIKE :search
                  )
        """

        total = db.execute(text(f"SELECT COUNT(*) {base_from}"), params).scalar() or 0
        rows = _rows_to_dicts(
            db.execute(
                text(
                    f"""
                    SELECT
                        c.crs_id,
                        qp.qpd_id,
                        c.crs_code AS course_code,
                        c.crs_title AS course_title,
                        CASE
                            WHEN LOWER(COALESCE(c.crs_type, '')) IN ('e', '2', 'elective') THEN 'Elective'
                            WHEN COALESCE(c.elective_crs_flag, 0) = 1 THEN 'Elective'
                            ELSE 'Core'
                        END AS core_or_elective,
                        COALESCE(c.total_credits, c.credit_hours) AS credits,
                        COALESCE(qp.qpd_gt_marks, qp.qpd_max_marks, c.total_marks, c.see_max_marks) AS total_marks,
                        COALESCE(NULLIF(faculty.course_owner, ''), '-') AS course_owner,
                        CASE
                            WHEN c.lab_course = '1' THEN 'Practical'
                            WHEN c.crs_mode = 1 THEN 'Practical'
                            ELSE 'Theory'
                        END AS mode,
                        sem.semester_id,
                        c.academic_batch_id,
                        CASE
                            WHEN qp.qpd_id IS NOT NULL THEN 'View Model QP'
                            ELSE 'QP not defined'
                        END AS view_qp_label,
                        CASE
                            WHEN qp.qpd_id IS NULL THEN 'Pending'
                            WHEN COALESCE(qc.question_count, 0) > 0 THEN 'Initiated'
                            ELSE 'Pending'
                        END AS model_qp_status,
                        qp.qpd_title,
                        upload.file_name,
                        COALESCE(qc.question_count, 0) AS question_count
                    {base_from}
                    ORDER BY c.crs_code
                    LIMIT :limit OFFSET :offset
                    """
                ),
                params,
            ).fetchall()
        )
        for index, row in enumerate(rows, start=offset + 1):
            row["si_no"] = index
            row["manage_qp_label"] = "Add / Edit Model QP"
            row["import_qp_label"] = "Import Model QP"
        return _success({"total": total, "limit": limit, "offset": offset, "items": rows})
    except Exception as exc:
        return _error(f"Error fetching model question paper list: {str(exc)}", 500)


@router.get("/context")
def get_qp_context(
    course_id: int = Query(...),
    curriculum_id: int = Query(...),
    semester_id: int = Query(...),
    db: Session = Depends(get_db),
):
    try:
        context = _get_course_context(db, course_id, curriculum_id, semester_id)
        if not context:
            return _error("Course context not found", 404)
        payload = {
            "course_context": context,
            "metadata": _metadata_payload(db, course_id, curriculum_id, semester_id),
        }
        if context["qpd_id"]:
            payload["question_paper"] = _compose_qp_payload(db, int(context["qpd_id"]))
        else:
            payload["question_paper"] = None
        return _success(payload)
    except Exception as exc:
        return _error(f"Error fetching question paper context: {str(exc)}", 500)


@router.get("/frameworks")
def get_frameworks(db: Session = Depends(get_db)):
    try:
        rows = _rows_to_dicts(
            db.execute(
                text(
                    """
                    SELECT
                        qpf.qpf_id AS id,
                        COALESCE(NULLIF(TRIM(qpf.qpf_type), ''), qpf.qpf_title, CONCAT('Framework ', qpf.qpf_id)) AS type_name,
                        qpf.qpf_title,
                        qpf.qpf_gt_marks,
                        qpf.qpf_max_marks
                    FROM cudos_qp_framework qpf
                    ORDER BY qpf.qpf_type, qpf.qpf_title, qpf.qpf_id
                    """
                )
            ).fetchall()
        )
        for row in rows:
            sections = _build_framework_sections(db, row["id"])
            row["sections_preview"] = sections
        return _success(rows)
    except Exception as exc:
        return _error(f"Error fetching frameworks: {str(exc)}", 500)


@router.get("/course-definitions")
def get_course_definitions(
    course_id: int = Query(...),
    curriculum_id: int = Query(...),
    semester_id: int = Query(...),
    db: Session = Depends(get_db),
):
    try:
        rows = _rows_to_dicts(
            db.execute(
                text(
                    """
                    SELECT
                        qpd_id,
                        qpd_title,
                        qpd_timing,
                        qpd_gt_marks,
                        qpd_max_marks,
                        created_date
                    FROM cudos_qp_definition
                    WHERE crs_id = :course_id
                      AND academic_batch_id = :curriculum_id
                      AND semester_id = :semester_id
                    ORDER BY qpd_id DESC
                    """
                ),
                {"course_id": course_id, "curriculum_id": curriculum_id, "semester_id": semester_id},
            ).fetchall()
        )
        for row in rows:
            row["qp_status"] = "INITIATED" if _get_question_count(db, int(row["qpd_id"])) > 0 else "PENDING"
        return _success(rows)
    except Exception as exc:
        return _error(f"Error fetching source question papers: {str(exc)}", 500)


@router.get("/{qp_definition_id}")
def get_qp_definition(qp_definition_id: int, db: Session = Depends(get_db)):
    try:
        payload = _compose_qp_payload(db, qp_definition_id)
        if not payload:
            return _error("Question paper definition not found", 404)
        return _success(payload)
    except Exception as exc:
        return _error(f"Error fetching question paper definition: {str(exc)}", 500)


@router.get("/{qp_definition_id}/analysis")
def get_qp_analysis(qp_definition_id: int, db: Session = Depends(get_db)):
    try:
        payload = _compose_qp_payload(db, qp_definition_id)
        if not payload:
            return _error("Question paper definition not found", 404)
        return _success(
            {
                "co_distribution": payload["co_distribution"],
                "bloom_distribution": payload["bloom_distribution"],
                "question_bloom_matrix": payload["question_bloom_matrix"],
            }
        )
    except Exception as exc:
        return _error(f"Error fetching question paper analysis: {str(exc)}", 500)


@router.post("/create-framework")
def create_framework(
    request: CreateFrameworkRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        sections = [section.model_dump() for section in request.sections]
        if request.use_framework and request.framework_type_id:
            sections = _build_framework_sections(db, request.framework_type_id)
            if not sections:
                return _error("Selected framework has no sections configured", 400)

        errors = _validate_framework_payload(
            request.title,
            request.total_duration,
            request.max_marks,
            request.grand_total,
            sections,
        )
        if errors:
            return _error("Validation failed", 400, errors)

        duplicate = db.execute(
            text(
                """
                SELECT qpd_id
                FROM cudos_qp_definition
                WHERE crs_id = :course_id
                  AND academic_batch_id = :curriculum_id
                  AND semester_id = :semester_id
                LIMIT 1
                """
            ),
            {
                "course_id": request.course_id,
                "curriculum_id": request.curriculum_id,
                "semester_id": request.semester_id,
            },
        ).first()
        if duplicate:
            return _error("Model question paper already exists for this course, curriculum, and term", 409)

        today = date.today()
        user_id = current_user.get("user_id")
        result = db.execute(
            text(
                """
                INSERT INTO cudos_qp_definition (
                    qpf_id,
                    qpd_type,
                    cia_model_qp,
                    qp_rollout,
                    academic_batch_id,
                    semester_id,
                    crs_id,
                    qpd_title,
                    qpd_timing,
                    qpd_gt_marks,
                    qpd_max_marks,
                    qpd_notes,
                    qpd_num_units,
                    created_by,
                    created_date,
                    modified_by,
                    modified_date
                ) VALUES (
                    :qpf_id,
                    :qpd_type,
                    0,
                    0,
                    :academic_batch_id,
                    :semester_id,
                    :crs_id,
                    :qpd_title,
                    :qpd_timing,
                    :qpd_gt_marks,
                    :qpd_max_marks,
                    :qpd_notes,
                    :qpd_num_units,
                    :created_by,
                    :created_date,
                    :modified_by,
                    :modified_date
                )
                """
            ),
            {
                "qpf_id": request.framework_type_id if request.use_framework else None,
                "qpd_type": 1,
                "academic_batch_id": request.curriculum_id,
                "semester_id": request.semester_id,
                "crs_id": request.course_id,
                "qpd_title": request.title.strip(),
                "qpd_timing": request.total_duration,
                "qpd_gt_marks": request.grand_total,
                "qpd_max_marks": request.max_marks,
                "qpd_notes": request.note.strip() if request.note else None,
                "qpd_num_units": len(sections),
                "created_by": user_id,
                "created_date": today,
                "modified_by": user_id,
                "modified_date": today,
            },
        )
        qpd_id = int(result.lastrowid)

        for index, section in enumerate(sections, start=1):
            db.execute(
                text(
                    """
                    INSERT INTO cudos_qp_unit_definition (
                        qpd_id,
                        qp_unit_code,
                        qp_total_unitquestion,
                        qp_attempt_unitquestion,
                        qp_utotal_marks,
                        created_by,
                        created_date,
                        modified_by,
                        modified_date,
                        FM
                    ) VALUES (
                        :qpd_id,
                        :qp_unit_code,
                        :qp_total_unitquestion,
                        :qp_attempt_unitquestion,
                        :qp_utotal_marks,
                        :created_by,
                        :created_date,
                        :modified_by,
                        :modified_date,
                        :sort_order
                    )
                    """
                ),
                {
                    "qpd_id": qpd_id,
                    "qp_unit_code": section["section_name"].strip(),
                    "qp_total_unitquestion": section["no_of_questions"],
                    "qp_attempt_unitquestion": section["no_of_questions"],
                    "qp_utotal_marks": section["max_marks"],
                    "created_by": user_id,
                    "created_date": today,
                    "modified_by": user_id,
                    "modified_date": today,
                    "sort_order": index,
                },
            )
        db.commit()
        return _success(_compose_qp_payload(db, qpd_id), "Question paper framework created successfully")
    except Exception as exc:
        db.rollback()
        return _error(f"Error creating question paper framework: {str(exc)}", 500)


@router.put("/{qp_definition_id}/framework")
def update_framework(
    qp_definition_id: int,
    request: UpdateFrameworkRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        existing = _get_qp_header(db, qp_definition_id)
        if not existing:
            return _error("Question paper definition not found", 404)

        sections = [section.model_dump() for section in request.sections]
        errors = _validate_framework_payload(
            request.title,
            request.total_duration,
            request.max_marks,
            request.grand_total,
            sections,
        )
        if errors:
            return _error("Validation failed", 400, errors)

        today = date.today()
        user_id = current_user.get("user_id")
        db.execute(
            text(
                """
                UPDATE cudos_qp_definition
                SET qpd_title = :qpd_title,
                    qpd_timing = :qpd_timing,
                    qpd_gt_marks = :qpd_gt_marks,
                    qpd_max_marks = :qpd_max_marks,
                    qpd_notes = :qpd_notes,
                    qpd_num_units = :qpd_num_units,
                    modified_by = :modified_by,
                    modified_date = :modified_date
                WHERE qpd_id = :qpd_id
                """
            ),
            {
                "qpd_id": qp_definition_id,
                "qpd_title": request.title.strip(),
                "qpd_timing": request.total_duration,
                "qpd_gt_marks": request.grand_total,
                "qpd_max_marks": request.max_marks,
                "qpd_notes": request.note.strip() if request.note else None,
                "qpd_num_units": len(sections),
                "modified_by": user_id,
                "modified_date": today,
            },
        )

        existing_section_ids = {
            int(row["qpd_unitd_id"])
            for row in _rows_to_dicts(
                db.execute(
                    text("SELECT qpd_unitd_id FROM cudos_qp_unit_definition WHERE qpd_id = :qpd_id"),
                    {"qpd_id": qp_definition_id},
                ).fetchall()
            )
        }
        kept_section_ids: set[int] = set()
        for index, section in enumerate(sections, start=1):
            if section.get("id"):
                kept_section_ids.add(int(section["id"]))
                db.execute(
                    text(
                        """
                        UPDATE cudos_qp_unit_definition
                        SET qp_unit_code = :qp_unit_code,
                            qp_total_unitquestion = :qp_total_unitquestion,
                            qp_attempt_unitquestion = :qp_attempt_unitquestion,
                            qp_utotal_marks = :qp_utotal_marks,
                            FM = :sort_order,
                            modified_by = :modified_by,
                            modified_date = :modified_date
                        WHERE qpd_unitd_id = :qpd_unitd_id
                          AND qpd_id = :qpd_id
                        """
                    ),
                    {
                        "qpd_unitd_id": section["id"],
                        "qpd_id": qp_definition_id,
                        "qp_unit_code": section["section_name"].strip(),
                        "qp_total_unitquestion": section["no_of_questions"],
                        "qp_attempt_unitquestion": section["no_of_questions"],
                        "qp_utotal_marks": section["max_marks"],
                        "sort_order": index,
                        "modified_by": user_id,
                        "modified_date": today,
                    },
                )
            else:
                insert_result = db.execute(
                    text(
                        """
                        INSERT INTO cudos_qp_unit_definition (
                            qpd_id,
                            qp_unit_code,
                            qp_total_unitquestion,
                            qp_attempt_unitquestion,
                            qp_utotal_marks,
                            created_by,
                            created_date,
                            modified_by,
                            modified_date,
                            FM
                        ) VALUES (
                            :qpd_id,
                            :qp_unit_code,
                            :qp_total_unitquestion,
                            :qp_attempt_unitquestion,
                            :qp_utotal_marks,
                            :created_by,
                            :created_date,
                            :modified_by,
                            :modified_date,
                            :sort_order
                        )
                        """
                    ),
                    {
                        "qpd_id": qp_definition_id,
                        "qp_unit_code": section["section_name"].strip(),
                        "qp_total_unitquestion": section["no_of_questions"],
                        "qp_attempt_unitquestion": section["no_of_questions"],
                        "qp_utotal_marks": section["max_marks"],
                        "created_by": user_id,
                        "created_date": today,
                        "modified_by": user_id,
                        "modified_date": today,
                        "sort_order": index,
                    },
                )
                kept_section_ids.add(int(insert_result.lastrowid))

        deleted_section_ids = list(existing_section_ids - kept_section_ids)
        if deleted_section_ids:
            section_delete_bind = bindparam("section_ids", expanding=True)
            db.execute(
                text(
                    """
                    DELETE m
                    FROM cudos_qp_mapping_definition m
                    INNER JOIN cudos_qp_mainquestion_definition mq ON mq.qp_mq_id = m.qp_mq_id
                    WHERE mq.qp_unitd_id IN :section_ids
                    """
                ).bindparams(section_delete_bind),
                {"section_ids": deleted_section_ids},
            )
            db.execute(
                text("DELETE FROM cudos_qp_mainquestion_definition WHERE qp_unitd_id IN :section_ids").bindparams(
                    section_delete_bind
                ),
                {"section_ids": deleted_section_ids},
            )
            db.execute(
                text("DELETE FROM cudos_qp_unit_definition WHERE qpd_unitd_id IN :section_ids").bindparams(
                    section_delete_bind
                ),
                {"section_ids": deleted_section_ids},
            )
        db.commit()
        return _success(_compose_qp_payload(db, qp_definition_id), "Question paper framework updated successfully")
    except Exception as exc:
        db.rollback()
        return _error(f"Error updating question paper framework: {str(exc)}", 500)


def _insert_question_mappings(
    db: Session,
    qp_mq_id: int,
    marks: float,
    co_ids: list[int],
    bloom_level_id: int,
    pi_code_id: Optional[int],
    user_id: Optional[int],
    today: date,
):
    entity_ids = _get_entity_ids(db)
    for co_id in co_ids:
        db.execute(
            text(
                """
                INSERT INTO cudos_qp_mapping_definition (
                    qp_mq_id, entity_id, actual_mapped_id, created_by, created_date, modified_by, modified_date, mapped_marks, mapped_percentage
                ) VALUES (
                    :qp_mq_id, :entity_id, :actual_mapped_id, :created_by, :created_date, :modified_by, :modified_date, :mapped_marks, :mapped_percentage
                )
                """
            ),
            {
                "qp_mq_id": qp_mq_id,
                "entity_id": entity_ids["clo"],
                "actual_mapped_id": co_id,
                "created_by": user_id,
                "created_date": today,
                "modified_by": user_id,
                "modified_date": today,
                "mapped_marks": marks,
                "mapped_percentage": 100,
            },
        )
    db.execute(
        text(
            """
            INSERT INTO cudos_qp_mapping_definition (
                qp_mq_id, entity_id, actual_mapped_id, created_by, created_date, modified_by, modified_date, mapped_marks, mapped_percentage
            ) VALUES (
                :qp_mq_id, :entity_id, :actual_mapped_id, :created_by, :created_date, :modified_by, :modified_date, :mapped_marks, :mapped_percentage
            )
            """
        ),
        {
            "qp_mq_id": qp_mq_id,
            "entity_id": entity_ids["bloom"],
            "actual_mapped_id": bloom_level_id,
            "created_by": user_id,
            "created_date": today,
            "modified_by": user_id,
            "modified_date": today,
            "mapped_marks": marks,
            "mapped_percentage": 100,
        },
    )
    if pi_code_id:
        db.execute(
            text(
                """
                INSERT INTO cudos_qp_mapping_definition (
                    qp_mq_id, entity_id, actual_mapped_id, created_by, created_date, modified_by, modified_date, mapped_marks, mapped_percentage
                ) VALUES (
                    :qp_mq_id, :entity_id, :actual_mapped_id, :created_by, :created_date, :modified_by, :modified_date, :mapped_marks, :mapped_percentage
                )
                """
            ),
            {
                "qp_mq_id": qp_mq_id,
                "entity_id": entity_ids["pi_code"],
                "actual_mapped_id": pi_code_id,
                "created_by": user_id,
                "created_date": today,
                "modified_by": user_id,
                "modified_date": today,
                "mapped_marks": marks,
                "mapped_percentage": 100,
            },
        )


@router.post("/{qp_definition_id}/questions")
def add_question(
    qp_definition_id: int,
    request: QuestionPayload,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        if not request.co_ids:
            return _error("At least one CO must be mapped", 400, [{"field": "co_ids", "message": "Select at least one CO"}])

        unit = _get_unit_row(db, request.qp_unit_id)
        if not unit or int(unit["qpd_id"]) != qp_definition_id:
            return _error("Selected section does not belong to this question paper", 400)

        used_marks = _section_used_marks(db, request.qp_unit_id)
        remaining_marks = _normalize_number(unit["qp_utotal_marks"]) - used_marks
        if request.marks > remaining_marks:
            return _error(
                "Question marks exceed the remaining marks available in this section",
                400,
                [{"field": "marks", "message": f"Remaining marks for section: {round(remaining_marks, 2)}"}],
            )

        user_id = current_user.get("user_id")
        today = date.today()
        result = db.execute(
            text(
                """
                INSERT INTO cudos_qp_mainquestion_definition (
                    qp_unitd_id, qp_mq_code, qp_content, qp_subq_marks, created_by, created_date, modified_by, modified_date
                ) VALUES (
                    :qp_unitd_id, :qp_mq_code, :qp_content, :qp_subq_marks, :created_by, :created_date, :modified_by, :modified_date
                )
                """
            ),
            {
                "qp_unitd_id": request.qp_unit_id,
                "qp_mq_code": request.question_number,
                "qp_content": request.question_text,
                "qp_subq_marks": request.marks,
                "created_by": user_id,
                "created_date": today,
                "modified_by": user_id,
                "modified_date": today,
            },
        )
        _insert_question_mappings(
            db,
            int(result.lastrowid),
            request.marks,
            request.co_ids,
            request.bloom_level_id,
            request.pi_code_id,
            user_id,
            today,
        )
        db.commit()
        return _success(_compose_qp_payload(db, qp_definition_id), "Question added successfully")
    except Exception as exc:
        db.rollback()
        return _error(f"Error adding question: {str(exc)}", 500)


@router.put("/questions/{question_id}")
def update_question(
    question_id: int,
    request: QuestionPayload,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        if not request.co_ids:
            return _error("At least one CO must be mapped", 400, [{"field": "co_ids", "message": "Select at least one CO"}])

        question_row = db.execute(
            text(
                """
                SELECT mq.qp_mq_id, mq.qp_unitd_id, qu.qpd_id
                FROM cudos_qp_mainquestion_definition mq
                INNER JOIN cudos_qp_unit_definition qu ON qu.qpd_unitd_id = mq.qp_unitd_id
                WHERE mq.qp_mq_id = :question_id
                """
            ),
            {"question_id": question_id},
        ).first()
        if not question_row:
            return _error("Question not found", 404)

        unit = _get_unit_row(db, request.qp_unit_id)
        if not unit or int(unit["qpd_id"]) != int(question_row.qpd_id):
            return _error("Selected section does not belong to this question paper", 400)

        used_marks = _section_used_marks(db, request.qp_unit_id, exclude_question_id=question_id)
        remaining_marks = _normalize_number(unit["qp_utotal_marks"]) - used_marks
        if request.marks > remaining_marks:
            return _error(
                "Question marks exceed the remaining marks available in this section",
                400,
                [{"field": "marks", "message": f"Remaining marks for section: {round(remaining_marks, 2)}"}],
            )

        user_id = current_user.get("user_id")
        today = date.today()
        db.execute(
            text(
                """
                UPDATE cudos_qp_mainquestion_definition
                SET qp_unitd_id = :qp_unitd_id,
                    qp_mq_code = :qp_mq_code,
                    qp_content = :qp_content,
                    qp_subq_marks = :qp_subq_marks,
                    modified_by = :modified_by,
                    modified_date = :modified_date
                WHERE qp_mq_id = :question_id
                """
            ),
            {
                "question_id": question_id,
                "qp_unitd_id": request.qp_unit_id,
                "qp_mq_code": request.question_number,
                "qp_content": request.question_text,
                "qp_subq_marks": request.marks,
                "modified_by": user_id,
                "modified_date": today,
            },
        )
        db.execute(text("DELETE FROM cudos_qp_mapping_definition WHERE qp_mq_id = :question_id"), {"question_id": question_id})
        _insert_question_mappings(
            db,
            question_id,
            request.marks,
            request.co_ids,
            request.bloom_level_id,
            request.pi_code_id,
            user_id,
            today,
        )
        db.commit()
        return _success(_compose_qp_payload(db, int(question_row.qpd_id)), "Question updated successfully")
    except Exception as exc:
        db.rollback()
        return _error(f"Error updating question: {str(exc)}", 500)


@router.delete("/questions/{question_id}")
def delete_question(question_id: int, db: Session = Depends(get_db)):
    try:
        question_row = db.execute(
            text(
                """
                SELECT qu.qpd_id
                FROM cudos_qp_mainquestion_definition mq
                INNER JOIN cudos_qp_unit_definition qu ON qu.qpd_unitd_id = mq.qp_unitd_id
                WHERE mq.qp_mq_id = :question_id
                """
            ),
            {"question_id": question_id},
        ).first()
        if not question_row:
            return _error("Question not found", 404)

        db.execute(text("DELETE FROM cudos_qp_mapping_definition WHERE qp_mq_id = :question_id"), {"question_id": question_id})
        db.execute(text("DELETE FROM cudos_qp_mainquestion_definition WHERE qp_mq_id = :question_id"), {"question_id": question_id})
        db.commit()
        return _success(
            {
                "qpd_id": int(question_row.qpd_id),
                "remaining_question_count": _get_question_count(db, int(question_row.qpd_id)),
            },
            "Question deleted successfully",
        )
    except Exception as exc:
        db.rollback()
        return _error(f"Error deleting question: {str(exc)}", 500)


@router.delete("/{qp_definition_id}")
def delete_qp_definition(qp_definition_id: int, db: Session = Depends(get_db)):
    try:
        existing = _get_qp_header(db, qp_definition_id)
        if not existing:
            return _error("Question paper definition not found", 404)

        db.execute(
            text(
                """
                DELETE m
                FROM cudos_qp_mapping_definition m
                INNER JOIN cudos_qp_mainquestion_definition mq ON mq.qp_mq_id = m.qp_mq_id
                INNER JOIN cudos_qp_unit_definition qu ON qu.qpd_unitd_id = mq.qp_unitd_id
                WHERE qu.qpd_id = :qpd_id
                """
            ),
            {"qpd_id": qp_definition_id},
        )
        db.execute(
            text(
                """
                DELETE mq
                FROM cudos_qp_mainquestion_definition mq
                INNER JOIN cudos_qp_unit_definition qu ON qu.qpd_unitd_id = mq.qp_unitd_id
                WHERE qu.qpd_id = :qpd_id
                """
            ),
            {"qpd_id": qp_definition_id},
        )
        db.execute(text("DELETE FROM cudos_qp_unit_definition WHERE qpd_id = :qpd_id"), {"qpd_id": qp_definition_id})
        db.execute(text("DELETE FROM cudos_qp_upload WHERE qpd_id = :qpd_id"), {"qpd_id": qp_definition_id})
        db.execute(text("DELETE FROM cudos_qp_definition WHERE qpd_id = :qpd_id"), {"qpd_id": qp_definition_id})
        db.commit()
        return _success(None, "Question paper deleted successfully")
    except Exception as exc:
        db.rollback()
        return _error(f"Error deleting question paper definition: {str(exc)}", 500)


@router.post("/import")
def import_model_qp(
    request: ImportModelQPRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        source = _compose_qp_payload(db, request.source_qp_definition_id)
        if not source:
            return _error("Source question paper definition not found", 404)

        duplicate = db.execute(
            text(
                """
                SELECT qpd_id
                FROM cudos_qp_definition
                WHERE crs_id = :course_id
                  AND academic_batch_id = :curriculum_id
                  AND semester_id = :semester_id
                LIMIT 1
                """
            ),
            {
                "course_id": request.target_course_id,
                "curriculum_id": request.target_curriculum_id,
                "semester_id": request.target_semester_id,
            },
        ).first()
        if duplicate:
            return _error("Model question paper already exists for this course, curriculum, and term", 409)

        source_course_id = int(source["qp_definition"]["course_id"])
        source_cos = {
            row["clo_id"]: row["clo_code"]
            for row in _rows_to_dicts(
                db.execute(
                    text("SELECT clo_id, clo_code FROM cudos_clo WHERE crs_id = :crs_id"),
                    {"crs_id": source_course_id},
                ).fetchall()
            )
        }
        target_cos_by_code = {
            row["clo_code"]: row["clo_id"]
            for row in _rows_to_dicts(
                db.execute(
                    text(
                        """
                        SELECT clo_id, clo_code
                        FROM cudos_clo
                        WHERE crs_id = :crs_id
                          AND academic_batch_id = :academic_batch_id
                          AND semester_id = :semester_id
                        """
                    ),
                    {
                        "crs_id": request.target_course_id,
                        "academic_batch_id": request.target_curriculum_id,
                        "semester_id": request.target_semester_id,
                    },
                ).fetchall()
            )
        }

        today = date.today()
        user_id = current_user.get("user_id")
        result = db.execute(
            text(
                """
                INSERT INTO cudos_qp_definition (
                    qpf_id, qpd_type, cia_model_qp, qp_rollout, academic_batch_id, semester_id, crs_id,
                    qpd_title, qpd_timing, qpd_gt_marks, qpd_max_marks, qpd_notes, qpd_num_units,
                    created_by, created_date, modified_by, modified_date, import_ref_qpd_id
                ) VALUES (
                    :qpf_id, :qpd_type, 0, 0, :academic_batch_id, :semester_id, :crs_id,
                    :qpd_title, :qpd_timing, :qpd_gt_marks, :qpd_max_marks, :qpd_notes, :qpd_num_units,
                    :created_by, :created_date, :modified_by, :modified_date, :import_ref_qpd_id
                )
                """
            ),
            {
                "qpf_id": source["qp_definition"].get("qpf_id"),
                "qpd_type": 1,
                "academic_batch_id": request.target_curriculum_id,
                "semester_id": request.target_semester_id,
                "crs_id": request.target_course_id,
                "qpd_title": source["qp_definition"]["title"],
                "qpd_timing": source["qp_definition"]["total_duration"],
                "qpd_gt_marks": source["qp_definition"]["grand_total"],
                "qpd_max_marks": source["qp_definition"]["max_marks"],
                "qpd_notes": source["qp_definition"]["note"],
                "qpd_num_units": len(source["sections"]),
                "created_by": user_id,
                "created_date": today,
                "modified_by": user_id,
                "modified_date": today,
                "import_ref_qpd_id": request.source_qp_definition_id,
            },
        )
        new_qpd_id = int(result.lastrowid)

        for section_index, section in enumerate(source["sections"], start=1):
            section_result = db.execute(
                text(
                    """
                    INSERT INTO cudos_qp_unit_definition (
                        qpd_id, qp_unit_code, qp_total_unitquestion, qp_attempt_unitquestion, qp_utotal_marks,
                        created_by, created_date, modified_by, modified_date, FM, import_ref_qpd_unitd_id
                    ) VALUES (
                        :qpd_id, :qp_unit_code, :qp_total_unitquestion, :qp_attempt_unitquestion, :qp_utotal_marks,
                        :created_by, :created_date, :modified_by, :modified_date, :sort_order, :import_ref_qpd_unitd_id
                    )
                    """
                ),
                {
                    "qpd_id": new_qpd_id,
                    "qp_unit_code": section["section_name"],
                    "qp_total_unitquestion": section["no_of_questions"],
                    "qp_attempt_unitquestion": section.get("attempt_questions") or section["no_of_questions"],
                    "qp_utotal_marks": section["max_marks"],
                    "created_by": user_id,
                    "created_date": today,
                    "modified_by": user_id,
                    "modified_date": today,
                    "sort_order": section_index,
                    "import_ref_qpd_unitd_id": section["id"],
                },
            )
            new_section_id = int(section_result.lastrowid)
            for question in section["questions"]:
                question_result = db.execute(
                    text(
                        """
                        INSERT INTO cudos_qp_mainquestion_definition (
                            qp_unitd_id, qp_mq_code, qp_content, qp_subq_marks, created_by, created_date, modified_by, modified_date, import_ref_qp_mq_id
                        ) VALUES (
                            :qp_unitd_id, :qp_mq_code, :qp_content, :qp_subq_marks, :created_by, :created_date, :modified_by, :modified_date, :import_ref_qp_mq_id
                        )
                        """
                    ),
                    {
                        "qp_unitd_id": new_section_id,
                        "qp_mq_code": question["question_number"],
                        "qp_content": question["question_text"],
                        "qp_subq_marks": question["marks"],
                        "created_by": user_id,
                        "created_date": today,
                        "modified_by": user_id,
                        "modified_date": today,
                        "import_ref_qp_mq_id": question["question_id"],
                    },
                )
                mapped_target_cos = []
                for source_co_id in question["co_ids"]:
                    co_code = source_cos.get(source_co_id)
                    if source_course_id == request.target_course_id:
                        mapped_target_cos.append(source_co_id)
                    elif co_code and co_code in target_cos_by_code:
                        mapped_target_cos.append(target_cos_by_code[co_code])
                if not mapped_target_cos:
                    continue
                _insert_question_mappings(
                    db,
                    int(question_result.lastrowid),
                    question["marks"],
                    mapped_target_cos,
                    question["bloom_level_id"],
                    question["pi_code_id"],
                    user_id,
                    today,
                )
        db.commit()
        return _success({"qp_definition_id": new_qpd_id}, "Question paper imported successfully")
    except Exception as exc:
        db.rollback()
        return _error(f"Error importing question paper: {str(exc)}", 500)
