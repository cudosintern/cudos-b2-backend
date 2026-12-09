from fastapi import APIRouter, Depends
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.orm import Session
from jinja2 import Template
from playwright.sync_api import sync_playwright
from docx import Document, document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from io import BytesIO

from app.core.database import get_db

from app.db.models import (
    IEMSAcademicBatch,
    IEMSemester,
    IEMSCourses,
    CudosPoPeoMap,
    CudosCloPoMap,
    CudosPeo,
    PO,
    CudosClo,
    IEMSDepartment,
    IEMOrganisation
)

router = APIRouter()


# =============================================================================
# CURRICULUM DROPDOWN
# =============================================================================

@router.get("/curriculum-dropdown")
def curriculum_dropdown(
    db: Session = Depends(get_db)
):

    result = (
        db.query(
            IEMSAcademicBatch.academic_batch_id,
            IEMSAcademicBatch.academic_batch_code,
            IEMSDepartment.dept_name
        )
        .join(
            IEMSDepartment,
            IEMSDepartment.dept_id == IEMSAcademicBatch.dept_id
        )
        .filter(
            IEMSAcademicBatch.status == 1
        )
        .order_by(
            IEMSDepartment.dept_name.asc(),
            IEMSAcademicBatch.academic_batch_code.asc()
        )
        .all()
    )

    grouped = {}

    for row in result:

        dept = row.dept_name or "Others"

        if dept not in grouped:
            grouped[dept] = []

        grouped[dept].append({
            "academic_batch_id": row.academic_batch_id,
            "curriculum_name": row.academic_batch_code
        })

    response = []

    for dept_name, items in grouped.items():

        response.append({
            "department_name": dept_name,
            "curriculums": items
        })

    return response


# =============================================================================
# TERM DROPDOWN
# =============================================================================

@router.get("/term-dropdown/{academic_batch_id}")
def term_dropdown(
    academic_batch_id: int,
    db: Session = Depends(get_db)
):

    result = (

        db.query(IEMSemester)

        .filter(
            IEMSemester.academic_batch_id == academic_batch_id,
            IEMSemester.status == 1
        )

        .order_by(
            IEMSemester.semester.asc()
        )

        .all()

    )

    return [

        {
            "label": row.term_name,
            "value": row.semester_id
        }

        for row in result

    ]


# =============================================================================
# COURSE DROPDOWN
# =============================================================================

@router.get("/course-dropdown/{academic_batch_id}/{semester_id}")
def course_dropdown(
    academic_batch_id: int,
    semester_id: int,
    db: Session = Depends(get_db)
):

    semester_obj = (

        db.query(IEMSemester)

        .filter(
            IEMSemester.semester_id == semester_id
        )

        .first()

    )

    if not semester_obj:
        return []

    result = (

        db.query(IEMSCourses)

        .filter(
            IEMSCourses.academic_batch_id == academic_batch_id,
            IEMSCourses.semester == semester_obj.semester,
            IEMSCourses.status == 1
        )

        .order_by(
            IEMSCourses.crs_code.asc()
        )

        .all()

    )

    return [

        {
            "label": f"{row.crs_code} - {row.crs_title}",
            "value": row.crs_id
        }

        for row in result

    ]


# =============================================================================
# COMPLETE MAPPING REPORT
# =============================================================================

@router.get("/mapping-report/{academic_batch_id}/{semester_id}/{crs_id}")
def mapping_report(
    academic_batch_id: int,
    semester_id: int,
    crs_id: int,
    db: Session = Depends(get_db)
):

    # =========================================================================
    # FETCH PEOs
    # =========================================================================

    peos = (

        db.query(CudosPeo)

        .filter(
            CudosPeo.academic_batch_id == academic_batch_id,
            CudosPeo.state_id != 0
        )

        .order_by(
            CudosPeo.peo_id.asc()
        )

        .all()

    )

    # =========================================================================
    # FETCH POs
    # =========================================================================

    pos = (

        db.query(PO)

        .filter(
            PO.academic_batch_id == academic_batch_id
        )

        .order_by(
            PO.po_id.asc()
        )

        .all()

    )

    # =========================================================================
    # PO -> PEO
    # =========================================================================

    po_peo_rows = []

    for po in pos:

        values = []

        for peo in peos:

            mapping = (

                db.query(CudosPoPeoMap)

                .filter(
                    CudosPoPeoMap.po_id == po.po_id,
                    CudosPoPeoMap.peo_id == peo.peo_id
                )

                .first()

            )

            if mapping:

                values.append({

                    "map_level":
                        mapping.map_level,

                    "justification":
                        mapping.justification

                })

            else:

                values.append({

                    "map_level": "",
                    "justification": ""

                })

        po_peo_rows.append({

            "po_id":
                po.po_id,

            "po_name":
                f"{po.po_reference}. {po.po_statement}",

            "values":
                values

        })

    # =========================================================================
    # FETCH CLOs
    # =========================================================================

    clos = (

        db.query(CudosClo)

        .filter(
            CudosClo.crs_id == crs_id
        )

        .order_by(
            CudosClo.clo_id.asc()
        )

        .all()

    )

    # =========================================================================
    # FETCH MAPPED POs
    # =========================================================================

    mapped_po_ids = (

        db.query(CudosCloPoMap.po_id)

        .filter(
            CudosCloPoMap.crs_id == crs_id
        )

        .distinct()

        .all()

    )

    mapped_po_ids = [x[0] for x in mapped_po_ids]

    filtered_pos = [

        po for po in pos
        if po.po_id in mapped_po_ids

    ]

    # =========================================================================
    # CO -> PO
    # =========================================================================

    co_po_rows = []

    for clo in clos:

        values = []

        for po in filtered_pos:

            mapping = (

                db.query(CudosCloPoMap)

                .filter(
                    CudosCloPoMap.clo_id == clo.clo_id,
                    CudosCloPoMap.po_id == po.po_id,
                    CudosCloPoMap.crs_id == crs_id
                )

                .first()

            )

            if mapping:

                values.append({

                    "map_level":
                        mapping.map_level,

                    "justification":
                        mapping.justification

                })

            else:

                values.append({

                    "map_level": "",
                    "justification": ""

                })

        co_po_rows.append({

            "clo_id":
                clo.clo_id,

            "clo_statement":
                clo.clo_statement,

            "values":
                values

        })

    return {

        "peos": [

            {

                "peo_id":
                    peo.peo_id,

                "peo_reference":
                    peo.peo_reference,

                "peo_statement":
                    peo.peo_statement

            }

            for peo in peos

        ],

        "po_headers": [

            {

                "po_id":
                    po.po_id,

                "po_reference":
                    po.po_reference

            }

            for po in filtered_pos

        ],

        "po_peo_mapping":
            po_peo_rows,

        "co_po_mapping":
            co_po_rows

    }


# =============================================================================
# COMMON FILTER FUNCTION
# =============================================================================

def filter_mapping_data(
    report,
    selected_option="ALL",
    mapped_only=False
):

    peos = report.get("peos", [])
    po_headers = report.get("po_headers", [])
    po_peo_mapping = report.get("po_peo_mapping", [])
    co_po_mapping = report.get("co_po_mapping", [])

    # =========================================================================
    # FILTER HEADERS
    # =========================================================================

    display_indexes = []

    filtered_po_headers = []

    for index, po in enumerate(po_headers):

        ref = (po.get("po_reference") or "").upper()

        allowed = False

        if selected_option == "ALL":

            allowed = True

        elif selected_option == "PO":

            allowed = ref.startswith("PO")

        elif selected_option == "PSO":

            allowed = ref.startswith("PSO")

        if not allowed:
            continue

        # ============================================================
        # MAPPED ONLY
        # ============================================================

        if mapped_only:

            has_mapping = False

            for row in co_po_mapping:

                if index < len(row["values"]):

                    value = row["values"][index]

                    if value.get("map_level"):

                        has_mapping = True
                        break

            if not has_mapping:
                continue

        display_indexes.append(index)

        filtered_po_headers.append(po)

    # =========================================================================
    # FILTER PO -> PEO
    # =========================================================================

    filtered_po_peo_mapping = []

    for row in po_peo_mapping:

        po_name = (row.get("po_name") or "").upper()

        allowed = False

        if selected_option == "ALL":

            allowed = True

        elif selected_option == "PO":

            allowed = po_name.startswith("PO")

        elif selected_option == "PSO":

            allowed = po_name.startswith("PSO")

        if not allowed:
            continue

        filtered_po_peo_mapping.append(row)

    # =========================================================================
    # FILTER CO -> PO
    # =========================================================================

    filtered_co_po_mapping = []

    for row in co_po_mapping:

        row_values = []

        has_mapping = False

        for index in display_indexes:

            if index < len(row["values"]):

                value = row["values"][index]

                row_values.append(value)

                if value.get("map_level"):

                    has_mapping = True

        if mapped_only:

            if has_mapping:

                filtered_co_po_mapping.append({

                    "clo_statement":
                        row["clo_statement"],

                    "values":
                        row_values

                })

        else:

            filtered_co_po_mapping.append({

                "clo_statement":
                    row["clo_statement"],

                "values":
                    row_values

            })

    return {

        "peos":
            peos,

        "filtered_po_headers":
            filtered_po_headers,

        "filtered_po_peo_mapping":
            filtered_po_peo_mapping,

        "filtered_co_po_mapping":
            filtered_co_po_mapping
    }


# =============================================================================
# EXPORT PDF
# =============================================================================

# =============================================================================
# EXPORT PDF
# =============================================================================

@router.get("/export/pdf/{academic_batch_id}/{semester_id}/{crs_id}")
def export_mapping_pdf(
    academic_batch_id: int,
    semester_id: int,
    crs_id: int,
    option: str = "ALL",
    mapped_only: bool = False,
    db: Session = Depends(get_db)
):

    # ================================================================
    # FETCH COMPLETE REPORT
    # ================================================================

    report = mapping_report(
        academic_batch_id=academic_batch_id,
        semester_id=semester_id,
        crs_id=crs_id,
        db=db
    )

    # ================================================================
    # APPLY SAME FILTERING AS REACT UI
    # ================================================================

    filtered = filter_mapping_data(
        report=report,
        selected_option=option,
        mapped_only=mapped_only
    )

    peos = filtered["peos"]

    filtered_po_headers = filtered["filtered_po_headers"]

    filtered_po_peo_mapping = filtered["filtered_po_peo_mapping"]

    filtered_co_po_mapping = filtered["filtered_co_po_mapping"]

    # ================================================================
    # BASIC DETAILS
    # ================================================================

    batch = (
        db.query(IEMSAcademicBatch)
        .filter(
            IEMSAcademicBatch.academic_batch_id == academic_batch_id
        )
        .first()
    )

    curriculum = ""

    department_name = ""

    if batch:

        curriculum = batch.academic_batch_code

        dept = (
            db.query(IEMSDepartment)
            .filter(
                IEMSDepartment.dept_id == batch.dept_id
            )
            .first()
        )

        if dept:
            department_name = dept.dept_name

    semester = (
        db.query(IEMSemester)
        .filter(
            IEMSemester.semester_id == semester_id
        )
        .first()
    )

    term_name = ""

    if semester:
        term_name = semester.term_name

    course = (
        db.query(IEMSCourses)
        .filter(
            IEMSCourses.crs_id == crs_id
        )
        .first()
    )

    course_name = ""

    if course:
        course_name = (
            f"{course.crs_code} - "
            f"{course.crs_title}"
        )

    organisation = (
        db.query(IEMOrganisation)
        .first()
    )

    org_name = ""

    if organisation:
        org_name = organisation.org_name


    option_text = {
        "ALL": "All (POs & PSOs)",
        "PO": "Program Outcomes (POs)",
        "PSO": "Program Specific Outcomes (PSOs)"
    }.get(option, option)

    # ================================================================
    # HTML TEMPLATE
    # ================================================================

    html_template = Template("""
<!DOCTYPE html>

<html>

<head>

<meta charset="UTF-8">

<style>

@page{
    size:A4;
    margin:95px 12mm 55px 12mm;
}

body{
    font-family:Arial, Helvetica, sans-serif;
    margin:0;
    padding:0;
    color:#000;
    font-size:11px;
}

/* ===========================================================
   REPORT TITLE
   =========================================================== */

.report-title{

    font-size:22px;

    font-weight:bold;

    color:#4f7f82;

    margin-bottom:20px;

}

/* ===========================================================
   INFORMATION TABLE
   =========================================================== */

.info-table{

    width:100%;

    border-collapse:collapse;

    margin-bottom:24px;

}

.info-table td{

    border:1px solid #cfcfcf;

    padding:8px;

    font-size:11px;

    vertical-align:top;

}

/* ===========================================================
   SECTION TITLE
   =========================================================== */

.section-title{

    font-size:15px;

    font-weight:bold;

    color:#4f7f82;

    margin-top:22px;

    margin-bottom:10px;

}

/* ===========================================================
   MAPPING TABLE
   =========================================================== */

.mapping-table{

    width:100%;

    border-collapse:collapse;

    table-layout:fixed;

    margin-bottom:22px;

}

.mapping-table th{

    border:1px solid #cfcfcf;

    background:#f5f5f5;

    color:#4f7f82;

    padding:6px;

    text-align:center;

    font-size:10px;

    font-weight:bold;

    word-wrap:break-word;

}

.mapping-table td{

    border:1px solid #cfcfcf;

    padding:6px;

    font-size:10px;

    vertical-align:top;

    word-wrap:break-word;

}

/* ===========================================================
   PEO TABLE
   =========================================================== */

.peo-table{

    width:100%;

    border-collapse:collapse;

}

.peo-table td{

    border:1px solid #cfcfcf;

    padding:8px;

    font-size:11px;

    vertical-align:top;

}

.left{

    text-align:left;

}

.center{

    text-align:center;

}

/* ===========================================================
   PAGE BREAKS
   =========================================================== */

thead{

    display:table-header-group;

}

tfoot{

    display:table-footer-group;

}

tr{

    page-break-inside:avoid;

}

table{

    page-break-inside:auto;

}

.justification{

    color:#555;

    font-size:8px;

    margin-top:3px;

    line-height:11px;

}

</style>

</head>

<body>

<div class="report-title">

Mapping Report

</div>

<table class="info-table">

<tr>

<td width="50%">

<b>Curriculum :</b><br>

{{ curriculum }}

</td>

<td width="50%">

<b>Term :</b><br>

{{ term_name }}

</td>

</tr>

<tr>

<td>

<b>Course :</b><br>

{{ course_name }}

</td>

<td>

<b>Option :</b><br>

{{ option_text }}

</td>

</tr>

<tr>

<td>

<b>Department :</b><br>

{{ department_name }}

</td>
</tr>

</table>

<!-- ===================================================== -->
<!-- PO -> PEO TABLE STARTS IN PART 2B.2 -->
<!-- ===================================================== -->

{% if filtered_po_peo_mapping|length > 0 %}

<div class="section-title">

Program Outcomes (POs) to Program Educational Objectives (PEOs) Mapping

</div>
<table class="mapping-table">

    <thead>

        <tr>

            <th style="width:55%;">

                Program Outcomes (POs) /
                Program Educational Objectives (PEOs)

            </th>

            {% for peo in peos %}

            <th>

                {{ peo["peo_reference"] }}

            </th>

            {% endfor %}

        </tr>

    </thead>

    <tbody>

        {% for row in filtered_po_peo_mapping %}

        <tr>

            <td class="left">

                {{ row["po_name"] }}

            </td>

            {% for value in row["values"] %}

            <td class="center">

                {% if value["map_level"] %}

                    <div>

                        <strong>

                            {{ value["map_level"] }}

                        </strong>

                    </div>

                    {% if value["justification"] %}

                    <div class="justification">

                        {{ value["justification"] }}

                    </div>

                    {% endif %}

                {% endif %}

            </td>

            {% endfor %}

        </tr>

        {% endfor %}

    </tbody>

</table>

{% endif %}

<!-- ========================================================= -->
<!-- CO -> PO MAPPING TABLE STARTS IN PART 2B.3 -->
<!-- ========================================================= -->

{% if filtered_co_po_mapping|length > 0 %}

<div class="section-title">

Mapping of Course Outcomes (COs) with Program Outcomes (POs)

</div>
<table class="mapping-table">

    <thead>

        <tr>

            <th style="width:65%;">

                Course Outcomes (COs) /
                Program Outcomes (POs)

            </th>

            {% for po in filtered_po_headers %}

            <th>

                {{ po["po_reference"] }}

            </th>

            {% endfor %}

        </tr>

    </thead>

    <tbody>

        {% for row in filtered_co_po_mapping %}

        <tr>

            <td class="left">

                {{ row["clo_statement"] }}

            </td>

            {% for value in row["values"] %}

            <td class="center">

                {% if value["map_level"] %}

                    <div>

                        <strong>

                            {{ value["map_level"] }}

                        </strong>

                    </div>

                    {% if value["justification"] %}

                    <div class="justification">

                        {{ value["justification"] }}

                    </div>

                    {% endif %}

                {% endif %}

            </td>

            {% endfor %}

        </tr>

        {% endfor %}

    </tbody>

</table>

{% endif %}

<!-- ====================================================== -->
<!-- PEO DESCRIPTION STARTS IN PART 2B.3B -->
<!-- ====================================================== -->

{% if peos|length > 0 %}

<div class="section-title">

Program Educational Outcomes (PEOs)

</div>
<table class="peo-table">

    <tbody>

    {% for peo in peos %}

        <tr>

            <td style="width:15%;">

                <strong>

                    {{ peo["peo_reference"] }}

                </strong>

            </td>

            <td>

                {{ peo["peo_statement"] }}

            </td>

        </tr>

    {% endfor %}

    </tbody>

</table>

{% endif %}

</body>

</html>

""")
    html_content = html_template.render(

        curriculum=curriculum,

        term_name=term_name,

        course_name=course_name,

        department_name=department_name,

        org_name=org_name,

        option=option,

        option_text=option_text,

        peos=peos,

        filtered_po_headers=filtered_po_headers,

        filtered_po_peo_mapping=filtered_po_peo_mapping,

        filtered_co_po_mapping=filtered_co_po_mapping

    )

    # ================================================================
    # GENERATE PDF USING PLAYWRIGHT
    # ================================================================

    with sync_playwright() as p:

        browser = p.chromium.launch(

            headless=True

        )

        page = browser.new_page(

            viewport={

                "width": 1400,

                "height": 900

            }

        )

        page.set_content(

            html_content,

            wait_until="networkidle"

        )
        pdf_bytes = page.pdf(

            format="A4",

            print_background=True,

            display_header_footer=True,

            prefer_css_page_size=True,

            margin={

                "top": "95px",

                "bottom": "55px",

                "left": "12mm",

                "right": "12mm"

            },

            header_template=f"""

<div style="
width:100%;
padding:0 20px;
box-sizing:border-box;
font-family:Arial, Helvetica, sans-serif;
">

    <div style="text-align:center;">

        <div style="
            font-size:18px;
            font-weight:bold;
            color:#4f7f82;
            line-height:22px;
        ">

            {org_name}

        </div>

        <div style="
            font-size:13px;
            font-weight:bold;
            color:#4f7f82;
            margin-top:2px;
        ">

            {department_name}

        </div>

    </div>

    <div style="
        margin-top:8px;
        border-top:1px solid #bdbdbd;
        width:100%;
    ">

    </div>

</div>

""",

            footer_template="""

<div style="
width:100%;
padding:0 20px;
box-sizing:border-box;
font-family:Arial, Helvetica, sans-serif;
font-size:9px;
">

    <div style="
        border-top:1px solid #bdbdbd;
        width:100%;
        margin-bottom:5px;
    ">

    </div>

    <table style="
        width:100%;
        border-collapse:collapse;
        font-size:9px;
    ">

        <tr>

            <td style="
                text-align:left;
            ">

                Powered by www.ioncudos.com

            </td>

            <td style="
                text-align:center;
            ">

                Generated Mapping Report

            </td>

            <td style="
                text-align:right;
            ">

                Page
                <span class="pageNumber"></span>
                /
                <span class="totalPages"></span>

            </td>

        </tr>

    </table>

</div>

"""

        )

        browser.close()
        return Response(

        content=pdf_bytes,

        media_type="application/pdf",

        headers={

            "Content-Disposition":
                "inline; filename=Mapping_Report.pdf"

        }

    )

@router.get("/export/doc/{academic_batch_id}/{semester_id}/{crs_id}")
def export_mapping_doc(
    academic_batch_id: int,
    semester_id: int,
    crs_id: int,
    option: str = "ALL",
    mapped_only: bool = False,
    db: Session = Depends(get_db)
):

    # ================================================================
    # FETCH COMPLETE REPORT
    # ================================================================

    report = mapping_report(
        academic_batch_id=academic_batch_id,
        semester_id=semester_id,
        crs_id=crs_id,
        db=db
    )

    # ================================================================
    # APPLY SAME FILTERING AS REACT UI
    # ================================================================

    filtered = filter_mapping_data(
        report=report,
        selected_option=option,
        mapped_only=mapped_only
    )

    peos = filtered["peos"]

    filtered_po_headers = filtered["filtered_po_headers"]

    filtered_po_peo_mapping = filtered["filtered_po_peo_mapping"]

    filtered_co_po_mapping = filtered["filtered_co_po_mapping"]

    # ================================================================
    # FETCH BASIC DETAILS
    # ================================================================

    batch = (
        db.query(IEMSAcademicBatch)
        .filter(
            IEMSAcademicBatch.academic_batch_id == academic_batch_id
        )
        .first()
    )

    curriculum = ""

    department_name = ""

    if batch:

        curriculum = batch.academic_batch_code

        dept = (
            db.query(IEMSDepartment)
            .filter(
                IEMSDepartment.dept_id == batch.dept_id
            )
            .first()
        )

        if dept:

            department_name = dept.dept_name

    semester = (
        db.query(IEMSemester)
        .filter(
            IEMSemester.semester_id == semester_id
        )
        .first()
    )

    term_name = ""

    if semester:

        term_name = semester.term_name

    course = (
        db.query(IEMSCourses)
        .filter(
            IEMSCourses.crs_id == crs_id
        )
        .first()
    )

    course_name = ""

    if course:

        course_name = (
            f"{course.crs_code} - "
            f"{course.crs_title}"
        )

    organisation = (
        db.query(IEMOrganisation)
        .first()
    )

    org_name = ""

    if organisation:

        org_name = organisation.org_name

    option_text = {
        "ALL": "All (POs & PSOs)",
        "PO": "Program Outcomes (POs)",
        "PSO": "Program Specific Outcomes (PSOs)"
    }.get(option, option)

    # ================================================================
    # CREATE DOCUMENT
    # ================================================================

    document = Document()

    section = document.sections[0]

    section.top_margin = Inches(0.45)

    section.bottom_margin = Inches(0.45)

    section.left_margin = Inches(0.40)

    section.right_margin = Inches(0.40)

    # ================================================================
    # DEFAULT FONT
    # ================================================================

    style = document.styles["Normal"]

    style.font.name = "Calibri"

    style.font.size = Pt(10)
    header = section.header

    header_para = header.paragraphs[0]

    header_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    org_run = header_para.add_run(
        org_name + "\n"
    )

    org_run.bold = True

    org_run.font.size = Pt(16)

    org_run.font.color.rgb = RGBColor(
        0,
        0,
        0
    )

    dept_run = header_para.add_run(
        department_name
    )

    dept_run.bold = True

    dept_run.font.size = Pt(11)

    dept_run.font.color.rgb = RGBColor(
        0,
        0,
        0
    )

    # ================================================================
    # HEADER BOTTOM BORDER
    # ================================================================

    pPr = header_para._element.get_or_add_pPr()

    pBdr = OxmlElement("w:pBdr")

    bottom = OxmlElement("w:bottom")

    bottom.set(qn("w:val"), "single")

    bottom.set(qn("w:sz"), "6")

    bottom.set(qn("w:space"), "1")

    bottom.set(qn("w:color"), "BDBDBD")

    pBdr.append(bottom)

    pPr.append(pBdr)

    # ================================================================
    # REPORT TITLE
    # ================================================================

    title = document.add_paragraph()

    title.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

    title_run = title.add_run(
        "Mapping Report"
    )

    title_run.bold = True

    title_run.font.size = Pt(18)

    title_run.font.color.rgb = RGBColor(
        79,
        127,
        130
    )

    document.add_paragraph()

    # ================================================================
    # INFORMATION TABLE
    # ================================================================
    info_table = document.add_table(
        rows=3,
        cols=2
    )

    info_table.style = "Table Grid"

    info_table.autofit = False

    info_table.columns[0].width = Inches(3.3)

    info_table.columns[1].width = Inches(3.3)

    info_table.cell(
        0,
        0
    ).text = f"Curriculum : {curriculum}"

    info_table.cell(
        0,
        1
    ).text = f"Term : {term_name}"

    info_table.cell(
        1,
        0
    ).text = f"Course : {course_name}"

    info_table.cell(
        1,
        1
    ).text = f"Option : {option_text}"

    info_table.cell(
        2,
        0
    ).text = f"Department : {department_name}"

    
    # ================================================================
    # FORMAT INFO TABLE
    # ================================================================

    for row in info_table.rows:

        for cell in row.cells:

            for para in cell.paragraphs:

                para.alignment = (
                    WD_PARAGRAPH_ALIGNMENT.LEFT
                )

                for run in para.runs:

                    run.font.size = Pt(10)

    document.add_paragraph()

    # ================================================================
    # PO -> PEO HEADING
    # ================================================================

    if filtered_po_peo_mapping:

        heading = document.add_paragraph()

        heading.alignment = (
            WD_PARAGRAPH_ALIGNMENT.LEFT
        )

        run = heading.add_run(
            "Program Outcomes (POs) to Program Educational Objectives (PEOs) Mapping"
        )

        run.bold = True

        run.font.size = Pt(13)

        run.font.color.rgb = RGBColor(
            79,
            127,
            130
        )

        document.add_paragraph()
        if filtered_po_peo_mapping:

         table = document.add_table(
            rows=1,
            cols=len(peos) + 1
        )

        table.style = "Table Grid"

        table.autofit = False

        # ------------------------------------------------------------
        # COLUMN WIDTHS
        # ------------------------------------------------------------

        table.columns[0].width = Inches(5.2)

        for i in range(1, len(table.columns)):

            table.columns[i].width = Inches(0.55)

        # ------------------------------------------------------------
        # HEADER ROW
        # ------------------------------------------------------------

        hdr = table.rows[0].cells

        hdr[0].text = (
            "Program Outcomes (POs) /\n"
            "Program Educational Objectives (PEOs)"
        )

        for i, peo in enumerate(peos):

            hdr[i + 1].text = peo["peo_reference"]

        # ------------------------------------------------------------
        # HEADER FORMAT
        # ------------------------------------------------------------

        for cell in hdr:

            for para in cell.paragraphs:

                para.alignment = (
                    WD_PARAGRAPH_ALIGNMENT.CENTER
                )

                for run in para.runs:

                    run.bold = True

                    run.font.size = Pt(9)

        # ------------------------------------------------------------
        # DATA ROWS
        # ------------------------------------------------------------

        for row in filtered_po_peo_mapping:

            row_cells = table.add_row().cells

            # --------------------------------------------------------
            # PO NAME
            # --------------------------------------------------------

            row_cells[0].text = row["po_name"]

            row_cells[0].paragraphs[0].alignment = (
                WD_PARAGRAPH_ALIGNMENT.LEFT
            )

            for run in row_cells[0].paragraphs[0].runs:

                run.font.size = Pt(9)

            # --------------------------------------------------------
            # PEO VALUES
            # --------------------------------------------------------

            for i, value in enumerate(row["values"]):

                cell = row_cells[i + 1]

                para = cell.paragraphs[0]

                para.alignment = (
                    WD_PARAGRAPH_ALIGNMENT.CENTER
                )

                if value.get("map_level"):

                    run = para.add_run(
                        str(value["map_level"])
                    )

                    run.bold = True

                    run.font.size = Pt(9)

                    justification = (
                        value.get("justification") or ""
                    ).strip()

                    if justification:

                        para.add_run("\n")

                        just_run = para.add_run(
                            justification
                        )

                        just_run.font.size = Pt(7)

                        just_run.font.italic = True

                else:

                    para.add_run("")

        # ------------------------------------------------------------
        # TABLE CELL ALIGNMENT
        # ------------------------------------------------------------

        for row in table.rows:

            for col_index, cell in enumerate(row.cells):

                for para in cell.paragraphs:

                    if col_index == 0:

                        para.alignment = (
                            WD_PARAGRAPH_ALIGNMENT.LEFT
                        )

                    else:

                        para.alignment = (
                            WD_PARAGRAPH_ALIGNMENT.CENTER
                        )

        document.add_paragraph()
    if filtered_co_po_mapping:

        heading = document.add_paragraph()

        heading.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

        run = heading.add_run(
            "Mapping of Course Outcomes (COs) with Program Outcomes (POs)"
        )

        run.bold = True

        run.font.size = Pt(13)

        run.font.color.rgb = RGBColor(
            79,
            127,
            130
        )

        document.add_paragraph()

        # ============================================================
        # CREATE TABLE
        # ============================================================

        table = document.add_table(
            rows=1,
            cols=len(filtered_po_headers) + 1
        )

        table.style = "Table Grid"

        table.autofit = False

        # ============================================================
        # COLUMN WIDTHS
        # ============================================================

        table.columns[0].width = Inches(5.4)

        for i in range(1, len(table.columns)):

            table.columns[i].width = Inches(0.45)

        # ============================================================
        # HEADER ROW
        # ============================================================

        hdr = table.rows[0].cells

        hdr[0].text = (
            "Course Outcomes (COs) /\n"
            "Program Outcomes (POs)"
        )

        for i, po in enumerate(filtered_po_headers):

            hdr[i + 1].text = po["po_reference"]

        # ============================================================
        # HEADER STYLE
        # ============================================================

        for cell in hdr:

            for para in cell.paragraphs:

                para.alignment = (
                    WD_PARAGRAPH_ALIGNMENT.CENTER
                )

                for run in para.runs:

                    run.bold = True

                    run.font.size = Pt(9)
    # ================================================================
    # CO -> PO DATA ROWS
    # ================================================================

    for row in filtered_co_po_mapping:

        row_cells = table.add_row().cells

        # ------------------------------------------------------------
        # CO STATEMENT
        # ------------------------------------------------------------

        row_cells[0].text = row["clo_statement"]

        row_cells[0].paragraphs[0].alignment = (
            WD_PARAGRAPH_ALIGNMENT.LEFT
        )

        for run in row_cells[0].paragraphs[0].runs:

            run.font.size = Pt(9)

        # ------------------------------------------------------------
        # MAPPING VALUES
        # ------------------------------------------------------------

        for i, value in enumerate(row["values"]):

            cell = row_cells[i + 1]

            para = cell.paragraphs[0]

            para.alignment = (
                WD_PARAGRAPH_ALIGNMENT.CENTER
            )

            if value.get("map_level"):

                # Mapping Level
                map_run = para.add_run(
                    str(value["map_level"])
                )

                map_run.bold = True

                map_run.font.size = Pt(9)

                # Justification
                justification = (
                    value.get("justification") or ""
                ).strip()

                if justification:

                    para.add_run("\n")

                    just_run = para.add_run(
                        justification
                    )

                    just_run.font.size = Pt(7)

                    just_run.italic = True

            else:

                para.add_run("")

        # ------------------------------------------------------------
        # VERTICAL ALIGNMENT
        # ------------------------------------------------------------

        for cell in row_cells:

            tcPr = cell._tc.get_or_add_tcPr()

            vAlign = OxmlElement("w:vAlign")

            vAlign.set(
                qn("w:val"),
                "center"
            )

            tcPr.append(vAlign)

    # ================================================================
    # FORMAT COMPLETE TABLE
    # ================================================================

    for row in table.rows:

        for col_index, cell in enumerate(row.cells):

            for para in cell.paragraphs:

                if col_index == 0:

                    para.alignment = (
                        WD_PARAGRAPH_ALIGNMENT.LEFT
                    )

                else:

                    para.alignment = (
                        WD_PARAGRAPH_ALIGNMENT.CENTER
                    )

                for run in para.runs:

                    run.font.name = "Calibri"

                    if col_index == 0:

                        run.font.size = Pt(9)

                    else:

                        run.font.size = Pt(8)

    document.add_paragraph()
    if peos:

        heading = document.add_paragraph()

        heading.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

        run = heading.add_run(
            "Program Educational Outcomes (PEOs)"
        )

        run.bold = True

        run.font.size = Pt(13)

        run.font.color.rgb = RGBColor(
            79,
            127,
            130
        )

        document.add_paragraph()

        peo_table = document.add_table(
            rows=1,
            cols=2
        )

        peo_table.style = "Table Grid"

        peo_table.autofit = False

        peo_table.columns[0].width = Inches(1.2)

        peo_table.columns[1].width = Inches(5.8)

        # ------------------------------------------------------------
        # HEADER
        # ------------------------------------------------------------

        hdr = peo_table.rows[0].cells

        hdr[0].text = "PEO"

        hdr[1].text = "Description"

        for cell in hdr:

            for para in cell.paragraphs:

                para.alignment = (
                    WD_PARAGRAPH_ALIGNMENT.CENTER
                )

                for run in para.runs:

                    run.bold = True

                    run.font.size = Pt(10)

        # ------------------------------------------------------------
        # PEO DATA
        # ------------------------------------------------------------

        for peo in peos:

            row = peo_table.add_row().cells

            row[0].text = peo["peo_reference"]

            row[1].text = peo["peo_statement"]

            row[0].paragraphs[0].alignment = (
                WD_PARAGRAPH_ALIGNMENT.CENTER
            )

            row[1].paragraphs[0].alignment = (
                WD_PARAGRAPH_ALIGNMENT.LEFT
            )

            for cell in row:

                for para in cell.paragraphs:

                    for run in para.runs:

                        run.font.size = Pt(9)

        document.add_paragraph()

    # ================================================================
    # FOOTER
    # ================================================================

    footer = section.footer

    footer_para = footer.paragraphs[0]

    footer_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    footer_run = footer_para.add_run(
        "Powered by www.ioncudos.com"
    )

    footer_run.font.size = Pt(9)

    footer_run.font.italic = True

    footer_run.font.color.rgb = RGBColor(
        120,
        120,
        120
    )

    # ================================================================
    # SAVE DOCUMENT
    # ================================================================

    output = BytesIO()

    document.save(output)

    output.seek(0)

    # ================================================================
    # RETURN DOCUMENT
    # ================================================================

    return StreamingResponse(

        output,

        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",

        headers={

            "Content-Disposition":
                "attachment; filename=Mapping_Report.docx"

        }

    )

    
