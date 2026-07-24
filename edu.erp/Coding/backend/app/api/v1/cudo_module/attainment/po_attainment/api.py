from __future__ import annotations

import base64
from datetime import datetime
from io import BytesIO
from typing import Any, Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnException, returnSuccess

from .schemas import (
    DIRECT_ATTAINMENT_METHODS,
    ExportPoAttainmentRequest,
    FinalWeightedPoAttainmentRequest,
    InitializePoWeightagesRequest,
    UpdatePoWeightageRequest,
)
from .service import (
    enforce_allowed_roles,
    generate_final_weighted_po_attainment_report,
    get_activities_data,
    get_activity_summary_data,
    get_bootstrap_data,
    get_direct_drilldown_data,
    get_direct_summary_data,
    get_indirect_summary_data,
    get_po_weightages_data,
    initialize_po_weightages,
    get_surveys_data,
    update_po_weightage,
    parse_term_ids,
)

router = APIRouter()

FORMULA_NOTES = [
    (
        "Actual secured marks based attainment",
        "X / Y, where X is sum of CLO attainment percentage mapped to that PO and Y is count of mapped CLOs.",
    ),
    (
        "Threshold method attainment",
        "X / Y, where X is sum of CLO threshold-based attainment percentage mapped to that PO and Y is count of mapped CLOs.",
    ),
    (
        "Weighted average method attainment",
        "X / Y, where X is sum of CLO attainment percentage multiplied by map-level weighted attainment percentage and Y is count of mapped CLOs.",
    ),
    (
        "Relative weighted average method attainment",
        "X / Y, where X is sum of CLO attainment percentage multiplied by map-level weighted attainment percentage multiplied by mapped value, and Y is sum of mapped values for the PO.",
    ),
]

DIRECT_EXPORT_METHOD_LABELS = {
    1: "Actual secured marks based attainment %",
    2: "Threshold method attainment %",
    3: "Weighted average method attainment %",
    4: "Relative weighted average method attainment %",
}

ORGANISATION_NAME = "IonIdea Institute of Technology and Management, Bangalore"
ORGANISATION_SUBTITLE = "IonIdea Institute of Technology and Management, Bangalore"
FOOTER_POWERED_BY = "Powered by"
FOOTER_URL = "www.ioncudos.com"


def _clean_export_type(value: str) -> str:
    export_type = str(value or "").strip().lower().lstrip(".")
    if export_type == "word":
        return "docx"
    if export_type == "doc":
        return "docx"
    return export_type


def _rows_from_report(report: Any) -> list[dict[str, Any]]:
    if isinstance(report, dict):
        rows = report.get("rows")
        if isinstance(rows, list):
            return [dict(row) if isinstance(row, dict) else {"value": row} for row in rows]
        data = report.get("data")
        if isinstance(data, dict):
            return _rows_from_report(data)
    if isinstance(report, list):
        return [dict(row) if isinstance(row, dict) else {"value": row} for row in report]
    return []


def _first_list_value(*values: Any) -> Optional[int]:
    for value in values:
        if isinstance(value, int):
            return value
        if isinstance(value, str) and value.strip().isdigit():
            return int(value.strip())
        if isinstance(value, (list, tuple)) and value:
            first = value[0]
            if isinstance(first, int):
                return first
            if isinstance(first, str) and first.strip().isdigit():
                return int(first.strip())
    return None


def _value(row: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in row and row.get(key) is not None:
            return row.get(key)
    return ""


def _format_decimal(value: Any) -> str:
    if value in (None, ""):
        return ""
    try:
        return f"{float(value):.2f}"
    except (TypeError, ValueError):
        return _to_plain_text(value)


def _active_tab_label(active_tab: str) -> str:
    return {
        "direct": "Direct Attainment",
        "activity": "Extracurricular / Co-curricular Activity",
        "indirect": "Indirect Attainment",
        "direct_indirect": "Direct and Indirect Attainment",
    }.get(active_tab, active_tab.replace("_", " ").title())


def _export_format_label(export_type: str) -> str:
    return "PDF" if _clean_export_type(export_type) == "pdf" else "DOC"


def _row_method_value(row: dict[str, Any], method: dict[str, Any], value_type: str) -> Any:
    data_key = method.get("dataKey", "")
    level_key = method.get("levelKey", "")
    method_cells = row.get("methodCells") if isinstance(row.get("methodCells"), dict) else {}
    method_cell = method_cells.get(data_key) if isinstance(method_cells, dict) else None

    if value_type == "percentage":
        if isinstance(method_cell, dict):
            percentage = method_cell.get("percentage")
            if isinstance(percentage, dict):
                return percentage.get("value")
        return _value(row, data_key)

    if isinstance(method_cell, dict):
        level = method_cell.get("level")
        if isinstance(level, dict):
            return level.get("value")
    return _value(row, level_key)


def _direct_export_method_label(method: dict[str, Any]) -> str:
    method_id = method.get("method")
    try:
        method_id = int(method_id)
    except (TypeError, ValueError):
        method_id = None
    return DIRECT_EXPORT_METHOD_LABELS.get(method_id) or f"{method.get('label', '')} %"


def _as_text(value: Any) -> str:
    if isinstance(value, float):
        return f"{value:.2f}".rstrip("0").rstrip(".")
    return _to_plain_text(value)


def _to_plain_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float)):
        return f"{value:.2f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)
    plain_text_getter = getattr(value, "getPlainText", None)
    if callable(plain_text_getter):
        try:
            return plain_text_getter() or ""
        except Exception:
            return ""
    return str(value)


def _is_positive_number(value: Any) -> bool:
    try:
        return float(value or 0) > 0
    except (TypeError, ValueError):
        return False


def _looks_like_placeholder_x_image(decoded: bytes) -> bool:
    try:
        from PIL import Image as PilImage

        image = PilImage.open(BytesIO(decoded)).convert("RGBA")
        image.thumbnail((180, 180))
        width, height = image.size
        if width <= 0 or height <= 0:
            return True

        pixels = list(image.getdata())
        opaque_pixels = [(r, g, b) for r, g, b, a in pixels if a > 32]
        if not opaque_pixels:
            return True

        opaque_count = len(opaque_pixels)
        dark_positions: list[tuple[int, int]] = []
        colored_count = 0
        for y in range(height):
            for x in range(width):
                r, g, b, a = image.getpixel((x, y))
                if a <= 32:
                    continue
                if max(r, g, b) - min(r, g, b) > 35 and max(r, g, b) > 80:
                    colored_count += 1
                if r < 45 and g < 45 and b < 45:
                    dark_positions.append((x, y))

        colored_ratio = colored_count / opaque_count
        dark_ratio = len(dark_positions) / opaque_count
        if colored_ratio >= 0.01 or dark_ratio < 0.02:
            return False

        diagonal_one = 0
        diagonal_two = 0
        for x, y in dark_positions:
            norm_x = x / max(1, width - 1)
            norm_y = y / max(1, height - 1)
            if abs(norm_x - norm_y) < 0.11:
                diagonal_one += 1
            if abs((norm_x + norm_y) - 1) < 0.11:
                diagonal_two += 1

        dark_count = len(dark_positions)
        return diagonal_one / dark_count > 0.2 and diagonal_two / dark_count > 0.2
    except Exception:
        return False


def _decode_chart_image(image_data: Optional[str]) -> Optional[BytesIO]:
    if not image_data:
        return None
    try:
        if isinstance(image_data, str) and image_data.strip().lower().startswith("data:"):
            header, raw = image_data.split(",", 1)
            if "base64" not in header.lower():
                return None
        else:
            raw = str(image_data or "")
        raw = "".join(raw.strip().split())
        decoded = base64.b64decode(raw, validate=True)
        if not decoded:
            return None
        image_signature = decoded[:12]
        supported_signatures = (
            image_signature.startswith(b"\x89PNG\r\n\x1a\n"),
            image_signature.startswith(b"\xff\xd8\xff"),
            image_signature.startswith(b"GIF87a"),
            image_signature.startswith(b"GIF89a"),
            image_signature.startswith(b"BM"),
            image_signature[:4] == b"RIFF" and image_signature[8:12] == b"WEBP",
        )
        if not any(supported_signatures):
            return None
        try:
            from PIL import Image as PilImage

            PilImage.open(BytesIO(decoded)).verify()
        except Exception:
            return None
        if _looks_like_placeholder_x_image(decoded):
            return None
        stream = BytesIO(decoded)
        stream.seek(0)
        return stream
    except Exception:
        return None


def _trim_chart_whitespace(chart_stream: Optional[BytesIO], padding: int = 12) -> Optional[BytesIO]:
    if chart_stream is None:
        return None
    try:
        from PIL import Image as PilImage

        chart_stream.seek(0)
        image = PilImage.open(chart_stream).convert("RGBA")
        width, height = image.size
        bbox: Optional[tuple[int, int, int, int]] = None

        for y in range(height):
            for x in range(width):
                r, g, b, a = image.getpixel((x, y))
                if a <= 20:
                    continue
                if r < 245 or g < 245 or b < 245:
                    if bbox is None:
                        bbox = (x, y, x + 1, y + 1)
                    else:
                        left, top, right, bottom = bbox
                        bbox = (
                            min(left, x),
                            min(top, y),
                            max(right, x + 1),
                            max(bottom, y + 1),
                        )

        if bbox is None:
            chart_stream.seek(0)
            return chart_stream

        left, top, right, bottom = bbox
        cropped = image.crop((
            max(0, left - padding),
            max(0, top - padding),
            min(width, right + padding),
            min(height, bottom + padding),
        ))
        output = BytesIO()
        cropped.save(output, format="PNG")
        output.seek(0)
        return output
    except Exception:
        chart_stream.seek(0)
        return chart_stream


def _context_rows(payload: ExportPoAttainmentRequest) -> list[tuple[str, str]]:
    active_tab = str(payload.active_tab or "").strip().lower()
    metadata = payload.export_metadata or {}
    rows: list[tuple[str, str]] = [
        ("Curriculum", _to_plain_text(metadata.get("curriculumLabel")) or "-"),
        ("Active Tab", _active_tab_label(active_tab)),
    ]
    term_labels = metadata.get("termLabels") or []
    if isinstance(term_labels, list) and term_labels:
        rows.append(("Term", ", ".join(_to_plain_text(term) for term in term_labels if _to_plain_text(term))))
    if payload.core_crs_id is not None:
        rows.append(("Core Courses", _to_plain_text(metadata.get("coreCoursesLabel")) or ("Yes" if payload.core_crs_id else "No")))
    activity_label = _to_plain_text(metadata.get("activityLabel"))
    if activity_label:
        rows.append(("Activity", activity_label))
    survey_label = _to_plain_text(metadata.get("surveyLabel"))
    if survey_label:
        rows.append(("Survey", survey_label))
    rows.append(("Generated At", datetime.now().strftime("%d-%m-%Y %I:%M %p")))
    rows.append(("Export Format", _export_format_label(payload.export_type)))
    return rows


def _paired_context_rows(context_rows: list[tuple[str, str]]) -> list[list[str]]:
    paired_rows: list[list[str]] = []
    for index in range(0, len(context_rows), 2):
        left_label, left_value = context_rows[index]
        right_label, right_value = context_rows[index + 1] if index + 1 < len(context_rows) else ("", "")
        paired_rows.append([
            left_label,
            left_value or "-",
            right_label,
            right_value or ("-" if right_label else ""),
        ])
    return paired_rows


def _direct_table(report: dict[str, Any]) -> tuple[list[str], list[list[Any]]]:
    methods = report.get("methods") or list(DIRECT_ATTAINMENT_METHODS.values())
    headers = ["Sl. No.", "PO Reference"]
    for method in methods:
        headers.extend([_direct_export_method_label(method), "Attainment Level"])
    rows = []
    for index, row in enumerate(_rows_from_report(report), start=1):
        item = [
            index,
            _value(row, "po_reference", "poReference", "po_code", "poId"),
        ]
        for method in methods:
            item.extend([
                _format_decimal(_row_method_value(row, method, "percentage")),
                _format_decimal(_row_method_value(row, method, "level")),
            ])
        rows.append(item)
    return headers, rows


def _activity_table(report: dict[str, Any]) -> tuple[list[str], list[list[Any]]]:
    return (
        ["Criteria", "Program Outcome Statement", "Attainment %", "Attainment Level"],
        [
            [
                _value(row, "criteria"),
                " - ".join(filter(None, [
                    _to_plain_text(_value(row, "po_code", "poCode")).strip(),
                    _to_plain_text(_value(row, "po_statement", "poStatement")).strip(),
                ])),
                _format_decimal(_value(row, "attainment_percentage", "attainment", "attainmentPercentage")),
                _format_decimal(_value(row, "attainment_level", "attainmentLevel")),
            ]
            for row in _rows_from_report(report)
        ],
    )


def _indirect_table(report: dict[str, Any]) -> tuple[list[str], list[list[Any]]]:
    return (
        ["PO Reference", "Program Outcome Statement", "Attainment %", "Attainment Level"],
        [
            [
                _value(row, "po_reference", "poReference"),
                _value(row, "po_statement", "poStatement"),
                _format_decimal(_value(row, "ia_percentage", "attainment_percentage", "attainmentPercentage")),
                _format_decimal(_value(row, "attainment_level", "attainmentLevel")),
            ]
            for row in _rows_from_report(report)
        ],
    )


def _final_table(report: dict[str, Any], include_activity_columns: bool = False) -> tuple[list[str], list[list[Any]]]:
    rows = _rows_from_report(report)
    has_activity = include_activity_columns and any(
        any(key in row for key in (
            "actual_activity_attainment_pct",
            "actual_activity_attainment_level",
            "activity_attainment_weightage_pct",
            "after_weightage_activity_attainment_pct",
            "after_weightage_activity_attainment_level",
            "actualActivityAttainmentPercentage",
            "actualActivityAttainmentLevel",
            "activityAttainmentWeightagePercentage",
            "afterWeightageActivityAttainmentPercentage",
            "afterWeightageActivityAttainmentLevel",
        ))
        for row in rows
    )
    headers = [
        "PO Reference",
        "Actual Direct Attainment %",
        "Actual Direct Attainment Level",
        "Actual Indirect Attainment %",
        "Actual Indirect Attainment Level",
        "Direct Attainment Weightage %",
        "Indirect Attainment Weightage %",
        "After Weightage/Average Direct Attainment %",
        "After Weightage/Average Direct Attainment Level",
        "After Weightage/Average Indirect Attainment %",
        "After Weightage/Average Indirect Attainment Level",
    ]
    if has_activity:
        headers.extend([
            "Actual Activity Attainment %",
            "Actual Activity Attainment Level",
            "Activity Attainment Weightage %",
            "After Weightage/Average Activity Attainment %",
            "After Weightage/Average Activity Attainment Level",
        ])
    headers.extend(["Overall Attainment %", "Attainment Level"])
    table_rows = []
    for row in rows:
        item = [
            _value(row, "po_reference", "poReference"),
            _format_decimal(_value(row, "actual_direct_attainment_pct", "actualDirectAttainmentPercentage")),
            _format_decimal(_value(row, "actual_direct_attainment_level", "actualDirectAttainmentLevel")),
            _format_decimal(_value(row, "actual_indirect_attainment_pct", "actualIndirectAttainmentPercentage")),
            _format_decimal(_value(row, "actual_indirect_attainment_level", "actualIndirectAttainmentLevel")),
            _format_decimal(_value(row, "direct_attainment_weightage_pct", "directAttainmentWeightagePercentage")),
            _format_decimal(_value(row, "indirect_attainment_weightage_pct", "indirectAttainmentWeightagePercentage")),
            _format_decimal(_value(row, "after_weightage_average_direct_attainment_pct", "afterWeightageDirectAttainmentPercentage")),
            _format_decimal(_value(row, "after_weightage_average_direct_attainment_level", "afterWeightageDirectAttainmentLevel")),
            _format_decimal(_value(row, "after_weightage_average_indirect_attainment_pct", "afterWeightageIndirectAttainmentPercentage")),
            _format_decimal(_value(row, "after_weightage_average_indirect_attainment_level", "afterWeightageIndirectAttainmentLevel")),
        ]
        if has_activity:
            item.extend([
                _format_decimal(_value(row, "actual_activity_attainment_pct", "actualActivityAttainmentPercentage")),
                _format_decimal(_value(row, "actual_activity_attainment_level", "actualActivityAttainmentLevel")),
                _format_decimal(_value(row, "activity_attainment_weightage_pct", "activityAttainmentWeightagePercentage")),
                _format_decimal(_value(row, "after_weightage_activity_attainment_pct", "afterWeightageActivityAttainmentPercentage")),
                _format_decimal(_value(row, "after_weightage_activity_attainment_level", "afterWeightageActivityAttainmentLevel")),
            ])
        item.extend([
            _format_decimal(_value(row, "overall_attainment_pct", "overallAttainmentPercentage")),
            _format_decimal(_value(row, "attainment_level", "attainmentLevel")),
        ])
        table_rows.append(item)
    return headers, table_rows


def _detail_tables(payload: ExportPoAttainmentRequest, active_tab: str) -> list[tuple[str, list[str], list[list[Any]]]]:
    if active_tab != "direct_indirect":
        return []
    metadata = payload.export_metadata or {}
    selection_rows = metadata.get("directIndirectSelections") or []
    combined_rows = []
    for index, row in enumerate(selection_rows, start=1):
        combined_rows.append([
            index,
            row.get("sourceLabel") or row.get("sourceId") or "",
            row.get("weightage", ""),
        ])
    if not combined_rows:
        return []
    return [(
        "Survey / Extracurricular Activity Details",
        ["Sl No.", "Survey / Extracurricular Activity Name", "Weightage %"],
        combined_rows,
    )]


def _export_sections(payload: ExportPoAttainmentRequest, report: dict[str, Any]) -> dict[str, Any]:
    active_tab = payload.active_tab.strip().lower()
    detail_tables: list[tuple[str, list[str], list[list[Any]]]] = []
    chart = _decode_chart_image(payload.latest_chart_image)
    if active_tab == "direct_indirect":
        chart = _trim_chart_whitespace(chart, padding=10)
    if active_tab == "direct":
        title = "Program Outcome (PO) Attainment"
        headers, rows = _direct_table(report)
        notes = FORMULA_NOTES
    elif active_tab == "activity":
        title = "Extracurricular / Co-curricular Activity Attainment"
        headers, rows = _activity_table(report)
        notes = []
    elif active_tab == "indirect":
        title = "Program Outcome (POs) Indirect Attainment Analysis"
        headers, rows = _indirect_table(report)
        notes = []
    else:
        title = "Program Outcome (PO) Direct and Indirect Attainment Analysis"
        headers, rows = _final_table(report, include_activity_columns=_is_positive_number(payload.act_attainment))
        notes = []
    return {
        "title": title,
        "context": _context_rows(payload),
        "summary": [
            f"Direct Attainment %: {round(float(payload.direct_attainment), 2):.2f}" if payload.direct_attainment is not None else "",
            f"Indirect Attainment %: {round(float(payload.indirect_attainment), 2):.2f}" if payload.indirect_attainment is not None else "",
            (payload.export_metadata or {}).get("directOnlyNote", ""),
        ] if active_tab == "direct_indirect" else [],
        "detail_tables": [] if active_tab == "direct" else detail_tables or _detail_tables(payload, active_tab),
        "headers": headers,
        "rows": rows,
        "notes": notes,
        "chart": chart,
        "doc_title": (
            "Program Outcome (PO) Direct Attainment"
            if active_tab == "direct"
            else "Extracurricular / Co-curricular Activity Attainment"
            if active_tab == "activity"
            else "Indirect Attainment"
            if active_tab == "indirect"
            else "Direct and Indirect Attainment"
            if active_tab == "direct_indirect"
            else title
        ),
        "chart_title": (
            "Preview Graph"
            if active_tab == "direct"
            else "Extracurricular / Co-curricular Activity Attainment"
            if active_tab == "activity"
            else "Indirect Attainment"
            if active_tab == "indirect"
            else "Direct and Indirect Attainment"
            if active_tab == "direct_indirect"
            else "Preview Graph"
        ),
        "render_main_table": True,
        "main_table_title": (
            "Program Outcome (PO) Direct Attainment Summary"
            if active_tab == "direct"
            else "Extracurricular / Co-curricular Activity Attainment Summary"
            if active_tab == "activity"
            else "Indirect Attainment Summary"
            if active_tab == "indirect"
            else "Direct and Indirect Attainment"
            if active_tab == "direct_indirect"
            else "Report Data"
        ),
        "main_table_page_break": active_tab == "direct_indirect",
        "active_tab": active_tab,
    }


def _build_pdf(sections: dict[str, Any]) -> BytesIO:
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.pdfgen import canvas
        from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    except Exception as exc:
        raise RuntimeError(f"PDF export dependencies are unavailable: {exc}")

    class NumberedCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._saved_page_states = []

        def showPage(self):
            self._saved_page_states.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            self._saved_page_states.append(dict(self.__dict__))
            while self._saved_page_states and not self._saved_page_states[-1].get("_code"):
                self._saved_page_states.pop()
            total_pages = len(self._saved_page_states)
            for page_number, state in enumerate(self._saved_page_states, start=1):
                self.__dict__.update(state)
                _draw_pdf_page_chrome(self, page_number, total_pages)
                super().showPage()
            super().save()

    def _draw_pdf_page_chrome(pdf_canvas: Any, page_number: int, page_count: int):
        page_width, page_height = A4
        header_left = 42
        header_right = 42
        footer_left = 24
        footer_right = 24
        logo_width = 70
        logo_height = 70
        logo_x = header_left
        logo_y = page_height - 98
        header_text_shift = 18
        header_rule_y = logo_y - 4

        pdf_canvas.saveState()
        pdf_canvas.setStrokeColor(colors.HexColor("#4A4A4A"))
        pdf_canvas.setLineWidth(1)
        pdf_canvas.roundRect(logo_x, logo_y, logo_width, logo_height, 4, stroke=1, fill=0)
        pdf_canvas.setLineWidth(0.8)
        pdf_canvas.setDash(4, 4)
        pdf_canvas.roundRect(logo_x + 4, logo_y + 4, logo_width - 8, logo_height - 8, 3, stroke=1, fill=0)
        pdf_canvas.setDash()
        pdf_canvas.setFillColor(colors.black)
        pdf_canvas.setFont("Helvetica-Bold", 10.5)
        pdf_canvas.drawCentredString(logo_x + (logo_width / 2), logo_y + 50, "YOUR")
        pdf_canvas.setFillColor(colors.HexColor("#63C265"))
        pdf_canvas.setFont("Helvetica-Bold", 16)
        pdf_canvas.drawCentredString(logo_x + (logo_width / 2), logo_y + 34, "LOGO")
        pdf_canvas.setFillColor(colors.black)
        pdf_canvas.setFont("Helvetica-Bold", 10.5)
        pdf_canvas.drawCentredString(logo_x + (logo_width / 2), logo_y + 18, "HERE")
        pdf_canvas.setFont("Helvetica-Bold", 12.3)
        pdf_canvas.drawCentredString((page_width / 2) + header_text_shift, page_height - 44, ORGANISATION_NAME)
        pdf_canvas.setFont("Helvetica", 11)
        pdf_canvas.drawCentredString((page_width / 2) + header_text_shift, page_height - 61, ORGANISATION_SUBTITLE)
        pdf_canvas.setStrokeColor(colors.HexColor("#8f8f8f"))
        pdf_canvas.setLineWidth(0.7)
        pdf_canvas.line(header_left, header_rule_y, page_width - header_right, header_rule_y)
        pdf_canvas.line(footer_left, 28, page_width - footer_right, 28)
        pdf_canvas.setFont("Helvetica", 8.5)
        pdf_canvas.drawCentredString(page_width / 2, 18, FOOTER_POWERED_BY)
        pdf_canvas.drawCentredString(page_width / 2, 10, FOOTER_URL)
        pdf_canvas.drawRightString(page_width - footer_right, 18, f"Page {page_number} of {page_count}")
        pdf_canvas.restoreState()

    stream = BytesIO()
    doc = SimpleDocTemplate(stream, pagesize=A4, rightMargin=24, leftMargin=24, topMargin=128, bottomMargin=42)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("PoTitle", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=13, leading=16, spaceAfter=8)
    section_style = ParagraphStyle("PoSection", parent=styles["Heading3"], fontName="Helvetica-Bold", fontSize=10.5, leading=13, spaceBefore=4, spaceAfter=5)
    note_style = ParagraphStyle("PoNote", parent=styles["Normal"], fontSize=8, leading=10)
    label_style = ParagraphStyle("PoLabel", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8, leading=10)
    compact_label_style = ParagraphStyle("PoCompactLabel", parent=label_style, fontSize=6.7, leading=8.1, alignment=1)

    story = [
        _pdf_paragraph(sections["title"], title_style, Paragraph),
        Spacer(1, 16 if sections.get("active_tab") == "direct_indirect" else 2),
    ]
    context_rows = _paired_context_rows(sections["context"])
    if context_rows:
        story.append(_pdf_table(
            ["Field", "Value", "Field", "Value"],
            context_rows,
            colors,
            Table,
            TableStyle,
            paragraph_cls=Paragraph,
            header_style=label_style,
            body_style=note_style,
            column_widths=[62, 200, 62, 201],
            label_columns={0, 2},
            cell_padding=8 if sections.get("active_tab") == "direct_indirect" else 4,
        ))
        story.append(Spacer(1, 20 if sections.get("active_tab") == "direct_indirect" else 5))
    for line in sections["summary"]:
        if line:
            story.append(_pdf_paragraph(line, note_style, Paragraph))
    story.append(Spacer(1, 26 if sections.get("active_tab") == "direct_indirect" else 5))
    detail_tables = [] if sections.get("active_tab") == "direct" else sections["detail_tables"]
    for title, headers, rows in detail_tables:
        if title == "Survey / Extracurricular Activity Details":
            section_table = _pdf_table(headers, rows, colors, Table, TableStyle, paragraph_cls=Paragraph, column_widths=[42, 355, 150], header_style=label_style, body_style=note_style)
        else:
            section_table = _pdf_table(headers, rows, colors, Table, TableStyle, paragraph_cls=Paragraph, header_style=label_style, body_style=note_style)
        story.append(KeepTogether([_pdf_paragraph(title, section_style, Paragraph), Spacer(1, 8), section_table, Spacer(1, 28 if sections.get("active_tab") == "direct_indirect" else 8)]))
    if sections["chart"]:
        graph_width = 7.0 * inch if sections.get("active_tab") == "direct_indirect" else 6.4 * inch
        graph_height = 5.8 * inch if sections.get("active_tab") == "direct_indirect" else 2.2 * inch
        graph = _pdf_chart_image(sections["chart"], Image, graph_width, graph_height)
        if graph is not None:
            graph_block = [_pdf_paragraph(sections.get("chart_title", "Preview Graph"), section_style, Paragraph), Spacer(1, 10), graph]
            graph_block.append(Spacer(1, 10 if sections.get("active_tab") == "direct_indirect" else 4))
            story.append(KeepTogether(graph_block))
    if sections.get("render_main_table", True):
        if sections.get("main_table_page_break"):
            story.append(PageBreak())
        report_table = _pdf_table(
            sections["headers"],
            sections["rows"],
            colors,
            Table,
            TableStyle,
            paragraph_cls=Paragraph,
            column_widths=_main_table_widths(sections["headers"], sections.get("active_tab", "")),
            header_style=compact_label_style if sections.get("active_tab") == "direct" else label_style,
            body_style=note_style,
        )
        story.append(_pdf_paragraph(sections.get("main_table_title", "Report Data"), section_style, Paragraph))
        story.append(report_table)
        story.append(Spacer(1, 6))
    if sections["notes"]:
        notes_headers = ["Title", "Details"]
        notes_rows = [[label, note] for label, note in sections["notes"]]
        notes_block = [
            _pdf_paragraph("Calculation Notes", section_style, Paragraph),
            _pdf_table(
                notes_headers,
                notes_rows,
                colors,
                Table,
                TableStyle,
                paragraph_cls=Paragraph,
                header_style=label_style,
                body_style=note_style,
                column_widths=[150, 375],
            ),
        ]
        story.append(Spacer(1, 2))
        story.append(KeepTogether(notes_block))
    doc.build(story, canvasmaker=NumberedCanvas)
    stream.seek(0)
    return stream


def _pdf_table(
    headers: list[str],
    rows: list[list[Any]],
    colors: Any,
    table_cls: Any,
    table_style_cls: Any,
    paragraph_cls: Any,
    include_header: bool = True,
    column_count: Optional[int] = None,
    header_style: Any = None,
    body_style: Any = None,
    column_widths: Optional[list[float]] = None,
    label_columns: Optional[set[int]] = None,
    cell_padding: float = 4,
) -> Any:
    label_columns = label_columns or set()
    total_columns = column_count or len(headers) or (len(rows[0]) if rows else 1)
    data = []
    header_style = header_style or body_style

    def _cell(value: Any, style: Any) -> Any:
        text = _to_plain_text(value)
        return _pdf_paragraph(text, style, paragraph_cls) if style else text

    if include_header:
        data.append([_cell(value, header_style) for value in headers])
    for row in rows:
        padded_row = list(row[:total_columns]) + [""] * max(0, total_columns - len(row))
        data.append([
            _cell(value, header_style if index in label_columns else body_style)
            for index, value in enumerate(padded_row)
        ])
    table = table_cls(data or [[""]], repeatRows=1 if include_header else 0)
    if column_widths:
        table._argW = column_widths
    else:
        available_width = 547
        table._argW = [available_width / max(1, total_columns)] * total_columns
    table.setStyle(table_style_cls([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9EAF7")),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("WORDWRAP", (0, 0), (-1, -1), "CJK"),
        ("LEFTPADDING", (0, 0), (-1, -1), cell_padding),
        ("RIGHTPADDING", (0, 0), (-1, -1), cell_padding),
        ("TOPPADDING", (0, 0), (-1, -1), cell_padding),
        ("BOTTOMPADDING", (0, 0), (-1, -1), cell_padding),
    ]))
    if not include_header:
        table.setStyle(table_style_cls([
            ("BACKGROUND", (0, 0), (-1, -1), colors.white),
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ]))
    return table


def _main_table_widths(headers: list[str], active_tab: str = "") -> Optional[list[float]]:
    if not headers:
        return None
    if active_tab == "direct" and len(headers) >= 4:
        method_count = max(0, (len(headers) - 2) // 2)
        widths = [28, 55] + [width for _ in range(method_count) for width in (78, 38)]
        total_width = sum(widths)
        if total_width > 547:
            scale = 547 / total_width
            return [width * scale for width in widths]
        extra_width = (547 - total_width) / max(1, method_count)
        adjusted_widths = widths[:2]
        for index in range(method_count):
            adjusted_widths.extend([widths[2 + (index * 2)] + extra_width, widths[3 + (index * 2)]])
        return adjusted_widths
    if len(headers) <= 4:
        return None
    if len(headers) <= 13:
        return [50] + [41] * (len(headers) - 1)
    return [45] + [32] * (len(headers) - 1)


def _escape_pdf_text(value: Any) -> str:
    text = _to_plain_text(value)
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _pdf_paragraph(value: Any, style: Any, paragraph_cls: Any) -> Any:
    return paragraph_cls(_escape_pdf_text(value), style)


def _pdf_rich_paragraph(markup: str, style: Any, paragraph_cls: Any) -> Any:
    return paragraph_cls(markup, style)


def _pdf_chart_image(chart_stream: BytesIO, image_cls: Any, width: float, height: float) -> Any:
    try:
        chart_stream.seek(0)
        return image_cls(chart_stream, width=width, height=height, kind="proportional")
    except Exception:
        return None


def _build_docx(sections: dict[str, Any]) -> BytesIO:
    try:
        from docx import Document
        from docx.enum.table import WD_TABLE_ALIGNMENT
        from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        from docx.shared import Inches, Pt
    except Exception as exc:
        raise RuntimeError(f"Word export dependencies are unavailable: {exc}")

    def _set_cell_shading(cell: Any, fill: str):
        cell_properties = cell._tc.get_or_add_tcPr()
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), fill)
        cell_properties.append(shading)

    def _set_repeat_header(row: Any):
        row_properties = row._tr.get_or_add_trPr()
        header = OxmlElement("w:tblHeader")
        header.set(qn("w:val"), "true")
        row_properties.append(header)

    def _set_cell_borders(cell: Any, **borders: dict[str, str]):
        cell_properties = cell._tc.get_or_add_tcPr()
        borders_element = cell_properties.first_child_found_in("w:tcBorders")
        if borders_element is None:
            borders_element = OxmlElement("w:tcBorders")
            cell_properties.append(borders_element)
        for edge, attrs in borders.items():
            edge_element = borders_element.find(qn(f"w:{edge}"))
            if edge_element is None:
                edge_element = OxmlElement(f"w:{edge}")
                borders_element.append(edge_element)
            for key, value in attrs.items():
                edge_element.set(qn(f"w:{key}"), value)

    def _set_paragraph_border_bottom(paragraph: Any, color: str = "8F8F8F", size: str = "8"):
        paragraph_properties = paragraph._p.get_or_add_pPr()
        border = paragraph_properties.find(qn("w:pBdr"))
        if border is None:
            border = OxmlElement("w:pBdr")
            paragraph_properties.append(border)
        bottom = border.find(qn("w:bottom"))
        if bottom is None:
            bottom = OxmlElement("w:bottom")
            border.append(bottom)
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), size)
        bottom.set(qn("w:space"), "2")
        bottom.set(qn("w:color"), color)

    def _set_cell_text(cell: Any, value: Any, *, bold: bool = False, size: float = 8, align: int = WD_ALIGN_PARAGRAPH.LEFT):
        paragraph = cell.paragraphs[0]
        paragraph.alignment = align
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(_as_text(value))
        run.bold = bold
        run.font.size = Pt(size)

    def _add_page_number(paragraph: Any):
        paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run("Page ")
        run.font.size = Pt(8)
        fld_simple = OxmlElement("w:fldSimple")
        fld_simple.set(qn("w:instr"), "PAGE")
        fld_run = OxmlElement("w:r")
        fld_text = OxmlElement("w:t")
        fld_text.text = "1"
        fld_run.append(fld_text)
        fld_simple.append(fld_run)
        paragraph._p.append(fld_simple)

    def _set_table_widths(table: Any, widths: list[float]):
        if not widths:
            return
        table.autofit = False
        for row in table.rows:
            for index, width in enumerate(widths[:len(row.cells)]):
                row.cells[index].width = Inches(width)

    def _add_logo_to_cell(cell: Any):
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        _set_cell_borders(
            cell,
            top={"val": "none", "sz": "0", "color": "FFFFFF"},
            left={"val": "none", "sz": "0", "color": "FFFFFF"},
            bottom={"val": "none", "sz": "0", "color": "FFFFFF"},
            right={"val": "none", "sz": "0", "color": "FFFFFF"},
        )
        for index, line in enumerate(("YOUR", "LOGO", "HERE")):
            current_paragraph = paragraph if index == 0 else cell.add_paragraph()
            current_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            current_paragraph.paragraph_format.space_before = Pt(0)
            current_paragraph.paragraph_format.space_after = Pt(0)
            run = current_paragraph.add_run(line)
            run.bold = True
            run.font.size = Pt(7 if line != "LOGO" else 8.5)

    document = Document()
    section = document.sections[0]
    section.left_margin = Inches(0.4)
    section.right_margin = Inches(0.4)
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.55)

    header = section.header
    header_table = header.add_table(rows=1, cols=2, width=Inches(7.0))
    header_table.alignment = WD_TABLE_ALIGNMENT.LEFT
    header_table.autofit = False
    header_table.rows[0].cells[0].width = Inches(0.7)
    header_table.rows[0].cells[1].width = Inches(6.3)

    logo_cell = header_table.rows[0].cells[0]
    logo_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    _add_logo_to_cell(logo_cell)

    heading_cell = header_table.rows[0].cells[1]
    heading_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    heading_para = heading_cell.paragraphs[0]
    heading_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    heading_para.paragraph_format.space_before = Pt(0)
    heading_para.paragraph_format.space_after = Pt(0)
    heading_run = heading_para.add_run(ORGANISATION_NAME)
    heading_run.bold = True
    heading_run.font.size = Pt(10.5)
    heading_subtitle = heading_cell.add_paragraph()
    heading_subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    heading_subtitle.paragraph_format.space_before = Pt(0)
    heading_subtitle.paragraph_format.space_after = Pt(0)
    heading_subtitle_run = heading_subtitle.add_run(ORGANISATION_SUBTITLE)
    heading_subtitle_run.font.size = Pt(9)
    divider = header.add_paragraph()
    divider.paragraph_format.space_before = Pt(2)
    divider.paragraph_format.space_after = Pt(0)
    _set_paragraph_border_bottom(divider)

    footer = section.footer
    footer_table = footer.add_table(rows=1, cols=2, width=Inches(7.0))
    footer_table.alignment = WD_TABLE_ALIGNMENT.LEFT
    footer_table.autofit = False
    footer_table.rows[0].cells[0].width = Inches(5.4)
    footer_table.rows[0].cells[1].width = Inches(1.3)
    left_footer = footer_table.rows[0].cells[0]
    right_footer = footer_table.rows[0].cells[1]
    left_footer.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    right_footer.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for cell in (left_footer, right_footer):
        _set_cell_borders(
            cell,
            top={"val": "none", "sz": "0", "color": "FFFFFF"},
            left={"val": "none", "sz": "0", "color": "FFFFFF"},
            bottom={"val": "none", "sz": "0", "color": "FFFFFF"},
            right={"val": "none", "sz": "0", "color": "FFFFFF"},
        )
    powered_by = left_footer.paragraphs[0]
    powered_by.alignment = WD_ALIGN_PARAGRAPH.CENTER
    powered_by.paragraph_format.space_before = Pt(0)
    powered_by.paragraph_format.space_after = Pt(0)
    powered_by_run = powered_by.add_run(FOOTER_POWERED_BY)
    powered_by_run.font.size = Pt(8)
    footer_url = left_footer.add_paragraph()
    footer_url.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_url.paragraph_format.space_before = Pt(0)
    footer_url.paragraph_format.space_after = Pt(0)
    footer_url_run = footer_url.add_run(FOOTER_URL)
    footer_url_run.font.size = Pt(8)
    _add_page_number(right_footer.paragraphs[0])

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title.paragraph_format.space_before = Pt(0)
    title.paragraph_format.space_after = Pt(8)
    title_run = title.add_run(sections.get("doc_title", sections["title"]))
    title_run.bold = True
    title_run.font.size = Pt(13)

    context_table = document.add_table(rows=0, cols=4)
    context_table.style = "Table Grid"
    context_table.alignment = WD_TABLE_ALIGNMENT.LEFT
    context_table.autofit = False
    _set_table_widths(context_table, [1.0, 2.0, 1.0, 2.0])
    for left_label, left_value, right_label, right_value in _paired_context_rows(sections["context"]):
        row = context_table.add_row().cells
        _set_cell_text(row[0], _to_plain_text(left_label), bold=True, size=8)
        _set_cell_text(row[1], _to_plain_text(left_value), size=8)
        _set_cell_text(row[2], _to_plain_text(right_label), bold=True, size=8)
        _set_cell_text(row[3], _to_plain_text(right_value) if right_label else "", size=8)
    document.add_paragraph().paragraph_format.space_after = Pt(2)
    for line in sections["summary"]:
        if line:
            summary_para = document.add_paragraph()
            summary_para.paragraph_format.space_before = Pt(0)
            summary_para.paragraph_format.space_after = Pt(2)
            summary_run = summary_para.add_run(_to_plain_text(line))
            summary_run.font.size = Pt(8)
    detail_tables = [] if sections.get("active_tab") == "direct" else sections["detail_tables"]
    for title, headers, rows in detail_tables:
        heading = document.add_paragraph()
        heading.paragraph_format.space_before = Pt(4)
        heading.paragraph_format.space_after = Pt(3)
        heading_run = heading.add_run(title)
        heading_run.bold = True
        heading_run.font.size = Pt(11)
        _docx_table(document, headers, rows, Pt, _set_cell_shading, _set_repeat_header)
    if sections["chart"]:
        _docx_add_picture(
            document,
            sections["chart"],
            Inches(7.0) if sections.get("active_tab") == "direct_indirect" else Inches(6.3),
            "Preview Graph",
        )
    if sections.get("render_main_table", True):
        report_heading = document.add_paragraph()
        report_heading.paragraph_format.space_before = Pt(6)
        report_heading.paragraph_format.space_after = Pt(3)
        report_heading_run = report_heading.add_run(sections.get("main_table_title", "Report Data"))
        report_heading_run.bold = True
        report_heading_run.font.size = Pt(11)
        _docx_table(document, sections["headers"], sections["rows"], Pt, _set_cell_shading, _set_repeat_header)
    if sections["notes"]:
        heading = document.add_paragraph()
        heading.paragraph_format.space_before = Pt(6)
        heading.paragraph_format.space_after = Pt(3)
        heading_run = heading.add_run("Calculation Notes")
        heading_run.bold = True
        heading_run.font.size = Pt(11)
        _docx_table(document, ["Title", "Details"], [[label, note] for label, note in sections["notes"]], Pt, _set_cell_shading, _set_repeat_header)
    stream = BytesIO()
    document.save(stream)
    stream.seek(0)
    return stream


def _docx_table(document: Any, headers: list[str], rows: list[list[Any]], pt: Any, set_cell_shading: Any, set_repeat_header: Any) -> None:
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = 0
    table.autofit = False
    width_map = _main_table_widths(headers)
    if headers == ["Field", "Value", "Field", "Value"]:
        width_map = [65, 166, 65, 166]
    if width_map:
        try:
            total_width = max(sum(width_map), 1)
            scaled_widths = [(width / total_width) * 6.7 for width in width_map]
            for index, width in enumerate(scaled_widths[:len(headers)]):
                for row in table.rows:
                    row.cells[index].width = Inches(width)
        except Exception:
            table.autofit = True
    header_font_size = 7.5 if len(headers) <= 8 else 6.5 if len(headers) <= 13 else 5.5
    body_font_size = 7.5 if len(headers) <= 8 else 6.5 if len(headers) <= 13 else 5.5
    for index, header in enumerate(headers):
        paragraph = table.rows[0].cells[index].paragraphs[0]
        paragraph.alignment = 1
        paragraph.paragraph_format.space_before = pt(0)
        paragraph.paragraph_format.space_after = pt(0)
        run = paragraph.add_run(_as_text(header))
        run.bold = True
        run.font.size = pt(header_font_size)
        set_cell_shading(table.rows[0].cells[index], "D9EAF7")
    set_repeat_header(table.rows[0])
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row[:len(headers)]):
            paragraph = cells[index].paragraphs[0]
            paragraph.paragraph_format.space_before = pt(0)
            paragraph.paragraph_format.space_after = pt(0)
            run = paragraph.add_run(_as_text(value))
            run.font.size = pt(body_font_size)
    document.add_paragraph()


def _docx_add_picture(document: Any, chart_stream: BytesIO, width: Any, heading: str = "Preview Graph") -> bool:
    try:
        chart_stream.seek(0)
        heading_para = document.add_paragraph()
        heading_para.paragraph_format.space_before = 0
        heading_para.paragraph_format.space_after = 0
        heading_run = heading_para.add_run(heading)
        heading_run.bold = True
        picture_para = document.add_paragraph()
        picture_para.alignment = 1
        picture_para.paragraph_format.space_before = 0
        picture_para.paragraph_format.space_after = 0
        picture_run = picture_para.add_run()
        picture_run.add_picture(chart_stream, width=width)
        return True
    except Exception:
        return False


def _build_docx_basic(sections: dict[str, Any]) -> BytesIO:
    try:
        from docx import Document
        from docx.enum.table import WD_TABLE_ALIGNMENT
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        from docx.shared import Inches, Pt
    except Exception as exc:
        raise RuntimeError(f"Word export dependencies are unavailable: {exc}")

    def _set_cell_shading(cell: Any, fill: str):
        cell_properties = cell._tc.get_or_add_tcPr()
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), fill)
        cell_properties.append(shading)

    def _set_repeat_header(row: Any):
        row_properties = row._tr.get_or_add_trPr()
        header = OxmlElement("w:tblHeader")
        header.set(qn("w:val"), "true")
        row_properties.append(header)

    document = Document()
    section = document.sections[0]
    section.left_margin = Inches(0.4)
    section.right_margin = Inches(0.4)
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.55)

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header_run = header.add_run(ORGANISATION_NAME)
    header_run.bold = True
    header_run.font.size = Pt(12)
    header2 = section.header.add_paragraph()
    header2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header2_run = header2.add_run(ORGANISATION_SUBTITLE)
    header2_run.font.size = Pt(10)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer.add_run(f"{FOOTER_POWERED_BY}\n{FOOTER_URL}")
    footer_run.font.size = Pt(8)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title_run = title.add_run(sections.get("doc_title", sections["title"]))
    title_run.bold = True
    title_run.font.size = Pt(13)

    context_table = document.add_table(rows=0, cols=4)
    context_table.style = "Table Grid"
    context_table.alignment = WD_TABLE_ALIGNMENT.LEFT
    for left_label, left_value, right_label, right_value in _paired_context_rows(sections["context"]):
        row = context_table.add_row().cells
        row[0].paragraphs[0].add_run(_to_plain_text(left_label)).bold = True
        row[1].paragraphs[0].add_run(_to_plain_text(left_value))
        row[2].paragraphs[0].add_run(_to_plain_text(right_label)).bold = True
        row[3].paragraphs[0].add_run(_to_plain_text(right_value) if right_label else "")
    for line in sections["summary"]:
        if line:
            document.add_paragraph(_to_plain_text(line))
    detail_tables = [] if sections.get("active_tab") == "direct" else sections["detail_tables"]
    for title, headers, rows in detail_tables:
        heading = document.add_paragraph()
        heading_run = heading.add_run(title)
        heading_run.bold = True
        heading_run.font.size = Pt(11)
        _docx_table(document, headers, rows, Pt, _set_cell_shading, _set_repeat_header)
    if sections["chart"]:
        _docx_add_picture(
            document,
            sections["chart"],
            Inches(7.0) if sections.get("active_tab") == "direct_indirect" else Inches(6.3),
            sections.get("chart_title", sections.get("doc_title", "Preview Graph")),
        )
    if sections.get("render_main_table", True):
        report_heading = document.add_paragraph()
        report_heading_run = report_heading.add_run(sections.get("main_table_title", sections.get("doc_title", "Report Data")))
        report_heading_run.bold = True
        report_heading_run.font.size = Pt(11)
        _docx_table(document, sections["headers"], sections["rows"], Pt, _set_cell_shading, _set_repeat_header)
    if sections["notes"]:
        heading = document.add_paragraph()
        heading_run = heading.add_run("Calculation Notes")
        heading_run.bold = True
        heading_run.font.size = Pt(11)
        _docx_table(document, ["Title", "Details"], [[label, note] for label, note in sections["notes"]], Pt, _set_cell_shading, _set_repeat_header)

    stream = BytesIO()
    document.save(stream)
    stream.seek(0)
    return stream


@router.get("/bootstrap")
def get_po_attainment_bootstrap(
    crclm_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        return returnSuccess(get_bootstrap_data(db, current_user, crclm_id))
    except Exception as exc:
        return returnException(f"Error fetching PO Attainment bootstrap: {str(exc)}")


@router.get("/surveys")
def get_po_attainment_surveys(
    crclm_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        if crclm_id is None:
            return returnException("crclm_id is required.")
        return returnSuccess(get_surveys_data(db, crclm_id))
    except Exception as exc:
        return returnException(f"Error fetching PO Attainment surveys: {str(exc)}")


@router.get("/activities")
def get_po_attainment_activities(
    crclm_id: Optional[int] = Query(None),
    term_ids: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        if crclm_id is None:
            return returnException("crclm_id is required.")
        if term_ids is None:
            return returnException("term_ids is required.")
        try:
            parsed_term_ids = parse_term_ids(term_ids)
        except ValueError as exc:
            return returnException(str(exc))
        return returnSuccess(get_activities_data(db, crclm_id, parsed_term_ids))
    except Exception as exc:
        return returnException(f"Error fetching PO Attainment activities: {str(exc)}")


@router.get("/po-weightages")
def get_po_attainment_weightages(
    crclm_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        if crclm_id is None:
            return returnException("crclm_id is required.")
        return returnSuccess(get_po_weightages_data(db, crclm_id))
    except Exception as exc:
        return returnException(f"Error fetching PO Attainment weightages: {str(exc)}")


@router.post("/po-weightages/initialize")
def post_po_attainment_weightages_initialize(
    payload: InitializePoWeightagesRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        data, message = initialize_po_weightages(db, payload)
        return returnSuccess(data, message)
    except Exception as exc:
        return returnException(f"Error initializing PO Attainment weightages: {str(exc)}")


@router.patch("/po-weightages/{po_id}")
def patch_po_attainment_weightage(
    po_id: int,
    payload: UpdatePoWeightageRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        return returnSuccess(update_po_weightage(db, po_id, payload), "Completed")
    except Exception as exc:
        return returnException(f"Error updating PO Attainment weightage: {str(exc)}")


@router.get("/direct-summary")
def get_po_attainment_direct_summary(
    crclm_id: Optional[int] = Query(None),
    term_ids: Optional[str] = Query(None),
    core_crs_id: int = Query(0),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        if crclm_id is None:
            return returnException("crclm_id is required.")
        if term_ids is None:
            return returnException("term_ids is required.")
        try:
            parsed_term_ids = parse_term_ids(term_ids)
        except ValueError as exc:
            return returnException(str(exc))
        return returnSuccess(get_direct_summary_data(db, current_user, crclm_id, parsed_term_ids, core_crs_id))
    except Exception as exc:
        return returnException(f"Error fetching PO Attainment direct summary: {str(exc)}")


@router.get("/direct-drilldown")
def get_po_attainment_direct_drilldown(
    crclm_id: Optional[int] = Query(None),
    term_ids: Optional[str] = Query(None),
    po_id: Optional[int] = Query(None),
    core_crs_id: int = Query(0),
    method_key: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        if crclm_id is None:
            return returnException("crclm_id is required.")
        if term_ids is None:
            return returnException("term_ids is required.")
        if po_id is None:
            return returnException("po_id is required.")
        if not method_key:
            return returnException("method_key is required.")
        try:
            parsed_term_ids = parse_term_ids(term_ids)
        except ValueError as exc:
            return returnException(str(exc))
        return returnSuccess(get_direct_drilldown_data(db, crclm_id, parsed_term_ids, po_id, core_crs_id, method_key))
    except Exception as exc:
        return returnException(f"Error fetching PO Attainment direct drilldown: {str(exc)}")


@router.get("/activity-summary")
def get_po_attainment_activity_summary(
    crclm_id: Optional[int] = Query(None),
    activity_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        if crclm_id is None:
            return returnException("crclm_id is required.")
        if activity_id is None:
            return returnException("activity_id is required.")
        return returnSuccess(get_activity_summary_data(db, crclm_id, activity_id))
    except Exception as exc:
        return returnException(f"Error fetching PO Attainment activity summary: {str(exc)}")


@router.get("/indirect-summary")
def get_po_attainment_indirect_summary(
    crclm_id: Optional[int] = Query(None),
    survey_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        if crclm_id is None:
            return returnException("crclm_id is required.")
        if survey_id is None:
            return returnException("survey_id is required.")
        return returnSuccess(get_indirect_summary_data(db, crclm_id, survey_id))
    except Exception as exc:
        return returnException(f"Error fetching PO Attainment indirect summary: {str(exc)}")


@router.post("/final-weighted")
def post_po_attainment_final_weighted(
    payload: FinalWeightedPoAttainmentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error
        return returnSuccess(generate_final_weighted_po_attainment_report(db, current_user, payload))
    except Exception as exc:
        return returnException(f"Error generating final weighted PO Attainment report: {str(exc)}")


def _payload_term_ids(payload: ExportPoAttainmentRequest) -> list[int]:
    if isinstance(payload.term_ids, list):
        parsed = []
        for item in payload.term_ids:
            if not str(item).isdigit():
                raise ValueError("term_ids must contain only integers.")
            parsed.append(int(item))
        if not parsed:
            raise ValueError("term_ids is required.")
        return parsed
    return parse_term_ids(str(payload.term_ids or ""))


def _report_or_regenerate(
    db: Session,
    current_user: dict[str, Any],
    payload: ExportPoAttainmentRequest,
) -> tuple[Optional[dict[str, Any]], Optional[str]]:
    active_tab = payload.active_tab.strip().lower()
    if active_tab in {"direct", "direct_indirect"}:
        try:
            term_ids = _payload_term_ids(payload)
        except ValueError as exc:
            return None, str(exc)

    if payload.latest_generated_report:
        report = payload.latest_generated_report
        if isinstance(report, dict) and isinstance(report.get("data"), dict):
            report = report["data"]
        return report if isinstance(report, dict) else {"rows": _rows_from_report(report)}, None

    if active_tab == "direct":
        return get_direct_summary_data(db, current_user, payload.crclm_id, term_ids, payload.core_crs_id), None

    if active_tab == "activity":
        activity_id = _first_list_value(payload.activity_id, payload.activity_ids)
        if activity_id is None:
            return None, "activity_id is required."
        return get_activity_summary_data(db, payload.crclm_id, activity_id), None

    if active_tab == "indirect":
        survey_id = _first_list_value(payload.survey_id, payload.survey_ids)
        if survey_id is None:
            return None, "survey_id is required."
        return get_indirect_summary_data(db, payload.crclm_id, survey_id), None

    report = generate_final_weighted_po_attainment_report(db, current_user, payload)
    if not _rows_from_report(report):
        return None, "Export is available only after Final Weighted PO Attainment report is generated."
    return report, None


@router.post("/export")
def export_po_attainment(
    payload: ExportPoAttainmentRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        access_error = enforce_allowed_roles(current_user)
        if access_error:
            return access_error

        active_tab = str(payload.active_tab or "").strip().lower()
        if active_tab not in {"direct", "activity", "indirect", "direct_indirect"}:
            return returnException("active_tab must be direct, activity, indirect, or direct_indirect.")

        export_type = _clean_export_type(payload.export_type)
        if export_type not in {"pdf", "docx"}:
            return returnException("export_type must be pdf, word, doc, or docx.")

        if payload.crclm_id is None:
            return returnException("crclm_id is required.")

        if active_tab in {"direct", "direct_indirect"} and not payload.term_ids:
            return returnException("term_ids is required.")
        if active_tab == "activity" and _first_list_value(payload.activity_id, payload.activity_ids) is None:
            return returnException("activity_id is required.")
        if active_tab == "indirect" and _first_list_value(payload.survey_id, payload.survey_ids) is None:
            return returnException("survey_id is required.")

        report, error = _report_or_regenerate(db, current_user, payload)
        if error:
            return returnException(error)
        if not report or not _rows_from_report(report):
            messages = {
                "direct": "Export is available only after Direct Attainment report is generated.",
                "activity": "Export is available only after Activity Attainment report is generated.",
                "indirect": "Export is available only after Indirect Attainment report is generated.",
                "direct_indirect": "Export is available only after Final Weighted PO Attainment report is generated.",
            }
            return returnException(messages[active_tab])

        if active_tab == "direct_indirect" and payload.export_status != 1 and not report.get("export_status"):
            return returnException("export_status = 1 is required unless final weighted report is regenerated successfully.")

        sections = _export_sections(payload, report)
        filename_prefix = f"po_attainment_{active_tab}"
        if export_type == "pdf":
            stream = _build_pdf(sections)
            media_type = "application/pdf"
            filename = f"{filename_prefix}.pdf"
        else:
            try:
                stream = _build_docx(sections)
            except Exception:
                stream = _build_docx_basic(sections)
            media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            filename = f"{filename_prefix}.docx"

        return StreamingResponse(
            stream,
            media_type=media_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except RuntimeError as exc:
        return returnException(str(exc))
    except Exception as exc:
        return returnException(f"Error generating PO Attainment export: {str(exc)}")
