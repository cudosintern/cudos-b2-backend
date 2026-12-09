from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import text
from jinja2 import Template
from playwright.sync_api import sync_playwright

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.shared import Inches
from docx.enum.section import WD_SECTION
from fastapi.staticfiles import StaticFiles
import base64
from docx.oxml.shared import OxmlElement, qn
from docx.oxml.ns import qn

from io import BytesIO

import os

from app.db.models import IEMOrganisation
from app.db.models import (
    IEMSDepartment,
    IEMSAcademicBatch,
    CudosDeptMissionMap,
    CudosDeptMissionElementMap,
    BloomLevel,
    PO,
    CudosPeo,
    CudosAttendeesNotes
)

from app.api.v1.cudo_module.reports.department_curriculum_details_list.schema import (
    CurriculumDropdownResponse,
    DepartmentCurriculumResponse
)

from typing import List


router = APIRouter()


# =========================================================
# DROPDOWN API
# =========================================================

@router.get(
    "/dropdown"
)
def get_curriculum_dropdown(
    db: Session = Depends(get_db)
):

    batches = (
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

    grouped_response = {}

    for batch in batches:

        dept_name = batch.dept_name or "Others"

        if dept_name not in grouped_response:
            grouped_response[dept_name] = []

        grouped_response[dept_name].append({
            "academic_batch_id": batch.academic_batch_id,
            "curriculum_name": batch.academic_batch_code
        })

    response = []

    for dept_name, curriculum_list in grouped_response.items():

        response.append({
            "department_name": dept_name,
            "curriculums": curriculum_list
        })

    return response


# =========================================================
# DETAILS API
# =========================================================

@router.get(
    "/details/{academic_batch_id}",
    response_model=DepartmentCurriculumResponse
)
def get_department_curriculum_details(
    academic_batch_id: int,
    db: Session = Depends(get_db)
):

    batch = (
        db.query(IEMSAcademicBatch)
        .filter(
            IEMSAcademicBatch.academic_batch_id
            == academic_batch_id
        )
        .first()
    )

    if not batch:
        return {}

    dept_id = batch.dept_id

    # =====================================================
    # VISION + MISSION
    # =====================================================

    mission_data = (
        db.query(CudosDeptMissionMap)
        .filter(
            CudosDeptMissionMap.dept_id == dept_id
        )
        .order_by(
            CudosDeptMissionMap.map_id.desc()
        )
        .first()
    )

    vision = ""
    mission = []

    if mission_data:

        vision = mission_data.dept_vision or ""

        if mission_data.dept_mission:

            mission = [
                item.strip()
                for item in mission_data.dept_mission.split("\n")
                if item.strip()
            ]

    # =====================================================
    # MISSION ELEMENTS
    # =====================================================

    mission_elements = (
        db.query(CudosDeptMissionElementMap)
        .filter(
            CudosDeptMissionElementMap.dept_id == dept_id
        )
        .all()
    )

    mission_elements_response = [
        item.dept_me
        for item in mission_elements
    ]

    # =====================================================
    # PEO
    # =====================================================

    peos = (
        db.query(CudosPeo)
        .filter(
            CudosPeo.academic_batch_id
            == academic_batch_id
        )
        .all()
    )

    peo_response = [
        item.peo_statement
        for item in peos
    ]

    # =====================================================
    # ATTENDEES
    # =====================================================

    attendees_data = (
        db.query(CudosAttendeesNotes)
        .filter(
            CudosAttendeesNotes.academic_batch_id
            == academic_batch_id
        )
        .first()
    )

    attendees = ""
    meeting_notes = ""

    if attendees_data:

        attendees = attendees_data.attendees_name or ""

        meeting_notes = attendees_data.attendees_notes or ""

    # =====================================================
    # PROGRAM OUTCOMES
    # =====================================================

    pos = (
        db.query(PO)
        .filter(
            PO.academic_batch_id
            == academic_batch_id
        )
        .all()
    )

    po_response = []

    for item in pos:

        po_response.append({
            "code": item.po_code,
            "text": item.po_statement
        })

    # =====================================================
    # BLOOMS
    # =====================================================

    blooms = db.query(BloomLevel).all()

    bloom_response = []

    for index, item in enumerate(blooms):

        bloom_response.append({
            "no": index + 1,
            "level": item.level,
            "characteristics": item.description,
            "verbs": item.bloom_actionverbs
        })

    # =====================================================
    # FINAL RESPONSE
    # =====================================================

    return {

        "curriculum_name": batch.academic_batch_code,

        "vision": vision,

        "mission": mission,

        "mission_elements": mission_elements_response,

        "peos": peo_response,

        "attendees": attendees,

        "meeting_notes": meeting_notes,

        "pos": po_response,

        "blooms": bloom_response
    }

@router.get("/export/pdf/{academic_batch_id}")
def export_pdf(
    academic_batch_id: int,
    db: Session = Depends(get_db)
):

    data = get_department_curriculum_details(
        academic_batch_id,
        db
    )

    batch = (
        db.query(IEMSAcademicBatch)
        .filter(
            IEMSAcademicBatch.academic_batch_id
            == academic_batch_id
        )
        .first()
    )

    if not batch:
        return {}

    dept = (
        db.query(IEMSDepartment)
        .filter(
            IEMSDepartment.dept_id == batch.dept_id
        )
        .first()
    )

    organisation = db.query(IEMOrganisation).first()

    org_name = "Organisation"

    if organisation and organisation.org_name:
        org_name = organisation.org_name

    dept_name = dept.dept_name if dept else ""

    # =====================================================
    # LOGO TO BASE64
    # =====================================================

    org_logo = ""

    if organisation and organisation.profile_image:

        image_path = os.path.join(
            "uploads",
            "org",
            organisation.profile_image
        )

        if os.path.exists(image_path):

            with open(image_path, "rb") as image_file:

                encoded = base64.b64encode(
                    image_file.read()
                ).decode("utf-8")

                ext = organisation.profile_image.split(".")[-1]

                org_logo = (
                    f"data:image/{ext};base64,{encoded}"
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
    font-family:Arial;
    font-size:10px;
    color:#000;
    margin:0;
    padding:0;
}

table{
    width:100%;
    border-collapse:collapse;
    margin-top:8px;
}

th, td{
    border:1px solid #d4d4d4;
    padding:7px;
    vertical-align:top;
}

th{
    background:#f7f7f7;
}

.section-title{
    font-size:12px;
    font-weight:bold;
    color:#4f7f82;
    margin-top:18px;
    margin-bottom:5px;
}

.statement-header{
    background:#f7f7f7;
    text-align:center;
    font-weight:bold;
    color:#4f7f82;
}

.content{
    line-height:18px;
    text-align:justify;
}

.heading{
    font-size:14px;
    font-weight:bold;
    color:#4f7f82;
    margin-bottom:10px;
    margin-top:0;
}

</style>

</head>

<body>

<div class="heading">
Department / Curriculum (Regulation) Details List
</div>

<table>

<tr>

<td style="width:180px;font-weight:bold;background:#f7f7f7;">
Curriculum
</td>

<td>
{{ curriculum_name }}
</td>

</tr>

</table>

<!-- VISION -->

{% if vision %}

<div class="section-title">
Vision
</div>

<table>

<tr>
<td class="statement-header">
Vision Statement
</td>
</tr>

<tr>
<td class="content">
{{ vision }}
</td>
</tr>

</table>

{% endif %}

<!-- MISSION -->

{% if mission %}

<div class="section-title">
Mission
</div>

<table>

<tr>
<td class="statement-header">
Mission Statement
</td>
</tr>

<tr>
<td class="content">

{% for item in mission %}

<div style="margin-bottom:5px;">
{{ loop.index }}. {{ item }}
</div>

{% endfor %}

</td>
</tr>

</table>

{% endif %}

<!-- MISSION ELEMENTS -->

{% if mission_elements %}

<div class="section-title">
Mission Elements
</div>

<table>

<thead>

<tr>

<th style="width:120px;">
Sl No.
</th>

<th>
Mission Element
</th>

</tr>

</thead>

<tbody>

{% for item in mission_elements %}

<tr>

<td>
ME {{ loop.index }}
</td>

<td class="content">
{{ item }}
</td>

</tr>

{% endfor %}

</tbody>

</table>

{% endif %}

<!-- PEOS -->

{% if peos %}

<div class="section-title">
Program Educational Objectives
</div>

<table>

<thead>

<tr>

<th style="width:120px;">
PEO
</th>

<th>
Statement
</th>

</tr>

</thead>

<tbody>

{% for item in peos %}

<tr>

<td>
PEO {{ loop.index }}
</td>

<td class="content">
{{ item }}
</td>

</tr>

{% endfor %}

</tbody>

</table>

{% endif %}

<!-- ATTENDEES -->

{% if attendees %}

<div class="section-title">
Attendees Name
</div>

<table>

<tr>

<td class="content">
{{ attendees }}
</td>

</tr>

</table>

{% endif %}

<!-- MEETING NOTES -->

{% if meeting_notes %}

<div class="section-title">
Meeting Notes
</div>

<table>

<tr>

<td class="content">
{{ meeting_notes }}
</td>

</tr>

</table>

{% endif %}

<!-- PROGRAM OUTCOMES -->

{% if pos %}

<div class="section-title">
Program Outcomes
</div>

<table>

<thead>

<tr>

<th style="width:120px;">
Code
</th>

<th>
Statement
</th>

</tr>

</thead>

<tbody>

{% for item in pos %}

<tr>

<td>
{{ item.code }}
</td>

<td class="content">
{{ item.text }}
</td>

</tr>

{% endfor %}

</tbody>

</table>

{% endif %}

<!-- BLOOMS -->

{% if blooms %}

<div class="section-title">
Bloom's Level Taxonomy
</div>

<table>

<thead>

<tr>

<th style="width:70px;">
Sr. No.
</th>

<th style="width:120px;">
Level
</th>

<th>
Characteristics
</th>

<th>
Verbs
</th>

</tr>

</thead>

<tbody>

{% for item in blooms %}

<tr>

<td>
{{ item.no }}
</td>

<td>
{{ item.level }}
</td>

<td class="content">
{{ item.characteristics }}
</td>

<td class="content">
{{ item.verbs }}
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

        curriculum_name=data["curriculum_name"],

        vision=data["vision"],

        mission=data["mission"],

        mission_elements=data["mission_elements"],

        peos=data["peos"],

        attendees=data["attendees"],

        meeting_notes=data["meeting_notes"],

        pos=data["pos"],

        blooms=data["blooms"]
    )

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

            display_header_footer=True,

            margin={
                "top": "100px",
                "bottom": "50px",
                "left": "12mm",
                "right": "12mm"
            },

            # =================================================
            # HEADER
            # =================================================

            header_template=f"""

<div style="
    width:100%;
    padding:0 10px;
    font-family:Arial;
">

<table style="
    width:100%;
    border-collapse:collapse;
    border:none;
">

<tr>

<td style="
    width:18%;
    border:none;
    text-align:left;
    vertical-align:middle;
">

{
f'<img src="{org_logo}" style="height:60px;width:auto;">'
if org_logo else ''
}

</td>

<td style="
    width:64%;
    border:none;
    text-align:center;
    vertical-align:middle;
">

<div style="
    font-size:17px;
    font-weight:bold;
    color:#4f7f82;
">
{org_name}
</div>

<div style="
    font-size:11px;
    margin-top:3px;
    color:#4f7f82;
">
{dept_name}
</div>

<div style="
    font-size:11px;
    font-weight:bold;
    margin-top:4px;
    color:#4f7f82;
">
Department / Curriculum Details
</div>

</td>

<td style="
    width:18%;
    border:none;
">
</td>

</tr>

</table>

<div style="
    width:100%;
    border-bottom:1px solid #cfcfcf;
    margin-top:8px;
"></div>

</div>

""",

            # =================================================
            # FOOTER
            # =================================================

            footer_template="""

<div style="
    width:100%;
    padding:0 10px;
    font-size:8px;
    font-family:Arial;
">

<div style="
    width:100%;
    border-top:1px solid #cfcfcf;
    padding-top:5px;
    color:#4f7f82;
">

<table style="
    width:100%;
    border:none;
    border-collapse:collapse;
">

<tr>

<td style="
    border:none;
    text-align:left;
    font-size:8px;
">
Powered by www.incidos.com
</td>

<td style="
    border:none;
    text-align:right;
    font-size:8px;
">
Page <span class="pageNumber"></span>
of
<span class="totalPages"></span>
</td>

</tr>

</table>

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
            "inline; filename=department_curriculum_details.pdf"
        }
    )

@router.get("/export/doc/{academic_batch_id}")
def export_doc(
    academic_batch_id: int,
    db: Session = Depends(get_db)
):

    data = get_department_curriculum_details(
        academic_batch_id,
        db
    )

    batch = (
        db.query(IEMSAcademicBatch)
        .filter(
            IEMSAcademicBatch.academic_batch_id
            == academic_batch_id
        )
        .first()
    )

    if not batch:
        return {}

    dept = (
        db.query(IEMSDepartment)
        .filter(
            IEMSDepartment.dept_id == batch.dept_id
        )
        .first()
    )

    organisation = db.query(IEMOrganisation).first()

    org_name = (
        organisation.org_name
        if organisation and organisation.org_name
        else "Organisation"
    )

    dept_name = dept.dept_name if dept else ""

    document = Document()

    section = document.sections[0]

    # =====================================================
    # PAGE MARGIN
    # =====================================================

    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.5)
    section.right_margin = Inches(0.5)

    # =====================================================
    # HEADER
    # =====================================================

    header = section.header

    header_para = header.paragraphs[0]
    header_para.text = ""

    header_table = header.add_table(
        rows=1,
        cols=2,
        width=Inches(7)
    )

    header_table.autofit = False

    header_table.columns[0].width = Inches(1.0)
    header_table.columns[1].width = Inches(6.0)

    # REMOVE TABLE BORDER

    tbl = header_table._tbl
    tblPr = tbl.tblPr

    borders = OxmlElement('w:tblBorders')

    for border_name in [
        'top',
        'left',
        'bottom',
        'right',
        'insideH',
        'insideV'
    ]:

        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'nil')
        borders.append(border)

    tblPr.append(borders)

    left_cell = header_table.cell(0, 0)
    right_cell = header_table.cell(0, 1)

    # =====================================================
    # LOGO
    # =====================================================

    if organisation and organisation.profile_image:

        image_path = os.path.join(
            "uploads",
            "org",
            organisation.profile_image
        )

        if os.path.exists(image_path):

            paragraph = left_cell.paragraphs[0]

            paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

            run = paragraph.add_run()

            run.add_picture(
                image_path,
                width=Inches(0.75)
            )

    # =====================================================
    # HEADER TEXT
    # =====================================================

    p = right_cell.paragraphs[0]

    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    # ORGANISATION NAME

    run = p.add_run(f"{org_name}\n")

    run.bold = True
    run.font.size = Pt(15)
    run.font.color.rgb = RGBColor(79, 127, 130)

    # DEPARTMENT NAME

    run = p.add_run(f"{dept_name}\n")

    run.bold = True
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(79, 127, 130)

    # REPORT TITLE

    run = p.add_run(
        "Department / Curriculum Details"
    )

    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(79, 127, 130)

    # =====================================================
    # FULL HEADER LINE
    # =====================================================

    line_para = header.add_paragraph()

    line_para.paragraph_format.space_before = Pt(0)
    line_para.paragraph_format.space_after = Pt(0)

    pPr = line_para._element.get_or_add_pPr()

    pBdr = OxmlElement('w:pBdr')

    bottom = OxmlElement('w:bottom')

    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '808080')

    pBdr.append(bottom)

    pPr.append(pBdr)

    # =====================================================
    # FOOTER
    # =====================================================

    footer = section.footer

    footer_para = footer.paragraphs[0]

    footer_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    footer_para.paragraph_format.space_before = Pt(0)
    footer_para.paragraph_format.space_after = Pt(0)

    # FULL FOOTER LINE

    pPr = footer_para._element.get_or_add_pPr()

    pBdr = OxmlElement('w:pBdr')

    top = OxmlElement('w:top')

    top.set(qn('w:val'), 'single')
    top.set(qn('w:sz'), '6')
    top.set(qn('w:space'), '1')
    top.set(qn('w:color'), '808080')

    pBdr.append(top)

    pPr.append(pBdr)

    run = footer_para.add_run(
        "\nPowered by www.incidos.com     "
    )

    run.font.size = Pt(8)

    # PAGE NUMBER

    page_run = footer_para.add_run("Page ")

    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')

    instrText = OxmlElement('w:instrText')
    instrText.text = "PAGE"

    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'end')

    page_run._r.append(fldChar1)
    page_run._r.append(instrText)
    page_run._r.append(fldChar2)

    # =====================================================
    # MAIN HEADING
    # =====================================================

    heading = document.add_heading(
        "Department / Curriculum (Regulation) Details List",
        level=1
    )

    heading.paragraph_format.space_before = Pt(0)
    heading.paragraph_format.space_after = Pt(10)

    heading.runs[0].font.color.rgb = RGBColor(
        79, 127, 130
    )

    heading.runs[0].font.size = Pt(16)

    # =====================================================
    # CURRICULUM
    # =====================================================

    table = document.add_table(
        rows=1,
        cols=2
    )

    table.style = "Table Grid"

    row = table.rows[0].cells

    row[0].text = "Curriculum"
    row[1].text = data["curriculum_name"]

    document.add_paragraph()

    # =====================================================
    # COMMON HEADING
    # =====================================================

    def add_heading(title):

        p = document.add_paragraph()

        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)

        run = p.add_run(title)

        run.bold = True

        run.font.size = Pt(12)

        run.font.color.rgb = RGBColor(
            79, 127, 130
        )

    # =====================================================
    # VISION
    # =====================================================

    if data["vision"]:

        add_heading("Vision")

        table = document.add_table(
            rows=2,
            cols=1
        )

        table.style = "Table Grid"

        p = table.cell(0, 0).paragraphs[0]

        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        run = p.add_run("Vision Statement")

        run.bold = True

        run.font.size = Pt(9)

        p = table.cell(1, 0).paragraphs[0]

        run = p.add_run(data["vision"])

        run.font.size = Pt(9)

        document.add_paragraph()

    # =====================================================
    # MISSION
    # =====================================================

    if data["mission"]:

        add_heading("Mission")

        table = document.add_table(
            rows=2,
            cols=1
        )

        table.style = "Table Grid"

        p = table.cell(0, 0).paragraphs[0]

        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        run = p.add_run("Mission Statement")

        run.bold = True

        run.font.size = Pt(9)

        p = table.cell(1, 0).paragraphs[0]

        for index, item in enumerate(data["mission"]):

            run = p.add_run(
                f"{index + 1}. {item}\n"
            )

            run.font.size = Pt(9)

        document.add_paragraph()

    # =====================================================
    # MISSION ELEMENTS
    # =====================================================

    if data["mission_elements"]:

        add_heading("Mission Elements")

        table = document.add_table(
            rows=1,
            cols=2
        )

        table.style = "Table Grid"

        hdr = table.rows[0].cells

        hdr[0].text = "Sl No."
        hdr[1].text = "Mission Element"

        for index, item in enumerate(
            data["mission_elements"]
        ):

            row = table.add_row().cells

            row[0].text = f"ME {index + 1}"
            row[1].text = item

        document.add_paragraph()

    # =====================================================
    # PEO
    # =====================================================

    if data["peos"]:

        add_heading(
            "Program Educational Objectives"
        )

        table = document.add_table(
            rows=1,
            cols=2
        )

        table.style = "Table Grid"

        hdr = table.rows[0].cells

        hdr[0].text = "PEO"
        hdr[1].text = "Statement"

        for index, item in enumerate(data["peos"]):

            row = table.add_row().cells

            row[0].text = f"PEO {index + 1}"
            row[1].text = item

        document.add_paragraph()

    # =====================================================
    # ATTENDEES
    # =====================================================

    if data["attendees"]:

        add_heading("Attendees Name")

        table = document.add_table(
            rows=1,
            cols=1
        )

        table.style = "Table Grid"

        table.cell(0, 0).text = data["attendees"]

        document.add_paragraph()

    # =====================================================
    # MEETING NOTES
    # =====================================================

    if data["meeting_notes"]:

        add_heading("Meeting Notes")

        table = document.add_table(
            rows=1,
            cols=1
        )

        table.style = "Table Grid"

        table.cell(0, 0).text = data["meeting_notes"]

        document.add_paragraph()

    # =====================================================
    # PROGRAM OUTCOMES
    # =====================================================

    if data["pos"]:

        add_heading(
            "Program Outcomes"
        )

        table = document.add_table(
            rows=1,
            cols=2
        )

        table.style = "Table Grid"

        hdr = table.rows[0].cells

        hdr[0].text = "Code"
        hdr[1].text = "Statement"

        for item in data["pos"]:

            row = table.add_row().cells

            row[0].text = item["code"]
            row[1].text = item["text"]

        document.add_paragraph()

    # =====================================================
    # BLOOMS
    # =====================================================

    if data["blooms"]:

        add_heading("Bloom's Level Taxonomy")

        table = document.add_table(
            rows=1,
            cols=4
        )

        table.style = "Table Grid"

        hdr = table.rows[0].cells

        hdr[0].text = "Sr. No."
        hdr[1].text = "Level"
        hdr[2].text = "Characteristics"
        hdr[3].text = "Verbs"

        for item in data["blooms"]:

            row = table.add_row().cells

            row[0].text = str(item["no"])
            row[1].text = item["level"]
            row[2].text = item["characteristics"]
            row[3].text = item["verbs"]

    # =====================================================
    # SAVE
    # =====================================================

    file_stream = BytesIO()

    document.save(file_stream)

    file_stream.seek(0)

    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={
            "Content-Disposition":
            "attachment; filename=department_curriculum_details.docx"
        }
    )