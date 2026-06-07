from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session
from sqlalchemy import text
from jinja2 import Template
from playwright.sync_api import sync_playwright
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.shared import OxmlElement, qn
from fastapi.responses import StreamingResponse
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from app.core.database import get_db
from app.db.models import (
    CudosDeptMissionMap,
    CudosDeptMissionElementMap,
    IEMSDepartment,
    IEMOrganisation
)

from io import BytesIO
import os
from docx.oxml import parse_xml
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)

router = APIRouter()


# =========================================================
# PDF HEADER + FOOTER
# =========================================================
def draw_header_footer(
    canvas,
    doc,
    org_name,
    dept_name,
    year
):
    canvas.saveState()

    width, height = A4

    # ================= TOP LINE =================
    canvas.setStrokeColor(colors.black)
    canvas.setLineWidth(0.7)

    canvas.line(
        15 * mm,
        height - 15 * mm,
        width - 15 * mm,
        height - 15 * mm
    )

    # ================= HEADER =================
    canvas.setFont("Helvetica-Bold", 16)

    canvas.drawCentredString(
        width / 2,
        height - 24 * mm,
        org_name
    )

    canvas.setFont("Helvetica", 11)

    canvas.drawCentredString(
        width / 2,
        height - 31 * mm,
        dept_name
    )

    canvas.drawCentredString(
        width / 2,
        height - 37 * mm,
        f"Year : {year}"
    )

    canvas.setFont("Helvetica-Bold", 12)

    canvas.drawCentredString(
        width / 2,
        height - 44 * mm,
        "Department Vision & Mission Report"
    )

    # ================= HEADER BOTTOM LINE =================
    canvas.line(
        15 * mm,
        height - 48 * mm,
        width - 15 * mm,
        height - 48 * mm
    )

    # ================= FOOTER LINE =================
    canvas.line(
        15 * mm,
        18 * mm,
        width - 15 * mm,
        18 * mm
    )

    # ================= FOOTER =================
    canvas.setFont("Helvetica", 9)

    canvas.drawString(
        18 * mm,
        10 * mm,
        "Powered by incidos.com"
    )

    canvas.drawRightString(
        width - 18 * mm,
        10 * mm,
        f"Page {canvas.getPageNumber()}"
    )

    canvas.restoreState()


# =========================================================
# GET DEPARTMENTS
# =========================================================
@router.get("/departments")
def get_departments(db: Session = Depends(get_db)):
    data = db.query(IEMSDepartment).all()

    return [
        {
            "dept_id": d.dept_id,
            "dept_name": d.dept_name
        }
        for d in data
    ]


# =========================================================
# GET REPORT
# =========================================================
@router.get("/report")
def get_report(
    dept_id: int,
    year: str,
    db: Session = Depends(get_db)
):

    main = db.query(CudosDeptMissionMap).filter(
        CudosDeptMissionMap.dept_id == dept_id,
        CudosDeptMissionMap.year == year
    ).first()

    if not main:
        return {
            "vision": "",
            "mission": "",
            "mission_elements": [],
            "is_valid": False
        }

    elements = db.query(
        CudosDeptMissionElementMap
    ).filter(
        CudosDeptMissionElementMap.map_id == main.map_id
    ).all()

    return {
        "vision": main.dept_vision or "",
        "mission": main.dept_mission or "",
        "mission_elements": [
            e.dept_me for e in elements
        ],
        "is_valid": True
    }

# =========================================================
# EXPORT PDF
# =========================================================
@router.get("/export/pdf")
def export_pdf(
    dept_id: int,
    year: str,
    db: Session = Depends(get_db)
):

    data = get_report(dept_id, year, db)

    organisation = db.query(IEMOrganisation).first()

    org_name = "Organisation"
    org_logo = ""

    if organisation:
        org_name = organisation.org_name or "Organisation"

        if organisation.profile_image:
            org_logo = (
                f"http://localhost:8000/uploads/org/"
                f"{organisation.profile_image}"
            )

    dept_query = text("""
        SELECT dept_name
        FROM iems_department
        WHERE dept_id = :dept_id
    """)

    dept_result = db.execute(
        dept_query,
        {"dept_id": dept_id}
    ).mappings().first()

    dept_name = (
        dept_result["dept_name"]
        if dept_result else ""
    )

    # =====================================================
    # HTML TEMPLATE
    # =====================================================
    html_template = Template("""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">

<style>

body{
    font-family: Arial, sans-serif;
    margin:0;
    padding:0;
    font-size:10px;
    color:#000;
}

.page-content{
    padding:0;
}

/* ================= MAIN TITLE ================= */

.section-heading{
    font-size:13px;
    font-weight:700;
    color:#4f7f82;
    margin-bottom:10px;
}

/* ================= TABLE ================= */

table{
    width:100%;
    border-collapse:collapse;
    font-size:10px;
}

th, td{
    border:1px solid #d4d4d4;
    padding:7px;
    vertical-align:top;
    color:#000;
}

thead{
    display:table-header-group;
}

tr{
    page-break-inside:avoid;
}

/* ================= INFO TABLE ================= */

.info-table td:first-child{
    width:140px;
    font-weight:600;
    background:#f7f7f7;
    color:#4f7f82;
}

/* ================= SECTION TITLE ================= */

.section-title{
    font-size:11px;
    font-weight:700;
    color:#4f7f82;
    margin-top:16px;
    margin-bottom:6px;
}

/* ================= STATEMENT HEADER ================= */

.statement-header{
    background:#f7f7f7;
    text-align:center;
    font-weight:700;
    color:#4f7f82;
    font-size:10px;
}

/* ================= MISSION TABLE ================= */

.mission-table th{
    background:#f7f7f7;
    text-align:center;
    font-weight:700;
    color:#4f7f82;
}

.mission-table td:first-child{
    width:90px;
    text-align:center;
}

/* ================= CONTENT ================= */

.content-text{
    line-height:18px;
    text-align:justify;
    font-size:10px;
    color:#000;
}

</style>
</head>

<body>

<div class="page-content">

    <!-- TITLE -->

    <div class="section-heading">
        Department Vision & Mission Report
    </div>

    <!-- INFO -->

    <table class="info-table">
        <tr>
            <td>Department</td>
            <td>{{ dept_name }}</td>

            <td style="
                width:90px;
                font-weight:600;
                background:#f7f7f7;
                color:#4f7f82;
            ">
                Year
            </td>

            <td style="width:100px;">
                {{ year }}
            </td>
        </tr>
    </table>

    <!-- VISION -->

    <div class="section-title">
        Department Vision
    </div>

    <table>
        <tr>
            <td class="statement-header">
                Department Vision Statement
            </td>
        </tr>

        <tr>
            <td class="content-text">
                {{ vision or '--' }}
            </td>
        </tr>
    </table>

    <!-- MISSION -->

    <div class="section-title">
        Department Mission
    </div>

    <table>
        <tr>
            <td class="statement-header">
                Department Mission Statement
            </td>
        </tr>

        <tr>
            <td class="content-text">
                {{ mission or '--' }}
            </td>
        </tr>
    </table>

    <!-- MISSION ELEMENTS -->

    <div class="section-title">
        Department Mission Elements
    </div>

    <table class="mission-table">

        <thead>
            <tr>
                <th style="width:90px;">
                    Sl No.
                </th>

                <th>
                    Department Mission Elements
                </th>
            </tr>
        </thead>

        <tbody>

        {% for item in mission_elements %}
        <tr>
            <td>
                ME {{ loop.index }}
            </td>

            <td class="content-text">
                {{ item }}
            </td>
        </tr>
        {% endfor %}

        </tbody>

    </table>

</div>

</body>
</html>
""")

    html_content = html_template.render(
        dept_name=dept_name,
        year=year,
        vision=data["vision"],
        mission=data["mission"],
        mission_elements=data["mission_elements"]
    )

    # =====================================================
    # PLAYWRIGHT PDF
    # =====================================================
    with sync_playwright() as p:

        browser = p.chromium.launch()

        page = browser.new_page()

        page.set_content(
            html_content,
            wait_until="networkidle"
        )

        pdf_bytes = page.pdf(
            format="A4",
            print_background=True,

            margin={
                "top": "95px",
                "bottom": "40px",
                "left": "12mm",
                "right": "12mm"
            },

            display_header_footer=True,

            # ================= HEADER =================
            header_template=f"""
<div style="
    width:100%;
    padding:0 12px;
    font-family:Arial;
">

<table style="
    width:100%;
    border-collapse:collapse;
">

<tr>

<td style="
    width:15%;
    text-align:left;
">

{
f'<img src="{org_logo}" style="height:50px;">'
if org_logo else ''
}

</td>

<td style="
    width:70%;
    text-align:center;
">

<div style="
    font-size:16px;
    font-weight:bold;
    color:#4f7f82;
">
{org_name}
</div>

<div style="
    font-size:11px;
    color:#4f7f82;
    margin-top:2px;
">
{dept_name}
</div>

<div style="
    font-size:11px;
    font-weight:bold;
    color:#4f7f82;
    margin-top:3px;
">
Department Vision & Mission Report
</div>

</td>

<td style="width:15%;">
</td>

</tr>

</table>

<div style="
    border-bottom:1px solid #cfcfcf;
    margin-top:8px;
"></div>

</div>
""",

            # ================= FOOTER =================
            footer_template="""
<div style="
    width:100%;
    font-size:8px;
    padding:0 12px;
">

<div style="
    border-top:1px solid #cfcfcf;
    padding-top:5px;
    width:100%;
    display:flex;
    justify-content:space-between;
    color:#4f7f82;
">

<span>
Powered by www.incidos.com
</span>

<span>
Page
<span class="pageNumber"></span>
of
<span class="totalPages"></span>
</span>

</div>

</div>
"""
        )

        browser.close()

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
            "inline; filename=department_report.pdf"
        }
    )

@router.get("/export/doc")
def export_doc(
    dept_id: int,
    year: str,
    db: Session = Depends(get_db)
):

    data = get_report(dept_id, year, db)

    organisation = db.query(IEMOrganisation).first()

    org_name = (
        organisation.org_name
        if organisation else "Organisation"
    )

    org_logo = None

    if organisation and organisation.profile_image:
        logo_path = os.path.join(
            "uploads",
            "org",
            organisation.profile_image
        )

        if os.path.exists(logo_path):
            org_logo = logo_path

    dept_result = db.execute(text("""
        SELECT dept_name
        FROM iems_department
        WHERE dept_id = :dept_id
    """), {
        "dept_id": dept_id
    }).mappings().first()

    dept_name = (
        dept_result["dept_name"]
        if dept_result else ""
    )

    document = Document()

    section = document.sections[0]

    section.top_margin = Inches(1.1)
    section.bottom_margin = Inches(0.6)
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)

    # ==================================================
    # HEADER (REPEATS ON EVERY PAGE)
    # ==================================================
    header = section.header

    header_table = header.add_table(
        rows=1,
        cols=3,
        width=Inches(7)
    )

    header_table.autofit = False

    header_table.columns[0].width = Inches(1.1)
    header_table.columns[1].width = Inches(5.5)
    header_table.columns[2].width = Inches(1.1)

    row = header_table.rows[0]

    # LOGO
    if org_logo:
        para = row.cells[0].paragraphs[0]
        para.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

        run = para.add_run()
        run.add_picture(
            org_logo,
            width=Inches(0.7)
        )

    # CENTER HEADER
    center_para = row.cells[1].paragraphs[0]
    center_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    run = center_para.add_run(org_name)
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0, 0, 0)

    center_para.add_run("\n")

    run = center_para.add_run(dept_name)
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0, 0, 0)

    center_para.add_run("\n")

    run = center_para.add_run(
        "Department Vision & Mission Report"
    )
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(0, 0, 0)

    # HEADER LINE
    p = header.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)

    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "808080")

    border.append(bottom)
    p._element.get_or_add_pPr().append(border)

    # ==================================================
    # INFO TABLE
    # ==================================================
    info_table = document.add_table(
        rows=1,
        cols=4
    )

    info_table.style = "Table Grid"

    row = info_table.rows[0].cells

    row[0].text = "Department"
    row[1].text = dept_name
    row[2].text = "Year"
    row[3].text = str(year)

    for i in [0, 2]:
        run = row[i].paragraphs[0].runs[0]
        run.bold = True
        run.font.size = Pt(9)

    for i in [1, 3]:
        row[i].paragraphs[0].runs[0].font.size = Pt(9)

    document.add_paragraph()

    # ==================================================
    # HEADING FUNCTION
    # ==================================================
    def add_heading(title):

        p = document.add_paragraph()

        run = p.add_run(title)
        run.bold = True
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(
            79, 127, 130
        )

    # ==================================================
    # VISION
    # ==================================================
    add_heading("Department Vision")

    table = document.add_table(
        rows=2,
        cols=1
    )

    table.style = "Table Grid"

    p = table.cell(0, 0).paragraphs[0]
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    run = p.add_run(
        "Department Vision Statement"
    )

    run.bold = True
    run.font.size = Pt(9)

    p = table.cell(1, 0).paragraphs[0]

    run = p.add_run(
        data["vision"] or "--"
    )

    run.font.size = Pt(9)

    document.add_paragraph()

    # ==================================================
    # MISSION
    # ==================================================
    add_heading("Department Mission")

    table = document.add_table(
        rows=2,
        cols=1
    )

    table.style = "Table Grid"

    p = table.cell(0, 0).paragraphs[0]
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    run = p.add_run(
        "Department Mission Statement"
    )

    run.bold = True
    run.font.size = Pt(9)

    p = table.cell(1, 0).paragraphs[0]

    run = p.add_run(
        data["mission"] or "--"
    )

    run.font.size = Pt(9)

    document.add_paragraph()

    # ==================================================
    # MISSION ELEMENTS
    # ==================================================
    add_heading(
        "Department Mission Elements"
    )

    table = document.add_table(
        rows=1,
        cols=2
    )

    table.style = "Table Grid"

    hdr = table.rows[0].cells

    hdr[0].text = "Sl No."
    hdr[1].text = (
        "Department Mission Elements"
    )

    for cell in hdr:
        para = cell.paragraphs[0]
        para.alignment = (
            WD_PARAGRAPH_ALIGNMENT.CENTER
        )

        run = para.runs[0]
        run.bold = True
        run.font.size = Pt(9)

    for index, item in enumerate(
        data["mission_elements"]
    ):

        row = table.add_row().cells

        p1 = row[0].paragraphs[0]
        p1.alignment = (
            WD_PARAGRAPH_ALIGNMENT.CENTER
        )

        r1 = p1.add_run(
            f"ME {index + 1}"
        )

        r1.font.size = Pt(9)

        p2 = row[1].paragraphs[0]

        r2 = p2.add_run(item)
        r2.font.size = Pt(9)

    # ==================================================
    # FOOTER
    # ==================================================
    footer = section.footer

    p = footer.paragraphs[0]

    border = OxmlElement("w:pBdr")
    top = OxmlElement("w:top")

    top.set(qn("w:val"), "single")
    top.set(qn("w:sz"), "8")
    top.set(qn("w:space"), "1")
    top.set(qn("w:color"), "808080")

    border.append(top)

    p._element.get_or_add_pPr().append(
        border
    )

    p.alignment = (
        WD_PARAGRAPH_ALIGNMENT.LEFT
    )

    run = p.add_run(
        "Powered by www.incidos.com"
    )

    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(
        0, 0, 0
    )

    # ==================================================
    # DOWNLOAD DOCX
    # ==================================================
    file_stream = BytesIO()

    document.save(file_stream)

    file_stream.seek(0)

    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={
            "Content-Disposition":
            "attachment; filename=department_report.docx"
        }
    )