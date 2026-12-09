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

from docx.oxml.shared import OxmlElement, qn

from io import BytesIO

import os
import base64

from app.db.models import (
    IEMSAcademicBatch,
    IEMProgram,
    IEMSDepartment,
    PO,
    CudosPerformanceIndicator,
    CudosMeasure,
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
# UNMAPPED MEASURES REPORT
# =========================================================
@router.get("/unmapped-measures-report")
def unmapped_measures_report(
    curriculum_id: int,
    db: Session = Depends(get_db)
):

    # =====================================================
    # FETCH ALL MEASURES
    # =====================================================

    all_measure = (
        db.query(
            CudosMeasure.msr_id,
            CudosMeasure.msr_statement,
            CudosMeasure.pi_codes
        )
        .join(
            CudosPerformanceIndicator,
            CudosMeasure.pi_id
            == CudosPerformanceIndicator.pi_id
        )
        .join(
            PO,
            CudosPerformanceIndicator.po_id
            == PO.po_id
        )
        .filter(
            PO.academic_batch_id == curriculum_id
        )
        .all()
    )

    msr_list_data_array = []

    if all_measure:

        for item in all_measure:

            msr_list_data_array.append(
                item.msr_id
            )

    else:

        msr_list_data_array.append(None)

    # =====================================================
    # FETCH MAPPED MEASURES
    # =====================================================

    mapped_measure = (
        db.query(
            CudosCloPoMap.msr_id
        )
        .join(
            CudosMeasure,
            CudosMeasure.msr_id
            == CudosCloPoMap.msr_id
        )
        .filter(
            CudosCloPoMap.academic_batch_id
            == curriculum_id
        )
        .distinct()
        .all()
    )

    mapped_msr_list_data_array = []

    if mapped_measure:

        for item in mapped_measure:

            mapped_msr_list_data_array.append(
                item.msr_id
            )

    else:

        mapped_msr_list_data_array.append(None)

    # =====================================================
    # UNMAPPED
    # =====================================================

    unmapped_msr = list(
        set(msr_list_data_array)
        -
        set(mapped_msr_list_data_array)
    )

    final_data = []

    if unmapped_msr:

        unmapped_rows = (
            db.query(

                CudosMeasure.msr_id,
                CudosMeasure.msr_statement,
                CudosMeasure.pi_codes,

                CudosPerformanceIndicator.pi_id,
                CudosPerformanceIndicator.pi_statement,

                PO.po_id,
                PO.po_code,
                PO.po_statement

            )
            .join(
                CudosPerformanceIndicator,
                CudosMeasure.pi_id
                == CudosPerformanceIndicator.pi_id
            )
            .join(
                PO,
                CudosPerformanceIndicator.po_id
                == PO.po_id
            )
            .filter(
                CudosMeasure.msr_id.in_(
                    unmapped_msr
                )
            )
            .order_by(
                PO.po_id,
                CudosPerformanceIndicator.pi_id,
                CudosMeasure.msr_id
            )
            .all()
        )

        # =================================================
        # EXACT SAME AS OLD PHP VIEW
        # =================================================

        po_tracker = None
        pi_tracker = None
        msr_tracker = None

        for item in unmapped_rows:

            # =============================================
            # PO DISPLAY
            # =============================================

            po_display = ""

            if po_tracker != item.po_id:

                po_display = (
                    f"{item.po_code}. "
                    f"{item.po_statement}"
                )

                po_tracker = item.po_id

                pi_tracker = None
                msr_tracker = None

            # =============================================
            # COMPETENCY DISPLAY
            # =============================================

            competency_display = ""

            if pi_tracker != item.pi_id:

                competency_display = (
                    item.pi_statement
                )

            # =============================================
            # PI DISPLAY
            # =============================================

            pi_display = ""

            if msr_tracker != item.msr_id:

                pi_display = (
                    f"{item.msr_statement}"
                    f" -({item.pi_codes})"
                )

                msr_tracker = item.msr_id
                pi_tracker = item.pi_id

            # =============================================
            # FINAL DATA
            # =============================================

            final_data.append({

                "po": po_display,

                "competency":
                    competency_display,

                "pi":
                    pi_display,

                "measure":
                    item.msr_statement
            })

    return {
        "status": True,
        "data": final_data
    }


# =========================================================
# PDF EXPORT
# =========================================================
@router.get("/unmapped-measures-report/pdf")
def export_unmapped_measures_pdf(
    curriculum_id: int,
    db: Session = Depends(get_db)
):

    # =====================================================
    # REPORT DATA
    # =====================================================

    report = unmapped_measures_report(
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
    font-size:11px;
    color:#000;
    margin:0;
    padding:0;
}

.main-heading{
    font-size:18px;
    font-weight:bold;
    color:#4f7f82;
    margin-top:10px;
    margin-bottom:12px;
}

.curriculum-table{
    width:40%;
    border-collapse:collapse;
    margin-bottom:18px;
}

.curriculum-table td{
    border:1px solid #d1d5db;
    padding:6px 8px;
    font-size:11px;
}

.curriculum-label{
    width:120px;
    font-weight:bold;
    background:#f3f4f6;
}

.report-table{
    width:100%;
    border-collapse:collapse;
    table-layout:fixed;
}

.report-table th{
    background:#f3f4f6;
    color:#1d4ed8;
    border:1px solid #d1d5db;
    padding:8px;
    text-align:left;
    font-size:11px;
}

.report-table td{
    border:1px solid #d1d5db;
    padding:8px;
    vertical-align:top;
    word-wrap:break-word;
    font-size:10px;
}

.po-column{
    color:#7f1d1d;
    width:28%;
}

.comp-column{
    color:#000;
    width:32%;
}

.pi-column{
    color:#1e3a8a;
    width:40%;
}

.no-data{
    text-align:center;
    padding:20px;
}

</style>

</head>

<body>

<div class="main-heading">
Unmapped Measures Report
</div>

<!-- ================================================= -->
<!-- CURRICULUM -->
<!-- ================================================= -->

<table class="curriculum-table">

<tr>

<td class="curriculum-label">
Curriculum
</td>

<td>
{{ curriculum_name }}
</td>

</tr>

</table>

<!-- ================================================= -->
<!-- REPORT TABLE -->
<!-- ================================================= -->

<table class="report-table">

<thead>

<tr>

<th style="width:28%;">
Program Outcomes (POs)
</th>

<th style="width:32%;">
Competencies
</th>

<th style="width:40%;">
Performance Indicators (PIs)
</th>

</tr>

</thead>

<tbody>

{% if report_data %}

    {% for item in report_data %}

    <tr>

        <td class="po-column">
            {{ item.po }}
        </td>

        <td class="comp-column">
            {{ item.competency }}
        </td>

        <td class="pi-column">
            {{ item.pi }}
        </td>

    </tr>

    {% endfor %}

{% else %}

<tr>

<td colspan="3" class="no-data">
No Data Found
</td>

</tr>

{% endif %}

</tbody>

</table>

</body>
</html>

""")

    # =====================================================
    # HTML CONTENT
    # =====================================================

    html_content = html_template.render(
        report_data=report_data,
        curriculum_name=curriculum_name
    )

    # =====================================================
    # GENERATE PDF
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

            landscape=True,

            print_background=True,

            display_header_footer=True,

            margin={
                "top": "100px",
                "bottom": "50px",
                "left": "20px",
                "right": "20px"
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
f'<img src="{org_logo}" style="height:50px;">'
if org_logo else ''
}

</td>

<td style="
width:64%;
border:none;
text-align:center;
">

<div style="
font-size:16px;
font-weight:bold;
color:#000;
">
{org_name}
</div>

<div style="
font-size:10px;
margin-top:2px;
color:#000;
">
{dept_name}
</div>

<div style="
font-size:10px;
font-weight:bold;
margin-top:3px;
color:#000;
">
Unmapped Measures Report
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

    # =====================================================
    # RETURN PDF
    # =====================================================

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
            "inline; filename=unmapped_measures_report.pdf"
        }
    )

@router.get("/unmapped-measures-report/doc")
def export_unmapped_measures_doc(
    curriculum_id: int,
    db: Session = Depends(get_db)
):

    # =====================================================
    # REPORT DATA
    # =====================================================

    report = unmapped_measures_report(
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

    section.top_margin = Inches(0.45)
    section.bottom_margin = Inches(0.45)
    section.left_margin = Inches(0.4)
    section.right_margin = Inches(0.4)

    # =====================================================
    # HEADER
    # =====================================================

    header = section.header

    header_para = header.paragraphs[0]

    header_para.text = ""

    header_table = header.add_table(
        rows=1,
        cols=3,
        width=Inches(6.8)
    )

    header_table.autofit = False

    header_table.columns[0].width = Inches(0.8)
    header_table.columns[1].width = Inches(5.0)
    header_table.columns[2].width = Inches(0.8)

    # =====================================================
    # REMOVE TABLE BORDER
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
                width=Inches(0.55)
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

    run.font.size = Pt(11)

    run.font.color.rgb = RGBColor(
        0,
        0,
        0
    )

    # =====================================================
    # DEPARTMENT NAME
    # =====================================================

    run = p.add_run(f"{dept_name}\n")

    run.font.size = Pt(8)

    run.font.color.rgb = RGBColor(
        0,
        0,
        0
    )

    # =====================================================
    # REPORT TITLE
    # =====================================================

    run = p.add_run(
        "Unmapped Measures Report"
    )

    run.bold = True

    run.font.size = Pt(8)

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
        "Unmapped Measures Report",
        level=1
    )

    heading.alignment = (
        WD_PARAGRAPH_ALIGNMENT.LEFT
    )

    heading.paragraph_format.space_before = Pt(0)

    heading.paragraph_format.space_after = Pt(8)

    heading_run = heading.runs[0]

    heading_run.font.size = Pt(13)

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

    curriculum_table.columns[0].width = Inches(1.5)
    curriculum_table.columns[1].width = Inches(2.5)

    row = curriculum_table.rows[0].cells

    # =====================================================
    # LABEL
    # =====================================================

    p1 = row[0].paragraphs[0]

    p1.paragraph_format.space_after = Pt(0)

    run1 = p1.add_run("Curriculum:")

    run1.bold = True

    run1.font.size = Pt(10)

    shading_elm = OxmlElement("w:shd")

    shading_elm.set(qn("w:fill"), "F3F4F6")

    row[0]._tc.get_or_add_tcPr().append(
        shading_elm
    )

    # =====================================================
    # VALUE
    # =====================================================

    p2 = row[1].paragraphs[0]

    p2.paragraph_format.space_after = Pt(0)

    run2 = p2.add_run(curriculum_name)

    run2.font.size = Pt(10)

    document.add_paragraph()

    # =====================================================
    # REPORT TABLE
    # =====================================================

    table = document.add_table(
        rows=1,
        cols=3
    )

    table.style = "Table Grid"

    table.autofit = False

    table.columns[0].width = Inches(2.0)
    table.columns[1].width = Inches(2.5)
    table.columns[2].width = Inches(3.0)

    hdr = table.rows[0].cells

    hdr[0].text = "Program Outcomes (POs)"
    hdr[1].text = "Competencies"
    hdr[2].text = "Performance Indicators (PIs)"

    # =====================================================
    # HEADER STYLE
    # =====================================================

    for cell in hdr:

        p = cell.paragraphs[0]

        p.paragraph_format.space_after = Pt(0)

        run = p.runs[0]

        run.bold = True

        run.font.size = Pt(9)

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

            p1.paragraph_format.space_after = Pt(0)

            run1 = p1.add_run(
                str(item["po"])
            )

            run1.font.size = Pt(8)

            run1.font.color.rgb = RGBColor(
                127,
                29,
                29
            )

            # =================================================
            # COMPETENCY
            # =================================================

            p2 = row[1].paragraphs[0]

            p2.paragraph_format.space_after = Pt(0)

            run2 = p2.add_run(
                str(item["competency"])
            )

            run2.font.size = Pt(8)

            # =================================================
            # PI
            # =================================================

            p3 = row[2].paragraphs[0]

            p3.paragraph_format.space_after = Pt(0)

            run3 = p3.add_run(
                str(item["pi"])
            )

            run3.font.size = Pt(8)

            run3.font.color.rgb = RGBColor(
                30,
                58,
                138
            )

    else:

        row = table.add_row().cells

        row[0].merge(row[2])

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
            "attachment; filename=unmapped_measures_report.docx"
        }
    )