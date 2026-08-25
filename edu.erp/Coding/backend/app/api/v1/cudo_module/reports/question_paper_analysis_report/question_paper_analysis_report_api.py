from email import header
from turtle import left, right
from wsgiref import headers
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from fastapi import APIRouter, Depends
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from docx.oxml.shared import OxmlElement, qn
from jinja2 import Template
from playwright.sync_api import sync_playwright
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx import Document, document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

from io import BytesIO
import os
import base64
import tempfile
import shutil

from app.core.database import get_db
from app.db.models import IEMOrganisation

router = APIRouter()


def image_to_base64(path: str):
    if not path:
        return ""

    if not os.path.exists(path):
        return ""

    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def decode_image(image_string):

    if not image_string:
        return None

    if "," not in image_string:
        return None

    data = image_string.split(",")[1]

    image = tempfile.NamedTemporaryFile(delete=False, suffix=".png")

    image.write(base64.b64decode(data))
    image.close()

    return image.name


def remove_temp_image(path):

    try:

        if path and os.path.exists(path):
            os.remove(path)

    except Exception:
        pass


import math


def create_svg_pie_chart(data):

    if not data:
        return ""

    total = sum(float(x["marks"]) for x in data)

    if total == 0:
        return ""

    colors = [
        "#48b0c7",
        "#e8a327",
        "#c8bc7d",
        "#5fa086",
        "#7f9350",
        "#a39a11",
    ]

    cx = 95
    cy = 110
    r = 75

    start_angle = 0

    svg = []

    svg.append("""
<svg width="300" height="220"
     xmlns="http://www.w3.org/2000/svg">
""")

    # ---------------- Pie ----------------

    for i, row in enumerate(data):

        value = float(row["marks"])

        angle = value / total * 360

        end_angle = start_angle + angle

        x1 = cx + r * math.cos(math.radians(start_angle - 90))
        y1 = cy + r * math.sin(math.radians(start_angle - 90))

        x2 = cx + r * math.cos(math.radians(end_angle - 90))
        y2 = cy + r * math.sin(math.radians(end_angle - 90))

        large = 1 if angle > 180 else 0

        svg.append(f"""
<path
d="M {cx} {cy}
L {x1:.2f} {y1:.2f}
A {r} {r} 0 {large} 1 {x2:.2f} {y2:.2f}
Z"
fill="{colors[i % len(colors)]}"
stroke="white"
stroke-width="1"/>
""")

        # ---------- Percentage ----------

        mid = start_angle + angle / 2

        tx = cx + (r * 0.55) * math.cos(math.radians(mid - 90))
        ty = cy + (r * 0.55) * math.sin(math.radians(mid - 90))

        percent = value / total * 100

        svg.append(f"""
<text
x="{tx:.2f}"
y="{ty:.2f}"
font-size="11"
text-anchor="middle"
fill="#333">
{percent:.2f}%
</text>
""")

        start_angle = end_angle

    # ---------------- Legend ----------------

    lx = 190
    ly = 70

    for i, row in enumerate(data):

        y = ly + i * 28

        svg.append(f"""
<rect
x="{lx}"
y="{y}"
width="14"
height="14"
fill="{colors[i]}"/>
""")

        svg.append(f"""
<text
x="{lx+20}"
y="{y+12}"
font-size="12">
{row["blooms_level"]}
</text>
""")

    svg.append("</svg>")

    return "".join(svg)


def get_organisation(db: Session):

    org = db.query(IEMOrganisation).first()

    if not org:
        return {}

    logo = ""

    if getattr(org, "profile_image", None):

        logo_path = os.path.join("uploads", "org", org.profile_image)

        logo = image_to_base64(logo_path)

    return {
        "name": getattr(org, "org_name", ""),
        "address1": getattr(org, "address", ""),
        "address2": getattr(org, "city", ""),
        "phone": getattr(org, "phone", ""),
        "email": getattr(org, "email", ""),
        "website": getattr(org, "website", ""),
        "logo": logo,
    }


def get_filter_details(
    curriculum_id, semester_id, course_id, section_id, occasion_ids, db
):

    details = {}

    curriculum = db.execute(
        text("""
        SELECT academic_batch_code
        FROM iems_academic_batch
        WHERE academic_batch_id=:id
    """),
        {"id": curriculum_id},
    ).fetchone()

    semester = db.execute(
        text("""
        SELECT CONCAT(semester,' - ',term_name) sem
        FROM iems_semester
        WHERE semester_id=:id
    """),
        {"id": semester_id},
    ).fetchone()

    course = db.execute(
        text("""
        SELECT CONCAT(crs_code,' - ',crs_title) course
        FROM iems_courses
        WHERE crs_id=:id
    """),
        {"id": course_id},
    ).fetchone()

    section = db.execute(
        text("""
        SELECT mt_details_name
        FROM cudos_master_type_details
        WHERE mt_details_id=:id
    """),
        {"id": section_id},
    ).fetchone()

    occasion = db.execute(
        text("""
        SELECT GROUP_CONCAT(
            ao_name
            SEPARATOR ', '
        ) names
        FROM iems_assessment_occasions
        WHERE FIND_IN_SET(ao_id,:ids)
    """),
        {"ids": occasion_ids},
    ).fetchone()

    details["curriculum"] = curriculum.academic_batch_code if curriculum else ""
    details["semester"] = semester.sem if semester else ""
    details["course"] = course.course if course else ""
    details["section"] = section.mt_details_name if section else ""
    details["occasion"] = occasion.names if occasion else ""

    return details


@router.get("/curriculum-dropdown")
def curriculum_dropdown(db: Session = Depends(get_db)):

    query = text("""
        SELECT
            ab.academic_batch_id,
            ab.academic_batch_code,
            d.dept_name
        FROM iems_academic_batch ab
        INNER JOIN iems_department d
            ON d.dept_id = ab.dept_id
        WHERE ab.status = 1
        ORDER BY
            d.dept_name,
            ab.academic_batch_code
    """)

    result = db.execute(query).fetchall()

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

    for dept, curriculums in grouped.items():

        response.append({
            "department_name": dept,
            "curriculums": curriculums
        })

    return response

# ============================================================
# TERM DROPDOWN
# ============================================================


@router.get("/term-dropdown")
def term_dropdown(curriculum_id: int, db: Session = Depends(get_db)):

    query = text("""
        SELECT
            semester_id AS value,
            CONCAT(semester, ' - ', term_name) AS label

        FROM iems_semester

        WHERE academic_batch_id = :curriculum_id
        AND status = 1

        ORDER BY semester
    """)

    result = db.execute(query, {"curriculum_id": curriculum_id}).fetchall()

    return [{"value": row.value, "label": row.label} for row in result]


# ============================================================
# COURSE DROPDOWN
# ============================================================


@router.get("/course-dropdown")
def course_dropdown(
    curriculum_id: int, semester_id: int, db: Session = Depends(get_db)
):

    semester_query = text("""
        SELECT semester

        FROM iems_semester

        WHERE semester_id = :semester_id
        LIMIT 1
    """)

    semester_result = db.execute(
        semester_query, {"semester_id": semester_id}
    ).fetchone()

    if not semester_result:
        return []

    semester_number = semester_result.semester

    query = text("""
        SELECT
            crs_id AS value,
            CONCAT(crs_code, ' - ', crs_title) AS label

        FROM iems_courses

        WHERE academic_batch_id = :curriculum_id
        AND semester = :semester_number
        AND status = 1

        ORDER BY crs_code
    """)

    result = db.execute(
        query, {"curriculum_id": curriculum_id, "semester_number": semester_number}
    ).fetchall()

    return [{"value": row.value, "label": row.label} for row in result]


# ============================================================
# SECTION DROPDOWN
# ============================================================


@router.get("/section-dropdown")
def section_dropdown(
    curriculum_id: int, semester_id: int, course_id: int, db: Session = Depends(get_db)
):

    print("\n========== SECTION DROPDOWN API ==========")
    print("Curriculum ID :", curriculum_id)
    print("Semester ID   :", semester_id)
    print("Course ID     :", course_id)

    query = text("""
        SELECT DISTINCT
            m.section_id AS value,
            mt.mt_details_name AS label

        FROM cudos_map_courseto_course_instructor AS m

        LEFT JOIN cudos_master_type_details AS mt
            ON mt.mt_details_id = m.section_id

        WHERE m.academic_batch_id = :curriculum_id
          AND m.semester_id = :semester_id
          AND m.crs_id = :course_id
          AND m.section_id IS NOT NULL

        ORDER BY mt.mt_details_name
    """)

    params = {
        "curriculum_id": curriculum_id,
        "semester_id": semester_id,
        "course_id": course_id,
    }

    print("\nQuery Params :", params)

    result = db.execute(query, params).fetchall()

    print("\nFetched Sections :")

    for row in result:
        print({"value": row.value, "label": row.label})

    print("Total Sections :", len(result))
    print("=========================================\n")

    return [{"value": row.value, "label": row.label} for row in result]


# ============================================================
# OCCASION DROPDOWN
# ============================================================


@router.get("/occasion-dropdown")
def occasion_dropdown(
    curriculum_id: int,
    semester_id: int,
    course_id: int,
    section_id: int,
    db: Session = Depends(get_db),
):

    print("Curriculum :", curriculum_id)
    print("Semester   :", semester_id)
    print("Course     :", course_id)
    print("Section    :", section_id)

    query = text("""
        SELECT DISTINCT
            iao.ao_id AS value,
            iao.ao_name AS label

        FROM iems_assessment_occasions iao

        INNER JOIN iems_semester s
            ON s.academic_batch_id = iao.academic_batch_id

        WHERE iao.academic_batch_id = :curriculum_id
          AND s.semester_id = :semester_id
          AND iao.semester_id = s.semester
          AND iao.crs_id = :course_id
          AND iao.status = 1

        ORDER BY iao.ao_name
    """)

    result = db.execute(
        query,
        {
            "curriculum_id": curriculum_id,
            "semester_id": semester_id,
            "course_id": course_id,
        },
    ).fetchall()

    return [{"value": row.value, "label": row.label} for row in result]


# ============================================================
# REPORT API
# ============================================================


@router.get("/report")
def get_question_paper_analysis_report(
    course_id: int,
    analysis_type: str = "sectionwise",
    section_ids: str = "",
    occasion_ids: str = "",
    db: Session = Depends(get_db),
):

    qpd_ids = ""

    if analysis_type == "sectionwise" and occasion_ids:

        qpd_query = text("""
            SELECT GROUP_CONCAT(DISTINCT qpd_id) AS qpd_ids
            FROM iems_assessment_occasions
            WHERE FIND_IN_SET(ao_id, :occasion_ids)
        """)

        qpd_result = db.execute(qpd_query, {"occasion_ids": occasion_ids}).fetchone()

        qpd_ids = qpd_result.qpd_ids if qpd_result and qpd_result.qpd_ids else ""

    print("===================================")
    print("Course ID :", course_id)
    print("Analysis  :", analysis_type)
    print("Occasion IDs :", occasion_ids)
    print("QPD IDs :", qpd_ids)

    query = text("""
        CALL cudos_getBloomsLevelMarksDistributionforReport(
            :course_id,
            :qpd_ids
        )
    """)

    result = db.execute(
        query,
        {
            "course_id": course_id,
            "qpd_ids": qpd_ids if analysis_type == "sectionwise" else "",
        },
    )

    rows = result.fetchall()
    print("========== STORED PROCEDURE RESULT ==========")

    for row in rows:
        print(dict(row._mapping))

    print("============================================")

    print("Rows Returned :", len(rows))

    equal_weightage = []
    actual_weightage = []

    total_marks = 0
    total_percentage = 0
    total_actual_marks = 0

    for row in rows:

        equal_marks = float(row.TotalMarks or 0)
        equal_percentage = float(row.PercentageDistribution or 0)
        actual_marks = float(row.weightage_marks or 0)

        equal_weightage.append(
            {
                "blooms_level": row.BloomsLevel,
                "marks": equal_marks,
                "percentage": equal_percentage,
            }
        )

        actual_weightage.append(
            {
                "blooms_level": row.BloomsLevel,
                "marks": actual_marks,
                "percentage": equal_percentage,
            }
        )

        total_marks += equal_marks
        total_percentage += equal_percentage
        total_actual_marks += actual_marks

    return {
        "equal_weightage": equal_weightage,
        "actual_weightage": actual_weightage,
        "equal_totals": {
            "marks": round(total_marks, 2),
            "percentage": round(total_percentage, 2),
        },
        "actual_totals": {
            "marks": round(total_actual_marks, 2),
            "percentage": round(total_percentage, 2),
        },
    }


@router.get("/pdf")
def export_pdf(
    curriculum_id: int,
    semester_id: int,
    course_id: int,
    analysis_type: str = "sectionwise",
    section_id: int | None = None,
    occasion_ids: str = "",
    db: Session = Depends(get_db),
):

    # --------------------------------------------------------
    # REPORT DATA
    # --------------------------------------------------------

    report = get_question_paper_analysis_report(
        course_id=course_id,
        analysis_type=analysis_type,
        section_ids=str(section_id) if section_id else "",
        occasion_ids=occasion_ids,
        db=db,
    )

    equal_chart_svg = create_svg_pie_chart(report["equal_weightage"])
    actual_chart_svg = create_svg_pie_chart(report["actual_weightage"])

    # --------------------------------------------------------
    # ORGANISATION DETAILS
    # --------------------------------------------------------

    organisation = get_organisation(db)

    # --------------------------------------------------------
    # FILTER DETAILS
    # --------------------------------------------------------

    filters = get_filter_details(
        curriculum_id,
        semester_id,
        course_id,
        section_id if section_id else 0,
        occasion_ids,
        db,
    )

    # --------------------------------------------------------
    # HTML TEMPLATE
    # --------------------------------------------------------

    html_template = Template("""

<!DOCTYPE html>
<html>

<head>

<meta charset="UTF-8">

<style>


@page {
    size: A4 portrait;
    margin: 15mm 12mm 20mm 12mm;
}


body {

    font-family: Arial, Helvetica, sans-serif;
    font-size:11px;
    color:#222;

}



.header-table {
    width:100%;
    border-collapse:collapse;
    border-bottom:1px solid #555;
    margin:0;
    padding:0;
}

.header-table td {

    padding:5px;

}
                             
body {

    font-family: Arial, Helvetica, sans-serif;
    font-size:11px;
    color:#222;
    margin:0;
}


.content {

    margin-top:10px;

}



.logo {

    width:80px;

}



.org {

    text-align:center;

}



.org h2 {

    margin:0;
    color:#000;
    font-size:18px;
    font-weight:bold;

}


.org p {

    margin:2px;

}



.report-title {

    margin-top:8px;
    font-size:18px;
    font-weight:bold;
    color:#4f7f82;

}




.filter-table,
.report-table,
.note-table {

    width:100%;
    border-collapse:collapse;
}



.filter-table td {

    border:1px solid #999;
    padding:6px;

}




.section-title {

    margin-top:15px;
    background:#4f7f82;
    color:white;
    padding:7px;
    font-weight:bold;
    font-size:13px;

}




.chart-table {
    width:100%;
    margin-top:10px;
    border-collapse:collapse;
    table-layout:fixed;
    page-break-inside: avoid;
    break-inside: avoid;
}



.chart-cell {

    width:38%;
    text-align:center;
    vertical-align:middle;

}



.data-cell {

    width:62%;
    vertical-align:top;

}



.chart-image {

    width:230px;
    height:230px;
    object-fit:contain;

}




.report-table th {

    background:#4f7f82;
    color:white;
    border:1px solid #888;
    padding:6px;

}



.report-table td {

    border:1px solid #999;
    padding:6px;
    text-align:center;

}




.total-row {

    background:#eeeeee;
    font-weight:bold;

}




.note-table {

    margin-top:15px;

}



.note-table th {

    background:#4f7f82;
    color:white;
    text-align:left;
    padding:8px;
    border:1px solid #999;

}



.note-table td {

    border:1px solid #999;
    padding:8px;

}



</style>


</head>



<body>
                             
<div class="content">


<!-- HEADER -->

<table class="header-table">

<tr>


<td width="15%">


{% if organisation.logo %}

<img class="logo" src="{{organisation.logo}}">

{% endif %}


</td>



<td class="org">


<h2>
{{organisation.name}}
</h2>


<p>
{{organisation.address1}}
</p>


<p>
{{organisation.address2}}
</p>


<p>
{{organisation.phone}}
</p>


<p>
{{organisation.email}}
</p>



<div class="report-title">

Question Paper Analysis Report

</div>


</td>



<td width="15%"></td>


</tr>


</table>

<div class="report-title">

Question Paper Analysis Report

</div>




<!-- FILTER -->


<table class="filter-table">


<tr>

<td><b>Curriculum</b></td>

<td>{{filters.curriculum}}</td>


<td><b>Semester</b></td>

<td>{{filters.semester}}</td>


</tr>



<tr>
    <td><b>Course</b></td>
    <td>{{filters.course}}</td>

    {% if analysis_type == "sectionwise" %}
        <td><b>Section</b></td>
        <td>{{filters.section}}</td>
    {% else %}
        <td></td>
        <td></td>
    {% endif %}
</tr>

{% if analysis_type == "sectionwise" %}
<tr>
    <td><b>Occasion</b></td>
    <td colspan="3">
        {{filters.occasion}}
    </td>
</tr>
{% endif %}


</table>






<!-- ================= EQUAL ================= -->


<div class="section-title">

Bloom's Level Marks Distribution based on Equal Weightage %

</div>




<table class="chart-table">


<tr>


<td class="chart-cell">
    {{ equal_chart_svg | safe }}
</td>



<td class="data-cell">



<table class="report-table">


<tr>

<th>
Bloom Level
</th>


<th>
Marks
</th>


<th>
%
</th>


</tr>



{% for row in equal %}


<tr>

<td>
{{row.blooms_level}}
</td>


<td>

{{ "%.2f"|format(row.marks) }}

</td>


<td>

{{ "%.2f"|format(row.percentage)}} %

</td>


</tr>


{% endfor %}



<tr class="total-row">


<td>
Total
</td>


<td>

{{eq_total}}

</td>


<td>

100 %

</td>


</tr>



</table>



</td>


</tr>


</table>








<!-- ================= ACTUAL ================= -->


<div class="section-title">

Bloom's Level Marks Distribution based on Actual Weightage %

</div>




<table class="chart-table">


<tr>


<td class="chart-cell">
    {{ actual_chart_svg | safe }}
</td>




<td class="data-cell">



<table class="report-table">


<tr>

<th>
Bloom Level
</th>


<th>
Marks
</th>


<th>
%
</th>


</tr>




{% for row in actual %}


<tr>

<td>
{{row.blooms_level}}
</td>


<td>

{{ "%.2f"|format(row.marks)}}

</td>


<td>

{{ "%.2f"|format(row.percentage)}} %

</td>


</tr>



{% endfor %}



<tr class="total-row">


<td>
Total
</td>


<td>

{{act_total}}

</td>


<td>

100 %

</td>


</tr>



</table>



</td>


</tr>


</table>







<!-- ================= NOTE ================= -->



<table class="note-table">


<tr>

<th colspan="2">

Note

</th>


</tr>



<tr>

<td width="20%">
Description
</td>


<td>

The above pie chart depicts the individual Bloom's Level actual marks percentage distribution as in the question paper.

</td>


</tr>




<tr>

<td>
Formula
</td>


<td>


<b>X = Individual Bloom's Level marks</b>
<br>

<b>Y = Sum of all Bloom's Level marks</b>
<br>

<b>% Distribution = (X / Y) * 100</b>


</td>


</tr>


</table>



</div>
</body>

</html>

""")

    def prepare_image(img):

        if not img:
            return ""

        if img.startswith("data:image"):
            return img

        return "data:image/png;base64," + img

    html = html_template.render(
        organisation=organisation,
        filters=filters,
        analysis_type=analysis_type,
        equal=report["equal_weightage"],
        actual=report["actual_weightage"],
        eq_total=report["equal_totals"]["marks"],
        act_total=report["actual_totals"]["marks"],
        equal_chart_svg=equal_chart_svg,
        actual_chart_svg=actual_chart_svg,
    )
    # ========================================================
    # GENERATE PDF USING PLAYWRIGHT
    # ========================================================

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=True)

        page = browser.new_page(viewport={"width": 794, "height": 1123})

        page.set_content(html, wait_until="networkidle")

        pdf = page.pdf(
            format="A4",
            landscape=False,
            print_background=True,
            display_header_footer=True,
            header_template="""

            <div></div>

            """,
            footer_template="""
<div style="
    width:100%;
    box-sizing:border-box;
    padding:5px 12mm 0 12mm;
    font-size:9px;
    font-family:Arial, Helvetica, sans-serif;
">

    <div style="
        border-top:1px solid #555;
        padding-top:5px;
        display:flex;
        justify-content:space-between;
        width:100%;
    ">

        <div>
            Powered by www.incidos.com
        </div>

        <div>
            Page
            <span class="pageNumber"></span>
            of
            <span class="totalPages"></span>
        </div>

    </div>

</div>
""",
            margin={"top": "20mm", "bottom": "20mm", "left": "12mm", "right": "12mm"},
        )

        browser.close()

    # ========================================================
    # RETURN PDF RESPONSE
    # ========================================================

    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "inline; filename=question_paper_analysis_report.pdf"
        },
    )


import tempfile
from playwright.sync_api import sync_playwright


def svg_to_png(svg_content):
    """
    Render SVG using Playwright and save as PNG.
    Returns PNG file path.
    """

    html = f"""
    <html>
    <body style="
        margin:0;
        padding:0;
        width:450px;
        height:450px;
        display:flex;
        justify-content:center;
        align-items:center;
        background:white;
    ">
        {svg_content}
    </body>
    </html>
    """

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=True)

        page = browser.new_page(viewport={"width": 450, "height": 450})

        page.set_content(html)

        page.screenshot(path=tmp.name, omit_background=False)

        browser.close()

    return tmp.name


@router.get("/doc")
def export_doc(
    curriculum_id: int,
    semester_id: int,
    course_id: int,
    analysis_type: str = "sectionwise",
    section_id: int | None = None,
    occasion_ids: str = "",
    db: Session = Depends(get_db),
):

    # =====================================================
    # REPORT DATA
    # =====================================================

    report = get_question_paper_analysis_report(
        course_id=course_id,
        analysis_type=analysis_type,
        section_ids=str(section_id) if section_id else "",
        occasion_ids=occasion_ids,
        db=db,
    )

    equal_weightage = report["equal_weightage"]
    actual_weightage = report["actual_weightage"]

    eq_total = report["equal_totals"]["marks"]
    act_total = report["actual_totals"]["marks"]

    equal_chart_svg = create_svg_pie_chart(equal_weightage)
    actual_chart_svg = create_svg_pie_chart(actual_weightage)

    # =====================================================
    # FILTERS
    # =====================================================

    filters = get_filter_details(
        curriculum_id,
        semester_id,
        course_id,
        section_id if section_id else 0,
        occasion_ids,
        db,
    )

    # =====================================================
    # ORGANISATION
    # =====================================================

    organisation = get_organisation(db)

    # =====================================================
    # DOCUMENT
    # =====================================================

    document = Document()

    section = document.sections[0]

    section.top_margin = Inches(0.45)
    section.bottom_margin = Inches(0.45)
    section.left_margin = Inches(0.40)
    section.right_margin = Inches(0.40)

    section.header_distance = Inches(0.15)
    section.footer_distance = Inches(0.20)

    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False

    # =====================================================
    # HEADER
    # =====================================================

    header = section.header

    if header.paragraphs:
        header.paragraphs[0].text = ""

    header_table = header.add_table(
        rows=1,
        cols=3,
        width=Inches(7.2)   # or 7.3
    )


    header_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_table.autofit = False

# Printable width ≈ 7.1"
    header_table.columns[0].width = Inches(0.70)
    header_table.columns[1].width = Inches(5.70)
    header_table.columns[2].width = Inches(0.70)

    header_table.cell(0,0).width = Inches(0.70)
    header_table.cell(0,1).width = Inches(5.70)
    header_table.cell(0,2).width = Inches(0.70)

    tbl = header_table._tbl
    tblPr = tbl.tblPr

    borders = OxmlElement("w:tblBorders")

    for name in [
        "top",
        "left",
        "bottom",
        "right",
        "insideH",
        "insideV",
    ]:
        b = OxmlElement(f"w:{name}")
        b.set(qn("w:val"), "nil")
        borders.append(b)

    tblPr.append(borders)

    left = header_table.cell(0, 0)
    center = header_table.cell(0, 1)
    from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT

    left.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    center.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    header_table.cell(0,2).vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    temp_logo = None

    if organisation.get("logo"):

        temp_logo = decode_image(organisation["logo"])

        if temp_logo:

            p = left.paragraphs[0]

            p.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

            run = p.add_run()

            run.add_picture(temp_logo, width=Inches(0.65))

    p = center.paragraphs[0]

    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    run = p.add_run(organisation.get("name", "") + "\n")
    run.bold = True
    run.font.size = Pt(12)

    if organisation.get("address1"):
        r = p.add_run(organisation["address1"] + "\n")
        r.font.size = Pt(7)

    if organisation.get("address2"):
        r = p.add_run(organisation["address2"] + "\n")
        r.font.size = Pt(7)

    if organisation.get("phone"):
        r = p.add_run(organisation["phone"] + "\n")
        r.font.size = Pt(7)

    if organisation.get("email"):
        r = p.add_run(organisation["email"] + "\n")
        r.font.size = Pt(7)

    if organisation.get("website"):
        r = p.add_run(organisation["website"] + "\n")
        r.font.size = Pt(7)

    title = p.add_run("\nQuestion Paper Analysis Report")
    title.bold = True
    title.font.size = Pt(10)

    # =====================================================
    # HEADER LINE
    # =====================================================

    hp = header.add_paragraph()

    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)

    pPr = hp._element.get_or_add_pPr()

    pBdr = OxmlElement("w:pBdr")

    bottom = OxmlElement("w:bottom")

    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:color"), "C0C0C0")

    pBdr.append(bottom)

    pPr.append(pBdr)

    # =====================================================
    # FOOTER
    # =====================================================

    footer = section.footer

    fp = footer.paragraphs[0]

    fp.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)

    pPr = fp._element.get_or_add_pPr()

    pBdr = OxmlElement("w:pBdr")

    top = OxmlElement("w:top")

    top.set(qn("w:val"), "single")
    top.set(qn("w:sz"), "6")
    top.set(qn("w:color"), "C0C0C0")

    pBdr.append(top)

    pPr.append(pBdr)

    run = fp.add_run("\nPowered by www.incidos.com     Page ")

    run.font.size = Pt(8)

    r = run._r

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")

    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "

    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    r.append(fld_begin)
    r.append(instr)
    r.append(fld_end)

    # =====================================================
    # REPORT TITLE
    # =====================================================

    heading = document.add_heading(
        "Question Paper Analysis Report",
        level=1,
    )

    heading.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

    heading.paragraph_format.space_before = Pt(0)
    heading.paragraph_format.space_after = Pt(8)

    heading.runs[0].font.size = Pt(13)
    heading.runs[0].font.color.rgb = RGBColor(79, 127, 130)

    # =====================================================
    # FILTER TABLE
    # =====================================================

    rows = 3 if analysis_type == "sectionwise" else 2

    filter_table = document.add_table(rows=rows, cols=4)

    filter_table.style = "Table Grid"
    filter_table.autofit = False

    widths = [1.2, 2.0, 1.2, 2.0]

    for row in filter_table.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Inches(w)

    # Row 1
    r = filter_table.rows[0].cells
    r[0].text = "Curriculum"
    r[1].text = filters["curriculum"]
    r[2].text = "Semester"
    r[3].text = filters["semester"]

    # Row 2
    r = filter_table.rows[1].cells
    r[0].text = "Course"
    r[1].text = filters["course"]

    if analysis_type == "sectionwise":
        r[2].text = "Section"
        r[3].text = filters["section"]

    # Row 3
    if analysis_type == "sectionwise":
        r = filter_table.rows[2].cells
        r[0].text = "Occasion"
        r[1].merge(r[3])
        r[1].text = filters["occasion"]

    for row in filter_table.rows:

        for i, cell in enumerate(row.cells):

            for para in cell.paragraphs:

                para.paragraph_format.space_before = Pt(0)
                para.paragraph_format.space_after = Pt(0)

                if para.runs:
                    para.runs[0].font.size = Pt(9)

            if i in (0, 2):

                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), "F3F4F6")
                cell._tc.get_or_add_tcPr().append(shade)

                if cell.paragraphs[0].runs:
                    cell.paragraphs[0].runs[0].bold = True

    document.add_paragraph()
    title_table = document.add_table(rows=1, cols=1)
    title_table.style = "Table Grid"
    title_table.autofit = False

    title_table.cell(0, 0).width = Inches(6.4)

    title_cell = title_table.cell(0, 0)

    shade = OxmlElement("w:shd")
    shade.set(qn("w:fill"), "4F7F82")
    title_cell._tc.get_or_add_tcPr().append(shade)

    p = title_cell.paragraphs[0]
    p.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)

    run = p.add_run("Bloom's Level Marks Distribution based on Equal Weightage %")
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(255, 255, 255)

    document.add_paragraph()

    # =====================================================
    # LAYOUT TABLE
    # =====================================================

    layout = document.add_table(rows=1, cols=2)
    layout.autofit = False

    tbl = layout._tbl
    tblPr = tbl.tblPr

    borders = OxmlElement("w:tblBorders")

    for edge in (
        "top",
        "left",
        "bottom",
        "right",
        "insideH",
        "insideV",
    ):
        border = OxmlElement(f"w:{edge}")
        border.set(qn("w:val"), "nil")
        borders.append(border)

    tblPr.append(borders)
    layout.autofit = False

    left = layout.cell(0, 0)
    right = layout.cell(0, 1)

    left.width = Inches(3.2)
    right.width = Inches(3.2)

    for cell in (left, right):
        for para in cell.paragraphs:
            para.paragraph_format.space_before = Pt(0)
            para.paragraph_format.space_after = Pt(0)

    # =====================================================
    # PIE CHART
    # =====================================================

    equal_png = svg_to_png(equal_chart_svg)

    pic_para = left.paragraphs[0]
    pic_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    pic_run = pic_para.add_run()
    pic_run.add_picture(equal_png, width=Inches(2.90))

    # =====================================================
    # REPORT TABLE
    # =====================================================

    report_table = right.add_table(rows=1, cols=3)
    report_table.style = "Table Grid"
    report_table.autofit = False
    report_table.alignment = WD_TABLE_ALIGNMENT.CENTER

    report_table.cell(0,0).width = Inches(1.70)
    report_table.cell(0,1).width = Inches(0.75)
    report_table.cell(0,2).width = Inches(0.75)

    headers = ["Bloom Level", "Marks", "%"]

    hdr = report_table.rows[0].cells

    for i in range(3):

        hdr[i].text = headers[i]

        p = hdr[i].paragraphs[0]

        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)

        run = p.runs[0]
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(255, 255, 255)

        shade = OxmlElement("w:shd")
        shade.set(qn("w:fill"), "4F7F82")
        hdr[i]._tc.get_or_add_tcPr().append(shade)

    # =====================================================
    # DATA ROWS
    # =====================================================

    for item in equal_weightage:

        row = report_table.add_row().cells

        row[0].text = str(item["blooms_level"])
        row[1].text = "{:.2f}".format(item["marks"])
        row[2].text = "{:.2f}%".format(item["percentage"])

        for cell in row:

            p = cell.paragraphs[0]
            p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)

            if p.runs:
                p.runs[0].font.size = Pt(9)

    # AFTER LOOP

    total = report_table.add_row().cells

    total[0].text = "Total"
    total[1].text = "{:.2f}".format(eq_total)
    total[2].text = "100%"

    for cell in total:

        shade = OxmlElement("w:shd")
        shade.set(qn("w:fill"), "EEEEEE")
        cell._tc.get_or_add_tcPr().append(shade)

    p = cell.paragraphs[0]

    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    if p.runs:
        p.runs[0].bold = True
        p.runs[0].font.size = Pt(9)

        document.add_paragraph()

    # =====================================================
    # REMOVE TEMP IMAGE
    # =====================================================

    remove_temp_image(equal_png)
    title_table = document.add_table(rows=1, cols=1)
    title_table.style = "Table Grid"
    title_table.autofit = False

    title_table.cell(0, 0).width = Inches(6.4)

    title_cell = title_table.cell(0, 0)

    shade = OxmlElement("w:shd")
    shade.set(qn("w:fill"), "4F7F82")
    title_cell._tc.get_or_add_tcPr().append(shade)

    p = title_cell.paragraphs[0]
    p.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    run = p.add_run("Bloom's Level Marks Distribution based on Actual Weightage %")
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(255, 255, 255)

    document.add_paragraph()

    # =====================================================
    # LAYOUT TABLE
    # =====================================================

    layout = document.add_table(rows=1, cols=2)
    layout.alignment = WD_TABLE_ALIGNMENT.CENTER
    layout.allow_autofit = False

    # Remove layout table borders
    tbl = layout._tbl
    tblPr = tbl.tblPr

    borders = OxmlElement("w:tblBorders")

    for edge in (
        "top",
        "left",
        "bottom",
        "right",
        "insideH",
        "insideV",
    ):
        border = OxmlElement(f"w:{edge}")
        border.set(qn("w:val"), "nil")
        borders.append(border)

    tblPr.append(borders)

    layout.columns[0].width = Inches(3.10)
    layout.columns[1].width = Inches(3.60)

    left = layout.cell(0, 0)
    right = layout.cell(0, 1)

    for cell in (left, right):
        for para in cell.paragraphs:
            para.paragraph_format.space_before = Pt(0)
            para.paragraph_format.space_after = Pt(0)

    # =====================================================
    # PIE CHART
    # =====================================================

    actual_png = svg_to_png(actual_chart_svg)

    pic_para = left.paragraphs[0]
    pic_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    pic_run = pic_para.add_run()
    pic_run.add_picture(actual_png, width=Inches(2.60))

    # =====================================================
    # REPORT TABLE
    # =====================================================

    report_table = right.add_table(rows=1, cols=3)
    report_table.style = "Table Grid"
    report_table.autofit = False
    report_table.alignment = WD_TABLE_ALIGNMENT.CENTER

    report_table.columns[0].width = Inches(1.60)
    report_table.columns[1].width = Inches(0.90)
    report_table.columns[2].width = Inches(0.90)

    headers = ["Bloom Level", "Marks", "%"]

    hdr = report_table.rows[0].cells

    for i in range(3):

        hdr[i].text = headers[i]

        p = hdr[i].paragraphs[0]

        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)

        run = p.runs[0]
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(255, 255, 255)

        shade = OxmlElement("w:shd")
        shade.set(qn("w:fill"), "4F7F82")
        hdr[i]._tc.get_or_add_tcPr().append(shade)

    # =====================================================
    # DATA ROWS
    # =====================================================

    for item in actual_weightage:

        row = report_table.add_row().cells

        row[0].text = str(item["blooms_level"])
        row[1].text = "{:.2f}".format(item["marks"])
        row[2].text = "{:.2f}%".format(item["percentage"])

        for cell in row:

            p = cell.paragraphs[0]
            p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)

            if p.runs:
                p.runs[0].font.size = Pt(9)

    # =====================================================
    # TOTAL ROW
    # =====================================================

    total = report_table.add_row().cells

    total[0].text = "Total"
    total[1].text = "{:.2f}".format(act_total)
    total[2].text = "100%"

    for cell in total:

        shade = OxmlElement("w:shd")
        shade.set(qn("w:fill"), "EEEEEE")
        cell._tc.get_or_add_tcPr().append(shade)

        p = cell.paragraphs[0]
        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)

        if p.runs:
            p.runs[0].bold = True
            p.runs[0].font.size = Pt(9)

    document.add_paragraph()

    # =====================================================
    # REMOVE TEMP IMAGE
    # =====================================================

    remove_temp_image(actual_png)
    document.add_paragraph()

    title_table = document.add_table(rows=1, cols=1)
    title_table.style = "Table Grid"

    cell = title_table.cell(0,0)

    shade = OxmlElement("w:shd")
    shade.set(qn("w:fill"), "4F7F82")
    cell._tc.get_or_add_tcPr().append(shade)

    p = cell.paragraphs[0]
    run = p.add_run("Note")
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(255,255,255)
    note_table = document.add_table(rows=3, cols=2)
    note_table.style = "Table Grid"
    note_table.autofit = False

    note_table.cell(0, 0).width = Inches(1.5)
    note_table.cell(0, 1).width = Inches(5.3)

    # -----------------------------------------------------
    # NOTE HEADER
    # -----------------------------------------------------

    header = note_table.rows[0].cells
    header[0].merge(header[1])

    header[0].text = "Note"

    shade = OxmlElement("w:shd")
    shade.set(qn("w:fill"), "4F7F82")
    header[0]._tc.get_or_add_tcPr().append(shade)

    p = header[0].paragraphs[0]
    p.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    run = p.runs[0]
    run.bold = True
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(255, 255, 255)

    # -----------------------------------------------------
    # DESCRIPTION
    # -----------------------------------------------------

    row = note_table.rows[1].cells

    row[0].text = "Description"
    row[1].text = (
        "The above pie chart depicts the individual Bloom's Level "
        "actual marks percentage distribution as in the question paper."
    )

    # -----------------------------------------------------
    # FORMULA
    # -----------------------------------------------------

    row = note_table.rows[2].cells

    row[0].text = "Formula"

    formula_para = row[1].paragraphs[0]
    formula_para.clear()

    r = formula_para.add_run("X = ")
    r.bold = True
    formula_para.add_run("Individual Bloom's Level marks\n")

    r = formula_para.add_run("Y = ")
    r.bold = True
    formula_para.add_run("Sum of all Bloom's Level marks\n")

    r = formula_para.add_run("% Distribution = ")
    r.bold = True
    formula_para.add_run("(X / Y) * 100")

    # =====================================================
    # NOTE TABLE STYLE
    # =====================================================

    for r in note_table.rows:

        for i, cell in enumerate(r.cells):

            for p in cell.paragraphs:

                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)

                if p.runs:
                    for run in p.runs:
                        run.font.size = Pt(9)

            if r != note_table.rows[0] and i == 0:

                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), "F3F4F6")
                cell._tc.get_or_add_tcPr().append(shade)

                if cell.paragraphs[0].runs:
                    cell.paragraphs[0].runs[0].bold = True

    # =====================================================
    # CLEANUP
    # =====================================================

    if temp_logo:
        remove_temp_image(temp_logo)

    # =====================================================
    # SAVE DOCUMENT
    # =====================================================

    file_stream = BytesIO()

    document.save(file_stream)

    file_stream.seek(0)

    # =====================================================
    # RETURN RESPONSE
    # =====================================================

    return StreamingResponse(
        file_stream,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={
            "Content-Disposition": (
                "attachment; " "filename=question_paper_analysis_report.docx"
            )
        },
    )
