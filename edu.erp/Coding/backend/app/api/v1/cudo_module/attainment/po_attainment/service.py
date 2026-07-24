from __future__ import annotations

import re
from typing import Any, Iterable, Optional

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.utils.http_return_helper import returnException

from .queries import (
    ACTIVITY_TABLE_CANDIDATES,
    ACTIVITY_ATTAINMENT_TABLE_CANDIDATES,
    ACTIVITY_CRITERIA_TABLE_CANDIDATES,
    ALLOWED_ROLE_NAMES,
    BOOTSTRAP_CONFIG_KEY,
    CURRICULUM_TABLE_CANDIDATES,
    DIRECT_ATTAINMENT_TABLE_CANDIDATES,
    DIRECT_DRILLDOWN_PROCEDURE_CANDIDATES,
    INDIRECT_ATTAINMENT_TABLE_CANDIDATES,
    ORG_CONFIG_TABLE_CANDIDATES,
    ORG_TABLE_CANDIDATES,
    PO_TABLE_CANDIDATES,
    SURVEY_TABLE_CANDIDATES,
)
from .schemas import DIRECT_ATTAINMENT_METHODS

FINAL_WEIGHTED_PROCEDURE_CANDIDATES = [
    "cudos_getDirectIndirectPOAttaintmentTableData",
]
MISSPELLED_DIRECT_TOTAL_KEYS = ("totalDirectAttaintment", "totalDirectAttaintmentLevel")
MISSPELLED_INDIRECT_TOTAL_KEYS = ("totalIndirectAttaintment", "totalIndirectAttaintmentLevel")
MISSPELLED_ACTIVITY_TOTAL_KEYS = ("totalActivityAttaintment", "totalActivityAttaintmentLevel")

METHOD_LEVEL_KEY_MAP = {
    "avg_po_attainment": "average_po_direct_attainment_level",
    "po_threshold_attainment": "average_da_level",
    "hml_weighted_average_da_avg": "hml_weighted_average_da_level",
    "hml_weighted_multiply_maplevel_da_avg": "hml_weighted_multiply_maplevel_da_level",
}

METHOD_SERIES_NAME_MAP = {
    "avg_po_attainment": "Actual secured marks based Attainment %",
    "po_threshold_attainment": "Threshold based Attainment %",
    "hml_weighted_average_da_avg": "Weighted average Attainment %",
    "hml_weighted_multiply_maplevel_da_avg": "Relative weighted average Attainment %",
}


def _as_int(value: Any, default: int = 0) -> int:
    try:
        if value is None or value == "":
            return default
        return int(value)
    except (TypeError, ValueError):
        return default


def _as_float(value: Any) -> Optional[float]:
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _round_value(value: Any, digits: int = 2) -> Optional[float]:
    parsed = _as_float(value)
    if parsed is None:
        return None
    return round(parsed, digits)


def _table_exists(db: Session, table_name: str) -> bool:
    try:
        return inspect(db.bind).has_table(table_name)
    except Exception:
        return False


def _first_existing_table(db: Session, candidates: Iterable[str]) -> Optional[str]:
    for table_name in candidates:
        if _table_exists(db, table_name):
            return table_name
    return None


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


def _first_existing_procedure(db: Session, candidates: Iterable[str]) -> Optional[str]:
    for procedure_name in candidates:
        if _procedure_exists(db, procedure_name):
            return procedure_name
    return None


def _table_columns(db: Session, table_name: str) -> set[str]:
    try:
        return {column["name"] for column in inspect(db.bind).get_columns(table_name)}
    except Exception:
        return set()


def _unique_ints(values: Iterable[Any]) -> list[int]:
    ordered: list[int] = []
    seen: set[int] = set()
    for value in values:
        parsed = _as_int(value, default=-1)
        if parsed < 0 or parsed in seen:
            continue
        seen.add(parsed)
        ordered.append(parsed)
    return ordered


def _curriculum_context(db: Session, requested_id: Optional[int]) -> dict[str, Any]:
    normalized_requested_id = _as_int(requested_id, default=0)
    context = {
        "requested_id": normalized_requested_id,
        "academic_batch_id": None,
        "logical_crclm_id": None,
        "academic_batch_ids": _unique_ints([normalized_requested_id]),
        "crclm_ids": _unique_ints([normalized_requested_id]),
    }
    if normalized_requested_id <= 0:
        return context

    batch_row = db.execute(
        text(
            """
            SELECT academic_batch_id
            FROM iems_academic_batch
            WHERE academic_batch_id = :requested_id
            LIMIT 1
            """
        ),
        {"requested_id": normalized_requested_id},
    ).mappings().first()
    if not batch_row:
        return context

    context["academic_batch_id"] = _as_int(batch_row.get("academic_batch_id"), default=normalized_requested_id)

    crclm_row = db.execute(
        text(
            """
            SELECT crclm_id
            FROM iems_semester
            WHERE academic_batch_id = :academic_batch_id
              AND crclm_id IS NOT NULL
            ORDER BY semester_id
            LIMIT 1
            """
        ),
        {"academic_batch_id": context["academic_batch_id"]},
    ).mappings().first()
    if not crclm_row:
        crclm_row = db.execute(
            text(
                """
                SELECT crclm_id
                FROM iems_courses
                WHERE academic_batch_id = :academic_batch_id
                  AND crclm_id IS NOT NULL
                ORDER BY crs_id
                LIMIT 1
                """
            ),
            {"academic_batch_id": context["academic_batch_id"]},
        ).mappings().first()

    logical_crclm_id = _as_int(crclm_row.get("crclm_id") if crclm_row else None, default=-1)
    if logical_crclm_id >= 0:
        context["logical_crclm_id"] = logical_crclm_id
        context["crclm_ids"] = _unique_ints([normalized_requested_id, logical_crclm_id])

    context["academic_batch_ids"] = _unique_ints([context["academic_batch_id"]])
    return context


def _context_values_for_column(context: dict[str, Any], column_name: Optional[str]) -> list[int]:
    if column_name == "academic_batch_id":
        return context.get("academic_batch_ids", []) or [context.get("requested_id", 0)]
    if column_name == "crclm_id":
        return context.get("crclm_ids", []) or [context.get("requested_id", 0)]
    return [context.get("requested_id", 0)]


def _candidate_filter_sql(
    column_name: str,
    values: list[int],
    prefix: str,
    params: dict[str, Any],
) -> str:
    safe_values = _unique_ints(values)
    if not safe_values:
        params[f"{prefix}_0"] = -999999
        return f"{column_name} = :{prefix}_0"
    if len(safe_values) == 1:
        params[f"{prefix}_0"] = safe_values[0]
        return f"{column_name} = :{prefix}_0"
    placeholders = []
    for index, value in enumerate(safe_values):
        key = f"{prefix}_{index}"
        params[key] = value
        placeholders.append(f":{key}")
    return f"{column_name} IN ({', '.join(placeholders)})"


def _first_column(columns: set[str], *names: str) -> Optional[str]:
    for name in names:
        if name in columns:
            return name
    return None


def _rows(db: Session, sql: str, params: Optional[dict[str, Any]] = None) -> list[dict[str, Any]]:
    return [dict(row) for row in db.execute(text(sql), params or {}).mappings().all()]


def _one_row(db: Session, sql: str, params: Optional[dict[str, Any]] = None) -> Optional[dict[str, Any]]:
    row = db.execute(text(sql), params or {}).mappings().first()
    return dict(row) if row else None


def _normalize_method_rows() -> list[dict[str, Any]]:
    return [
        DIRECT_ATTAINMENT_METHODS[method_id]
        for method_id in sorted(DIRECT_ATTAINMENT_METHODS)
    ]


def _org_id(current_user: dict[str, Any]) -> int:
    for key in ("org_id", "organization_id", "orgId"):
        try:
            if current_user.get(key) is not None:
                return int(current_user[key])
        except (TypeError, ValueError):
            continue
    return 1


def _require_numeric_percentage(value: Any, field_name: str, *, default: Optional[float] = None) -> float:
    if value is None or value == "":
        if default is not None:
            value = default
        else:
            raise ValueError(f"{field_name} is required.")
    parsed = _as_float(value)
    if parsed is None:
        raise ValueError(f"{field_name} must be numeric.")
    if parsed < 0 or parsed > 100:
        raise ValueError(f"{field_name} must be between 0 and 100.")
    return parsed


def _validate_percentage_total(values: list[float], message: str) -> None:
    if round(sum(values), 6) != 100:
        raise ValueError(message)


def _normalize_mixed_list(value: Any, field_name: str) -> list[str]:
    if value is None or value == "":
        return []
    if isinstance(value, str):
        return [item.strip() for item in value.split(",") if item.strip()]
    if isinstance(value, (list, tuple, set)):
        normalized: list[str] = []
        for item in value:
            item_str = str(item).strip()
            if item_str:
                normalized.append(item_str)
        return normalized
    raise ValueError(f"{field_name} must be an array or comma-separated string.")


def _normalize_integer_list(value: Any, field_name: str, *, required: bool = False) -> list[int]:
    items = _normalize_mixed_list(value, field_name)
    parsed: list[int] = []
    for item in items:
        if not str(item).isdigit():
            raise ValueError(f"{field_name} must contain only integers.")
        parsed.append(int(item))
    if required and not parsed:
        raise ValueError(f"{field_name} is required.")
    return parsed


def _normalize_percentage_list(value: Any, field_name: str) -> list[float]:
    items = _normalize_mixed_list(value, field_name)
    return [_require_numeric_percentage(item, field_name) for item in items]


def _ensure_no_duplicates(values: list[int], field_name: str) -> None:
    if len(values) != len(set(values)):
        raise ValueError(f"Duplicate {field_name} are not allowed.")


def _csv_or_zero(values: list[Any]) -> str:
    if not values:
        return "0"
    return ",".join(str(value) for value in values)


def _stringify_number_list(values: list[float]) -> list[str]:
    result: list[str] = []
    for value in values:
        if float(value).is_integer():
            result.append(str(int(value)))
        else:
            result.append(str(round(value, 6)).rstrip("0").rstrip("."))
    return result


def _po_table_and_batch_col(db: Session) -> tuple[Optional[str], Optional[str]]:
    po_table = _first_existing_table(db, PO_TABLE_CANDIDATES)
    if not po_table:
        return None, None
    columns = _table_columns(db, po_table)
    return po_table, _first_column(columns, "academic_batch_id", "crclm_id")


def _get_po_row(db: Session, crclm_id: int, po_id: int) -> Optional[dict[str, Any]]:
    po_table, batch_col = _po_table_and_batch_col(db)
    if not po_table or not batch_col:
        return None
    context = _curriculum_context(db, crclm_id)
    params = {"po_id": po_id}
    batch_filter = _candidate_filter_sql(
        batch_col,
        _context_values_for_column(context, batch_col),
        "po_row_batch",
        params,
    )
    return _one_row(
        db,
        f"""
        SELECT
            po_id,
            po_code,
            po_reference,
            po_statement,
            direct_attainment,
            indirect_attainment,
            extra_curricular,
            {batch_col} AS crclm_id
        FROM {po_table}
        WHERE {batch_filter}
          AND po_id = :po_id
        LIMIT 1
        """,
        params,
    )


def _get_po_direct_indirect_flag(db: Session, current_user: dict[str, Any]) -> int:
    org_table = _first_existing_table(db, ORG_TABLE_CANDIDATES)
    if not org_table:
        return 0
    org_columns = _table_columns(db, org_table)
    flag_col = _first_column(org_columns, "po_dirt_indirt_flag")
    org_id_col = _first_column(org_columns, "org_id") or "org_id"
    if not flag_col:
        return 0
    row = db.execute(
        text(
            f"""
            SELECT {flag_col} AS po_direct_indirect_flag
            FROM {org_table}
            WHERE {org_id_col} = :org_id
            LIMIT 1
            """
        ),
        {"org_id": _org_id(current_user)},
    ).mappings().first()
    return _as_int(row.get("po_direct_indirect_flag") if row else 0)


def _update_all_po_weightages(
    db: Session,
    crclm_id: int,
    direct_attainment: float,
    indirect_attainment: float,
    extra_curricular: float,
) -> None:
    po_table, batch_col = _po_table_and_batch_col(db)
    if not po_table or not batch_col:
        return
    db.execute(
        text(
            f"""
            UPDATE {po_table}
            SET
                direct_attainment = :direct_attainment,
                indirect_attainment = :indirect_attainment,
                extra_curricular = :extra_curricular
            WHERE {batch_col} = :crclm_id
            """
        ),
        {
            "crclm_id": crclm_id,
            "direct_attainment": direct_attainment,
            "indirect_attainment": indirect_attainment,
            "extra_curricular": extra_curricular,
        },
    )


def _procedure_rows(db: Session, procedure_name: str, params: list[Any]) -> list[dict[str, Any]]:
    placeholders = ", ".join(f":p{index}" for index in range(len(params)))
    query_params = {f"p{index}": value for index, value in enumerate(params)}
    return _rows(db, f"CALL {procedure_name}({placeholders})", query_params)


def _first_present(row: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in row and row.get(key) is not None:
            return row.get(key)
    return None


def enforce_allowed_roles(current_user: dict[str, Any]) -> Optional[Any]:
    raw_values: list[Any] = []
    for key in (
        "role",
        "roles",
        "role_name",
        "role_names",
        "user_role",
        "user_roles",
        "designation",
        "designation_name",
    ):
        value = current_user.get(key)
        if value is not None:
            raw_values.append(value)

    role_names: set[str] = set()
    for value in raw_values:
        if isinstance(value, (list, tuple, set)):
            items = value
        else:
            items = re.split(r"[,|]", str(value))
        for item in items:
            normalized = str(item).strip().lower()
            if normalized and not normalized.isdigit():
                role_names.add(normalized)

    if role_names and role_names.isdisjoint(ALLOWED_ROLE_NAMES):
        return returnException("Access denied for this module.")
    return None


def parse_term_ids(term_ids: str) -> list[int]:
    raw_items = [item.strip() for item in str(term_ids or "").split(",")]
    parsed: list[int] = []
    for item in raw_items:
        if not item:
            continue
        if not item.isdigit():
            raise ValueError("term_ids must be a comma-separated list of integers.")
        parsed.append(int(item))
    if not parsed:
        raise ValueError("term_ids is required.")
    return parsed


def _sort_reference_key(value: Any) -> tuple[int, str]:
    text_value = str(value or "").strip()
    return (len(text_value), text_value)


def _latest_direct_attainment_table(db: Session) -> Optional[str]:
    return _first_existing_table(db, DIRECT_ATTAINMENT_TABLE_CANDIDATES)


def _core_course_filter_sql(core_crs_id: int) -> tuple[str, str]:
    if int(core_crs_id or 0) != 1:
        return "", ""
    return (
        """
        JOIN iems_courses ic ON ic.crs_id = pda.crs_id
        LEFT JOIN iems_course_type ict ON ict.course_type_id = ic.course_type_id
        """,
        """
          AND (
              LOWER(COALESCE(ict.course_type_code, '')) LIKE '%core%'
              OR LOWER(COALESCE(ict.course_type_desc, '')) LIKE '%core%'
          )
        """,
    )


def _enabled_methods(db: Session, current_user: dict[str, Any]) -> list[dict[str, Any]]:
    return get_bootstrap_data(db, current_user, None)["supportedDirectAttainmentMethods"]


def _direct_attainment_columns(db: Session, table_name: str) -> Optional[dict[str, str]]:
    columns = _table_columns(db, table_name)
    batch_col = _first_column(columns, "academic_batch_id", "crclm_id")
    term_col = _first_column(columns, "semester_id", "crclm_term_id")
    avg_level_col = _first_column(columns, "average_po_attainment_level", "average_po_direct_attainment_level")
    threshold_level_col = _first_column(columns, "threshold_po_attainment_level", "threshold_po_direct_attainment_level")
    weighted_level_col = _first_column(columns, "hml_wtd_avg_attainment_level", "hml_weighted_average_da_level")
    relative_level_col = _first_column(columns, "hml_wtd_avg_mul_attainment_level", "hml_weighted_multiply_maplevel_da_level")
    if not all([batch_col, term_col, avg_level_col, threshold_level_col, weighted_level_col, relative_level_col]):
        return None
    return {
        "batch_col": batch_col,
        "term_col": term_col,
        "avg_level_col": avg_level_col,
        "threshold_level_col": threshold_level_col,
        "weighted_level_col": weighted_level_col,
        "relative_level_col": relative_level_col,
    }


def _direct_summary_rows(
    db: Session,
    crclm_id: int,
    term_ids: list[int],
    core_crs_id: int,
    po_id: Optional[int] = None,
) -> list[dict[str, Any]]:
    direct_table = _latest_direct_attainment_table(db)
    if not direct_table:
        return []
    direct_columns = _direct_attainment_columns(db, direct_table)
    if not direct_columns:
        return []

    join_sql, filter_sql = _core_course_filter_sql(core_crs_id)
    term_placeholders = ", ".join(f":term_id_{index}" for index in range(len(term_ids)))
    context = _curriculum_context(db, crclm_id)
    params: dict[str, Any] = {}
    batch_filter = _candidate_filter_sql(
        direct_columns["batch_col"],
        _context_values_for_column(context, direct_columns["batch_col"]),
        "direct_summary_batch",
        params,
    )
    for index, term_id in enumerate(term_ids):
        params[f"term_id_{index}"] = term_id
    po_filter = ""
    if po_id is not None:
        po_filter = "AND latest.po_id = :po_id"
        params["po_id"] = po_id

    return _rows(
        db,
        f"""
        SELECT
            latest.po_id,
            po.po_reference,
            po.po_code,
            po.po_statement,
            AVG(latest.average_po_direct_attainment) AS avg_po_attainment,
            AVG(latest.{direct_columns["avg_level_col"]}) AS average_po_direct_attainment_level,
            AVG(latest.threshold_po_direct_attainment) AS po_threshold_attainment,
            AVG(latest.{direct_columns["threshold_level_col"]}) AS average_da_level,
            AVG(latest.hml_weighted_average_da) AS hml_weighted_average_da_avg,
            AVG(latest.{direct_columns["weighted_level_col"]}) AS hml_weighted_average_da_level,
            AVG(latest.hml_weighted_multiply_maplevel_da) AS hml_weighted_multiply_maplevel_da_avg,
            AVG(latest.{direct_columns["relative_level_col"]}) AS hml_weighted_multiply_maplevel_da_level
        FROM (
            SELECT pda.*
            FROM {direct_table} pda
            JOIN (
                SELECT
                    MAX(po_da_id) AS max_po_da_id
                FROM {direct_table}
                WHERE {batch_filter}
                  AND {direct_columns["term_col"]} IN ({term_placeholders})
                GROUP BY {direct_columns["batch_col"]}, {direct_columns["term_col"]}, crs_id, po_id
            ) latest_ids ON latest_ids.max_po_da_id = pda.po_da_id
            {join_sql}
            WHERE {batch_filter.replace(direct_columns["batch_col"], f'pda.{direct_columns["batch_col"]}')}
              AND pda.{direct_columns["term_col"]} IN ({term_placeholders})
              {filter_sql}
        ) latest
        LEFT JOIN cudos_po po ON po.po_id = latest.po_id
        WHERE 1 = 1
          {po_filter}
        GROUP BY latest.po_id, po.po_reference, po.po_code, po.po_statement
        ORDER BY CHAR_LENGTH(COALESCE(po.po_reference, po.po_code, '')), COALESCE(po.po_reference, po.po_code, '')
        """,
        params,
    )


def get_direct_summary_data(
    db: Session,
    current_user: dict[str, Any],
    crclm_id: int,
    term_ids: list[int],
    core_crs_id: int,
) -> dict[str, Any]:
    methods = _enabled_methods(db, current_user)
    rows = _direct_summary_rows(db, crclm_id, term_ids, core_crs_id)

    categories = [row.get("po_reference") or row.get("po_code") or f"PO{row.get('po_id')}" for row in rows]
    tooltips = [
        {
            "po_reference": row.get("po_reference") or row.get("po_code") or f"PO{row.get('po_id')}",
            "po_statement": row.get("po_statement"),
        }
        for row in rows
    ]
    series = [
        {
            "name": METHOD_SERIES_NAME_MAP.get(method["dataKey"], method["label"]),
            "dataKey": method["dataKey"],
            "data": [_as_float(row.get(method["dataKey"])) for row in rows],
        }
        for method in methods
    ]

    return {
        "methods": methods,
        "chart": {
            "categories": categories,
            "series": series,
            "tooltips": tooltips,
        },
        "rows": rows,
    }


def _course_wise_direct_rows(
    db: Session,
    crclm_id: int,
    term_ids: list[int],
    po_id: int,
    core_crs_id: int,
) -> list[dict[str, Any]]:
    direct_table = _latest_direct_attainment_table(db)
    if not direct_table:
        return []
    direct_columns = _direct_attainment_columns(db, direct_table)
    if not direct_columns:
        return []

    filter_sql = _core_course_filter_sql(core_crs_id)[1]
    term_placeholders = ", ".join(f":term_id_{index}" for index in range(len(term_ids)))
    context = _curriculum_context(db, crclm_id)
    params: dict[str, Any] = {"po_id": po_id}
    batch_filter = _candidate_filter_sql(
        direct_columns["batch_col"],
        _context_values_for_column(context, direct_columns["batch_col"]),
        "course_wise_batch",
        params,
    )
    for index, term_id in enumerate(term_ids):
        params[f"term_id_{index}"] = term_id

    return _rows(
        db,
        f"""
        SELECT
            pda.crs_id,
            ic.crs_code AS course_code,
            ic.crs_title AS course_title,
            AVG(pda.average_po_direct_attainment) AS avg_po_attainment,
            AVG(pda.{direct_columns["avg_level_col"]}) AS average_po_direct_attainment_level,
            AVG(pda.threshold_po_direct_attainment) AS po_threshold_attainment,
            AVG(pda.{direct_columns["threshold_level_col"]}) AS average_da_level,
            AVG(pda.hml_weighted_average_da) AS hml_weighted_average_da_avg,
            AVG(pda.{direct_columns["weighted_level_col"]}) AS hml_weighted_average_da_level,
            AVG(pda.hml_weighted_multiply_maplevel_da) AS hml_weighted_multiply_maplevel_da_avg,
            AVG(pda.{direct_columns["relative_level_col"]}) AS hml_weighted_multiply_maplevel_da_level
        FROM (
            SELECT latest_rows.*
            FROM {direct_table} latest_rows
            JOIN (
                SELECT
                    MAX(po_da_id) AS max_po_da_id
                FROM {direct_table}
                WHERE {batch_filter}
                  AND {direct_columns["term_col"]} IN ({term_placeholders})
                  AND po_id = :po_id
                GROUP BY {direct_columns["batch_col"]}, {direct_columns["term_col"]}, crs_id, po_id
            ) latest_ids ON latest_ids.max_po_da_id = latest_rows.po_da_id
        ) pda
        JOIN iems_courses ic ON ic.crs_id = pda.crs_id
        LEFT JOIN iems_course_type ict ON ict.course_type_id = ic.course_type_id
        WHERE {batch_filter.replace(direct_columns["batch_col"], f'pda.{direct_columns["batch_col"]}')}
          AND pda.{direct_columns["term_col"]} IN ({term_placeholders})
          AND pda.po_id = :po_id
          {filter_sql}
        GROUP BY pda.crs_id, ic.crs_code, ic.crs_title
        ORDER BY ic.crs_code, ic.crs_title
        """,
        params,
    )


def _direct_drilldown_rows_from_procedure(
    db: Session,
    crclm_id: int,
    term_ids: list[int],
    po_id: int,
    core_crs_id: int,
) -> Optional[list[dict[str, Any]]]:
    procedure_name = _first_existing_procedure(db, DIRECT_DRILLDOWN_PROCEDURE_CANDIDATES)
    if not procedure_name:
        return None

    term_ids_value = ",".join(str(term_id) for term_id in term_ids)
    try:
        return [
            dict(row)
            for row in db.execute(
                text(f"CALL {procedure_name}(:crclm_id, :term_ids, :core_crs_id, :po_id)"),
                {
                    "crclm_id": crclm_id,
                    "term_ids": term_ids_value,
                    "core_crs_id": core_crs_id,
                    "po_id": po_id,
                },
            ).mappings().all()
        ]
    except Exception:
        return None


def get_direct_drilldown_data(
    db: Session,
    crclm_id: int,
    term_ids: list[int],
    po_id: int,
    core_crs_id: int,
    method_key: str,
) -> dict[str, Any]:
    po_rows = _rows(
        db,
        """
        SELECT po_id, po_reference, po_statement
        FROM cudos_po
        WHERE po_id = :po_id
        LIMIT 1
        """,
        {"po_id": po_id},
    )
    po_data = po_rows[0] if po_rows else {
        "po_id": po_id,
        "po_reference": None,
        "po_statement": None,
    }

    rows = _direct_drilldown_rows_from_procedure(db, crclm_id, term_ids, po_id, core_crs_id)
    if rows is None:
        rows = _course_wise_direct_rows(db, crclm_id, term_ids, po_id, core_crs_id)

    level_key = METHOD_LEVEL_KEY_MAP.get(method_key)
    normalized_rows: list[dict[str, Any]] = []
    for row in rows:
        course_code = row.get("course_code") or row.get("crs_code")
        course_title = row.get("course_title") or row.get("crs_title")
        attainment_value = _as_float(row.get(method_key))
        attainment_level = _as_float(row.get(level_key)) if level_key else None

        if attainment_value in (0.0, 0):
            attainment_value = None
        if attainment_level in (0.0, 0):
            attainment_level = None

        normalized_rows.append(
            {
                "course_code": course_code,
                "course_title": course_title,
                "attainment_value": attainment_value,
                "attainment_level": attainment_level,
            }
        )

    return {
        "po": po_data,
        "chart": {
            "categories": [row.get("course_code") or row.get("course_title") for row in normalized_rows],
            "series": [
                {
                    "name": "PO Attainment %",
                    "data": [row.get("attainment_value") for row in normalized_rows],
                }
            ],
            "tooltips": [
                {
                    "course_code": row.get("course_code"),
                    "course_title": row.get("course_title"),
                }
                for row in normalized_rows
            ],
        },
        "rows": normalized_rows,
    }


def get_activity_summary_data(db: Session, crclm_id: int, activity_id: int) -> dict[str, Any]:
    attainment_table = _first_existing_table(db, ACTIVITY_ATTAINMENT_TABLE_CANDIDATES)
    criteria_table = _first_existing_table(db, ACTIVITY_CRITERIA_TABLE_CANDIDATES)
    if not attainment_table or not criteria_table:
        return {
            "chart": {"categories": [], "series": [{"name": "Attainment %", "data": []}], "tooltips": []},
            "rows": [],
        }

    attainment_columns = _table_columns(db, attainment_table)
    criteria_columns = _table_columns(db, criteria_table)

    activity_col = _first_column(attainment_columns, "po_extca_id", "activity_id", "actual_id")
    criteria_id_col = _first_column(attainment_columns, "rubrics_criteria_id", "criteria_id")
    criteria_pk_col = _first_column(criteria_columns, "rubrics_criteria_id", "criteria_id")
    criteria_name_col = _first_column(criteria_columns, "criteria", "criteria_name")
    po_col = _first_column(attainment_columns, "po_id")
    crclm_col = _first_column(attainment_columns, "crclm_id", "academic_batch_id")
    attainment_col = _first_column(
        attainment_columns,
        "attainment_percentage",
        "po_rubrics_attainment",
        "attainment",
        "attainment_percent",
    )
    level_col = _first_column(attainment_columns, "attainment_level", "assess_level_value")

    if not all([activity_col, criteria_id_col, criteria_pk_col, criteria_name_col, po_col, crclm_col]):
        return {
            "chart": {"categories": [], "series": [{"name": "Attainment %", "data": []}], "tooltips": []},
            "rows": [],
        }
    context = _curriculum_context(db, crclm_id)
    params = {"activity_id": activity_id}
    crclm_filter = _candidate_filter_sql(
        f"att.{crclm_col}",
        _context_values_for_column(context, crclm_col),
        "activity_summary_crclm",
        params,
    )

    rows = _rows(
        db,
        f"""
        SELECT
            crit.{criteria_name_col} AS criteria,
            COALESCE(po.po_reference, po.po_code) AS po_reference,
            po.po_statement,
            {'att.' + attainment_col if attainment_col else 'NULL'} AS attainment_percentage,
            {'att.' + level_col if level_col else 'NULL'} AS attainment_level
        FROM {attainment_table} att
        JOIN {criteria_table} crit ON crit.{criteria_pk_col} = att.{criteria_id_col}
        LEFT JOIN cudos_po po ON po.po_id = att.{po_col}
        WHERE {crclm_filter}
          AND att.{activity_col} = :activity_id
        ORDER BY CHAR_LENGTH(COALESCE(po.po_reference, '')), COALESCE(po.po_reference, ''), crit.{criteria_name_col}
        """,
        params,
    )

    grouped: dict[str, dict[str, Any]] = {}
    for row in rows:
        key = str(row.get("po_reference") or "")
        bucket = grouped.setdefault(
            key,
            {
                "po_reference": row.get("po_reference"),
                "po_statement": row.get("po_statement"),
                "percentages": [],
                "levels": [],
            },
        )
        pct = _as_float(row.get("attainment_percentage"))
        lvl = _as_float(row.get("attainment_level"))
        if pct is not None:
            bucket["percentages"].append(pct)
        if lvl is not None:
            bucket["levels"].append(lvl)

    sorted_groups = sorted(grouped.values(), key=lambda item: _sort_reference_key(item.get("po_reference")))
    chart = {
        "categories": [item.get("po_reference") for item in sorted_groups],
        "series": [
            {
                "name": "Attainment %",
                "data": [
                    round(sum(item["percentages"]) / len(item["percentages"]), 2) if item["percentages"] else None
                    for item in sorted_groups
                ],
            }
        ],
        "tooltips": [
            {
                "po_reference": item.get("po_reference"),
                "po_statement": item.get("po_statement"),
            }
            for item in sorted_groups
        ],
    }
    return {"chart": chart, "rows": rows}


def get_indirect_summary_data(db: Session, crclm_id: int, survey_id: int) -> dict[str, Any]:
    indirect_table = _first_existing_table(db, INDIRECT_ATTAINMENT_TABLE_CANDIDATES)
    if not indirect_table:
        return {
            "chart": {"categories": [], "series": [{"name": "Attainment %", "data": []}], "tooltips": []},
            "rows": [],
        }

    columns = _table_columns(db, indirect_table)
    crclm_col = _first_column(columns, "crclm_id", "academic_batch_id")
    survey_col = _first_column(columns, "survey_id", "su_survey_id")
    actual_col = _first_column(columns, "actual_id", "po_id")
    pct_col = _first_column(columns, "ia_percentage", "attainment_percentage", "indirect_attainment")
    level_col = _first_column(columns, "attainment_level", "assess_level_value")
    if not all([crclm_col, survey_col, actual_col, pct_col]):
        return {
            "chart": {"categories": [], "series": [{"name": "Attainment %", "data": []}], "tooltips": []},
            "rows": [],
        }
    context = _curriculum_context(db, crclm_id)
    params = {"survey_id": survey_id}
    crclm_filter = _candidate_filter_sql(
        f"ia.{crclm_col}",
        _context_values_for_column(context, crclm_col),
        "indirect_summary_crclm",
        params,
    )

    rows = _rows(
        db,
        f"""
        SELECT
            COALESCE(po.po_reference, po.po_code) AS po_reference,
            po.po_statement,
            ia.{pct_col} AS ia_percentage,
            {'ia.' + level_col if level_col else 'NULL'} AS attainment_level
        FROM {indirect_table} ia
        LEFT JOIN cudos_po po ON po.po_id = ia.{actual_col}
        WHERE {crclm_filter}
          AND ia.{survey_col} = :survey_id
        ORDER BY CHAR_LENGTH(COALESCE(po.po_reference, '')), COALESCE(po.po_reference, '')
        """,
        params,
    )

    return {
        "chart": {
            "categories": [row.get("po_reference") for row in rows],
            "series": [
                {
                    "name": "Attainment %",
                    "data": [_as_float(row.get("ia_percentage")) for row in rows],
                }
            ],
            "tooltips": [
                {
                    "po_reference": row.get("po_reference"),
                    "po_statement": row.get("po_statement"),
                }
                for row in rows
            ],
        },
        "rows": rows,
    }


def get_bootstrap_data(db: Session, current_user: dict[str, Any], crclm_id: Optional[int]) -> dict[str, Any]:
    org_table = _first_existing_table(db, ORG_TABLE_CANDIDATES)
    org_config_table = _first_existing_table(db, ORG_CONFIG_TABLE_CANDIDATES)
    curriculum_table = _first_existing_table(db, CURRICULUM_TABLE_CANDIDATES)

    po_direct_indirect_flag = 0
    if org_table:
        org_columns = _table_columns(db, org_table)
        flag_col = _first_column(org_columns, "po_dirt_indirt_flag")
        org_id_col = _first_column(org_columns, "org_id") or "org_id"
        if flag_col:
            row = db.execute(
                text(
                    f"""
                    SELECT {flag_col} AS po_direct_indirect_flag
                    FROM {org_table}
                    WHERE {org_id_col} = :org_id
                    LIMIT 1
                    """
                ),
                {"org_id": _org_id(current_user)},
            ).mappings().first()
            po_direct_indirect_flag = _as_int(
                row.get("po_direct_indirect_flag") if row else 0
            )

    initial_avg_po_attainment_flag = 0
    if crclm_id and curriculum_table:
        context = _curriculum_context(db, crclm_id)
        curriculum_columns = _table_columns(db, curriculum_table)
        batch_col = _first_column(curriculum_columns, "crclm_id", "academic_batch_id")
        avg_flag_col = _first_column(curriculum_columns, "avg_po_attnt_flag")
        if batch_col and avg_flag_col:
            params: dict[str, Any] = {}
            batch_filter = _candidate_filter_sql(
                batch_col,
                _context_values_for_column(context, batch_col),
                "bootstrap_batch",
                params,
            )
            row = db.execute(
                text(
                    f"""
                    SELECT {avg_flag_col} AS initial_avg_po_attainment_flag
                    FROM {curriculum_table}
                    WHERE {batch_filter}
                    LIMIT 1
                    """
                ),
                params,
            ).mappings().first()
            initial_avg_po_attainment_flag = _as_int(
                row.get("initial_avg_po_attainment_flag") if row else 0
            )

    supported_method_ids = [1, 2, 3, 4]
    if org_config_table:
        config_columns = _table_columns(db, org_config_table)
        config_col = _first_column(config_columns, "config_type", "config")
        value_col = _first_column(config_columns, "value")
        org_id_col = _first_column(config_columns, "org_id") or "org_id"
        if config_col and value_col:
            row = db.execute(
                text(
                    f"""
                    SELECT {value_col} AS config_value
                    FROM {org_config_table}
                    WHERE {config_col} = :config_key
                      AND ({org_id_col} = :org_id OR {org_id_col} IS NULL)
                    ORDER BY CASE WHEN {org_id_col} = :org_id THEN 0 ELSE 1 END, id
                    LIMIT 1
                    """
                ),
                {
                    "config_key": BOOTSTRAP_CONFIG_KEY,
                    "org_id": _org_id(current_user),
                },
            ).mappings().first()
            config_value = str(row.get("config_value") or "").strip() if row else ""
            if config_value and config_value.upper() != "ALL":
                parsed_ids = []
                for item in config_value.split(","):
                    item = item.strip()
                    if item.isdigit() and int(item) in DIRECT_ATTAINMENT_METHODS:
                        parsed_ids.append(int(item))
                if parsed_ids:
                    supported_method_ids = parsed_ids

    return {
        "poDirectIndirectFlag": po_direct_indirect_flag,
        "initialAvgPoAttainmentFlag": initial_avg_po_attainment_flag,
        "supportedDirectAttainmentMethods": [
            DIRECT_ATTAINMENT_METHODS[method_id]
            for method_id in supported_method_ids
            if method_id in DIRECT_ATTAINMENT_METHODS
        ],
    }


def get_surveys_data(db: Session, crclm_id: int) -> list[dict[str, Any]]:
    survey_table = _first_existing_table(db, SURVEY_TABLE_CANDIDATES)
    if not survey_table:
        return []

    columns = _table_columns(db, survey_table)
    id_col = _first_column(columns, "survey_id", "id", "su_survey_id")
    name_col = _first_column(columns, "name", "survey_name", "survey_title", "title")
    status_col = _first_column(columns, "status", "survey_status", "is_closed")
    for_col = _first_column(columns, "su_for", "survey_for")
    crclm_col = _first_column(columns, "crclm_id", "academic_batch_id")

    if not id_col or not name_col or not crclm_col:
        return []

    context = _curriculum_context(db, crclm_id)
    params: dict[str, Any] = {}
    filters = [
        _candidate_filter_sql(
            crclm_col,
            _context_values_for_column(context, crclm_col),
            "surveys_crclm",
            params,
        )
    ]
    if for_col:
        filters.append(f"{for_col} = 7")
    if status_col:
        filters.append(f"{status_col} = 2")

    return _rows(
        db,
        f"""
        SELECT
            {id_col} AS survey_id,
            {name_col} AS name
        FROM {survey_table}
        WHERE {' AND '.join(filters)}
        ORDER BY {name_col}, {id_col}
        """,
        params,
    )


def get_activities_data(db: Session, crclm_id: int, term_ids: list[int]) -> list[dict[str, Any]]:
    activity_table = _first_existing_table(db, ACTIVITY_TABLE_CANDIDATES)
    if not activity_table:
        return []

    columns = _table_columns(db, activity_table)
    id_col = _first_column(columns, "po_extca_id", "id")
    name_col = _first_column(columns, "activity_name", "name", "po_extca_name")
    crclm_col = _first_column(columns, "crclm_id", "academic_batch_id")
    term_col = _first_column(columns, "term_id", "semester_id")

    if not id_col or not name_col or not crclm_col or not term_col:
        return []

    term_placeholders = ", ".join(f":term_id_{index}" for index in range(len(term_ids)))
    context = _curriculum_context(db, crclm_id)
    params: dict[str, Any] = {}
    for index, term_id in enumerate(term_ids):
        params[f"term_id_{index}"] = term_id
    crclm_filter = _candidate_filter_sql(
        crclm_col,
        _context_values_for_column(context, crclm_col),
        "activities_crclm",
        params,
    )

    return _rows(
        db,
        f"""
        SELECT
            {id_col} AS po_extca_id,
            {name_col} AS activity_name,
            {crclm_col} AS crclm_id,
            {term_col} AS term_id
        FROM {activity_table}
        WHERE {crclm_filter}
          AND {term_col} IN ({term_placeholders})
        ORDER BY {term_col}, {name_col}, {id_col}
        """,
        params,
    )


def get_po_weightages_data(db: Session, crclm_id: int) -> list[dict[str, Any]]:
    po_table = _first_existing_table(db, PO_TABLE_CANDIDATES)
    if not po_table:
        return []

    columns = _table_columns(db, po_table)
    batch_col = _first_column(columns, "academic_batch_id", "crclm_id")
    if not batch_col:
        return []
    context = _curriculum_context(db, crclm_id)
    params: dict[str, Any] = {}
    batch_filter = _candidate_filter_sql(
        batch_col,
        _context_values_for_column(context, batch_col),
        "po_weightages_batch",
        params,
    )

    return _rows(
        db,
        f"""
        SELECT
            po_id,
            po_code,
            po_reference,
            po_statement,
            direct_attainment,
            indirect_attainment,
            extra_curricular,
            {batch_col} AS crclm_id
        FROM {po_table}
        WHERE {batch_filter}
        ORDER BY po_id
        """,
        params,
    )


def initialize_po_weightages(db: Session, payload: Any) -> tuple[list[dict[str, Any]], str]:
    if payload.crclm_id is None:
        raise ValueError("crclm_id is required.")
    direct_attainment = _require_numeric_percentage(payload.direct_attainment, "direct_attainment")
    indirect_attainment = _require_numeric_percentage(payload.indirect_attainment, "indirect_attainment")
    extra_activity = _require_numeric_percentage(payload.extra_activity, "extra_activity", default=0)
    _validate_percentage_total(
        [direct_attainment, indirect_attainment, extra_activity],
        "direct_attainment + indirect_attainment + extra_activity must equal 100.",
    )

    rows = get_po_weightages_data(db, payload.crclm_id)
    if not rows:
        raise ValueError("PO weightage rows not found for the selected curriculum.")

    first_row = rows[0]
    if first_row.get("direct_attainment") is not None or first_row.get("indirect_attainment") is not None:
        return rows, "PO weightages are already initialized."

    _update_all_po_weightages(
        db,
        payload.crclm_id,
        direct_attainment,
        indirect_attainment,
        extra_activity,
    )
    db.commit()
    return get_po_weightages_data(db, payload.crclm_id), "PO weightages initialized successfully."


def update_po_weightage(db: Session, po_id: int, payload: Any) -> dict[str, Any]:
    if payload.crclm_id is None:
        raise ValueError("crclm_id is required.")
    direct_attainment = _require_numeric_percentage(payload.direct_attainment, "direct_attainment")
    indirect_attainment = _require_numeric_percentage(payload.indirect_attainment, "indirect_attainment")
    extra_curricular = _require_numeric_percentage(payload.extra_curricular, "extra_curricular", default=0)
    _validate_percentage_total(
        [direct_attainment, indirect_attainment, extra_curricular],
        "direct_attainment + indirect_attainment + extra_curricular must equal 100.",
    )

    po_table, batch_col = _po_table_and_batch_col(db)
    if not po_table or not batch_col:
        raise ValueError("PO table is not available in the current database schema.")

    existing_row = _get_po_row(db, payload.crclm_id, po_id)
    if not existing_row:
        raise ValueError("PO row not found")

    db.execute(
        text(
            f"""
            UPDATE {po_table}
            SET
                direct_attainment = :direct_attainment,
                indirect_attainment = :indirect_attainment,
                extra_curricular = :extra_curricular
            WHERE {batch_col} = :crclm_id
              AND po_id = :po_id
            """
        ),
        {
            "crclm_id": payload.crclm_id,
            "po_id": po_id,
            "direct_attainment": direct_attainment,
            "indirect_attainment": indirect_attainment,
            "extra_curricular": extra_curricular,
        },
    )
    db.commit()
    updated_row = _get_po_row(db, payload.crclm_id, po_id)
    if not updated_row:
        raise ValueError("PO row not found")
    return updated_row


def _validate_individual_po_weightages(db: Session, crclm_id: int) -> list[dict[str, Any]]:
    rows = get_po_weightages_data(db, crclm_id)
    if not rows:
        raise ValueError("PO weightage rows not found for the selected curriculum.")
    for row in rows:
        direct_value = _require_numeric_percentage(row.get("direct_attainment"), "direct_attainment")
        indirect_value = _require_numeric_percentage(row.get("indirect_attainment"), "indirect_attainment")
        extra_value = _require_numeric_percentage(row.get("extra_curricular"), "extra_curricular", default=0)
        _validate_percentage_total(
            [direct_value, indirect_value, extra_value],
            "Each PO row must have direct_attainment + indirect_attainment + extra_curricular equal to 100.",
        )
    return rows


def _normalize_weighted_request(payload: Any) -> dict[str, Any]:
    if payload.crclm_id is None:
        raise ValueError("crclm_id is required.")
    weightage_mode = str(payload.weightage_mode or "overall").strip().lower() or "overall"
    if weightage_mode not in {"overall", "individual"}:
        raise ValueError("weightage_mode must be either overall or individual.")

    term_ids = _normalize_integer_list(payload.term_ids, "term_ids", required=True)
    survey_ids = _normalize_integer_list(payload.survey_ids, "survey_ids")
    survey_weightages = _normalize_percentage_list(payload.survey_weightages, "survey_weightages")
    survey_type_flags = _normalize_integer_list(payload.survey_type_flags, "survey_type_flags")
    activity_ids = _normalize_integer_list(payload.activity_ids, "activity_ids")
    activity_weightages = _normalize_percentage_list(payload.activity_weightages, "activity_weightages")
    activity_type_flags = _normalize_integer_list(payload.activity_type_flags, "activity_type_flags")

    direct_attainment = _require_numeric_percentage(payload.direct_attainment, "direct_attainment")
    indirect_attainment = _require_numeric_percentage(payload.indirect_attainment, "indirect_attainment")
    act_attainment = _require_numeric_percentage(payload.act_attainment, "act_attainment", default=0)
    avg_flag = _as_int(payload.avg_po_attnt_flag)
    if avg_flag not in (0, 1):
        avg_flag = 0

    has_activity_sources = bool(activity_ids)
    if has_activity_sources and act_attainment <= 0:
        raise ValueError("act_attainment is required when activities are selected.")
    if not has_activity_sources and act_attainment != 0:
        raise ValueError("act_attainment must be 0 when no activities are selected.")

    if weightage_mode == "overall":
        _validate_percentage_total(
            [direct_attainment, indirect_attainment, act_attainment],
            "direct_attainment + indirect_attainment + act_attainment must equal 100 in overall mode.",
        )

    _ensure_no_duplicates(survey_ids, "survey_ids")
    _ensure_no_duplicates(activity_ids, "activity_ids")

    if survey_ids:
        if survey_type_flags and len(survey_type_flags) != len(survey_ids):
            raise ValueError("survey_type_flags length must match survey_ids length.")
        if avg_flag == 0 and len(survey_weightages) != len(survey_ids):
            raise ValueError("survey_weightages length must match survey_ids length when avg_po_attnt_flag is 0.")
    elif survey_weightages and avg_flag == 0:
        raise ValueError("survey_weightages length must match survey_ids length when avg_po_attnt_flag is 0.")

    if activity_ids:
        if activity_type_flags and len(activity_type_flags) != len(activity_ids):
            raise ValueError("activity_type_flags length must match activity_ids length.")
        if avg_flag == 0 and len(activity_weightages) != len(activity_ids):
            raise ValueError("activity_weightages length must match activity_ids length when activities are selected and avg_po_attnt_flag is 0.")
    elif activity_weightages and avg_flag == 0:
        raise ValueError("activity_weightages length must match activity_ids length when activities are selected and avg_po_attnt_flag is 0.")

    if survey_ids and avg_flag == 0:
        _validate_percentage_total(survey_weightages, "Survey row weightages must total 100.")
    if activity_ids and avg_flag == 0:
        _validate_percentage_total(activity_weightages, "Activity row weightages must total 100.")

    return {
        "crclm_id": payload.crclm_id,
        "term_ids": term_ids,
        "core_crs_id": _as_int(payload.core_crs_id),
        "direct_attainment": direct_attainment,
        "indirect_attainment": indirect_attainment,
        "act_attainment": act_attainment,
        "survey_ids": survey_ids,
        "survey_weightages": survey_weightages,
        "survey_type_flags": survey_type_flags,
        "activity_ids": activity_ids,
        "activity_weightages": activity_weightages,
        "activity_type_flags": activity_type_flags,
        "avg_po_attnt_flag": avg_flag,
        "weightage_mode": weightage_mode,
    }


def _map_final_weighted_row(row: dict[str, Any], avg_flag: int) -> dict[str, Any]:
    mapped = {
        "po_reference": _first_present(row, "po_reference", "po_code", "PO Reference", "poReference", "PO"),
        "actual_direct_attainment_pct": _round_value(_first_present(row, "totalDirectAttaintment", "directAttaintment")),
        "actual_direct_attainment_level": _round_value(_first_present(row, "totalDirectAttaintmentLevel", "po_direct_attainment_level", "directAttaintmentLevel")),
        "actual_indirect_attainment_pct": _round_value(_first_present(row, "totalIndirectAttaintment", "indirectAttaintment")),
        "actual_indirect_attainment_level": _round_value(_first_present(row, "totalIndirectAttaintmentLevel", "po_indirect_attainment_level", "indirectAttaintmentLevel")),
        "direct_attainment_weightage_pct": _round_value(_first_present(row, "direct_attainment", "directPercentage", "directAttainmentWeightage")),
        "indirect_attainment_weightage_pct": _round_value(_first_present(row, "indirect_attainment", "indirectPercentage", "indirectAttainmentWeightage")),
        "after_weightage_average_direct_attainment_pct": _round_value(_first_present(row, "directAttaintment")),
        "after_weightage_average_direct_attainment_level": _round_value(_first_present(row, "directAttaintmentLevel", "directAttaintment_level")),
        "after_weightage_average_indirect_attainment_pct": _round_value(_first_present(row, "indirectAttaintment")),
        "after_weightage_average_indirect_attainment_level": _round_value(_first_present(row, "indirectAttaintmentLevel", "indirectAttaintment_level")),
        "overall_attainment_pct": _round_value(_first_present(row, "Attaintment", "overall_attainment")),
        "attainment_level": _round_value(_first_present(row, "AttaintmentLevel", "Attaintment_level", "attainment_level")),
        "avg_po_attnt_flag": avg_flag,
        "raw": row,
    }

    activity_actual = _first_present(row, "totalActivityAttaintment", "activityAttainment")
    activity_actual_level = _first_present(row, "totalActivityAttaintmentLevel", "activityAttainmentLevel")
    activity_after = _first_present(row, "activityAttainment")
    activity_after_level = _first_present(row, "activityAttainmentLevel")
    activity_weightage = _first_present(row, "extra_curricular", "activityAttainmentWeightage", "act_attainment")
    if any(value is not None for value in (activity_actual, activity_actual_level, activity_after, activity_after_level, activity_weightage)):
        mapped.update(
            {
                "actual_activity_attainment_pct": _round_value(activity_actual),
                "actual_activity_attainment_level": activity_actual_level,
                "activity_attainment_weightage_pct": _round_value(activity_weightage),
                "after_weightage_activity_attainment_pct": _round_value(activity_after),
                "after_weightage_activity_attainment_level": activity_after_level,
            }
        )
    return mapped


def _aggregate_selected_sources(
    db: Session,
    normalized: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    survey_weights = _normalize_weights_for_selected_sources(
        normalized["survey_ids"],
        normalized["survey_weightages"],
    )
    activity_weights = _normalize_weights_for_selected_sources(
        normalized["activity_ids"],
        normalized["activity_weightages"],
    )

    aggregated: dict[str, dict[str, Any]] = {}

    for index, survey_id in enumerate(normalized["survey_ids"]):
        report = get_indirect_summary_data(db, normalized["crclm_id"], survey_id)
        weight = survey_weights[index] if index < len(survey_weights) else 0
        for row in report.get("rows", []):
            po_reference = str(row.get("po_reference") or "")
            if not po_reference:
                continue
            bucket = aggregated.setdefault(
                po_reference,
                {
                    "po_statement": row.get("po_statement"),
                    "survey_percentages": [],
                    "survey_levels": [],
                    "activity_percentages": [],
                    "activity_levels": [],
                },
            )
            bucket["survey_percentages"].append((_as_float(row.get("ia_percentage")), weight))
            bucket["survey_levels"].append((_as_float(row.get("attainment_level")), weight))

    for index, activity_id in enumerate(normalized["activity_ids"]):
        report = get_activity_summary_data(db, normalized["crclm_id"], activity_id)
        weight = activity_weights[index] if index < len(activity_weights) else 0
        for row in report.get("rows", []):
            po_reference = str(row.get("po_reference") or "")
            if not po_reference:
                continue
            bucket = aggregated.setdefault(
                po_reference,
                {
                    "po_statement": row.get("po_statement"),
                    "survey_percentages": [],
                    "survey_levels": [],
                    "activity_percentages": [],
                    "activity_levels": [],
                },
            )
            bucket["activity_percentages"].append((_as_float(row.get("attainment_percentage")), weight))
            bucket["activity_levels"].append((_as_float(row.get("attainment_level")), weight))

    return aggregated


def _po_lookup_by_reference(db: Session, crclm_id: int) -> dict[str, dict[str, Any]]:
    context = _curriculum_context(db, crclm_id)
    params: dict[str, Any] = {}
    filters = [
        _candidate_filter_sql(
            "academic_batch_id",
            context.get("academic_batch_ids", []),
            "po_lookup_batch",
            params,
        )
    ]
    crclm_values = context.get("crclm_ids", [])
    if crclm_values:
        filters.append(
            _candidate_filter_sql(
                "crclm_id",
                crclm_values,
                "po_lookup_crclm",
                params,
            )
        )
    return {
        str(row.get("po_reference") or row.get("po_code") or f"PO{row.get('po_id')}"): row
        for row in _rows(
            db,
            f"""
            SELECT po_id, po_reference, po_code, po_statement
            FROM cudos_po
            WHERE {' OR '.join(filters)}
            ORDER BY po_id
            """,
            params,
        )
    }


def _build_final_weighted_response_from_sources(
    db: Session,
    normalized: dict[str, Any],
    procedure_rows: list[dict[str, Any]],
    procedure_name: str,
    note: Optional[str] = None,
) -> dict[str, Any]:
    direct_rows = _direct_summary_rows(
        db,
        normalized["crclm_id"],
        normalized["term_ids"],
        normalized["core_crs_id"],
    )
    direct_by_reference = {
        str(row.get("po_reference") or row.get("po_code") or f"PO{row.get('po_id')}"): row
        for row in direct_rows
    }
    source_by_reference = _aggregate_selected_sources(db, normalized)
    po_lookup = _po_lookup_by_reference(db, normalized["crclm_id"])

    ordered_references: list[str] = []
    for row in procedure_rows:
        po_reference = _first_present(row, "po_reference", "po_code")
        if po_reference:
            ordered_references.append(str(po_reference))
            continue
        po_id = _as_int(row.get("po_id"), 0)
        po_row = next((value for value in po_lookup.values() if _as_int(value.get("po_id"), 0) == po_id), None)
        if po_row:
            ordered_references.append(str(po_row.get("po_reference") or po_row.get("po_code") or f"PO{po_id}"))

    if not ordered_references:
        ordered_references = list(dict.fromkeys([*direct_by_reference.keys(), *source_by_reference.keys()]))
    else:
        ordered_references = list(dict.fromkeys(ordered_references))

    mapped_rows: list[dict[str, Any]] = []
    for po_reference in ordered_references:
        direct_row = direct_by_reference.get(po_reference)
        source_row = source_by_reference.get(po_reference, {})
        po_row = po_lookup.get(po_reference, {})
        po_statement = source_row.get("po_statement") or po_row.get("po_statement") or (direct_row or {}).get("po_statement")

        direct_value, direct_level = _pick_best_direct_attainment(direct_row or {})
        survey_percentages = source_row.get("survey_percentages", [])
        survey_levels = source_row.get("survey_levels", [])
        activity_percentages = source_row.get("activity_percentages", [])
        activity_levels = source_row.get("activity_levels", [])
        indirect_percentages = survey_percentages
        indirect_levels = survey_levels

        indirect_value = _weighted_average(indirect_percentages)
        indirect_level = _weighted_average(indirect_levels)
        activity_value = _weighted_average(activity_percentages)
        activity_level = _weighted_average(activity_levels)

        direct_weight = normalized["direct_attainment"]
        indirect_weight = normalized["indirect_attainment"]
        activity_weight = normalized["act_attainment"]

        after_direct = round((direct_value * direct_weight) / 100, 2) if direct_value is not None else None
        after_direct_level = round((direct_level * direct_weight) / 100, 2) if direct_level is not None else None
        after_indirect = round((indirect_value * indirect_weight) / 100, 2) if indirect_value is not None else None
        after_indirect_level = round((indirect_level * indirect_weight) / 100, 2) if indirect_level is not None else None
        after_activity = round((activity_value * activity_weight) / 100, 2) if activity_value is not None else None
        after_activity_level = round((activity_level * activity_weight) / 100, 2) if activity_level is not None else None

        overall_attainment = None
        overall_level = None
        if any(value is not None for value in (after_direct, after_indirect, after_activity)):
            overall_attainment = round((after_direct or 0) + (after_indirect or 0) + (after_activity or 0), 2)
        if any(value is not None for value in (after_direct_level, after_indirect_level, after_activity_level)):
            overall_level = round((after_direct_level or 0) + (after_indirect_level or 0) + (after_activity_level or 0), 2)

        mapped_rows.append(
            {
                "po_reference": po_reference,
                "po_statement": po_statement,
                "actual_direct_attainment_pct": _round_value(direct_value),
                "actual_direct_attainment_level": _round_value(direct_level),
                "actual_indirect_attainment_pct": _round_value(indirect_value),
                "actual_indirect_attainment_level": _round_value(indirect_level),
                "direct_attainment_weightage_pct": _round_value(direct_weight),
                "indirect_attainment_weightage_pct": _round_value(indirect_weight),
                "after_weightage_average_direct_attainment_pct": _round_value(after_direct),
                "after_weightage_average_direct_attainment_level": _round_value(after_direct_level),
                "after_weightage_average_indirect_attainment_pct": _round_value(after_indirect),
                "after_weightage_average_indirect_attainment_level": _round_value(after_indirect_level),
                "overall_attainment_pct": _round_value(overall_attainment),
                "attainment_level": _round_value(overall_level),
                "avg_po_attnt_flag": normalized["avg_po_attnt_flag"],
                "raw": next((row for row in procedure_rows if str(_first_present(row, "po_reference", "po_code") or "") == po_reference), None),
                "actual_activity_attainment_pct": _round_value(activity_value),
                "actual_activity_attainment_level": _round_value(activity_level),
                "activity_attainment_weightage_pct": _round_value(activity_weight),
                "after_weightage_activity_attainment_pct": _round_value(after_activity),
                "after_weightage_activity_attainment_level": _round_value(after_activity_level),
            }
        )

    return {
        "chart": {
            "categories": [row.get("po_reference") for row in mapped_rows],
            "series": [
                {
                    "name": "PO Attainment %",
                    "data": [row.get("overall_attainment_pct") for row in mapped_rows],
                }
            ],
            "tooltips": [
                {
                    "po_reference": row.get("po_reference"),
                    "po_statement": row.get("po_statement"),
                    "overall_attainment_pct": row.get("overall_attainment_pct"),
                    "attainment_level": row.get("attainment_level"),
                }
                for row in mapped_rows
            ],
        },
        "rows": mapped_rows,
        "note": note,
        "export_status": 1,
        "procedure_available": True,
        "procedure_used": procedure_name,
        "calculation_mode": "official_tier_ii_adapter_db_backed_breakout",
        "avg_po_attnt_flag": normalized["avg_po_attnt_flag"],
    }


def _pick_best_direct_attainment(row: dict[str, Any]) -> tuple[Optional[float], Optional[float]]:
    value = _first_present(
        row,
        "po_threshold_attainment",
        "avg_po_attainment",
        "hml_weighted_average_da_avg",
        "hml_weighted_multiply_maplevel_da_avg",
    )
    level = _first_present(
        row,
        "average_da_level",
        "average_po_direct_attainment_level",
        "hml_weighted_average_da_level",
        "hml_weighted_multiply_maplevel_da_level",
    )
    return _as_float(value), _as_float(level)


def _build_direct_only_fallback_report(normalized: dict[str, Any], direct_rows: list[dict[str, Any]]) -> dict[str, Any]:
    mapped_rows: list[dict[str, Any]] = []
    direct_weightage = normalized["direct_attainment"]
    indirect_weightage = normalized["indirect_attainment"]

    for row in direct_rows:
        selected_direct_value, selected_direct_level = _pick_best_direct_attainment(row)
        after_weightage_direct = (
            round((selected_direct_value * direct_weightage) / 100, 2)
            if selected_direct_value is not None
            else None
        )
        after_weightage_direct_level = (
            round((selected_direct_level * direct_weightage) / 100, 2)
            if selected_direct_level is not None
            else None
        )
        mapped_rows.append(
            {
                "po_reference": row.get("po_reference") or row.get("po_code") or f"PO{row.get('po_id')}",
                "actual_direct_attainment_pct": _round_value(selected_direct_value),
                "actual_direct_attainment_level": _round_value(selected_direct_level),
                "actual_indirect_attainment_pct": None,
                "actual_indirect_attainment_level": None,
                "direct_attainment_weightage_pct": _round_value(direct_weightage),
                "indirect_attainment_weightage_pct": _round_value(indirect_weightage),
                "after_weightage_average_direct_attainment_pct": _round_value(after_weightage_direct),
                "after_weightage_average_direct_attainment_level": _round_value(after_weightage_direct_level),
                "after_weightage_average_indirect_attainment_pct": None,
                "after_weightage_average_indirect_attainment_level": None,
                "overall_attainment_pct": _round_value(after_weightage_direct),
                "attainment_level": _round_value(after_weightage_direct_level),
                "avg_po_attnt_flag": normalized["avg_po_attnt_flag"],
                "raw": row,
            }
        )

    return {
        "chart": {
            "categories": [row.get("po_reference") for row in mapped_rows],
            "series": [
                {
                    "name": "PO Attainment %",
                    "data": [row.get("overall_attainment_pct") for row in mapped_rows],
                }
            ],
            "tooltips": [
                {
                    "po_reference": row.get("po_reference"),
                    "po_statement": row.get("raw", {}).get("po_statement"),
                    "overall_attainment_pct": row.get("overall_attainment_pct"),
                    "attainment_level": row.get("attainment_level"),
                }
                for row in mapped_rows
            ],
        },
        "rows": mapped_rows,
        "note": "Analysis is purely based on Direct Attainment because no survey is selected.",
        "export_status": 1,
        "procedure_available": False,
        "calculation_mode": "fallback_direct_only_no_db_side_effects",
        "avg_po_attnt_flag": normalized["avg_po_attnt_flag"],
    }


def _weighted_average(values: list[tuple[Optional[float], float]]) -> Optional[float]:
    numerator = 0.0
    denominator = 0.0
    for value, weight in values:
        if value is None:
            continue
        numerator += value * weight
        denominator += weight
    if denominator == 0:
        return None
    return round(numerator / denominator, 2)


def _normalize_weights_for_selected_sources(source_ids: list[int], raw_weights: list[float]) -> list[float]:
    if not source_ids:
        return []
    if len(raw_weights) == len(source_ids) and any(weight > 0 for weight in raw_weights):
        return raw_weights
    equal_weight = round(100 / len(source_ids), 6)
    return [equal_weight for _ in source_ids]


def _build_source_weightage_map(
    survey_ids: list[int],
    survey_weightages: list[float],
    activity_ids: list[int],
    activity_weightages: list[float],
) -> dict[str, float]:
    weights: dict[str, float] = {}
    for index, survey_id in enumerate(survey_ids):
        weights[f"survey:{survey_id}"] = survey_weightages[index] if index < len(survey_weightages) else 0
    for index, activity_id in enumerate(activity_ids):
        weights[f"activity:{activity_id}"] = activity_weightages[index] if index < len(activity_weightages) else 0
    return weights


def _build_direct_indirect_fallback_report(
    db: Session,
    normalized: dict[str, Any],
    direct_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    survey_weights = _normalize_weights_for_selected_sources(normalized["survey_ids"], normalized["survey_weightages"])
    weight_by_source = _build_source_weightage_map(
        normalized["survey_ids"],
        survey_weights,
        [],
        [],
    )

    indirect_by_po: dict[str, dict[str, Any]] = {}
    for survey_id in normalized["survey_ids"]:
        report = get_indirect_summary_data(db, normalized["crclm_id"], survey_id)
        weight = weight_by_source.get(f"survey:{survey_id}", 0)
        for row in report.get("rows", []):
            po_reference = str(row.get("po_reference") or "")
            if not po_reference:
                continue
            bucket = indirect_by_po.setdefault(
                po_reference,
                {
                    "po_statement": row.get("po_statement"),
                    "percentages": [],
                    "levels": [],
                },
            )
            bucket["percentages"].append((_as_float(row.get("ia_percentage")), weight))
            bucket["levels"].append((_as_float(row.get("attainment_level")), weight))

    mapped_rows: list[dict[str, Any]] = []
    direct_weightage = normalized["direct_attainment"]
    indirect_weightage = normalized["indirect_attainment"]

    for row in direct_rows:
        po_reference = row.get("po_reference") or row.get("po_code") or f"PO{row.get('po_id')}"
        selected_direct_value, selected_direct_level = _pick_best_direct_attainment(row)
        indirect_bucket = indirect_by_po.get(str(po_reference), {})
        selected_indirect_value = _weighted_average(indirect_bucket.get("percentages", []))
        selected_indirect_level = _weighted_average(indirect_bucket.get("levels", []))

        after_weightage_direct = (
            round((selected_direct_value * direct_weightage) / 100, 2)
            if selected_direct_value is not None
            else None
        )
        after_weightage_direct_level = (
            round((selected_direct_level * direct_weightage) / 100, 2)
            if selected_direct_level is not None
            else None
        )
        after_weightage_indirect = (
            round((selected_indirect_value * indirect_weightage) / 100, 2)
            if selected_indirect_value is not None
            else None
        )
        after_weightage_indirect_level = (
            round((selected_indirect_level * indirect_weightage) / 100, 2)
            if selected_indirect_level is not None
            else None
        )
        overall_attainment = None
        if after_weightage_direct is not None or after_weightage_indirect is not None:
            overall_attainment = round((after_weightage_direct or 0) + (after_weightage_indirect or 0), 2)
        overall_level = None
        if after_weightage_direct_level is not None or after_weightage_indirect_level is not None:
            overall_level = round((after_weightage_direct_level or 0) + (after_weightage_indirect_level or 0), 2)

        mapped_rows.append(
            {
                "po_reference": po_reference,
                "actual_direct_attainment_pct": _round_value(selected_direct_value),
                "actual_direct_attainment_level": _round_value(selected_direct_level),
                "actual_indirect_attainment_pct": _round_value(selected_indirect_value),
                "actual_indirect_attainment_level": _round_value(selected_indirect_level),
                "direct_attainment_weightage_pct": _round_value(direct_weightage),
                "indirect_attainment_weightage_pct": _round_value(indirect_weightage),
                "after_weightage_average_direct_attainment_pct": _round_value(after_weightage_direct),
                "after_weightage_average_direct_attainment_level": _round_value(after_weightage_direct_level),
                "after_weightage_average_indirect_attainment_pct": _round_value(after_weightage_indirect),
                "after_weightage_average_indirect_attainment_level": _round_value(after_weightage_indirect_level),
                "overall_attainment_pct": _round_value(overall_attainment),
                "attainment_level": _round_value(overall_level),
                "avg_po_attnt_flag": normalized["avg_po_attnt_flag"],
                "raw": row,
            }
        )

    return {
        "chart": {
            "categories": [row.get("po_reference") for row in mapped_rows],
            "series": [
                {
                    "name": "PO Attainment %",
                    "data": [row.get("overall_attainment_pct") for row in mapped_rows],
                }
            ],
            "tooltips": [
                {
                    "po_reference": row.get("po_reference"),
                    "po_statement": row.get("raw", {}).get("po_statement"),
                    "overall_attainment_pct": row.get("overall_attainment_pct"),
                    "attainment_level": row.get("attainment_level"),
                }
                for row in mapped_rows
            ],
        },
        "rows": mapped_rows,
        "note": "Analysis is based on direct summary data and indirect summary data because the final weighted database procedure is unavailable locally.",
        "export_status": 1,
        "procedure_available": False,
        "calculation_mode": "fallback_direct_indirect_local_demo_no_db_side_effects",
        "avg_po_attnt_flag": normalized["avg_po_attnt_flag"],
    }


def generate_final_weighted_po_attainment_report(
    db: Session,
    current_user: dict[str, Any],
    payload: Any,
) -> dict[str, Any]:
    normalized = _normalize_weighted_request(payload)
    procedure_name = _first_existing_procedure(db, FINAL_WEIGHTED_PROCEDURE_CANDIDATES)
    note = None

    if normalized["weightage_mode"] == "individual":
        if _get_po_direct_indirect_flag(db, current_user) == 0:
            raise ValueError("Individual weightage mode is not allowed for this organisation.")
        po_rows = _validate_individual_po_weightages(db, normalized["crclm_id"])
        if any((_as_float(row.get("extra_curricular")) or 0) > 0 for row in po_rows):
            normalized["activity_enabled_by_individual_mode"] = True

    if not normalized["survey_ids"] and not normalized["activity_ids"]:
        note = "Analysis is purely based on Direct Attainment because no survey is selected."

    if not procedure_name:
        raise ValueError("Approved Direct and Indirect PO Attainment procedure is not available.")

    survey_ids_csv = _csv_or_zero(normalized["survey_ids"])
    survey_weightages_csv = _csv_or_zero(_stringify_number_list(normalized["survey_weightages"])) if normalized["survey_ids"] else "0"
    survey_type_flags_csv = _csv_or_zero(normalized["survey_type_flags"]) if normalized["survey_ids"] else "0"
    activity_ids_csv = _csv_or_zero(normalized["activity_ids"])
    activity_weightages_csv = _csv_or_zero(_stringify_number_list(normalized["activity_weightages"])) if normalized["activity_ids"] else "0"
    activity_type_flags_csv = _csv_or_zero(normalized["activity_type_flags"]) if normalized["activity_ids"] else "0"

    procedure_rows = _procedure_rows(
        db,
        procedure_name,
        [
            normalized["crclm_id"],
            ",".join(str(term_id) for term_id in normalized["term_ids"]),
            normalized["core_crs_id"],
            None,
            None,
            None,
            "BOTH",
            normalized["direct_attainment"],
            normalized["indirect_attainment"],
            normalized["act_attainment"],
            survey_ids_csv,
            survey_weightages_csv,
            activity_ids_csv,
            activity_weightages_csv,
            survey_type_flags_csv,
            activity_type_flags_csv,
            normalized["avg_po_attnt_flag"],
        ],
    )

    if not procedure_rows:
        fallback_note = note or None
        return _build_final_weighted_response_from_sources(
            db,
            normalized,
            procedure_rows,
            procedure_name,
            fallback_note,
        )

    mapped_rows = [_map_final_weighted_row(row, normalized["avg_po_attnt_flag"]) for row in procedure_rows]
    for mapped_row in mapped_rows:
        mapped_row["direct_attainment_weightage_pct"] = _round_value(normalized["direct_attainment"])
        mapped_row["indirect_attainment_weightage_pct"] = _round_value(normalized["indirect_attainment"])
        mapped_row["activity_attainment_weightage_pct"] = _round_value(normalized["act_attainment"])

    return {
        "chart": {
            "categories": [row.get("po_reference") for row in mapped_rows],
            "series": [
                {
                    "name": "PO Attainment %",
                    "data": [row.get("overall_attainment_pct") for row in mapped_rows],
                }
            ],
            "tooltips": [
                {
                    "po_reference": row.get("po_reference"),
                    "overall_attainment_pct": row.get("overall_attainment_pct"),
                    "attainment_level": row.get("attainment_level"),
                }
                for row in mapped_rows
            ],
        },
        "rows": mapped_rows,
        "note": note,
        "export_status": 1,
        "procedure_available": True,
        "procedure_used": procedure_name,
        "avg_po_attnt_flag": normalized["avg_po_attnt_flag"],
    }
