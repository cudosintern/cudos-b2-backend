from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.core.database import get_db
from fastapi.responses import Response, StreamingResponse
from jinja2 import Template
from playwright.sync_api import sync_playwright

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
import os
import base64

from docx.oxml.shared import OxmlElement, qn
from io import BytesIO
from app.db.models import (
    IEMSAcademicBatch,
    IEMProgram,
    IEMSDepartment,
    PO,
    CudosPerformanceIndicator,
    CudosCloPoMap,
    IEMOrganisation
)

router = APIRouter()

# =========================================================
# CURRICULUM DROPDOWN
# =========================================================
@router.get("/curriculum-dropdown")
def curriculum_dropdown(
    db: Session = Depends(get_db)
):

    rows = (
        db.query(
            IEMSAcademicBatch.academic_batch_id,
            IEMSAcademicBatch.academic_batch_code,
            IEMProgram.pgm_title,
            IEMSDepartment.dept_name
        )
        .join(
            IEMProgram,
            IEMProgram.pgm_id == IEMSAcademicBatch.pgm_id
        )
        .join(
            IEMSDepartment,
            IEMSDepartment.dept_id == IEMSAcademicBatch.dept_id
        )
        .filter(
            IEMSAcademicBatch.status == 1
        )
        .order_by(
            IEMSDepartment.dept_name,
            IEMProgram.pgm_title,
            IEMSAcademicBatch.academic_batch_code
        )
        .all()
    )

    grouped_data = {}

    for row in rows:

        group_name = row.pgm_title

        option = {
            "value": row.academic_batch_id,
            "label": row.academic_batch_code
        }

        if group_name not in grouped_data:
            grouped_data[group_name] = []

        grouped_data[group_name].append(option)

    final_data = []

    for group_name, options in grouped_data.items():

        final_data.append({
            "label": group_name,
            "options": options
        })

    return {
        "status": True,
        "data": final_data
    }


# =========================================================
# UNMAPPED COMPETENCIES REPORT
# =========================================================
@router.get("/unmapped-competencies-report")
def unmapped_competencies_report(
    curriculum_id: int,
    db: Session = Depends(get_db)
):

    # =====================================================
    # FETCH ALL PI
    # =====================================================
    all_pi = (
        db.query(
            CudosPerformanceIndicator.pi_id,
            CudosPerformanceIndicator.pi_statement
        )
        .join(
            PO,
            CudosPerformanceIndicator.po_id == PO.po_id
        )
        .filter(
            PO.academic_batch_id == curriculum_id
        )
        .all()
    )

    pi_list_data_array = []

    if all_pi:

        for item in all_pi:
            pi_list_data_array.append(item.pi_id)

    else:
        pi_list_data_array.append(None)

    # =====================================================
    # FETCH MAPPED PI
    # =====================================================
    mapped_pi = (
        db.query(
            CudosCloPoMap.pi_id
        )
        .filter(
            CudosCloPoMap.academic_batch_id == curriculum_id
        )
        .distinct()
        .all()
    )

    mapped_pi_list_data_array = []

    if mapped_pi:

        for item in mapped_pi:
            mapped_pi_list_data_array.append(item.pi_id)

    else:
        mapped_pi_list_data_array.append(None)

    # =====================================================
    # ARRAY DIFF
    # =====================================================
    unmapped_pi = list(
        set(pi_list_data_array) -
        set(mapped_pi_list_data_array)
    )

    # =====================================================
    # FINAL RESULT
    # =====================================================
    final_data = []

    if unmapped_pi:

        unmapped_rows = (
            db.query(
                CudosPerformanceIndicator.pi_id,
                CudosPerformanceIndicator.pi_statement,
                PO.po_id,
                PO.po_code,
                PO.po_statement
            )
            .join(
                PO,
                CudosPerformanceIndicator.po_id == PO.po_id
            )
            .filter(
                CudosPerformanceIndicator.pi_id.in_(unmapped_pi)
            )
            .all()
        )

        for item in unmapped_rows:

            final_data.append({
                "po": (
                    f"{item.po_code} - "
                    f"{item.po_statement}"
                ),
                "competency": item.pi_statement
            })

    return {
        "status": True,
        "data": final_data
    }

@router.get("/unmapped-competencies-report/pdf")
def export_unmapped_competencies_pdf(
    curriculum_id: int,
    db: Session = Depends(get_db)
):

    report = unmapped_competencies_report(
        curriculum_id,
        db
    )

    report_data = report["data"]

    # =====================================================
    # CURRICULUM
    # =====================================================

    batch = (
        db.query(IEMSAcademicBatch)
        .filter(
            IEMSAcademicBatch.academic_batch_id
            == curriculum_id
        )
        .first()
    )

    curriculum_name = ""

    dept_name = ""

    if batch:

        curriculum_name = (
            batch.academic_batch_code
        )

        dept = (
            db.query(IEMSDepartment)
            .filter(
                IEMSDepartment.dept_id
                == batch.dept_id
            )
            .first()
        )

        if dept:
            dept_name = dept.dept_name

    # =====================================================
    # ORGANISATION
    # =====================================================

    organisation = db.query(
        IEMOrganisation
    ).first()

    org_name = ""

    if organisation:
        org_name = organisation.org_name

    # =====================================================
    # LOGO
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

                ext = (
                    organisation.profile_image
                    .split(".")[-1]
                )

                org_logo = (
                    f"data:image/{ext};base64,{encoded}"
                )

    # =====================================================
    # HTML
    # =====================================================

    html_template = Template("""

<!DOCTYPE html>
<html>

<head>

<meta charset="utf-8">

<style>

body{
    font-family:Arial;
    font-size:11px;
    color:#000;
}

table{
    width:100%;
    border-collapse:collapse;
}

th{
    background:#f3f4f6;
    color:#1d4ed8;
    text-align:left;
    border:1px solid #d1d5db;
    padding:8px;
}

td{
    border:1px solid #d1d5db;
    padding:8px;
    vertical-align:top;
}

.po{
    color:#7f1d1d;
}

.comp{
    color:#1e3a8a;
}

.heading{
    font-size:18px;
    font-weight:bold;
    color:#4f7f82;
    margin-bottom:15px;
}

.curriculum{
    margin-bottom:15px;
}

</style>

</head>

<body>

<div class="heading">
Unmapped Competencies Report
</div>

<table class="curriculum">

<tr>

<td style="width:180px;font-weight:bold;background:#f3f4f6;">
Curriculum
</td>

<td>
{{ curriculum_name }}
</td>

</tr>

</table>

<table>

<thead>

<tr>

<th style="width:40%;">
Program Outcomes (POs)
</th>

<th>
Competencies
</th>

</tr>

</thead>

<tbody>

{% if report_data %}

    {% for item in report_data %}

    <tr>

        <td class="po">
            {{ item.po }}
        </td>

        <td class="comp">
            {{ item.competency }}
        </td>

    </tr>

    {% endfor %}

{% else %}

<tr>

<td colspan="2"
style="text-align:center;padding:20px;">
No Data Found
</td>

</tr>

{% endif %}

</tbody>

</table>

</body>
</html>

""")

    html_content = html_template.render(
        report_data=report_data,
        curriculum_name=curriculum_name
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
                "top": "110px",
                "bottom": "50px",
                "left": "15px",
                "right": "15px"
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
border:none;
border-collapse:collapse;
">

<tr>

<td style="
width:18%;
border:none;
">

{
f'<img src="{org_logo}" style="height:55px;">'
if org_logo else ''
}

</td>

<td style="
width:64%;
border:none;
text-align:center;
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
Unmapped Competencies Report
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
border-bottom:1px solid #d1d5db;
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
border-top:1px solid #d1d5db;
padding-top:5px;
color:#4f7f82;
">

<table style="
width:100%;
border:none;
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
Page
<span class="pageNumber"></span>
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
            "inline; filename=unmapped_competencies_report.pdf"
        }
    )

@router.get("/unmapped-competencies-report/doc")
def export_unmapped_competencies_doc(
    curriculum_id: int,
    db: Session = Depends(get_db)
):

    # =====================================================
    # REPORT DATA
    # =====================================================

    report = unmapped_competencies_report(
        curriculum_id,
        db
    )

    report_data = report["data"]

    # =====================================================
    # CURRICULUM
    # =====================================================

    batch = (
        db.query(IEMSAcademicBatch)
        .filter(
            IEMSAcademicBatch.academic_batch_id
            == curriculum_id
        )
        .first()
    )

    curriculum_name = ""

    dept_name = ""

    if batch:

        curriculum_name = (
            batch.academic_batch_code
        )

        dept = (
            db.query(IEMSDepartment)
            .filter(
                IEMSDepartment.dept_id
                == batch.dept_id
            )
            .first()
        )

        if dept:
            dept_name = dept.dept_name

    # =====================================================
    # ORGANISATION
    # =====================================================

    organisation = db.query(
        IEMOrganisation
    ).first()

    org_name = (
        organisation.org_name
        if organisation and organisation.org_name
        else "Organisation"
    )

    # =====================================================
    # DOCUMENT
    # =====================================================

    document = Document()

    section = document.sections[0]

    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False

    # =====================================================
    # PAGE MARGIN
    # =====================================================

    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.6)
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
        cols=3,
        width=Inches(7.5)
    )

    header_table.autofit = False

    header_table.columns[0].width = Inches(1.0)
    header_table.columns[1].width = Inches(5.5)
    header_table.columns[2].width = Inches(1.0)

    # =====================================================
    # REMOVE HEADER TABLE BORDER
    # =====================================================

    tbl = header_table._tbl
    tblPr = tbl.tblPr

    borders = OxmlElement("w:tblBorders")

    for border_name in [
        "top",
        "left",
        "bottom",
        "right",
        "insideH",
        "insideV"
    ]:

        border = OxmlElement(f"w:{border_name}")

        border.set(qn("w:val"), "nil")

        borders.append(border)

    tblPr.append(borders)

    left_cell = header_table.cell(0, 0)
    center_cell = header_table.cell(0, 1)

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

            p = left_cell.paragraphs[0]

            p.alignment = (
                WD_PARAGRAPH_ALIGNMENT.LEFT
            )

            run = p.add_run()

            run.add_picture(
                image_path,
                width=Inches(0.60)
            )

    # =====================================================
    # HEADER TEXT
    # =====================================================

    p = center_cell.paragraphs[0]

    p.alignment = (
        WD_PARAGRAPH_ALIGNMENT.CENTER
    )

    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    # =====================================================
    # ORGANISATION NAME
    # =====================================================

    run = p.add_run(f"{org_name}\n")

    run.bold = True

    run.font.size = Pt(12)

    run.font.color.rgb = RGBColor(
        0,
        0,
        0
    )

    # =====================================================
    # DEPARTMENT NAME
    # =====================================================

    run = p.add_run(f"{dept_name}\n")

    run.bold = False

    run.font.size = Pt(9)

    run.font.color.rgb = RGBColor(
        0,
        0,
        0
    )

    # =====================================================
    # REPORT TITLE
    # =====================================================

    run = p.add_run(
        "Unmapped Competencies Report"
    )

    run.bold = True

    run.font.size = Pt(9)

    run.font.color.rgb = RGBColor(
        0,
        0,
        0
    )

    # =====================================================
    # HEADER LINE
    # =====================================================

    line_para = header.add_paragraph()

    line_para.paragraph_format.space_before = Pt(0)
    line_para.paragraph_format.space_after = Pt(0)

    pPr = line_para._element.get_or_add_pPr()

    pBdr = OxmlElement("w:pBdr")

    bottom = OxmlElement("w:bottom")

    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "CFCFCF")

    pBdr.append(bottom)

    pPr.append(pBdr)

    # =====================================================
    # FOOTER
    # =====================================================

    footer = section.footer

    footer_para = footer.paragraphs[0]

    footer_para.alignment = (
        WD_PARAGRAPH_ALIGNMENT.CENTER
    )

    footer_para.paragraph_format.space_before = Pt(0)
    footer_para.paragraph_format.space_after = Pt(0)

    pPr = footer_para._element.get_or_add_pPr()

    pBdr = OxmlElement("w:pBdr")

    top = OxmlElement("w:top")

    top.set(qn("w:val"), "single")
    top.set(qn("w:sz"), "6")
    top.set(qn("w:space"), "1")
    top.set(qn("w:color"), "CFCFCF")

    pBdr.append(top)

    pPr.append(pBdr)

    run = footer_para.add_run(
        "\nPowered by www.incidos.com     "
    )

    run.font.size = Pt(8)

    # =====================================================
    # PAGE NUMBER
    # =====================================================

    page_run = footer_para.add_run("Page ")

    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")

    instrText = OxmlElement("w:instrText")
    instrText.text = "PAGE"

    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")

    page_run._r.append(fldChar1)
    page_run._r.append(instrText)
    page_run._r.append(fldChar2)

    # =====================================================
    # MAIN TITLE
    # =====================================================

    heading = document.add_heading(
        "Unmapped Competencies Report",
        level=1
    )

    heading.alignment = (
        WD_PARAGRAPH_ALIGNMENT.LEFT
    )

    heading.paragraph_format.space_before = Pt(0)
    heading.paragraph_format.space_after = Pt(10)

    heading_run = heading.runs[0]

    heading_run.font.size = Pt(15)

    heading_run.font.color.rgb = RGBColor(
        79,
        127,
        130
    )

    # =====================================================
    # CURRICULUM TABLE
    # =====================================================

    curriculum_table = document.add_table(
        rows=1,
        cols=2
    )

    curriculum_table.style = "Table Grid"

    curriculum_table.autofit = False

    curriculum_table.columns[0].width = Inches(2)
    curriculum_table.columns[1].width = Inches(5)

    row = curriculum_table.rows[0].cells

    # LABEL

    p1 = row[0].paragraphs[0]

    run1 = p1.add_run("Curriculum:")

    run1.bold = True
    run1.font.size = Pt(11)

    shading_elm = OxmlElement("w:shd")

    shading_elm.set(qn("w:fill"), "F3F4F6")

    row[0]._tc.get_or_add_tcPr().append(
        shading_elm
    )

    # VALUE

    p2 = row[1].paragraphs[0]

    run2 = p2.add_run(curriculum_name)

    run2.font.size = Pt(11)

    document.add_paragraph()

    # =====================================================
    # REPORT TABLE
    # =====================================================

    table = document.add_table(
        rows=1,
        cols=2
    )

    table.style = "Table Grid"

    table.autofit = False

    table.columns[0].width = Inches(3)
    table.columns[1].width = Inches(4)

    hdr = table.rows[0].cells

    hdr[0].text = "Program Outcomes (POs)"
    hdr[1].text = "Competencies"

    # =====================================================
    # HEADER STYLE
    # =====================================================

    for cell in hdr:

        p = cell.paragraphs[0]

        run = p.runs[0]

        run.bold = True

        run.font.size = Pt(10)

        run.font.color.rgb = RGBColor(
            29,
            78,
            216
        )

        shade = OxmlElement("w:shd")

        shade.set(qn("w:fill"), "F3F4F6")

        cell._tc.get_or_add_tcPr().append(
            shade
        )

    # =====================================================
    # TABLE DATA
    # =====================================================

    if report_data:

        for item in report_data:

            row = table.add_row().cells

            # =================================================
            # PO
            # =================================================

            p1 = row[0].paragraphs[0]

            run1 = p1.add_run(item["po"])

            run1.font.size = Pt(9)

            run1.font.color.rgb = RGBColor(
                127,
                29,
                29
            )

            # =================================================
            # COMPETENCY
            # =================================================

            p2 = row[1].paragraphs[0]

            run2 = p2.add_run(
                item["competency"]
            )

            run2.font.size = Pt(9)

            run2.font.color.rgb = RGBColor(
                30,
                58,
                138
            )

    else:

        row = table.add_row().cells

        row[0].merge(row[1])

        p = row[0].paragraphs[0]

        p.alignment = (
            WD_PARAGRAPH_ALIGNMENT.CENTER
        )

        run = p.add_run("No Data Found")

        run.font.size = Pt(10)

    # =====================================================
    # SAVE FILE
    # =====================================================

    file_stream = BytesIO()

    document.save(file_stream)

    file_stream.seek(0)

    return StreamingResponse(

        file_stream,

        media_type=(
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        ),

        headers={
            "Content-Disposition":
            "attachment; filename=unmapped_competencies_report.docx"
        }
    )