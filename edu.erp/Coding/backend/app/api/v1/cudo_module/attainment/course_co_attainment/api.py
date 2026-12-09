from __future__ import annotations

import re
from typing import Any, Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.utils.auth_helper import get_current_user


router = APIRouter()


class CourseCoSelectionRequest(BaseModel):
    curriculum_id: int
    term_id: int
    course_id: int


class CombinedAttainmentRequest(CourseCoSelectionRequest):
    assessment_types: list[str] = Field(default_factory=list)


class BloomsPreviewRequest(CourseCoSelectionRequest):
    section_id: Optional[int] = None
    assessment_type: str
    occasion_id: Optional[int] = None
    qpd_id: Optional[int] = None
    student_usn: Optional[str] = None


class DirectIndirectRequest(BaseModel):
    course_id: int
    qpd_id: Optional[int] = None
    assessment_type: Optional[str] = None
    direct_weight: float
    indirect_weight: float
    survey_id: Optional[int] = None


class ExportRequest(CourseCoSelectionRequest):
    tab: str
    export_type: str
    rendered_content: str
    chart_image: Optional[str] = None


def _success(data: dict[str, Any], message: str = "Completed") -> dict[str, Any]:
    return {"success": True, "message": message, "data": data}


def _failure(message: str, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    return {"success": False, "message": message, "data": data or {}}


def _as_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    return str(value).strip().lower() in {"1", "true", "yes", "y", "on"}


def _as_float(value: Any) -> float:
    if value is None:
        return 0.0
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _org_id(current_user: dict[str, Any]) -> int:
    try:
        return int(current_user.get("org_id") or 1)
    except (TypeError, ValueError):
        return 1


def _user_id(current_user: dict[str, Any]) -> int:
    for key in ("id", "user_id", "uid"):
        try:
            if current_user.get(key) is not None:
                return int(current_user[key])
        except (TypeError, ValueError):
            continue
    return 1


def _table_exists(db: Session, table_name: str) -> bool:
    try:
        return inspect(db.bind).has_table(table_name)
    except Exception:
        return False


def _procedure_exists(db: Session, procedure_name: str) -> bool:
    try:
        row = db.execute(
            text(
                """
                SELECT 1
                FROM information_schema.ROUTINES
                WHERE ROUTINE_SCHEMA = DATABASE()
                  AND ROUTINE_TYPE = 'PROCEDURE'
                  AND ROUTINE_NAME = :procedure_name
                LIMIT 1
                """
            ),
            {"procedure_name": procedure_name},
        ).first()
        return row is not None
    except Exception:
        return False


def _first_existing_procedure(db: Session, procedure_names: list[str]) -> Optional[str]:
    for procedure_name in procedure_names:
        if _procedure_exists(db, procedure_name):
            return procedure_name
    return None


def _first_existing_table(db: Session, table_names: list[str]) -> Optional[str]:
    for table_name in table_names:
        if _table_exists(db, table_name):
            return table_name
    return None


def _table_columns(db: Session, table_name: str) -> set[str]:
    try:
        return {column["name"] for column in inspect(db.bind).get_columns(table_name)}
    except Exception:
        return set()


def _first_column(columns: set[str], *names: str) -> Optional[str]:
    for name in names:
        if name in columns:
            return name
    return None


def _rows(db: Session, sql: str, params: Optional[dict[str, Any]] = None) -> list[dict[str, Any]]:
    return [dict(row) for row in db.execute(text(sql), params or {}).mappings().all()]


def _format_percent(value: Any) -> str:
    return f"{_as_float(value):.2f} %"


def _format_percent_compact(value: Any) -> str:
    return f"{_as_float(value):.2f}%"


def _format_level(value: Any) -> str:
    numeric_value = _as_float(value)
    if abs(numeric_value - round(numeric_value)) < 0.005:
        return str(int(round(numeric_value)))
    return f"{numeric_value:.2f}".rstrip("0").rstrip(".")


def _sort_code_key(value: Any) -> tuple[int, Any, str]:
    text_value = str(value or "")
    match = re.search(r"(\d+)", text_value)
    if match:
        return (0, int(match.group(1)), text_value)
    return (1, text_value.lower(), text_value)


def _map_level_value(value: Any) -> float:
    if value is None:
        return 0.0

    text_value = str(value).strip()
    if not text_value:
        return 0.0

    numeric_match = re.search(r"(\d+(?:\.\d+)?)", text_value)
    if numeric_match:
        return _as_float(numeric_match.group(1))

    lowered = text_value.lower()
    if "high" in lowered:
        return 3.0
    if "medium" in lowered:
        return 2.0
    if "low" in lowered:
        return 1.0
    if "zero" in lowered:
        return 0.0
    return 0.0


def _map_level_label(value: float) -> str:
    rounded = int(round(value))
    if rounded >= 3:
        return "High"
    if rounded == 2:
        return "Medium"
    if rounded == 1:
        return "Low"
    return "Zero"


def _direct_target_rows(target_levels: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for row in target_levels:
        threshold = None
        for key in ("cia_target_percentage", "mte_target_percentage", "tee_target_percentage"):
            value = row.get(key)
            if value is not None:
                threshold = _as_float(value)
                break
        rows.append(
            {
                "threshold": threshold if threshold is not None else -1.0,
                "level": _as_float(row.get("attainment_level_value")),
            }
        )
    return sorted(rows, key=lambda item: (item["threshold"], item["level"]))


def _level_for_percent(percent: float, target_levels: list[dict[str, Any]]) -> str:
    matched_level = 0.0
    for row in _direct_target_rows(target_levels):
        if percent >= row["threshold"]:
            matched_level = row["level"]
    return _format_level(matched_level)


def _direct_target_rows_for_type(
    target_levels: list[dict[str, Any]],
    assessment_type: str,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    type_key = _normalise_assessment_type(assessment_type)
    threshold_column = {
        "CIA": "cia_target_percentage",
        "MTE": "mte_target_percentage",
        "TEE": "tee_target_percentage",
    }.get(type_key, "cia_target_percentage")

    for row in target_levels:
        rows.append(
            {
                "threshold": _as_float(row.get(threshold_column)),
                "level": _as_float(row.get("attainment_level_value")),
            }
        )

    return sorted(rows, key=lambda item: (item["threshold"], item["level"]))


def _level_for_percent_by_type(percent: float, target_levels: list[dict[str, Any]], assessment_type: str) -> str:
    matched_level = 0.0
    for row in _direct_target_rows_for_type(target_levels, assessment_type):
        if percent >= row["threshold"]:
            matched_level = row["level"]
    return _format_level(matched_level)


def _indirect_level_for_percent(percent: float, target_levels: list[dict[str, Any]]) -> str:
    rows: list[dict[str, Any]] = []
    for row in target_levels:
        threshold = row.get("indirect_percentage")
        if threshold is None:
            threshold = row.get("cia_target_percentage")
        rows.append(
            {
                "threshold": _as_float(threshold),
                "level": _as_float(row.get("attainment_level_value")),
            }
        )

    matched_level = 0.0
    for row in sorted(rows, key=lambda item: (item["threshold"], item["level"])):
        if percent >= row["threshold"]:
            matched_level = row["level"]
    return _format_level(matched_level)


def _call_rows(db: Session, sql: str, params: Optional[dict[str, Any]] = None) -> list[dict[str, Any]]:
    try:
        result = db.execute(text(sql), params or {})
        if not result.returns_rows:
            return []
        return [dict(row) for row in result.mappings().all()]
    except Exception:
        return []


def _normalise_assessment_type(assessment_type: str) -> str:
    value = (assessment_type or "").strip().upper()
    if value in {"CCE", "CIE"}:
        return "CIA"
    if value in {"SEE", "ESE"}:
        return "TEE"
    return value


def _assessment_type_id(assessment_type: str) -> int:
    return 5 if _normalise_assessment_type(assessment_type) in {"MTE", "TEE"} else 3


def _named_params(prefix: str, values: list[Any]) -> tuple[str, dict[str, Any]]:
    placeholders: list[str] = []
    params: dict[str, Any] = {}
    for index, value in enumerate(values):
        key = f"{prefix}_{index}"
        placeholders.append(f":{key}")
        params[key] = value
    return ", ".join(placeholders), params


def _bloom_threshold_rows(
    db: Session,
    curriculum_id: int,
    term_id: int,
    course_id: int,
    assessment_type: str,
) -> list[dict[str, Any]]:
    threshold_column = "tee_bloomlevel_minthreshhold" if _normalise_assessment_type(assessment_type) == "TEE" else "cia_bloomlevel_minthreshhold"
    return _rows(
        db,
        f"""
        SELECT
            mcbl.bloom_id,
            bl.level,
            bl.description,
            mcbl.{threshold_column} AS threshold_percent
        FROM cudos_map_course_bloomlevel mcbl
        INNER JOIN cudos_bloom_level bl ON bl.bloom_id = mcbl.bloom_id
        WHERE mcbl.academic_batch_id = :curriculum_id
          AND mcbl.term_id = :term_id
          AND mcbl.crs_id = :course_id
        ORDER BY bl.level, mcbl.bloom_id
        """,
        {
            "curriculum_id": curriculum_id,
            "term_id": term_id,
            "course_id": course_id,
        },
    )


def _cia_qpd_ids_for_bloom(
    db: Session,
    curriculum_id: int,
    term_id: int,
    course_id: int,
    section_id: Optional[int],
    occasion_id: Optional[int],
    payload_qpd_id: Optional[int],
) -> list[int]:
    if payload_qpd_id:
        return [payload_qpd_id]

    if occasion_id:
        occasion_rows = _rows(
            db,
            """
            SELECT qpd_id
            FROM iems_assessment_occasions
            WHERE ao_id = :occasion_id
              AND academic_batch_id = :curriculum_id
              AND semester_id = :term_id
              AND crs_id = :course_id
            LIMIT 1
            """,
            {
                "occasion_id": occasion_id,
                "curriculum_id": curriculum_id,
                "term_id": term_id,
                "course_id": course_id,
            },
        )
        return [int(row["qpd_id"]) for row in occasion_rows if row.get("qpd_id") is not None]

    occasion_rows = _rows(
        db,
        """
        SELECT DISTINCT qpd_id
        FROM iems_assessment_occasions
        WHERE academic_batch_id = :curriculum_id
          AND semester_id = :term_id
          AND crs_id = :course_id
          AND COALESCE(mte_flag, 0) = 0
          AND (:section_id IS NULL OR section_id = :section_id)
          AND qpd_id IS NOT NULL
        ORDER BY qpd_id
        """,
        {
            "curriculum_id": curriculum_id,
            "term_id": term_id,
            "course_id": course_id,
            "section_id": section_id,
        },
    )
    return [int(row["qpd_id"]) for row in occasion_rows if row.get("qpd_id") is not None]


def _tee_qpd_ids_for_bloom(
    db: Session,
    curriculum_id: int,
    term_id: int,
    course_id: int,
    payload_qpd_id: Optional[int],
) -> list[int]:
    if payload_qpd_id:
        return [payload_qpd_id]

    rows = _rows(
        db,
        """
        SELECT qpd_id
        FROM cudos_qp_definition
        WHERE academic_batch_id = :curriculum_id
          AND semester_id = :term_id
          AND crs_id = :course_id
          AND qpd_type = 5
          AND qp_rollout = 2
        ORDER BY qpd_id
        """,
        {
            "curriculum_id": curriculum_id,
            "term_id": term_id,
            "course_id": course_id,
        },
    )
    return [int(row["qpd_id"]) for row in rows if row.get("qpd_id") is not None]


def _question_ids_by_qpd(db: Session, qpd_ids: list[int]) -> dict[int, list[int]]:
    if not qpd_ids:
        return {}

    placeholders, params = _named_params("qpd_id", qpd_ids)
    rows = _rows(
        db,
        f"""
        SELECT qpu.qpd_id, qpm.qp_mq_id
        FROM cudos_qp_unit_definition qpu
        INNER JOIN cudos_qp_mainquestion_definition qpm ON qpm.qp_unitd_id = qpu.qpd_unitd_id
        WHERE qpu.qpd_id IN ({placeholders})
        ORDER BY qpu.qpd_id, qpm.qp_mq_id
        """,
        params,
    )

    question_ids_by_qpd: dict[int, list[int]] = {}
    for row in rows:
        qpd_id = int(row["qpd_id"])
        question_ids_by_qpd.setdefault(qpd_id, []).append(int(row["qp_mq_id"]))
    return question_ids_by_qpd


def _student_bloom_percentages(
    db: Session,
    bloom_ids: list[int],
    question_ids: list[int],
    section_id: Optional[int],
    student_usn: Optional[str],
) -> dict[str, dict[int, float]]:
    if not bloom_ids or not question_ids:
        return {}

    bloom_placeholders, bloom_params = _named_params("bloom_id", bloom_ids)
    question_placeholders, question_params = _named_params("question_id", question_ids)
    params: dict[str, Any] = {
        **bloom_params,
        **question_params,
        "section_id": section_id,
        "student_usn": student_usn,
    }

    rows = _rows(
        db,
        f"""
        SELECT
            sa.student_usn,
            qm.actual_mapped_id AS bloom_id,
            SUM((COALESCE(sa.secured_marks, 0) * COALESCE(qm.mapped_percentage, 0)) / 100) AS secured_marks,
            SUM(COALESCE(qm.mapped_marks, 0)) AS max_marks
        FROM cudos_student_assessment sa
        INNER JOIN cudos_qp_mapping_definition qm
            ON qm.qp_mq_id = sa.qp_mq_id
           AND qm.entity_id = 23
        WHERE sa.qp_mq_id IN ({question_placeholders})
          AND qm.actual_mapped_id IN ({bloom_placeholders})
          AND COALESCE(sa.status_flag, 1) = 1
          AND (:section_id IS NULL OR sa.section_id = :section_id)
          AND (:student_usn IS NULL OR sa.student_usn = :student_usn)
        GROUP BY sa.student_usn, qm.actual_mapped_id
        ORDER BY sa.student_usn, qm.actual_mapped_id
        """,
        params,
    )

    percentages: dict[str, dict[int, float]] = {}
    for row in rows:
        max_marks = _as_float(row.get("max_marks"))
        if max_marks <= 0:
            continue
        percentages.setdefault(str(row["student_usn"]), {})[int(row["bloom_id"])] = round(
            (_as_float(row.get("secured_marks")) * 100.0) / max_marks,
            2,
        )
    return percentages


def _compute_bloom_preview_rows(
    db: Session,
    payload: BloomsPreviewRequest,
) -> tuple[list[dict[str, Any]], list[str]]:
    messages: list[str] = []
    assessment_type = _normalise_assessment_type(payload.assessment_type)
    threshold_rows = _bloom_threshold_rows(
        db,
        payload.curriculum_id,
        payload.term_id,
        payload.course_id,
        assessment_type,
    )
    if not threshold_rows:
        return [], ["Bloom level thresholds are not configured for the selected course."]

    if assessment_type == "TEE":
        qpd_ids = _tee_qpd_ids_for_bloom(
            db,
            payload.curriculum_id,
            payload.term_id,
            payload.course_id,
            payload.qpd_id,
        )
        if not qpd_ids:
            return [], ["SEE/TEE Bloom data is not available yet. Roll out the SEE/TEE question paper to preview Bloom attainment."]
    else:
        if payload.section_id is None:
            return [], ["Section is required for CCE/CIA Bloom preview."]
        qpd_ids = _cia_qpd_ids_for_bloom(
            db,
            payload.curriculum_id,
            payload.term_id,
            payload.course_id,
            payload.section_id,
            payload.occasion_id,
            payload.qpd_id,
        )
        if not qpd_ids:
            return [], ["No CCE/CIA assessment occasion is available for the selected section and course."]

    question_ids_by_qpd = _question_ids_by_qpd(db, qpd_ids)
    question_ids = sorted({question_id for question_ids in question_ids_by_qpd.values() for question_id in question_ids})
    if not question_ids:
        return [], ["Bloom preview cannot be calculated because the question paper hierarchy is missing for the selected assessment."]

    bloom_ids = [int(row["bloom_id"]) for row in threshold_rows if row.get("bloom_id") is not None]
    student_percentages = _student_bloom_percentages(
        db,
        bloom_ids,
        question_ids,
        payload.section_id if assessment_type == "CIA" else None,
        payload.student_usn,
    )
    if not student_percentages:
        missing_for = payload.student_usn or "the selected filters"
        return [], [f"No Bloom attainment marks were found for {missing_for}."]

    rows: list[dict[str, Any]] = []
    for index, threshold_row in enumerate(threshold_rows, start=1):
        bloom_id = int(threshold_row["bloom_id"])
        values = [student_row[bloom_id] for student_row in student_percentages.values() if bloom_id in student_row]
        attainment_percent = round(sum(values) / len(values), 2) if values else 0.0
        rows.append(
            {
                "serial_no": index,
                "bloom_id": bloom_id,
                "bloom_level": threshold_row.get("level") or f"L{index}",
                "description": threshold_row.get("description") or "",
                "threshold_percent": round(_as_float(threshold_row.get("threshold_percent")), 2),
                "attainment_percent": attainment_percent,
                "assessment_type": assessment_type,
                "assessment_type_id": _assessment_type_id(assessment_type),
                "occasion_id": payload.occasion_id,
                "qpd_ids": qpd_ids,
                "student_usn": payload.student_usn,
            }
        )

    return rows, messages


def _organisation_flags(db: Session, org_id: int) -> dict[str, bool]:
    flags = {"mte_flag": False, "ems_integration": False}
    org_columns = _table_columns(db, "iems_organisation")

    select_parts = []
    if "mte_flag" in org_columns:
        select_parts.append("mte_flag")
    if "ems_integration" in org_columns:
        select_parts.append("ems_integration")

    if select_parts:
        row = db.execute(
            text(f"SELECT {', '.join(select_parts)} FROM iems_organisation WHERE org_id = :org_id"),
            {"org_id": org_id},
        ).mappings().first()
        if row:
            for key in flags:
                if key in row:
                    flags[key] = _as_bool(row[key])

    config_rows = _rows(
        db,
        """
        SELECT config_type, value
        FROM iems_org_configs
        WHERE org_id = :org_id
          AND config_type IN ('mte_flag', 'ems_integration', 'is_dvs', 'is_dvs_sync')
        """,
        {"org_id": org_id},
    )
    for row in config_rows:
        config_type = row.get("config_type")
        if config_type in flags:
            flags[config_type] = _as_bool(row.get("value"))
        elif config_type in {"is_dvs", "is_dvs_sync"}:
            flags["ems_integration"] = flags["ems_integration"] or _as_bool(row.get("value"))

    return flags


def _course_row(db: Session, curriculum_id: int, term_id: int, course_id: int) -> Optional[dict[str, Any]]:
    return db.execute(
        text(
            """
            SELECT
                c.crs_id AS course_id,
                c.crs_code AS course_code,
                c.crs_title AS course_title,
                COALESCE(c.cia_flag, 0) AS cia_flag,
                COALESCE(c.mte_flag, 0) AS mte_flag,
                COALESCE(c.tee_flag, 0) AS tee_flag,
                COALESCE(c.cia_weightage, 0) AS total_cia_weightage,
                COALESCE(c.mte_weightage, 0) AS total_mte_weightage,
                COALESCE(c.see_weightage, 0) AS total_tee_weightage,
                COALESCE(c.crs_attainment_finalize_flag, 0) AS crs_attainment_finalize_flag,
                COALESCE(c.crs_mte_finalize_flag, 0) AS crs_mte_finalize_flag,
                COALESCE(c.crs_ovrl_cia_finalise_flag, 0) AS crs_ovrl_cia_finalise_flag
            FROM iems_courses c
            WHERE c.academic_batch_id = :curriculum_id
              AND c.crs_id = :course_id
              AND COALESCE(c.status, 1) = 1
              AND EXISTS (
                  SELECT 1
                  FROM cudos_qp_definition qpd
                  WHERE qpd.crs_id = c.crs_id
                    AND qpd.academic_batch_id = :curriculum_id
                    AND qpd.semester_id = :term_id
                    AND qpd.qpd_type IN (3, 5)
              )
            """
        ),
        {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
    ).mappings().first()


def _available_assessment_types(course: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {"code": "CIA", "label": "CCE/CIA", "available": _as_bool(course.get("cia_flag"))},
        {"code": "MTE", "label": "MTE", "available": _as_bool(course.get("mte_flag"))},
        {"code": "TEE", "label": "TEE", "available": _as_bool(course.get("tee_flag"))},
    ]


def _section_name(section_id: Any, name: Any) -> str:
    if name:
        return str(name)
    if section_id is None:
        return ""
    return str(section_id)


def _active_clo_date_filter_sql(alias: str = "clo") -> str:
    return f"""
          AND COALESCE({alias}.create_date, {alias}.modify_date) = (
              SELECT MAX(COALESCE(clo2.create_date, clo2.modify_date))
              FROM cudos_clo clo2
              WHERE clo2.academic_batch_id = :curriculum_id
                AND clo2.semester_id = :term_id
                AND clo2.crs_id = :course_id
          )
    """


def _cia_section_summary(db: Session, curriculum_id: int, term_id: int, course_id: int) -> list[dict[str, Any]]:
    section_rows = _rows(
        db,
        """
        SELECT DISTINCT
            mcci.section_id,
            mtd.mt_details_name AS section_name,
            COALESCE(mcci.cia_finalise_flag, 0) AS cia_finalized,
            COALESCE(mcci.tee_section_wise_marks_uploaded_flag, 0) AS tee_marks_uploaded
        FROM cudos_map_courseto_course_instructor mcci
        LEFT JOIN cudos_master_type_details mtd ON mtd.mt_details_id = mcci.section_id
        WHERE mcci.academic_batch_id = :curriculum_id
          AND mcci.semester_id = :term_id
          AND mcci.crs_id = :course_id
        ORDER BY mtd.mt_details_name, mcci.section_id
        """,
        {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
    )

    attainment_rows = _rows(
        db,
        f"""
        SELECT
            oa.section_id,
            mtd.mt_details_name AS section_name,
            oa.clo_id AS co_id,
            COALESCE(clo.clo_code, CONCAT('CO', oa.clo_id)) AS co_code,
            clo.clo_statement AS co_statement,
            oa.threshold_clo_da_attainment AS threshold_based_attainment_percent,
            oa.attainment_level,
            oa.average_clo_da_attainment AS average_based_attainment_percent,
            oa.individual_da_percentage AS course_attainment_after_weightage
        FROM cudos_tier_ii_section_clo_overall_cia_attainment oa
        LEFT JOIN cudos_clo clo ON clo.clo_id = oa.clo_id
        LEFT JOIN cudos_master_type_details mtd ON mtd.mt_details_id = oa.section_id
        WHERE oa.academic_batch_id = :curriculum_id
          AND oa.semester_id = :term_id
          AND oa.crs_id = :course_id
          AND clo.clo_id IS NOT NULL
          {_active_clo_date_filter_sql("clo")}
          AND oa.clo_oa_id IN (
              SELECT MAX(oa2.clo_oa_id)
              FROM cudos_tier_ii_section_clo_overall_cia_attainment oa2
              WHERE oa2.academic_batch_id = :curriculum_id
                AND oa2.semester_id = :term_id
                AND oa2.crs_id = :course_id
              GROUP BY oa2.section_id, oa2.clo_id
          )
          AND EXISTS (
              SELECT 1
              FROM cudos_qp_definition qpd
              WHERE qpd.academic_batch_id = :curriculum_id
                AND qpd.semester_id = :term_id
                AND qpd.crs_id = oa.crs_id
          )
        ORDER BY mtd.mt_details_name, oa.section_id, clo.clo_code, oa.clo_id
        """,
        {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
    )

    sections: dict[Any, dict[str, Any]] = {}
    for row in section_rows:
        section_id = row.get("section_id")
        sections[section_id] = {
            "section_id": section_id,
            "section_name": _section_name(section_id, row.get("section_name")),
            "cia_finalized": _as_bool(row.get("cia_finalized")),
            "tee_marks_uploaded": _as_bool(row.get("tee_marks_uploaded")),
            "status": "CCE Attainment is Finalized" if _as_bool(row.get("cia_finalized")) else "CCE Attainment is not Finalized",
            "rows": [],
            "actual_course_attainment": 0.0,
            "course_attainment_after_weightage": 0.0,
        }

    for row in attainment_rows:
        section_id = row.get("section_id")
        section = sections.setdefault(
            section_id,
            {
                "section_id": section_id,
                "section_name": _section_name(section_id, row.get("section_name")),
                "cia_finalized": False,
                "tee_marks_uploaded": False,
                "status": "CCE Attainment is not Finalized",
                "rows": [],
                "actual_course_attainment": 0.0,
                "course_attainment_after_weightage": 0.0,
            },
        )
        section["rows"].append(
            {
                "co_id": row.get("co_id"),
                "co_code": row.get("co_code"),
                "co_statement": row.get("co_statement"),
                "threshold_based_attainment_percent": _as_float(row.get("threshold_based_attainment_percent")),
                "attainment_level": _as_float(row.get("attainment_level")),
                "average_based_attainment_percent": _as_float(row.get("average_based_attainment_percent")),
                "course_attainment_after_weightage": _as_float(row.get("course_attainment_after_weightage")),
            }
        )

    for section in sections.values():
        rows = section["rows"]
        if rows:
            section["actual_course_attainment"] = round(
                sum(row["threshold_based_attainment_percent"] for row in rows) / len(rows),
                2,
            )
            section["course_attainment_after_weightage"] = round(
                sum(row["course_attainment_after_weightage"] for row in rows) / len(rows),
                2,
            )

    return list(sections.values())


def _mte_summary(db: Session, curriculum_id: int, term_id: int, course_id: int) -> list[dict[str, Any]]:
    if not _table_exists(db, "cudos_tier_ii_section_clo_ao_attainment"):
        return []

    return _rows(
        db,
        f"""
        SELECT
            ao.section_id,
            mtd.mt_details_name AS section_name,
            ao.clo_id AS co_id,
            COALESCE(clo.clo_code, CONCAT('CO', ao.clo_id)) AS co_code,
            clo.clo_statement AS co_statement,
            ao.threshold_direct_attainment AS threshold_based_attainment_percent,
            ao.attainment_level,
            ao.average_direct_attainment AS average_based_attainment_percent
        FROM cudos_tier_ii_section_clo_ao_attainment ao
        LEFT JOIN cudos_clo clo ON clo.clo_id = ao.clo_id
        LEFT JOIN cudos_master_type_details mtd ON mtd.mt_details_id = ao.section_id
        WHERE ao.academic_batch_id = :curriculum_id
          AND ao.semester_id = :term_id
          AND ao.crs_id = :course_id
          AND ao.assess_type = 5
          AND clo.clo_id IS NOT NULL
          {_active_clo_date_filter_sql("clo")}
          AND ao.sclo_ao_id IN (
              SELECT MAX(ao2.sclo_ao_id)
              FROM cudos_tier_ii_section_clo_ao_attainment ao2
              WHERE ao2.academic_batch_id = :curriculum_id
                AND ao2.semester_id = :term_id
                AND ao2.crs_id = :course_id
                AND ao2.assess_type = 5
              GROUP BY ao2.section_id, ao2.clo_id
          )
        ORDER BY mtd.mt_details_name, ao.section_id, clo.clo_code, ao.clo_id
        """,
        {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
    )


def _target_levels(db: Session, curriculum_id: int, term_id: int, course_id: int) -> list[dict[str, Any]]:
    if not _table_exists(db, "cudos_attainment_level_course"):
        return []

    columns = _table_columns(db, "cudos_attainment_level_course")
    name_col = _first_column(columns, "attainment_level_name", "assess_level_name") or "attainment_level_name"
    alias_col = _first_column(columns, "attainment_level_name_alias", "assess_level_name_alias") or name_col
    value_col = _first_column(columns, "attainment_level_value", "assess_level_value") or "attainment_level_value"

    return _rows(
        db,
        f"""
        SELECT
            alp_id AS id,
            {name_col} AS attainment_level_name,
            {alias_col} AS attainment_level_alias,
            {value_col} AS attainment_level_value,
            cia_direct_percentage,
            mte_direct_percentage,
            tee_direct_percentage,
            indirect_percentage,
            conditional_opr,
            cia_target_percentage,
            mte_target_percentage,
            tee_target_percentage
        FROM cudos_attainment_level_course
        WHERE academic_batch_id = :curriculum_id
          AND semester_id = :term_id
          AND crs_id = :course_id
        ORDER BY {value_col}, alp_id
        """,
        {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
    )


def _finalized_course_attainment(db: Session, curriculum_id: int, term_id: int, course_id: int) -> list[dict[str, Any]]:
    table_name = "cudos_tier_ii_crs_clo_overall_attainment"
    if not _table_exists(db, table_name):
        table_name = "cudos_tier1_crs_clo_overall_attainment"
        if not _table_exists(db, table_name):
            return []

    columns = _table_columns(db, table_name)

    def column_expr(column_name: str, alias: str) -> str:
        if column_name in columns:
            return f"oa.{column_name} AS {alias}"
        return f"NULL AS {alias}"

    rows = _rows(
        db,
        f"""
        SELECT
            oa.clo_id AS co_id,
            COALESCE(clo.clo_code, CONCAT('CO', oa.clo_id)) AS co_code,
            clo.clo_statement AS co_statement,
            {column_expr("threshold_clo_da_attainment", "threshold_based_attainment_percent")},
            {column_expr("threshold_clo_da_attainment_level", "threshold_attainment_level")},
            {column_expr("average_clo_da_attainment", "average_based_attainment_percent")},
            {column_expr("average_clo_da_attainment_level", "average_attainment_level")},
            {column_expr("threshold_clo_overall_attainment", "threshold_overall_attainment")},
            {column_expr("average_clo_overall_attainment", "average_overall_attainment")},
            {column_expr("overall_attainment", "overall_attainment")},
            {column_expr("attainment_level", "attainment_level")}
        FROM {table_name} oa
        LEFT JOIN cudos_clo clo ON clo.clo_id = oa.clo_id
        WHERE oa.academic_batch_id = :curriculum_id
          AND oa.semester_id = :term_id
          AND oa.crs_id = :course_id
          AND clo.clo_id IS NOT NULL
          {_active_clo_date_filter_sql("clo")}
          AND oa.clo_oall_id IN (
              SELECT MAX(oa2.clo_oall_id)
              FROM {table_name} oa2
              WHERE oa2.academic_batch_id = :curriculum_id
                AND oa2.semester_id = :term_id
                AND oa2.crs_id = :course_id
              GROUP BY oa2.clo_id
          )
          AND EXISTS (
              SELECT 1
              FROM cudos_qp_definition qpd
              WHERE qpd.academic_batch_id = :curriculum_id
                AND qpd.semester_id = :term_id
                AND qpd.crs_id = oa.crs_id
          )
        ORDER BY clo.clo_code, oa.clo_id
        """,
        {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
    )
    return _latest_rows_by_co_code(rows)


def _po_direct_attainment_rows(db: Session, curriculum_id: int, term_id: int, course_id: int) -> list[dict[str, Any]]:
    table_name = "cudos_tier_ii_po_direct_attainment"
    if not _table_exists(db, table_name):
        table_name = "cudos_tier1_po_direct_attainment"
        if not _table_exists(db, table_name):
            return []

    return _rows(
        db,
        f"""
        SELECT
            pda.po_da_id,
            pda.po_id,
            COALESCE(po.po_code, CONCAT('PO', pda.po_id)) AS po_code,
            po.po_statement,
            pda.direct_attainment,
            pda.attainment_level,
            pda.average_po_direct_attainment,
            pda.average_po_attainment_level,
            pda.threshold_po_direct_attainment,
            pda.threshold_po_attainment_level,
            pda.hml_weighted_average_da,
            pda.hml_wtd_avg_attainment_level,
            pda.hml_weighted_multiply_maplevel_da,
            pda.hml_wtd_avg_mul_attainment_level
        FROM {table_name} pda
        LEFT JOIN cudos_po po ON po.po_id = pda.po_id
        WHERE pda.academic_batch_id = :curriculum_id
          AND pda.semester_id = :term_id
          AND pda.crs_id = :course_id
          AND pda.created_date = (
              SELECT MAX(pda2.created_date)
              FROM {table_name} pda2
              WHERE pda2.academic_batch_id = :curriculum_id
                AND pda2.semester_id = :term_id
                AND pda2.crs_id = :course_id
          )
        ORDER BY po.po_code, pda.po_id, pda.po_da_id
        """,
        {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
    )


def _finalized_course_details(
    db: Session,
    curriculum_id: int,
    term_id: int,
    course_id: int,
    target_levels: list[dict[str, Any]],
    finalized_rows: Optional[list[dict[str, Any]]] = None,
) -> dict[str, Any]:
    finalized_rows = finalized_rows if finalized_rows is not None else _finalized_course_attainment(db, curriculum_id, term_id, course_id)
    sorted_finalized_rows = sorted(finalized_rows, key=lambda row: _sort_code_key(row.get("co_code")))
    mapping_rows = _rows(
        db,
        """
        SELECT
            cpm.clo_po_id,
            cpm.clo_id AS mapped_clo_id,
            COALESCE(clo.clo_code, CONCAT('CO', cpm.clo_id)) AS mapped_co_code,
            cpm.po_id,
            COALESCE(po.po_code, CONCAT('PO', cpm.po_id)) AS po_code,
            po.po_statement,
            cpm.map_level
        FROM cudos_clo_po_map cpm
        LEFT JOIN cudos_clo clo ON clo.clo_id = cpm.clo_id
        LEFT JOIN cudos_po po ON po.po_id = cpm.po_id
        WHERE cpm.academic_batch_id = :curriculum_id
          AND cpm.crs_id = :course_id
          AND cpm.create_date = (
              SELECT MAX(cpm2.create_date)
              FROM cudos_clo_po_map cpm2
              WHERE cpm2.academic_batch_id = :curriculum_id
                AND cpm2.crs_id = :course_id
          )
        ORDER BY po.po_code, cpm.po_id, clo.clo_code, cpm.clo_id, cpm.clo_po_id
        """,
        {"curriculum_id": curriculum_id, "course_id": course_id},
    ) if _table_exists(db, "cudos_clo_po_map") and _table_exists(db, "cudos_po") else []

    finalized_by_id = {
        int(row.get("co_id") or 0): row
        for row in sorted_finalized_rows
        if int(row.get("co_id") or 0) > 0
    }
    finalized_by_code = {
        str(row.get("co_code") or "").strip().upper(): row
        for row in sorted_finalized_rows
        if str(row.get("co_code") or "").strip()
    }

    active_mappings: list[dict[str, Any]] = []
    for row in mapping_rows:
        mapped_clo_id = int(row.get("mapped_clo_id") or 0)
        mapped_co_code = str(row.get("mapped_co_code") or "").strip().upper()
        finalized_row = finalized_by_id.get(mapped_clo_id) or finalized_by_code.get(mapped_co_code)
        if not finalized_row:
            continue

        active_mappings.append(
            {
                "co_code": str(finalized_row.get("co_code") or ""),
                "threshold_based_attainment_percent": _as_float(finalized_row.get("threshold_based_attainment_percent")),
                "average_based_attainment_percent": _as_float(finalized_row.get("average_based_attainment_percent")),
                "overall_attainment": _as_float(
                    finalized_row.get("average_overall_attainment")
                    or finalized_row.get("threshold_overall_attainment")
                    or finalized_row.get("overall_attainment")
                ),
                "attainment_level": _as_float(
                    finalized_row.get("attainment_level")
                    or finalized_row.get("average_attainment_level")
                    or finalized_row.get("threshold_attainment_level")
                ),
                "po_code": str(row.get("po_code") or ""),
                "po_statement": str(row.get("po_statement") or ""),
                "map_level_value": _map_level_value(row.get("map_level")),
            }
        )

    po_columns = sorted({row["po_code"] for row in active_mappings if row["po_code"]}, key=_sort_code_key)
    matrix_row_map = {
        str(row.get("co_code") or ""): ["-"] * len(po_columns)
        for row in sorted_finalized_rows
        if str(row.get("co_code") or "")
    }

    for mapping in active_mappings:
        row_values = matrix_row_map.get(mapping["co_code"])
        if row_values is None:
            continue
        try:
            column_index = po_columns.index(mapping["po_code"])
        except ValueError:
            continue
        map_level_text = _format_level(mapping["map_level_value"])
        row_values[column_index] = (
            f"{map_level_text} ({_format_percent_compact(mapping['threshold_based_attainment_percent'])})"
            if mapping["map_level_value"] > 0
            else f"- ({_format_percent_compact(mapping['threshold_based_attainment_percent'])})"
        )

    co_po_matrix_rows = [
        {"co_code": co_code, "values": values}
        for co_code, values in sorted(matrix_row_map.items(), key=lambda item: _sort_code_key(item[0]))
    ]

    po_groups: dict[str, dict[str, Any]] = {}
    for mapping in active_mappings:
        group = po_groups.setdefault(
            mapping["po_code"],
            {
                "po_code": mapping["po_code"],
                "po_statement": mapping["po_statement"],
                "mappings": [],
            },
        )
        group["mappings"].append(mapping)

    seeded_po_direct_rows = _po_direct_attainment_rows(db, curriculum_id, term_id, course_id)
    if seeded_po_direct_rows:
        program_outcome_rows = [
            {
                "serial_no": index,
                "program_outcome": str(row.get("po_code") or ""),
                "threshold_method_percent": _format_percent(row.get("threshold_po_direct_attainment") or row.get("direct_attainment")),
                "threshold_method_level": _format_level(row.get("threshold_po_attainment_level") or row.get("attainment_level")),
                "weighted_average_percent": _format_percent(
                    row.get("hml_weighted_average_da") or row.get("average_po_direct_attainment")
                ),
                "weighted_average_level": _format_level(
                    row.get("hml_wtd_avg_attainment_level") or row.get("average_po_attainment_level")
                ),
                "relative_weighted_average_percent": _format_percent(
                    row.get("hml_weighted_multiply_maplevel_da") or row.get("hml_weighted_average_da")
                ),
                "relative_weighted_average_level": _format_level(
                    row.get("hml_wtd_avg_mul_attainment_level") or row.get("hml_wtd_avg_attainment_level")
                ),
            }
            for index, row in enumerate(seeded_po_direct_rows, start=1)
        ]
    else:
        program_outcome_rows = []
        for index, po_code in enumerate(sorted(po_groups.keys(), key=_sort_code_key), start=1):
            group = po_groups[po_code]
            mappings_for_po = group["mappings"]
            total_map_weight = sum(mapping["map_level_value"] for mapping in mappings_for_po if mapping["map_level_value"] > 0)
            if total_map_weight <= 0:
                total_map_weight = float(len(mappings_for_po) or 1)

            threshold_percent = sum(
                mapping["threshold_based_attainment_percent"] * (mapping["map_level_value"] or 1.0)
                for mapping in mappings_for_po
            ) / total_map_weight
            weighted_average_percent = sum(
                mapping["average_based_attainment_percent"] * (mapping["map_level_value"] or 1.0)
                for mapping in mappings_for_po
            ) / total_map_weight
            relative_weighted_average_percent = sum(
                mapping["overall_attainment"] * (mapping["map_level_value"] or 1.0)
                for mapping in mappings_for_po
            ) / total_map_weight
            relative_weighted_average_level = sum(
                mapping["attainment_level"] * (mapping["map_level_value"] or 1.0)
                for mapping in mappings_for_po
            ) / total_map_weight

            program_outcome_rows.append(
                {
                    "serial_no": index,
                    "program_outcome": po_code,
                    "threshold_method_percent": _format_percent(threshold_percent),
                    "threshold_method_level": _level_for_percent(threshold_percent, target_levels),
                    "weighted_average_percent": _format_percent(weighted_average_percent),
                    "weighted_average_level": _level_for_percent(weighted_average_percent, target_levels),
                    "relative_weighted_average_percent": _format_percent(relative_weighted_average_percent),
                    "relative_weighted_average_level": _format_level(relative_weighted_average_level),
                }
            )

    map_level_totals: dict[float, float] = {}
    for mapping in active_mappings:
        map_level_value = mapping["map_level_value"]
        if map_level_value > 0:
            map_level_totals[map_level_value] = map_level_totals.get(map_level_value, 0.0) + map_level_value

    total_mapping_weight = sum(map_level_totals.values())
    map_level_weightage_rows = [
        {
            "serial_no": index,
            "map_level": f"{_map_level_label(level)} ({_format_level(level)})" if int(round(level)) != 1 else "0",
            "value": _format_level(level),
            "map_level_weightage": _format_percent(0),
        }
        for index, (level, weight) in enumerate(sorted(map_level_totals.items(), key=lambda item: item[0], reverse=True), start=1)
    ]

    calculation_notes = [
        {
            "title": "For Attainment based on Threshold method % = X / Y",
            "lines": [
                "X = Sum of all the Course Outcomes(COs) Threshold based Attainment % mapped to the respective Program Outcome(PO)",
                "Y = Count of Course Outcomes(COs) mapped to respective PO",
            ],
        },
        {
            "title": "For Attainment based on Weighted Average Method % = X / Y",
            "lines": [
                "X = Sum of all the Course Outcomes(COs) Attainment % * Map Level Weighted Attainment % mapped to the respective Program Outcome(PO)",
                "Y = Count of Course Outcomes(COs) mapped to respective PO",
            ],
        },
        {
            "title": "For Attainment based on Relative Weighted Average Method % = X / Y",
            "lines": [
                "X = Sum of all the Course Outcomes(COs) Attainment % * Map Level Weighted * Mapped Value",
                "Y = Sum of all Mapped Value of the respective Program Outcome(PO)",
            ],
        },
    ]

    return {
        "finalized_table_title": "Overall Course Outcomes COs Attainments are Finalized",
        "finalized_rows": sorted_finalized_rows,
        "co_po_matrix_title": "Course - Course Outcomes (COs) to Program Outcomes (POs) Attainment Matrix",
        "co_po_matrix_columns": po_columns,
        "co_po_matrix_rows": co_po_matrix_rows,
        "program_outcomes_title": "Program Outcomes POs Attainment by the Course",
        "program_outcome_rows": program_outcome_rows,
        "map_level_weightage_title": "Map Level Weightage",
        "map_level_weightage_rows": map_level_weightage_rows,
        "calculation_notes": calculation_notes,
    }


def _sections(db: Session, curriculum_id: int, term_id: int, course_id: int) -> list[dict[str, Any]]:
    if not _table_exists(db, "cudos_map_courseto_course_instructor"):
        return []

    return _rows(
        db,
        """
        SELECT DISTINCT
            mcci.section_id,
            mtd.mt_details_name AS section_name,
            mcci.course_instructor_id,
            COALESCE(mcci.cia_marks_finalise_flag, 0) AS cia_marks_finalized,
            COALESCE(mcci.cia_finalise_flag, 0) AS cia_finalized,
            COALESCE(mcci.tee_section_wise_marks_uploaded_flag, 0) AS tee_marks_uploaded
        FROM cudos_map_courseto_course_instructor mcci
        LEFT JOIN cudos_master_type_details mtd ON mtd.mt_details_id = mcci.section_id
        WHERE mcci.academic_batch_id = :curriculum_id
          AND mcci.semester_id = :term_id
          AND mcci.crs_id = :course_id
        ORDER BY mtd.mt_details_name, mcci.section_id
        """,
        {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
    )


def _course_prerequisites(
    db: Session,
    curriculum_id: int,
    term_id: int,
    course_id: int,
    assessment_types: Optional[list[str]] = None,
) -> dict[str, Any]:
    course = _course_row(db, curriculum_id, term_id, course_id)
    selected_types = {_normalise_assessment_type(item) for item in (assessment_types or []) if item}
    if not selected_types:
        selected_types = {"CIA"}
        if course and _as_bool(course.get("mte_flag")):
            selected_types.add("MTE")
        if course and _as_bool(course.get("tee_flag")):
            selected_types.add("TEE")

    sections = _cia_section_summary(db, curriculum_id, term_id, course_id)
    mte_rows = _mte_summary(db, curriculum_id, term_id, course_id) if course and _as_bool(course.get("mte_flag")) else []
    finalized_rows = _finalized_course_attainment(db, curriculum_id, term_id, course_id) if course else []
    has_finalized_course_rows = bool(finalized_rows)
    cia_finalized = bool(sections) and all(_as_bool(section.get("cia_finalized")) for section in sections)
    mte_finalized = bool(course and _as_bool(course.get("crs_mte_finalize_flag"))) or bool(mte_rows)
    tee_available = bool(course and _as_bool(course.get("tee_flag")))
    tee_marks_uploaded = any(_as_bool(section.get("tee_marks_uploaded")) for section in sections)
    messages: list[str] = []

    if course is None:
        messages.append("Course not found for selected curriculum and term.")
    else:
        if "CIA" in selected_types and not cia_finalized:
            messages.append("CCE is not Finalized for this course.")
        if "MTE" in selected_types and course and _as_bool(course.get("mte_flag")) and not mte_finalized:
            messages.append("MTE Attainment is not Finalized for this course.")
        if "TEE" in selected_types and tee_available and not tee_marks_uploaded:
            messages.append("SEE marks not uploaded for this course.")

    return {
        "course": dict(course) if course else None,
        "selected_assessment_types": sorted(selected_types),
        "messages": messages,
        "flags": {
            "cia_finalized": cia_finalized,
            "mte_finalized": mte_finalized,
            "tee_available": tee_available,
            "tee_marks_uploaded": tee_marks_uploaded,
            "has_finalized_course_rows": has_finalized_course_rows,
            "can_finalize_course": not messages and course is not None,
        },
    }


def _course_type_weight(course: Optional[dict[str, Any]], assessment_type: str) -> float:
    if not course:
        return 0.0

    type_key = _normalise_assessment_type(assessment_type)
    field_name = {
        "CIA": "total_cia_weightage",
        "MTE": "total_mte_weightage",
        "TEE": "total_tee_weightage",
    }.get(type_key)
    if not field_name:
        return 0.0
    return _as_float(course.get(field_name)) / 100.0


def _latest_rows_by_co_code(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    latest_by_code: dict[str, dict[str, Any]] = {}
    for row in rows:
        co_code = str(row.get("co_code") or row.get("clo_code") or "").strip().upper()
        if not co_code:
            continue
        current = latest_by_code.get(co_code)
        current_id = int(current.get("co_id") or current.get("clo_id") or 0) if current else -1
        row_id = int(row.get("co_id") or row.get("clo_id") or 0)
        if current is None or row_id >= current_id:
            latest_by_code[co_code] = row
    return [latest_by_code[co_code] for co_code in sorted(latest_by_code.keys(), key=_sort_code_key)]


def _aggregate_preview_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows = _latest_rows_by_co_code(rows)
    grouped: dict[str, dict[str, Any]] = {}

    for row in rows:
        co_key = str(row.get("co_code") or row.get("clo_code") or row.get("co_id") or "")
        if not co_key:
            continue

        entry = grouped.setdefault(
            co_key,
            {
                "co_id": row.get("co_id") or row.get("clo_id"),
                "co_code": str(row.get("co_code") or row.get("clo_code") or ""),
                "co_statement": str(row.get("co_statement") or ""),
                "threshold_values": [],
                "average_values": [],
                "levels": [],
            },
        )
        entry["threshold_values"].append(_as_float(row.get("threshold_based_attainment_percent")))
        entry["average_values"].append(_as_float(row.get("average_based_attainment_percent")))
        entry["levels"].append(_as_float(row.get("attainment_level")))

    aggregated_rows: list[dict[str, Any]] = []
    for entry in grouped.values():
        threshold_values = entry["threshold_values"]
        average_values = entry["average_values"]
        levels = entry["levels"]
        aggregated_rows.append(
            {
                "co_id": entry["co_id"],
                "co_code": entry["co_code"],
                "co_statement": entry["co_statement"],
                "threshold_based_attainment_percent": (
                    sum(threshold_values) / len(threshold_values) if threshold_values else 0.0
                ),
                "average_based_attainment_percent": (
                    sum(average_values) / len(average_values) if average_values else 0.0
                ),
                "attainment_level": sum(levels) / len(levels) if levels else 0.0,
            }
        )

    return sorted(aggregated_rows, key=lambda row: _sort_code_key(row.get("co_code")))


def _cia_preview_rows(db: Session, curriculum_id: int, term_id: int, course_id: int) -> list[dict[str, Any]]:
    sections = _cia_section_summary(db, curriculum_id, term_id, course_id)
    return _aggregate_preview_rows([row for section in sections for row in section.get("rows", [])])


def _mte_preview_rows(db: Session, curriculum_id: int, term_id: int, course_id: int) -> list[dict[str, Any]]:
    return _aggregate_preview_rows(_mte_summary(db, curriculum_id, term_id, course_id))


def _tee_preview_rows(
    finalized_rows: list[dict[str, Any]],
    cia_rows: list[dict[str, Any]],
    mte_rows: list[dict[str, Any]],
    course: Optional[dict[str, Any]],
) -> list[dict[str, Any]]:
    if not finalized_rows:
        return []

    finalized_rows = _latest_rows_by_co_code(finalized_rows)

    cia_by_code = {str(row.get("co_code") or "").strip().upper(): row for row in cia_rows}
    mte_by_code = {str(row.get("co_code") or "").strip().upper(): row for row in mte_rows}
    cia_weight = _course_type_weight(course, "CIA")
    mte_weight = _course_type_weight(course, "MTE")
    tee_weight = _course_type_weight(course, "TEE")

    if tee_weight <= 0:
        return []

    derived_rows: list[dict[str, Any]] = []
    for row in finalized_rows:
        co_code = str(row.get("co_code") or "").strip().upper()
        cia_row = cia_by_code.get(co_code)
        mte_row = mte_by_code.get(co_code)
        final_threshold = _as_float(
            row.get("threshold_overall_attainment")
            or row.get("threshold_based_attainment_percent")
            or row.get("overall_attainment")
        )
        final_average = _as_float(
            row.get("average_overall_attainment")
            or row.get("average_based_attainment_percent")
            or row.get("overall_attainment")
        )

        derived_rows.append(
            {
                "co_id": row.get("co_id"),
                "co_code": str(row.get("co_code") or ""),
                "co_statement": str(row.get("co_statement") or ""),
                "threshold_based_attainment_percent": (
                    final_threshold
                    - (_as_float(cia_row.get("threshold_based_attainment_percent")) * cia_weight if cia_row else 0.0)
                    - (_as_float(mte_row.get("threshold_based_attainment_percent")) * mte_weight if mte_row else 0.0)
                )
                / tee_weight,
                "average_based_attainment_percent": (
                    final_average
                    - (_as_float(cia_row.get("average_based_attainment_percent")) * cia_weight if cia_row else 0.0)
                    - (_as_float(mte_row.get("average_based_attainment_percent")) * mte_weight if mte_row else 0.0)
                )
                / tee_weight,
                "attainment_level": _as_float(row.get("attainment_level")),
            }
        )

    return sorted(derived_rows, key=lambda row: _sort_code_key(row.get("co_code")))


def _selected_target_columns(selected_types: list[str]) -> list[dict[str, str]]:
    ordered_types = [assessment_type for assessment_type in ["CIA", "MTE", "TEE"] if assessment_type in selected_types]
    return [
        {
            "assessment_type": assessment_type,
            "label": {"CIA": "CCE Target %", "MTE": "MTE Target %", "TEE": "SEE Target %"}[assessment_type],
        }
        for assessment_type in ordered_types
    ]


def _selected_target_rows(target_levels: list[dict[str, Any]], selected_types: list[str]) -> list[dict[str, Any]]:
    deduped_levels: dict[float, dict[str, Any]] = {}
    for row in target_levels:
        level_value = _as_float(row.get("attainment_level_value"))
        current = deduped_levels.get(level_value)
        row_score = sum(1 for key in ("cia_target_percentage", "mte_target_percentage", "tee_target_percentage") if row.get(key) is not None)
        current_score = (
            sum(1 for key in ("cia_target_percentage", "mte_target_percentage", "tee_target_percentage") if current.get(key) is not None)
            if current
            else -1
        )
        if current is None or row_score >= current_score:
            deduped_levels[level_value] = row

    rows: list[dict[str, Any]] = []
    type_fields = {
        "CIA": ("cia_target_percentage", "cia_direct_percentage"),
        "MTE": ("mte_target_percentage", "mte_direct_percentage"),
        "TEE": ("tee_target_percentage", "tee_direct_percentage"),
    }

    for index, row in enumerate(
        sorted(deduped_levels.values(), key=lambda item: _as_float(item.get("attainment_level_value"))),
        start=1,
    ):
        targets: list[dict[str, str]] = []
        for assessment_type in selected_types:
            target_field, threshold_field = type_fields[assessment_type]
            targets.append(
                {
                    "assessment_type": assessment_type,
                    "label": {"CIA": "CCE Target %", "MTE": "MTE Target %", "TEE": "SEE Target %"}[assessment_type],
                    "value": (
                        f"{_format_level(_as_float(row.get(target_field)))}% students scoring >= "
                        f"{_format_level(_as_float(row.get(threshold_field)))}% marks out of relevant maximum marks."
                    ),
                }
            )

        rows.append(
            {
                "serial_no": index,
                "attainment_level_name": str(row.get("attainment_level_name") or ""),
                "attainment_level_value": _as_float(row.get("attainment_level_value")),
                "targets": targets,
            }
        )

    return rows


def _combined_preview_rows(
    selected_types: list[str],
    target_levels: list[dict[str, Any]],
    course: Optional[dict[str, Any]],
    finalized_rows: list[dict[str, Any]],
    source_rows: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    if not selected_types:
        return []

    ordered_types = [assessment_type for assessment_type in ["CIA", "MTE", "TEE"] if assessment_type in selected_types]
    if not ordered_types:
        return []

    source_by_type = {assessment_type: source_rows.get(assessment_type, []) for assessment_type in ordered_types}
    co_codes = sorted(
        {
            str(row.get("co_code") or "")
            for rows in source_by_type.values()
            for row in rows
            if str(row.get("co_code") or "")
        },
        key=_sort_code_key,
    )
    source_maps = {
        assessment_type: {str(row.get("co_code") or "").strip().upper(): row for row in rows}
        for assessment_type, rows in source_by_type.items()
    }
    finalized_by_code = {
        str(row.get("co_code") or "").strip().upper(): row
        for row in finalized_rows
        if str(row.get("co_code") or "").strip()
    }

    preview_rows: list[dict[str, Any]] = []
    single_type = len(ordered_types) == 1

    for co_code in co_codes:
        source_code = co_code.strip().upper()
        source_row = next(
            (row for row in (source_maps[assessment_type].get(source_code) for assessment_type in ordered_types) if row),
            None,
        )
        if not source_row:
            continue

        if single_type:
            assessment_type = ordered_types[0]
            threshold_value = _as_float(source_row.get("threshold_based_attainment_percent"))
            average_value = _as_float(source_row.get("average_based_attainment_percent"))
            attainment_level = _format_level(
                _as_float(source_row.get("attainment_level"))
                or _as_float(_level_for_percent_by_type(threshold_value, target_levels, assessment_type))
            )
        else:
            threshold_value = 0.0
            average_value = 0.0
            for assessment_type in ordered_types:
                weighted_row = source_maps[assessment_type].get(source_code)
                if not weighted_row:
                    continue
                weight = _course_type_weight(course, assessment_type)
                threshold_value += _as_float(weighted_row.get("threshold_based_attainment_percent")) * weight
                average_value += _as_float(weighted_row.get("average_based_attainment_percent")) * weight

            finalized_row = finalized_by_code.get(source_code)
            attainment_level = (
                _format_level(finalized_row.get("attainment_level"))
                if finalized_row and len(ordered_types) >= 2
                else _level_for_percent_by_type(threshold_value, target_levels, ordered_types[0])
            )

        preview_rows.append(
            {
                "co_id": source_row.get("co_id"),
                "co_code": str(source_row.get("co_code") or ""),
                "co_statement": str(source_row.get("co_statement") or ""),
                "threshold_based_attainment_percent": round(threshold_value, 2),
                "average_based_attainment_percent": round(average_value, 2),
                "attainment_level": attainment_level,
                "drill_down_available": True,
            }
        )

    return sorted(preview_rows, key=lambda row: _sort_code_key(row.get("co_code")))


def _co_row_by_clo_id(rows: list[dict[str, Any]], clo_id: int) -> Optional[dict[str, Any]]:
    for row in rows:
        if int(row.get("co_id") or row.get("clo_id") or 0) == clo_id:
            return row
    return None


def _format_modal_percent(value: Optional[float]) -> Optional[str]:
    if value is None:
        return None
    return _format_percent_compact(value)


def _build_clo_drilldown_payload(
    db: Session,
    curriculum_id: int,
    term_id: int,
    course_id: int,
    clo_id: int,
) -> dict[str, Any]:
    course = dict(_course_row(db, curriculum_id, term_id, course_id) or {})
    target_levels = _target_levels(db, curriculum_id, term_id, course_id)
    cia_rows = _cia_preview_rows(db, curriculum_id, term_id, course_id)
    mte_rows = _mte_preview_rows(db, curriculum_id, term_id, course_id)
    finalized_rows = _finalized_course_attainment(db, curriculum_id, term_id, course_id)
    tee_rows = _tee_preview_rows(finalized_rows, cia_rows, mte_rows, course)

    cia_row = _co_row_by_clo_id(cia_rows, clo_id)
    mte_row = _co_row_by_clo_id(mte_rows, clo_id)
    tee_row = _co_row_by_clo_id(tee_rows, clo_id)
    overall_row = _co_row_by_clo_id(finalized_rows, clo_id)

    clo_row = cia_row or mte_row or tee_row or overall_row or {}
    clo_code = str(clo_row.get("co_code") or "")
    clo_statement = str(clo_row.get("co_statement") or "")

    def build_assessment_row(assessment_type: str, row: Optional[dict[str, Any]]) -> dict[str, Any]:
        weightage_percent = _as_float(course.get({
            "CIA": "total_cia_weightage",
            "MTE": "total_mte_weightage",
            "TEE": "total_tee_weightage",
        }[assessment_type]))

        if not row or weightage_percent <= 0:
            return {
                "assessment_type": assessment_type,
                "assessment_label": {"CIA": "CCE", "MTE": "MTE", "TEE": "SEE"}[assessment_type],
                "weightage_percent": weightage_percent if weightage_percent > 0 else None,
                "available": False,
                "actual_attainment_percent": None,
                "actual_attainment_level": None,
                "after_weightage_attainment_percent": None,
                "after_weightage_attainment_level": None,
            }

        actual_percent = _as_float(row.get("threshold_based_attainment_percent"))
        actual_level = _format_level(
            _as_float(row.get("attainment_level"))
            or _as_float(_level_for_percent_by_type(actual_percent, target_levels, assessment_type))
        )
        after_weightage_percent = round(actual_percent * (weightage_percent / 100.0), 2)
        after_weightage_level = _level_for_percent_by_type(after_weightage_percent, target_levels, assessment_type)

        return {
            "assessment_type": assessment_type,
            "assessment_label": {"CIA": "CCE", "MTE": "MTE", "TEE": "SEE"}[assessment_type],
            "weightage_percent": weightage_percent,
            "available": True,
            "actual_attainment_percent": actual_percent,
            "actual_attainment_level": actual_level,
            "after_weightage_attainment_percent": after_weightage_percent,
            "after_weightage_attainment_level": after_weightage_level,
        }

    assessment_rows = [
        build_assessment_row("CIA", cia_row),
        build_assessment_row("MTE", mte_row),
        build_assessment_row("TEE", tee_row),
    ]

    overall_attainment_percent = None
    overall_attainment_level = None
    if overall_row:
        overall_attainment_percent = _as_float(
            overall_row.get("threshold_overall_attainment")
            or overall_row.get("threshold_based_attainment_percent")
            or overall_row.get("overall_attainment")
        )
        overall_attainment_level = _format_level(
            _as_float(overall_row.get("attainment_level"))
            or _as_float(overall_row.get("threshold_attainment_level"))
            or _as_float(_level_for_percent(overall_attainment_percent, target_levels))
        )

    return {
        "selection": {
            "curriculum_id": curriculum_id,
            "term_id": term_id,
            "course_id": course_id,
            "clo_id": clo_id,
        },
        "course": {
            "course_id": course.get("course_id"),
            "course_code": course.get("course_code"),
            "course_title": course.get("course_title"),
            "total_cia_weightage": course.get("total_cia_weightage"),
            "total_mte_weightage": course.get("total_mte_weightage"),
            "total_tee_weightage": course.get("total_tee_weightage"),
        },
        "clo": {
            "co_id": clo_id,
            "co_code": clo_code,
            "co_statement": clo_statement,
        },
        "weights": {
            "cia": _format_modal_percent(_as_float(course.get("total_cia_weightage"))),
            "mte": _format_modal_percent(_as_float(course.get("total_mte_weightage"))),
            "tee": _format_modal_percent(_as_float(course.get("total_tee_weightage")))
            if _as_float(course.get("total_tee_weightage")) > 0
            else None,
        },
        "assessment_rows": assessment_rows,
        "overall": {
            "overall_attainment_percent": overall_attainment_percent,
            "overall_attainment_percent_display": _format_modal_percent(overall_attainment_percent)
            if overall_attainment_percent is not None
            else None,
            "overall_attainment_level": overall_attainment_level,
        },
        "source": {
            "cia": cia_row,
            "mte": mte_row,
            "tee": tee_row,
            "overall": overall_row,
        },
    }


def _chart_from_co_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    labels: list[str] = []
    threshold_values: list[float] = []
    average_values: list[float] = []
    for row in rows:
        labels.append(str(row.get("co_code") or row.get("clo_code") or ""))
        threshold_values.append(_as_float(row.get("threshold_based_attainment_percent")))
        average_values.append(_as_float(row.get("average_based_attainment_percent")))
    return {
        "labels": labels,
        "series": [
            {"name": "Threshold based Attainment %", "values": threshold_values},
            {"name": "Average based Attainment %", "values": average_values},
        ],
    }


def _occasion_type_filter(assessment_type: str) -> str:
    kind = _normalise_assessment_type(assessment_type)
    if kind == "MTE":
        return "AND COALESCE(ao.mte_flag, 0) = 1"
    if kind == "CIA":
        return "AND COALESCE(ao.mte_flag, 0) = 0"
    return ""


def _survey_rows(db: Session, course_id: int) -> list[dict[str, Any]]:
    survey_table = _first_existing_table(db, ["su_survey", "cudos_su_survey"])
    if not survey_table:
        return []

    columns = _table_columns(db, survey_table)
    id_col = _first_column(columns, "survey_id", "id", "su_survey_id") or "survey_id"
    title_col = _first_column(columns, "survey_title", "survey_name", "name", "title") or id_col
    status_col = _first_column(columns, "status", "survey_status", "is_closed")
    course_col = _first_column(columns, "crs_id", "course_id")
    survey_for_col = _first_column(columns, "su_for", "survey_for")

    filters = []
    params: dict[str, Any] = {}
    if course_col:
        filters.append(f"{course_col} = :course_id")
        params["course_id"] = course_id
    if survey_for_col:
        filters.append(f"{survey_for_col} = 8")
    if status_col:
        filters.append(f"{status_col} = 2")
    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""

    return _rows(
        db,
        f"""
        SELECT
            {id_col} AS survey_id,
            {title_col} AS survey_name
            {f", {status_col} AS status" if status_col else ""}
        FROM {survey_table}
        {where_clause}
        ORDER BY {title_col}
        """,
        params,
    )


def _survey_row_by_id(db: Session, survey_id: int) -> Optional[dict[str, Any]]:
    survey_table = _first_existing_table(db, ["su_survey", "cudos_su_survey"])
    if not survey_table:
        return None

    columns = _table_columns(db, survey_table)
    id_col = _first_column(columns, "survey_id", "id", "su_survey_id") or "survey_id"
    title_col = _first_column(columns, "survey_title", "survey_name", "name", "title") or id_col
    course_col = _first_column(columns, "crs_id", "course_id")

    rows = _rows(
        db,
        f"""
        SELECT
            {id_col} AS survey_id,
            {title_col} AS survey_name
            {f", {course_col} AS course_id" if course_col else ""}
        FROM {survey_table}
        WHERE {id_col} = :survey_id
        LIMIT 1
        """,
        {"survey_id": survey_id},
    )
    return rows[0] if rows else None


def _course_context_for_direct_indirect(db: Session, course_id: int) -> Optional[dict[str, Any]]:
    if _table_exists(db, "cudos_course"):
        rows = _rows(
            db,
            """
            SELECT
                crs_id AS course_id,
                academic_batch_id AS curriculum_id,
                semester_id AS term_id
            FROM cudos_course
            WHERE crs_id = :course_id
            ORDER BY modify_date DESC, create_date DESC, crs_id DESC
            LIMIT 1
            """,
            {"course_id": course_id},
        )
        if rows:
            return rows[0]

    rows = _rows(
        db,
        """
        SELECT
            crs_id AS course_id,
            academic_batch_id AS curriculum_id,
            semester AS term_id
        FROM iems_courses
        WHERE crs_id = :course_id
        LIMIT 1
        """,
        {"course_id": course_id},
    )
    return rows[0] if rows else None


def _normalise_co_code(value: Any) -> str:
    text_value = str(value or "").strip().upper()
    if text_value.startswith("CLO"):
        suffix = text_value[3:]
        if suffix.isdigit():
            return f"CO{suffix}"
    return text_value


def _survey_attainment_by_co(db: Session, survey_id: int) -> dict[str, dict[str, Any]]:
    question_table = _first_existing_table(db, ["su_survey_questions", "cudos_su_survey_questions"])
    option_table = _first_existing_table(db, ["su_survey_qstn_options", "cudos_su_survey_qstn_options"])
    response_option_table = _first_existing_table(db, ["su_survey_resp_options", "cudos_su_survey_resp_options"])
    if not question_table:
        return {}

    question_rows = _rows(
        db,
        f"""
        SELECT
            survey_question_id,
            co,
            total_count,
            attainment,
            question
        FROM {question_table}
        WHERE survey_id = :survey_id
          AND COALESCE(co, '') <> ''
        ORDER BY survey_question_id
        """,
        {"survey_id": survey_id},
    )
    if not question_rows:
        return {}

    option_rows: list[dict[str, Any]] = []
    if option_table:
        option_rows = _rows(
            db,
            f"""
            SELECT
                survey_qstn_option_id,
                survey_question_id,
                option_val,
                response_count
            FROM {option_table}
            WHERE survey_id = :survey_id
            ORDER BY survey_question_id, survey_qstn_option_id
            """,
            {"survey_id": survey_id},
        )

    response_counts_by_option: dict[int, int] = {}
    if response_option_table and option_rows:
        response_rows = _rows(
            db,
            f"""
            SELECT survey_qstn_option_id, COUNT(*) AS response_count
            FROM {response_option_table}
            WHERE survey_question_id IN (
                SELECT survey_question_id
                FROM {question_table}
                WHERE survey_id = :survey_id
            )
            GROUP BY survey_qstn_option_id
            """,
            {"survey_id": survey_id},
        )
        response_counts_by_option = {
            int(row["survey_qstn_option_id"]): int(row.get("response_count") or 0) for row in response_rows
        }

    options_by_question: dict[int, list[dict[str, Any]]] = {}
    for row in option_rows:
        question_id = int(row["survey_question_id"])
        response_count = int(row.get("response_count") or 0)
        option_id = int(row.get("survey_qstn_option_id") or 0)
        if option_id in response_counts_by_option:
            response_count = response_counts_by_option[option_id]
        options_by_question.setdefault(question_id, []).append(
            {
                "option_val": _as_float(row.get("option_val")),
                "response_count": response_count,
            }
        )

    grouped: dict[str, dict[str, Any]] = {}
    for question_row in question_rows:
        co_code = _normalise_co_code(question_row.get("co"))
        if not co_code:
            continue

        question_id = int(question_row["survey_question_id"])
        question_options = options_by_question.get(question_id, [])
        weighted_score = 0.0
        weighted_count = 0
        max_option_value = 0.0
        for option_row in question_options:
            option_value = _as_float(option_row.get("option_val"))
            response_count = int(option_row.get("response_count") or 0)
            weighted_score += option_value * response_count
            weighted_count += response_count
            max_option_value = max(max_option_value, option_value)

        if weighted_count > 0 and max_option_value > 0:
            question_attainment = round((weighted_score / (weighted_count * max_option_value)) * 100.0, 2)
            question_weight = weighted_count
        else:
            question_attainment = _as_float(question_row.get("attainment"))
            question_weight = int(question_row.get("total_count") or 0) or 1

        grouped.setdefault(
            co_code,
            {"weighted_attainment_total": 0.0, "weight_total": 0, "question_count": 0},
        )
        grouped[co_code]["weighted_attainment_total"] += question_attainment * question_weight
        grouped[co_code]["weight_total"] += question_weight
        grouped[co_code]["question_count"] += 1

    results: dict[str, dict[str, Any]] = {}
    for co_code, grouped_row in grouped.items():
        weight_total = int(grouped_row["weight_total"])
        if weight_total <= 0:
            continue
        results[co_code] = {
            "indirect_attainment": round(grouped_row["weighted_attainment_total"] / weight_total, 2),
            "response_count": weight_total,
            "question_count": int(grouped_row["question_count"]),
        }
    return results


def _direct_indirect_preview_payload(
    db: Session,
    payload: DirectIndirectRequest,
) -> tuple[dict[str, Any], list[str]]:
    messages: list[str] = []
    context = _course_context_for_direct_indirect(db, payload.course_id)
    if not context:
        messages.append("Selected course context could not be resolved for direct and indirect attainment.")
        return {
            "flags": {"preview_ready": False, "can_finalize": False},
            "selected_survey": {},
            "direct_weight": payload.direct_weight,
            "indirect_weight": payload.indirect_weight,
            "rows": [],
            "chart": {"labels": [], "series": [{"name": "Overall Attainment %", "values": []}]},
            "prerequisites": {"messages": messages},
        }, messages

    curriculum_id = int(context.get("curriculum_id") or 0)
    term_id = int(context.get("term_id") or 0)
    target_levels = _target_levels(db, curriculum_id, term_id, payload.course_id)
    finalized_rows = _finalized_course_attainment(db, curriculum_id, term_id, payload.course_id)
    if not finalized_rows:
        messages.append("Finalize Course - COs Attainment must be available before previewing direct and indirect attainment.")
        return {
            "flags": {"preview_ready": False, "can_finalize": False},
            "selected_survey": {},
            "direct_weight": payload.direct_weight,
            "indirect_weight": payload.indirect_weight,
            "rows": [],
            "chart": {"labels": [], "series": [{"name": "Overall Attainment %", "values": []}]},
            "prerequisites": {"messages": messages},
        }, messages

    survey_row = _survey_row_by_id(db, int(payload.survey_id or 0)) if payload.survey_id else None
    if not survey_row:
        messages.append("Select a valid closed survey to preview indirect attainment.")
        return {
            "flags": {"preview_ready": False, "can_finalize": False},
            "selected_survey": {},
            "direct_weight": payload.direct_weight,
            "indirect_weight": payload.indirect_weight,
            "rows": [],
            "chart": {"labels": [], "series": [{"name": "Overall Attainment %", "values": []}]},
            "prerequisites": {"messages": messages},
        }, messages

    survey_attainment_by_co = _survey_attainment_by_co(db, int(payload.survey_id))
    if not survey_attainment_by_co:
        messages.append("The selected survey does not have CO-wise response data yet.")

    rows: list[dict[str, Any]] = []
    for index, finalized_row in enumerate(sorted(finalized_rows, key=lambda row: _sort_code_key(row.get("co_code"))), start=1):
        co_code = _normalise_co_code(finalized_row.get("co_code"))
        direct_attainment = round(
            _as_float(
                finalized_row.get("overall_attainment")
                or finalized_row.get("threshold_overall_attainment")
                or finalized_row.get("average_overall_attainment")
                or finalized_row.get("threshold_based_attainment_percent")
                or finalized_row.get("average_based_attainment_percent")
            ),
            2,
        )
        indirect_attainment = round(
            _as_float(survey_attainment_by_co.get(co_code, {}).get("indirect_attainment")),
            2,
        )
        direct_percentage = round(direct_attainment * payload.direct_weight / 100.0, 2)
        indirect_percentage = round(indirect_attainment * payload.indirect_weight / 100.0, 2)
        overall_attainment = round(direct_percentage + indirect_percentage, 2)
        direct_attainment_level = _format_level(
            _as_float(
                finalized_row.get("attainment_level")
                or finalized_row.get("average_attainment_level")
                or finalized_row.get("threshold_attainment_level")
            )
        )
        indirect_attainment_level = _indirect_level_for_percent(indirect_attainment, target_levels)
        overall_attainment_level = _level_for_percent(overall_attainment, target_levels)

        rows.append(
            {
                "serialNo": index,
                "sl_no": index,
                "coCode": co_code,
                "co_code": co_code,
                "cloCode": co_code,
                "coStatement": str(finalized_row.get("co_statement") or ""),
                "co_statement": str(finalized_row.get("co_statement") or ""),
                "cloStatement": str(finalized_row.get("co_statement") or ""),
                "directPercentage": direct_percentage,
                "direct_percentage": direct_percentage,
                "directAttaintment": direct_attainment,
                "direct_attainment": direct_attainment,
                "directAttaintment_level": direct_attainment_level,
                "direct_attainment_level": direct_attainment_level,
                "indirectPercentage": indirect_percentage,
                "indirect_percentage": indirect_percentage,
                "indirectAttaintment": indirect_attainment,
                "indirect_attainment": indirect_attainment,
                "indirectAttaintment_level": indirect_attainment_level,
                "indirect_attainment_level": indirect_attainment_level,
                "Attaintment": overall_attainment,
                "overall_attainment": overall_attainment,
                "Attaintment_level": overall_attainment_level,
                "overall_attainment_level": overall_attainment_level,
            }
        )

    can_finalize = _procedure_exists(db, "getDirectIndirectCOAttaintmentData")
    if not can_finalize:
        messages.append("Direct and indirect finalization procedure is not available locally, so preview is read-only.")

    return {
        "flags": {"preview_ready": bool(rows), "can_finalize": can_finalize},
        "selected_survey": {
            "survey_id": survey_row.get("survey_id"),
            "label": survey_row.get("survey_name"),
            "name": survey_row.get("survey_name"),
        },
        "direct_weight": payload.direct_weight,
        "indirect_weight": payload.indirect_weight,
        "rows": rows,
        "chart": {
            "labels": [row["co_code"] for row in rows],
            "series": [{"name": "Overall Attainment %", "values": [row["overall_attainment"] for row in rows]}],
        },
        "prerequisites": {"messages": messages},
    }, messages


@router.get("/initial")
def get_initial(
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        org_id = _org_id(current_user)
        curricula = _rows(
            db,
            """
            SELECT
                academic_batch_id AS curriculum_id,
                academic_batch_code AS curriculum_name,
                academic_batch_desc AS curriculum_description,
                academic_year,
                start_year,
                end_year
            FROM iems_academic_batch
            WHERE COALESCE(status, 1) = 1
              AND (org_id = :org_id OR org_id IS NULL)
            ORDER BY start_year DESC, end_year DESC, academic_batch_code
            """,
            {"org_id": org_id},
        )
        return _success(
            {
                "curricula": curricula,
                "organisation_flags": _organisation_flags(db, org_id),
                "selected": {"curriculum_id": None, "term_id": None, "course_id": None},
            },
            "Course CO Attainment initial data loaded.",
        )
    except Exception as exc:
        return _failure(str(exc), {"curricula": [], "organisation_flags": {}, "selected": {}})


@router.get("/terms")
def get_terms(
    curriculum_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        org_id = _org_id(current_user)
        terms = _rows(
            db,
            """
            SELECT
                semester_id AS term_id,
                COALESCE(term_name, semester_desc, semester_code, CONCAT(semester, ' - Semester')) AS term_name,
                semester,
                semester_desc
            FROM iems_semester
            WHERE academic_batch_id = :curriculum_id
              AND COALESCE(status, 1) = 1
              AND (org_id = :org_id OR org_id IS NULL)
            ORDER BY semester, semester_id
            """,
            {"curriculum_id": curriculum_id, "org_id": org_id},
        )
        return _success({"terms": terms}, "Terms loaded.")
    except Exception as exc:
        return _failure(str(exc), {"terms": []})


@router.get("/courses")
def get_courses(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        org_id = _org_id(current_user)
        base_sql = """
            SELECT DISTINCT
                c.crs_id AS course_id,
                c.crs_code AS course_code,
                c.crs_title AS course_title,
                COALESCE(c.cia_flag, 0) AS cia_flag,
                COALESCE(c.mte_flag, 0) AS mte_flag,
                COALESCE(c.tee_flag, 0) AS tee_flag,
                COALESCE(c.cia_weightage, 0) AS total_cia_weightage,
                COALESCE(c.mte_weightage, 0) AS total_mte_weightage,
                COALESCE(c.see_weightage, 0) AS total_tee_weightage
            FROM iems_courses c
            INNER JOIN cudos_qp_definition qpd ON qpd.crs_id = c.crs_id
            WHERE c.academic_batch_id = :curriculum_id
              AND COALESCE(c.status, 1) = 1
              AND (c.org_id = :org_id OR c.org_id IS NULL)
              AND qpd.academic_batch_id = :curriculum_id
              AND qpd.semester_id = :term_id
              AND qpd.qpd_type IN (3, 5)
              {rollout_filter}
            ORDER BY c.crs_code, c.crs_title
        """
        params = {"curriculum_id": curriculum_id, "term_id": term_id, "org_id": org_id}
        courses = _rows(db, base_sql.format(rollout_filter="AND qpd.qp_rollout = 2"), params)
        rollout_filter_applied = True
        if not courses:
            courses = _rows(db, base_sql.format(rollout_filter=""), params)
            rollout_filter_applied = False

        return _success(
            {"courses": courses, "qp_rollout_filter_applied": rollout_filter_applied},
            "Courses loaded.",
        )
    except Exception as exc:
        return _failure(str(exc), {"courses": [], "qp_rollout_filter_applied": False})


@router.get("/overview")
def get_overview(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    course_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        org_id = _org_id(current_user)
        course = _course_row(db, curriculum_id, term_id, course_id)
        if not course:
            return _failure(
                "Course not found for selected curriculum and term.",
                {
                    "selection": {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
                    "course": None,
                    "available_assessment_types": [],
                    "cia": {"sections": []},
                    "mte": {"rows": []},
                    "target_levels": [],
                    "finalized_overall_course_attainment": [],
                    "flags": {
                        "cia_finalized": False,
                        "mte_finalized": False,
                        "tee_available": False,
                        "can_finalize_course": False,
                    },
                    "prerequisites": {"messages": ["Course not found."]},
                },
            )

        course = dict(course)
        cia_sections = _cia_section_summary(db, curriculum_id, term_id, course_id)
        target_levels = _target_levels(db, curriculum_id, term_id, course_id)
        finalized_rows = _finalized_course_attainment(db, curriculum_id, term_id, course_id)
        finalized_details = _finalized_course_details(
            db,
            curriculum_id,
            term_id,
            course_id,
            target_levels,
            finalized_rows=finalized_rows,
        )
        mte_rows = _mte_summary(db, curriculum_id, term_id, course_id) if _as_bool(course.get("mte_flag")) else []

        cia_finalized = bool(cia_sections) and all(section["cia_finalized"] for section in cia_sections)
        mte_finalized = _as_bool(course.get("crs_mte_finalize_flag")) or bool(mte_rows)
        tee_available = _as_bool(course.get("tee_flag"))
        tee_marks_uploaded = any(section.get("tee_marks_uploaded") for section in cia_sections)
        can_finalize_course = cia_finalized and (not _as_bool(course.get("mte_flag")) or mte_finalized)

        prerequisite_messages = []
        if _as_bool(course.get("cia_flag")) and not cia_finalized:
            prerequisite_messages.append("CCE is not Finalized for this course.")
        if _as_bool(course.get("mte_flag")) and not mte_finalized:
            prerequisite_messages.append("MTE Attainment is not Finalized for this course.")
        if tee_available and not tee_marks_uploaded and not finalized_rows:
            prerequisite_messages.append("SEE marks not uploaded for this course.")

        data = {
            "selection": {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
            "course": course,
            "organisation_flags": _organisation_flags(db, org_id),
            "available_assessment_types": _available_assessment_types(course),
            "cia": {"sections": cia_sections},
            "mte": {"rows": mte_rows},
            "target_levels": target_levels,
            "finalized_overall_course_attainment": finalized_details,
            "flags": {
                "cia_finalized": cia_finalized,
                "mte_finalized": mte_finalized,
                "tee_available": tee_available,
                "tee_marks_uploaded": tee_marks_uploaded,
                "can_finalize_course": can_finalize_course,
            },
            "prerequisites": {"messages": prerequisite_messages},
        }
        return _success(data, "Course CO Attainment overview loaded.")
    except Exception as exc:
        return _failure(
            str(exc),
            {
                "selection": {"curriculum_id": curriculum_id, "term_id": term_id, "course_id": course_id},
                "course": None,
                "available_assessment_types": [],
                "cia": {"sections": []},
                "mte": {"rows": []},
                "target_levels": [],
                "finalized_overall_course_attainment": [],
                "flags": {
                    "cia_finalized": False,
                    "mte_finalized": False,
                    "tee_available": False,
                    "can_finalize_course": False,
                },
                "prerequisites": {"messages": []},
            },
        )


@router.get("/sections")
def get_sections(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    course_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        rows = _sections(db, curriculum_id, term_id, course_id)
        return _success({"sections": rows}, "Sections loaded.")
    except Exception as exc:
        return _failure(str(exc), {"sections": []})


@router.get("/occasions")
def get_occasions(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    course_id: int = Query(...),
    section_id: Optional[int] = Query(None),
    assessment_type: str = Query(...),
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        if not _table_exists(db, "iems_assessment_occasions"):
            return _success({"occasions": []}, "Assessment occasions table is not available.")

        section_filter = "AND (:section_id IS NULL OR ao.section_id = :section_id)"
        type_filter = _occasion_type_filter(assessment_type)
        rows = _rows(
            db,
            f"""
            SELECT
                ao.ao_id AS occasion_id,
                ao.qpd_id,
                ao.section_id,
                ao.ao_name AS occasion_name,
                ao.cia_occasion AS occasion_code,
                ao.max_marks,
                ao.weightage,
                COALESCE(ao.mte_flag, 0) AS mte_flag,
                CASE WHEN COALESCE(ao.mte_flag, 0) = 1 THEN 'MTE' ELSE 'CIA' END AS assessment_type
            FROM iems_assessment_occasions ao
            WHERE ao.academic_batch_id = :curriculum_id
              AND ao.semester_id = :term_id
              AND ao.crs_id = :course_id
              {section_filter}
              {type_filter}
            ORDER BY ao.ao_sl_no, ao.ao_name, ao.ao_id
            """,
            {
                "curriculum_id": curriculum_id,
                "term_id": term_id,
                "course_id": course_id,
                "section_id": section_id,
            },
        )
        for row in rows:
            row.pop("ao_sl_no", None)
        return _success({"occasions": rows}, "Occasions loaded.")
    except Exception as exc:
        return _failure(str(exc), {"occasions": []})


@router.get("/students")
def get_students(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    course_id: int = Query(...),
    occasion_id: Optional[int] = Query(None),
    section_id: Optional[int] = Query(None),
    assessment_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        students: list[dict[str, Any]] = []
        normalised_assessment_type = _normalise_assessment_type(assessment_type or "")

        if occasion_id is not None and _table_exists(db, "cudos_student_assessment_totalmarks"):
            students = _rows(
                db,
                """
                SELECT DISTINCT
                    sat.student_usn,
                    sat.student_name,
                    sat.roll_number
                FROM cudos_student_assessment_totalmarks sat
                WHERE sat.crclm_id = :curriculum_id
                  AND sat.term_id = :term_id
                  AND sat.crs_id = :course_id
                  AND sat.ao_id = :occasion_id
                ORDER BY sat.roll_number, sat.student_name, sat.student_usn
                """,
                {
                    "curriculum_id": curriculum_id,
                    "term_id": term_id,
                    "course_id": course_id,
                    "occasion_id": occasion_id,
                },
            )

        if (
            not students
            and occasion_id is None
            and _table_exists(db, "cudos_student_assessment_totalmarks")
        ):
            students = _rows(
                db,
                """
                SELECT DISTINCT
                    sat.student_usn,
                    sat.student_name,
                    sat.roll_number
                FROM cudos_student_assessment_totalmarks sat
                WHERE sat.crclm_id = :curriculum_id
                  AND sat.term_id = :term_id
                  AND sat.crs_id = :course_id
                  AND (:section_id IS NULL OR sat.section_id = :section_id)
                  AND (
                    :assessment_type = ''
                    OR (:assessment_type = 'CIA' AND COALESCE(sat.qpd_type, 0) = 3)
                    OR (:assessment_type IN ('MTE', 'TEE') AND COALESCE(sat.qpd_type, 0) = 5)
                  )
                ORDER BY sat.roll_number, sat.student_name, sat.student_usn
                """,
                {
                    "curriculum_id": curriculum_id,
                    "term_id": term_id,
                    "course_id": course_id,
                    "section_id": section_id,
                    "assessment_type": normalised_assessment_type,
                },
            )

        if not students and _table_exists(db, "iems_assessment_occasions") and _table_exists(
            db, "cudos_su_student_stakeholder_details"
        ):
            if occasion_id is not None:
                students = _rows(
                    db,
                    """
                    SELECT DISTINCT
                        s.student_usn,
                        TRIM(CONCAT(COALESCE(s.first_name, ''), ' ', COALESCE(s.middle_name, ''), ' ', COALESCE(s.last_name, ''))) AS student_name,
                        s.roll_number
                    FROM iems_assessment_occasions ao
                    INNER JOIN cudos_su_student_stakeholder_details s
                        ON s.academic_batch_id = ao.academic_batch_id
                       AND (ao.section_id IS NULL OR s.section_id = ao.section_id)
                    WHERE ao.ao_id = :occasion_id
                      AND ao.academic_batch_id = :curriculum_id
                      AND ao.semester_id = :term_id
                      AND ao.crs_id = :course_id
                      AND COALESCE(s.status_active, 1) = 1
                    ORDER BY s.roll_number, student_name, s.student_usn
                    """,
                    {
                        "curriculum_id": curriculum_id,
                        "term_id": term_id,
                        "course_id": course_id,
                        "occasion_id": occasion_id,
                    },
                )
            else:
                students = _rows(
                    db,
                    """
                    SELECT DISTINCT
                        s.student_usn,
                        TRIM(CONCAT(COALESCE(s.first_name, ''), ' ', COALESCE(s.middle_name, ''), ' ', COALESCE(s.last_name, ''))) AS student_name,
                        s.roll_number
                    FROM cudos_su_student_stakeholder_details s
                    WHERE s.academic_batch_id = :curriculum_id
                      AND (:section_id IS NULL OR s.section_id = :section_id)
                      AND COALESCE(s.status_active, 1) = 1
                    ORDER BY s.roll_number, student_name, s.student_usn
                    """,
                    {
                        "curriculum_id": curriculum_id,
                        "section_id": section_id,
                    },
                )

        return _success({"students": students}, "Students loaded.")
    except Exception as exc:
        return _failure(str(exc), {"students": []})


@router.post("/combined-attainment/preview")
def preview_combined_attainment(
    payload: CombinedAttainmentRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        prereq = _course_prerequisites(
            db,
            payload.curriculum_id,
            payload.term_id,
            payload.course_id,
            payload.assessment_types,
        )
        selected_types = [
            assessment_type
            for assessment_type in ["CIA", "MTE", "TEE"]
            if assessment_type in prereq["selected_assessment_types"]
        ]
        rows = _finalized_course_attainment(db, payload.curriculum_id, payload.term_id, payload.course_id)
        target_levels = _target_levels(db, payload.curriculum_id, payload.term_id, payload.course_id)
        cia_rows = _cia_preview_rows(db, payload.curriculum_id, payload.term_id, payload.course_id)
        mte_rows = _mte_preview_rows(db, payload.curriculum_id, payload.term_id, payload.course_id)
        tee_rows = _tee_preview_rows(rows, cia_rows, mte_rows, prereq["course"])
        co_rows = (
            _combined_preview_rows(
                selected_types,
                target_levels,
                prereq["course"],
                rows,
                {"CIA": cia_rows, "MTE": mte_rows, "TEE": tee_rows},
            )
            if not prereq["messages"]
            else []
        )
        data = {
            "selection": payload.model_dump(),
            "prerequisites": {"messages": prereq["messages"]},
            "flags": prereq["flags"],
            "selected_assessment_types": selected_types,
            "co_rows": co_rows,
            "graph": _chart_from_co_rows(co_rows),
            "target_levels": {
                "title": "Direct Attainment / Target Levels",
                "columns": _selected_target_columns(selected_types),
                "rows": _selected_target_rows(target_levels, selected_types),
            },
            "finalized_details": _finalized_course_details(
                db,
                payload.curriculum_id,
                payload.term_id,
                payload.course_id,
                target_levels,
                rows,
            ) if rows else None,
            "ready": bool(co_rows),
        }
        return _success(data, "Combined attainment preview loaded.")
    except Exception as exc:
        return _failure(
            str(exc),
            {
                "selection": payload.model_dump(),
                "prerequisites": {"messages": []},
                "flags": {"can_finalize_course": False},
                "selected_assessment_types": [],
                "co_rows": [],
                "graph": {"labels": [], "series": []},
                "target_levels": {"title": "Direct Attainment / Target Levels", "columns": [], "rows": []},
                "finalized_details": None,
                "ready": False,
            },
        )


@router.post("/combined-attainment/finalize")
def finalize_combined_attainment(
    payload: CombinedAttainmentRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        prereq = _course_prerequisites(
            db,
            payload.curriculum_id,
            payload.term_id,
            payload.course_id,
            payload.assessment_types,
        )
        if not prereq["flags"]["can_finalize_course"]:
            return _failure(
                "Course CO Attainment cannot be finalized until prerequisites are complete.",
                {"prerequisites": {"messages": prereq["messages"]}, "flags": prereq["flags"]},
            )
        if not _procedure_exists(db, "tier_ii_finalize_co_attainment"):
            return _failure(
                "Finalization procedure tier_ii_finalize_co_attainment is not available.",
                {"prerequisites": {"messages": ["Finalization procedure is not available."]}, "flags": prereq["flags"]},
            )

        db.execute(
            text("CALL tier_ii_finalize_co_attainment(:curriculum_id, :term_id, :course_id, :user_id)"),
            {
                "curriculum_id": payload.curriculum_id,
                "term_id": payload.term_id,
                "course_id": payload.course_id,
                "user_id": _user_id(current_user),
            },
        )
        db.commit()
        return _success({"finalized": True, "flags": prereq["flags"]}, "Course CO Attainment finalized.")
    except Exception as exc:
        db.rollback()
        return _failure(str(exc), {"finalized": False})


@router.post("/ems/check-cia-marks-finalized")
def check_cia_marks_finalized(
    payload: CourseCoSelectionRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        sections = _sections(db, payload.curriculum_id, payload.term_id, payload.course_id)
        all_finalized = bool(sections) and all(_as_bool(row.get("cia_marks_finalized")) for row in sections)
        messages = [] if all_finalized else ["CIA marks are not finalized for all sections."]
        return _success(
            {"all_finalized": all_finalized, "sections": sections, "messages": messages},
            "CIA marks finalization status loaded.",
        )
    except Exception as exc:
        return _failure(str(exc), {"all_finalized": False, "sections": [], "messages": []})


@router.post("/ems/check-sections-finalized")
def check_sections_finalized(
    payload: CourseCoSelectionRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        sections = _sections(db, payload.curriculum_id, payload.term_id, payload.course_id)
        all_finalized = bool(sections) and all(_as_bool(row.get("cia_finalized")) for row in sections)
        messages = [] if all_finalized else ["CCE/CIA attainment is not finalized for all sections."]
        return _success(
            {"all_finalized": all_finalized, "sections": sections, "messages": messages},
            "Section finalization status loaded.",
        )
    except Exception as exc:
        return _failure(str(exc), {"all_finalized": False, "sections": [], "messages": []})


@router.post("/ems/finalize-course-cia")
def finalize_course_cia(
    payload: CourseCoSelectionRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        sections = _sections(db, payload.curriculum_id, payload.term_id, payload.course_id)
        marks_finalized = bool(sections) and all(_as_bool(row.get("cia_marks_finalized")) for row in sections)
        attainment_finalized = bool(sections) and all(_as_bool(row.get("cia_finalized")) for row in sections)
        messages: list[str] = []
        if not marks_finalized:
            messages.append("CIA marks are not finalized for all sections.")
        if not attainment_finalized:
            messages.append("CCE/CIA attainment is not finalized for all sections.")
        if messages:
            return _failure(
                "Course CIA cannot be finalized until prerequisites are complete.",
                {"finalized": False, "messages": messages, "sections": sections},
            )

        db.execute(
            text(
                """
                UPDATE iems_courses
                SET crs_ovrl_cia_finalise_flag = 1
                WHERE academic_batch_id = :curriculum_id
                  AND crs_id = :course_id
                """
            ),
            {"curriculum_id": payload.curriculum_id, "course_id": payload.course_id},
        )
        db.commit()
        return _success({"finalized": True, "messages": [], "sections": sections}, "Course CIA finalized.")
    except Exception as exc:
        db.rollback()
        return _failure(str(exc), {"finalized": False, "messages": []})


@router.get("/clo-drilldown")
def get_clo_drilldown(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    course_id: int = Query(...),
    clo_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        return _success(
            _build_clo_drilldown_payload(db, curriculum_id, term_id, course_id, clo_id),
            "CLO drilldown loaded.",
        )
    except Exception as exc:
        return _failure(
            str(exc),
            {
                "selection": {
                    "curriculum_id": curriculum_id,
                    "term_id": term_id,
                    "course_id": course_id,
                    "clo_id": clo_id,
                },
                "course": None,
                "clo": {"co_id": clo_id, "co_code": "", "co_statement": ""},
                "weights": {"cia": None, "mte": None, "tee": None},
                "assessment_rows": [],
                "overall": {
                    "overall_attainment_percent": None,
                    "overall_attainment_percent_display": None,
                    "overall_attainment_level": None,
                },
                "source": {"cia": None, "mte": None, "tee": None, "overall": None},
            },
        )


@router.post("/blooms/preview")
def preview_blooms(
    payload: BloomsPreviewRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        rows, messages = _compute_bloom_preview_rows(db, payload)
        normalized_rows = [
            {
                **row,
                "bloom_level": row.get("blooms_level") or row.get("bloom_level") or row.get("level") or row.get("label"),
                "threshold_percent": row.get("threshold_percent")
                or row.get("threshold")
                or row.get("cia_bloomlevel_minthreshhold")
                or row.get("mte_bloomlevel_minthreshhold")
                or row.get("tee_bloomlevel_minthreshhold"),
                "attainment_percent": row.get("attainment_percent") or row.get("attainment") or row.get("Attainment"),
            }
            for row in rows
        ]
        labels = [str(row.get("bloom_level") or "") for row in normalized_rows]
        thresholds = [_as_float(row.get("threshold_percent")) for row in normalized_rows]
        attainments = [_as_float(row.get("attainment_percent")) for row in normalized_rows]
        return _success(
            {
                "rows": normalized_rows,
                "chart": {
                    "labels": labels,
                    "series": [
                        {"name": "Threshold %", "values": thresholds},
                        {"name": "Attainment %", "values": attainments},
                    ],
                    "min_threshold_values": thresholds,
                },
                "prerequisites": {"messages": messages},
            },
            "Bloom's Level preview loaded.",
        )
    except Exception as exc:
        return _failure(
            str(exc),
            {"rows": [], "chart": {"labels": [], "series": [], "min_threshold_values": []}, "prerequisites": {"messages": []}},
        )


@router.get("/surveys")
def get_surveys(
    course_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        surveys = _survey_rows(db, course_id)
        return _success({"surveys": surveys}, "Surveys loaded.")
    except Exception as exc:
        return _failure(str(exc), {"surveys": []})


@router.post("/direct-indirect/preview")
def preview_direct_indirect(
    payload: DirectIndirectRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    try:
        messages: list[str] = []
        if round(payload.direct_weight + payload.indirect_weight, 2) != 100.0:
            messages.append("Direct and indirect weightage total must be 100.")
            return _failure(
                "Invalid direct/indirect weightage.",
                {
                    "flags": {"preview_ready": False, "can_finalize": False},
                    "selected_survey": {},
                    "direct_weight": payload.direct_weight,
                    "indirect_weight": payload.indirect_weight,
                    "rows": [],
                    "chart": {"labels": [], "series": [{"name": "Overall Attainment %", "values": []}]},
                    "prerequisites": {"messages": messages},
                },
            )

        procedure_name = _first_existing_procedure(
            db,
            [
                "getTier2DirectIndirectCOAttaintmentTableData",
                "cudos_tier2DirectIndirectCOAttainmentTableData",
                "getDirectIndirectCOAttaintmentData",
            ],
        )
        if procedure_name:
            rows = _call_rows(
                db,
                f"""
                CALL {procedure_name}(
                    :course_id,
                    :qpd_id,
                    :assessment_type,
                    :direct_weight,
                    :indirect_weight,
                    :survey_id,
                    0
                )
                """,
                {
                    "course_id": payload.course_id,
                    "qpd_id": payload.qpd_id,
                    "assessment_type": _normalise_assessment_type(payload.assessment_type or ""),
                    "direct_weight": payload.direct_weight,
                    "indirect_weight": payload.indirect_weight,
                    "survey_id": payload.survey_id,
                },
            )
            if rows:
                labels = [str(row.get("co_code") or row.get("cloCode") or row.get("label") or "") for row in rows]
                values = [
                    _as_float(
                        row.get("overall_attainment")
                        or row.get("Attaintment")
                        or row.get("attainment")
                        or row.get("attainment_percent")
                    )
                    for row in rows
                ]
                return _success(
                    {
                        "flags": {"preview_ready": True, "can_finalize": _procedure_exists(db, "getDirectIndirectCOAttaintmentData")},
                        "selected_survey": _survey_row_by_id(db, int(payload.survey_id or 0)) or {},
                        "direct_weight": payload.direct_weight,
                        "indirect_weight": payload.indirect_weight,
                        "rows": rows,
                        "chart": {"labels": labels, "series": [{"name": "Overall Attainment %", "values": values}]},
                        "prerequisites": {"messages": messages},
                    },
                    "Direct and indirect preview loaded.",
                )

        preview_data, _ = _direct_indirect_preview_payload(db, payload)
        return _success(preview_data, "Direct and indirect preview loaded.")
    except Exception as exc:
        return _failure(
            str(exc),
            {
                "flags": {"preview_ready": False, "can_finalize": False},
                "selected_survey": {},
                "rows": [],
                "chart": {"labels": [], "series": [{"name": "Overall Attainment %", "values": []}]},
                "prerequisites": {"messages": []},
            },
        )


@router.post("/direct-indirect/finalize")
def finalize_direct_indirect(
    payload: DirectIndirectRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    if round(payload.direct_weight + payload.indirect_weight, 2) != 100.0:
        return _failure(
            "Invalid direct/indirect weightage.",
            {"finalized": False, "messages": ["Direct and indirect weightage total must be 100."]},
        )
    if not _procedure_exists(db, "getDirectIndirectCOAttaintmentData"):
        return _failure(
            "Direct and indirect finalization path is not implemented because no confirmed procedure/table write is available.",
            {"finalized": False, "messages": ["Direct and indirect finalization procedure is not available."]},
        )
    return _failure(
        "Direct and indirect finalization procedure exists but is not invoked automatically because the writable target is not confirmed in this environment.",
        {"finalized": False, "messages": ["Direct and indirect finalization is blocked until the target write path is confirmed."]},
    )


@router.post("/export")
def export_course_co_attainment(
    payload: ExportRequest,
    db: Session = Depends(get_db),
    current_user: dict[str, Any] = Depends(get_current_user),
):
    export_type = payload.export_type.strip().lower().lstrip(".")
    if export_type not in {"pdf", "doc", "docx"}:
        return _failure("Unsupported export type.", {"exported": False})
    return _success(
        {
            "exported": True,
            "export_type": "doc" if export_type == "docx" else export_type,
            "filters": {
                "curriculum_id": payload.curriculum_id,
                "term_id": payload.term_id,
                "course_id": payload.course_id,
                "tab": payload.tab,
            },
            "content_ready": bool(payload.rendered_content),
            "chart_image_ready": bool(payload.chart_image),
        },
        f"{export_type.upper()} export data prepared successfully.",
    )
