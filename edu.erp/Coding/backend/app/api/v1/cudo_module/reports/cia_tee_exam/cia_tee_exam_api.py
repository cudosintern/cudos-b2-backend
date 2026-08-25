from turtle import heading, heading, heading, title

from click import group
from docx.oxml import OxmlElement
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi.responses import Response
from jinja2 import Template
from playwright.sync_api import sync_playwright
from docx import Document, document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import io
import os
import base64
from app import db
from app.db.models import (
    IEMSAcademicBatch,
    IEMOrganisation,
    IEMSCourses,
    IEMSemester
)

from app.core.database import get_db
# from app.access_control.api import get_current_user

router = APIRouter()

# ============================================================
# ACADEMIC BATCH DROPDOWN
# (Instead of Curriculum)
# ============================================================

@router.get("/academic-batch-dropdown")
def academic_batch_dropdown(
    db: Session = Depends(get_db),
):
    try:

        query = text("""
            SELECT
                ab.academic_batch_id,
                ab.academic_batch_code,
                d.dept_name
            FROM iems_academic_batch ab
            INNER JOIN iems_department d
                ON d.dept_id = ab.dept_id
            WHERE ab.status = 1
            ORDER BY d.dept_name, ab.academic_batch_code
        """)

        result = db.execute(query).fetchall()

        grouped = {}

        for row in result:

            dept = row.dept_name or "Others"

            if dept not in grouped:
                grouped[dept] = []

            grouped[dept].append({
                "value": row.academic_batch_id,
                "label": row.academic_batch_code
            })

        response = []

        for dept, curriculums in grouped.items():

            response.append({
                "department_name": dept,
                "curriculums": curriculums
            })

        return {
            "status": True,
            "data": response
        }

    except Exception as e:

        return {
            "status": False,
            "message": str(e)
        }


# ============================================================
# SEMESTER DROPDOWN
# (Instead of crclm_term)
# ============================================================

@router.get("/semester-dropdown")
def semester_dropdown(
    academic_batch_id: int = Query(...),
    db: Session = Depends(get_db),
    # current_user: dict = Depends(get_current_user)
):
    try:

        query = text("""
            SELECT
                semester_id AS value,
                CONCAT(semester, ' - ', term_name) AS label
            FROM iems_semester
            WHERE academic_batch_id = :academic_batch_id
            ORDER BY semester
        """)

        result = db.execute(
            query,
            {
                "academic_batch_id": academic_batch_id
            }
        ).fetchall()

        data = [
            {
                "value": row.value,
                "label": row.label
            }
            for row in result
        ]

        return {
            "status": True,
            "data": data
        }

    except Exception as e:
        return {
            "status": False,
            "message": str(e)
        }


# ============================================================
# COURSE DROPDOWN
# ============================================================

@router.get("/course-dropdown")
def course_dropdown(
    academic_batch_id: int = Query(...),
    semester_id: int = Query(...),
    db: Session = Depends(get_db),
    # current_user: dict = Depends(get_current_user)
):
    try:

        query = text("""
            SELECT DISTINCT
                c.crs_id AS value,
                CONCAT(c.crs_title, ' (', c.crs_code, ')') AS label
            FROM iems_courses c
            INNER JOIN cudos_course_clo_owner co
                ON co.crs_id = c.crs_id
            WHERE co.academic_batch_id = :academic_batch_id
            AND co.semester_id = :semester_id
            ORDER BY c.crs_title
        """)

        result = db.execute(
            query,
            {
                "academic_batch_id": academic_batch_id,
                "semester_id": semester_id
            }
        ).fetchall()

        data = [
            {
                "value": row.value,
                "label": row.label
            }
            for row in result
        ]

        return {
            "status": True,
            "data": data
        }

    except Exception as e:
        return {
            "status": False,
            "message": str(e)
        }


# ============================================================
# OCCASION DROPDOWN
# ============================================================

@router.get("/occasion-dropdown")
def occasion_dropdown(
    academic_batch_id: int = Query(...),
    semester_id: int = Query(...),
    crs_id: int = Query(...),
    exam_type: str = Query(...),
    db: Session = Depends(get_db),
):

    query = text("""
        SELECT DISTINCT
            iao.ao_id AS value,
            iao.ao_name AS label
        FROM iems_assessment_occasions iao
        INNER JOIN iems_semester s
            ON s.academic_batch_id = iao.academic_batch_id
        WHERE iao.academic_batch_id = :academic_batch_id
          AND s.semester_id = :semester_id
          AND iao.semester_id = s.semester
          AND iao.crs_id = :crs_id
          AND iao.status = 1
        ORDER BY iao.ao_name
    """)

    result = db.execute(
        query,
        {
            "academic_batch_id": academic_batch_id,
            "semester_id": semester_id,
            "crs_id": crs_id,
        },
    ).fetchall()

    return {
        "status": True,
        "data": [
            {
                "value": row.value,
                "label": row.label
            }
            for row in result
        ]
    }


# ============================================================
# QUESTION PAPER REPORT
# ============================================================

@router.get("/question-paper-report")
def question_paper_report(
    academic_batch_id: int = Query(...),
    semester_id: int = Query(...),
    crs_id: int = Query(...),
    exam_type: str = Query(...),       # CIA / TEE / MTE
    ao_id: int = Query(None),
    db: Session = Depends(get_db),
    # current_user: dict = Depends(get_current_user)
):
    try:

        # ====================================================
        # GET QUESTION PAPER HEADER
        # ====================================================

        header_query = text("""
            SELECT
                qd.qpd_id,
                qd.qpd_title,
                qd.qpd_timing,
                qd.qpd_max_marks,

                c.crs_title,
                c.crs_code,

                ab.academic_batch_code,

                s.semester,
                s.term_name

            FROM cudos_qp_definition qd

            INNER JOIN iems_assessment_occasions iao
                ON iao.qpd_id = qd.qpd_id

            INNER JOIN iems_courses c
                ON c.crs_id = qd.crs_id

            INNER JOIN iems_academic_batch ab
                ON ab.academic_batch_id = qd.academic_batch_id

            INNER JOIN iems_semester s
                ON s.semester_id = qd.semester_id

            WHERE qd.academic_batch_id = :academic_batch_id
            AND qd.semester_id = :semester_id
            AND qd.crs_id = :crs_id

            AND (
                :ao_id IS NULL
                OR iao.ao_id = :ao_id
            )

            AND (
                (:exam_type = 'CIA' AND qd.qpd_type = 3)
                OR
                (:exam_type = 'MTE' AND qd.qpd_type = 4)
                OR
                (:exam_type = 'TEE' AND qd.qpd_type = 5)
            )

            ORDER BY qd.qpd_id DESC
            LIMIT 1
        """)

        header_result = db.execute(
            header_query,
            {
                "academic_batch_id": academic_batch_id,
                "semester_id": semester_id,
                "crs_id": crs_id,
                "exam_type": exam_type,
                 "ao_id": ao_id
            }
        ).fetchone()

        if not header_result:
            return {
                "status": False,
                "message": "Question Paper Not Found"
            }

        qpd_id = header_result.qpd_id
        or_query = text("""
            SELECT
                question_one,
                question_two
            FROM cudos_qp_or_mapping_definition
            WHERE qpd_id = :qpd_id
        """)

        or_result = db.execute(
            or_query,
            {"qpd_id": qpd_id}
        ).fetchall()

        or_groups = []

        for row in or_result:

            group_a = [
                int(x)
                for x in (row.question_one or "").split(",")
                if x.strip()
            ]

            group_b = [
                int(x)
                for x in (row.question_two or "").split(",")
                if x.strip()
            ]

            or_groups.append({
                "A": group_a,
                "B": group_b
            })

        # ====================================================
        # GET QUESTIONS
        # ====================================================

        question_query = text("""
            SELECT
                qm.qp_mq_id,

                CASE
                    WHEN qm.qp_subq_code IS NOT NULL
                    THEN qm.qp_subq_code
                    ELSE qm.qp_mq_code
                END AS qno,

                qm.qp_content AS question,

                qm.qp_subq_marks AS marks,

                qu.qp_unit_code,

                qm.qp_mq_flag

            FROM cudos_qp_mainquestion_definition qm

            INNER JOIN cudos_qp_unit_definition qu
                ON qu.qpd_unitd_id = qm.qp_unitd_id

            WHERE qu.qpd_id = :qpd_id

            ORDER BY qm.qp_mq_id
        """)

        question_result = db.execute(
            question_query,
            {
                "qpd_id": qpd_id
            }
        ).fetchall()

        question_map = {}
        question_order = []

        for row in question_result:

            q = {
                "qp_mq_id": row.qp_mq_id,
                "qno": row.qno,
                "question": row.question,
                "marks": float(row.marks) if row.marks else 0,
                "unit": row.qp_unit_code,

                "mandatory": row.qp_mq_flag == 1,

                "or_group": False,

                # Used for drawing thick border
                "start_block": False
            }

            question_map.setdefault(row.qp_mq_id, []).append(q)

            if row.qp_mq_id not in question_order:
                question_order.append(row.qp_mq_id)

        questions = []
        used = set()

        for mq_id in question_order:

            if mq_id in used:
                continue

            found = False

            for group in or_groups:

                if mq_id in group["A"] or mq_id in group["B"]:

                    if used.intersection(group["A"]) or used.intersection(group["B"]):
                        continue

                    used.update(group["A"])
                    used.update(group["B"])

                    # First Group
                    first = True

                    for qid in group["A"]:
                        for q in question_map.get(qid, []):

                            q["or_group"] = True

                            # First question gets thick border
                            q["start_block"] = first
                            first = False

                            questions.append(q)

                    # OR Row
                    questions.append({
                        "is_or": 1,
                        "qno": "",
                        "question": "OR",
                        "marks": ""
                    })

                    # Second Group
                    first = False

                    for qid in group["B"]:
                        for q in question_map.get(qid, []):

                            q["or_group"] = True

                            # Continue with thin border
                            q["start_block"] = first

                            questions.append(q)

                    found = True
                    break

            if not found:
                used.add(mq_id)
                for q in question_map.get(mq_id, []):

                    q["or_group"] = False

                    # Every normal question starts a new block
                    q["start_block"] = True

                    questions.append(q)

        # ====================================================
        # BLOOMS LEVEL DISTRIBUTION
        # ====================================================

        blooms_query = text("""
            CALL cudos_getBloomsLevelMarksDistribution(
                :courseID,
                :qpid,
                :qpType
            )
        """)

        blooms_result = db.execute(
            blooms_query,
            {
                "courseID": crs_id,
                "qpid": qpd_id,
                "qpType": exam_type
            }
        ).fetchall()

        blooms_data = []

        for row in blooms_result:
            blooms_data.append({
                "bloom_id": row.bloom_id,
                "description": row.description,
                "blooms_level": row.BloomsLevel,
                "total_marks": float(row.TotalMarks)
                    if row.TotalMarks else 0,
                "percentage_distribution":
                    float(row.PercentageDistribution)
                    if row.PercentageDistribution else 0,
                "weightage_marks":
                    float(row.weightage_marks)
                    if row.weightage_marks else 0
            })

        # ====================================================
        # CO DISTRIBUTION
        # ====================================================

        co_query = text("""
            CALL cudos_getCOLevelMarksDistribution(
                :courseID,
                :qpid
            )
        """)

        co_result = db.execute(
            co_query,
            {
                "courseID": crs_id,
                "qpid": qpd_id
            }
        ).fetchall()

        co_data = []

        for row in co_result:
            co_data.append({
                "clo_id": row.clo_id,
                "clo_code": row.clocode,
                "clo_statement": row.clo_statement,
                "total_marks":
                    float(row.TotalMarks)
                    if row.TotalMarks else 0,
                "percentage_distribution":
                    float(row.PercentageDistribution)
                    if row.PercentageDistribution else 0
            })

        # ====================================================
        # FINAL RESPONSE
        # ====================================================

        return {
            "status": True,

            "header": {
                "qpd_id": header_result.qpd_id,
                "qpd_title": header_result.qpd_title,
                "qpd_timing": header_result.qpd_timing,
                "maximum_marks": header_result.qpd_max_marks,

                "course_name": header_result.crs_title,
                "course_code": header_result.crs_code,

                "academic_batch":
                    header_result.academic_batch_code,

                "semester":
                    header_result.semester,

                "term_name":
                    header_result.term_name
            },

            "questions": questions,

            "blooms_distribution": blooms_data,

            "co_distribution": co_data
        }

    except Exception as e:
        return {
            "status": False,
            "message": str(e)
        }
    
# =========================================================
# PDF EXPORT
# =========================================================

from fastapi.responses import Response
from jinja2 import Template
from playwright.sync_api import sync_playwright

import os
import base64

from app.db.models import (
    IEMOrganisation,
    IEMSAcademicBatch,
    IEMSCourses,
    IEMSemester
)


@router.get("/question-paper-report/pdf")
def export_question_paper_pdf(
    academic_batch_id: int,
    semester_id: int,
    crs_id: int,
    exam_type: str,
    ao_id: int = None,
    db: Session = Depends(get_db)
):

    # =====================================================
    # REPORT DATA
    # =====================================================

    report = question_paper_report(
        academic_batch_id=academic_batch_id,
        semester_id=semester_id,
        crs_id=crs_id,
        exam_type=exam_type,
        ao_id=ao_id,
        db=db
    )

    if not report.get("status"):
        return report

    header = report["header"]
    questions = report["questions"]

    # =====================================================
    # COURSE
    # =====================================================

    course = (
        db.query(IEMSCourses)
        .filter(
            IEMSCourses.crs_id == crs_id
        )
        .first()
    )

    course_name = ""
    course_code = ""

    if course:

        course_name = course.crs_title
        course_code = course.crs_code

    department_query = text("""
        SELECT d.dept_name
        FROM iems_academic_batch ab
        INNER JOIN iems_department d
            ON d.dept_id = ab.dept_id
        WHERE ab.academic_batch_id = :academic_batch_id
    """)

    department_result = db.execute(
        department_query,
        {"academic_batch_id": academic_batch_id}
    ).fetchone()

    department_name = department_result.dept_name if department_result else ""

    # =====================================================
    # ORGANISATION
    # =====================================================

    organisation = (
        db.query(IEMOrganisation)
        .first()
    )

    org_name = ""
    org_logo = ""

    if organisation:

        org_name = organisation.org_name or ""

        if organisation.profile_image:

            image_path = os.path.join(
                "uploads",
                "org",
                organisation.profile_image
            )

            if os.path.exists(image_path):

                with open(image_path, "rb") as img:

                    encoded = base64.b64encode(
                        img.read()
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

    font-family:Arial, Helvetica, sans-serif;
    font-size:11px;
    color:#000;
    margin:0;
    padding:0;

}

.main-heading{

    font-size:18px;
    font-weight:bold;
    color:#4f7f82;
    margin-bottom:12px;

}

.header-table{

    width:100%;
    border-collapse:collapse;
    margin-bottom:10px;

}

.header-table td{

    border:1px solid #d1d5db;
    padding:8px;
    font-size:11px;

}

.question-table{

    width:100%;
    border-collapse:collapse;
    table-layout:fixed;

}

.question-table th{

    background:#f3f4f6;
    border:1px solid #d1d5db;
    padding:8px;
    font-size:11px;
    font-weight:bold;

}

.question-table td{

    border:1px solid #d1d5db;
    padding:8px;
    font-size:10px;
    vertical-align:top;
    word-wrap:break-word;

}

.qno{

    width:10%;
    text-align:center;

}

.question{

    width:80%;

}

.marks{

    width:10%;
    text-align:center;

}

.or-row{

    text-align:center;
    font-weight:bold;
    background:#fafafa;

}

.block-start{

    border-top:2px solid #444 !important;

}

</style>

</head>

<body>

<div class="main-heading">
CIA / TEE Question Paper Report
</div>

<table class="header-table">

<tr>

<td colspan="3" style="text-align:center;font-weight:bold;">

Question Paper Title :
{{ header.qpd_title }}

</td>

</tr>

<tr>

<td width="30%">

Duration :
{{ header.qpd_timing }}

</td>

<td width="40%">

Course :
{{ header.course_name }}
({{ header.course_code }})

</td>

<td width="30%">

Maximum Marks :
{{ header.maximum_marks }}

</td>

</tr>

</table>
<!-- NOTE -->
<div
    style="
        font-size:11px;
        margin:10px 0;
        padding:4px 0;
    "
>
    <strong>Note :</strong>
    An asterisk
    <span style="color:red;font-weight:bold;">(*)</span>
    indicates a mandatory question.
</div>                             
<table class="question-table">

<thead>

<tr>

<th class="qno">
Q.No
</th>

<th class="question">
Question
</th>

<th class="marks">
Marks
</th>

</tr>

</thead>

<tbody>

{% if questions %}

{% for item in questions %}

    <!-- OR ROW -->

    {% if item.is_or %}

    <tr>

        <td
            colspan="3"
            class="or-row"
            style="
                border-top:1px solid #999;
                border-bottom:1px solid #999;
                padding:10px;
            "
        >

            OR

        </td>

    </tr>

    {% else %}

    <tr>

        <!-- QUESTION NUMBER -->

        <td
            {% if item.start_block %}
                class="block-start"
            {% endif %}
        >

            {{ item.qno }}

            {% if item.mandatory %}
                <span style="color:red;font-weight:bold;">
                    *
                </span>
            {% endif %}

        </td>

        <!-- QUESTION -->

        <td
            {% if item.start_block %}
                class="block-start"
            {% endif %}
        >

            {{ item.question }}

        </td>

        <!-- MARKS -->

        <td
            {% if item.start_block %}
                class="block-start"
            {% endif %}
        >

            {{ item.marks }}

        </td>

    </tr>

    {% endif %}

{% endfor %}

{% else %}

<tr>

<td colspan="3" style="text-align:center;padding:20px;">

No Question Paper Found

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
    header=header,
    questions=questions,
    course_name=course_name,
    course_code=course_code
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

            landscape=False,

            print_background=True,

            display_header_footer=True,

            margin={
                "top": "95px",
                "bottom": "55px",
                "left": "20px",
                "right": "20px"
            },

            # =================================================
            # HEADER
            # =================================================

            header_template=f"""

<div
style="
width:100%;
font-family:Arial;
padding:0 10px;
">

<table
style="
width:100%;
border-collapse:collapse;
border:none;
">

<tr>

<td
style="
width:18%;
border:none;
vertical-align:middle;
">

{
f'<img src="{org_logo}" style="height:55px;">'
if org_logo else ''
}

</td>

<td
style="
width:64%;
border:none;
text-align:center;
">

<div
style="
font-size:16px;
font-weight:bold;
color:#000;
">
{org_name}
</div>

<div
style="
font-size:12px;
font-weight:bold;
margin-top:3px;
color:#444;
">
{department_name}
</div>

<div
style="
font-size:10px;
margin-top:3px;
">
Question Paper Report
</div>

</tr>

</table>

<div
style="
width:100%;
border-bottom:1px solid #d1d5db;
margin-top:8px;
">
</div>

</div>

""",

            # =================================================
            # FOOTER
            # =================================================

            footer_template="""

<div
style="
width:100%;
font-family:Arial;
font-size:8px;
padding:0 10px;
">

<div
style="
border-top:1px solid #d1d5db;
padding-top:5px;
">

<table
style="
width:100%;
border:none;
">

<tr>

<td
style="
border:none;
text-align:left;
font-size:8px;
">

Powered by www.incidos.com

</td>

<td
style="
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

            "inline; filename=question_paper_report.pdf"

        }

    )

def remove_table_border(table):

    tbl = table._tbl
    tblPr = tbl.tblPr

    borders = OxmlElement("w:tblBorders")

    for edge in [
        "top",
        "left",
        "bottom",
        "right",
        "insideH",
        "insideV"
    ]:

        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "nil")
        borders.append(element)

    tblPr.append(borders)


# ============================================================
# CELL MARGIN
# ============================================================

def set_cell_margin(
    cell,
    top=40,
    start=50,
    bottom=40,
    end=50
):

    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()

    tcMar = OxmlElement("w:tcMar")

    for margin in (
        ("top", top),
        ("start", start),
        ("bottom", bottom),
        ("end", end),
    ):

        node = OxmlElement(f"w:{margin[0]}")
        node.set(qn("w:w"), str(margin[1]))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)

    tcPr.append(tcMar)


# ============================================================
# DOC EXPORT
# ============================================================

@router.get("/question-paper-report/doc")
def export_question_paper_doc(
    academic_batch_id: int,
    semester_id: int,
    crs_id: int,
    exam_type: str,
    ao_id: int = None,
    db: Session = Depends(get_db)
):

    # =====================================================
    # REPORT
    # =====================================================

    report = question_paper_report(
        academic_batch_id=academic_batch_id,
        semester_id=semester_id,
        crs_id=crs_id,
        exam_type=exam_type,
        ao_id=ao_id,
        db=db
    )

    if not report.get("status"):
        return report

    header = report["header"]
    questions = report["questions"]

    # =====================================================
    # COURSE
    # =====================================================

    course = (
        db.query(IEMSCourses)
        .filter(IEMSCourses.crs_id == crs_id)
        .first()
    )

    course_name = ""
    course_code = ""

    if course:
        course_name = course.crs_title or ""
        course_code = course.crs_code or ""

    # =====================================================
    # DEPARTMENT
    # =====================================================

    department_query = text("""

        SELECT
            d.dept_name

        FROM iems_academic_batch ab

        INNER JOIN iems_department d

            ON d.dept_id = ab.dept_id

        WHERE ab.academic_batch_id=:academic_batch_id

    """)

    department = db.execute(
        department_query,
        {
            "academic_batch_id": academic_batch_id
        }
    ).fetchone()

    department_name = ""

    if department:
        department_name = department.dept_name

    # =====================================================
    # ORGANISATION
    # =====================================================

    organisation = db.query(IEMOrganisation).first()

    org_name = ""
    logo_path = None

    if organisation:

        org_name = organisation.org_name or ""

        if organisation.profile_image:

            image_path = os.path.join(
                "uploads",
                "org",
                organisation.profile_image
            )

            if os.path.exists(image_path):
                logo_path = image_path

    # =====================================================
    # DOCUMENT
    # =====================================================

    document = Document()

    section = document.sections[0]

    section.left_margin = Inches(0.30)
    section.right_margin = Inches(0.30)
    section.top_margin = Inches(0.30)
    section.bottom_margin = Inches(0.35)

    # =====================================================
    # DEFAULT FONT
    # =====================================================

    style = document.styles["Normal"]

    style.font.name = "Arial"
    style.font.size = Pt(8)

    style.paragraph_format.space_before = Pt(0)
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.line_spacing = 1

    # =====================================================
    # HEADER TABLE
    # =====================================================

    header_table = document.add_table(
        rows=1,
        cols=3
    )

    header_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_table.autofit = False

    remove_table_border(header_table)

    header_table.columns[0].width = Inches(0.90)
    header_table.columns[1].width = Inches(5.80)
    header_table.columns[2].width = Inches(0.80)

    for row in header_table.rows:
        for cell in row.cells:
            set_cell_margin(cell)

    # =====================================================
    # LOGO
    # =====================================================

    logo = header_table.cell(0, 0)

    p = logo.paragraphs[0]
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    if logo_path:

        run = p.add_run()

        run.add_picture(
            logo_path,
            width=Inches(0.70)
        )

    # =====================================================
    # ORGANISATION NAME
    # =====================================================

    center = header_table.cell(0, 1)

    p = center.paragraphs[0]
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    run = p.add_run(org_name)
    run.bold = True
    run.font.size = Pt(14)

    # =====================================================
    # DEPARTMENT NAME
    # =====================================================

    p = center.add_paragraph()
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    run = p.add_run(department_name)
    run.bold = True
    run.font.size = Pt(10)

    # =====================================================
    # REPORT NAME
    # =====================================================


    # =====================================================
    # EXAM TYPE
    # =====================================================

    right = header_table.cell(0, 2)

    p = right.paragraphs[0]
    p.alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT

    # run = p.add_run(f"Exam : {exam_type}")
    run.bold = True
    run.font.size = Pt(8)

    # =====================================================
    # SPACE
    # =====================================================

    document.add_paragraph()

    # =====================================================
    # QUESTION PAPER TITLE
    # =====================================================

    from docx.shared import RGBColor

    heading = document.add_paragraph()

    heading.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

    run = heading.add_run("CIA / TEE Question Paper Report")

    run.font.name = "Arial"
    run.font.size = Pt(16)      # changed from 20 to 16
    run.bold = True
    run.font.color.rgb = RGBColor(79, 127, 130)

    heading.paragraph_format.space_before = Pt(0)
    heading.paragraph_format.space_after = Pt(6)
    title = document.add_paragraph()

    title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    run = title.add_run(
        f"Question Paper Title : {header['qpd_title']}"
    )

    run.bold = True
    run.font.size = Pt(14)

    title.paragraph_format.space_after = Pt(8)
    details = document.add_table(
        rows=2,
        cols=3
    )

    details.style = "Table Grid"
    details.alignment = WD_TABLE_ALIGNMENT.CENTER
    details.autofit = False

    details.columns[0].width = Inches(1.50)
    details.columns[1].width = Inches(4.30)
    details.columns[2].width = Inches(1.30)

    # -------------------------
    # HEADER ROW
    # -------------------------

    headers = [
        "Duration",
        "Course",
        "Maximum Marks"
    ]

    for i, value in enumerate(headers):

        cell = details.cell(0, i)

        p = cell.paragraphs[0]
        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        run = p.add_run(value)
        run.bold = True
        run.font.size = Pt(11)

    # -------------------------
    # VALUE ROW
    # -------------------------

    values = [

        str(header["qpd_timing"]),

        f"{course_name}\n({course_code})",

        str(header["maximum_marks"])

    ]

    for i, value in enumerate(values):

        cell = details.cell(1, i)

        p = cell.paragraphs[0]
        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        run = p.add_run(value)
        run.font.size = Pt(11)

    document.add_paragraph().paragraph_format.space_after = Pt(4)

    note_para = document.add_paragraph()

    # Align Note with Question Table
    note_para.paragraph_format.left_indent = Inches(0.25)

    note_para.paragraph_format.space_before = Pt(2)
    note_para.paragraph_format.space_after = Pt(4)

    # "Note :"
    run = note_para.add_run("Note : ")
    run.bold = True
    run.font.size = Pt(11)

    # Text before asterisk
    run = note_para.add_run("An asterisk ")
    run.font.size = Pt(11)

    # Red asterisk
    from docx.shared import RGBColor

    run = note_para.add_run("(*)")
    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(255, 0, 0)

    # Remaining text
    run = note_para.add_run(" indicates a mandatory question.")
    run.font.size = Pt(11)

    # =====================================================
    # QUESTION TABLE
    # =====================================================

    table = document.add_table(
        rows=1,
        cols=3
    )

    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_indent = table._tbl.tblPr

    tblInd = OxmlElement("w:tblInd")
    tblInd.set(qn("w:w"), "360")      # 360 = 0.25 inch
    tblInd.set(qn("w:type"), "dxa")

    table_indent.append(tblInd)
    table.autofit = False

    table.columns[0].width = Inches(0.80)
    table.columns[1].width = Inches(5.70)
    table.columns[2].width = Inches(0.80)

    # =====================================================
    # TABLE HEADER
    # =====================================================

    hdr = table.rows[0].cells

    headers = [

        "Q.No",

        "Question",

        "Marks"

    ]

    for i in range(3):

        p = hdr[i].paragraphs[0]

        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        run = p.add_run(headers[i])

        run.bold = True

        run.font.size = Pt(11)

    # =====================================================
    # QUESTIONS
    # =====================================================

    for item in questions:

        # --------------------------------------------
        # OR ROW
        # --------------------------------------------

        if item.get("is_or"):

            row = table.add_row()

            merged = row.cells[0].merge(row.cells[2])

            p = merged.paragraphs[0]

            p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

            run = p.add_run("OR")

            run.bold = True
            run.font.size = Pt(10)

            continue

        # --------------------------------------------
        # NORMAL QUESTION
        # --------------------------------------------

        cells = table.add_row().cells

        qno = item["qno"]

        if item.get("mandatory"):
            qno += " *"

        # --------------------------------------------
        # QUESTION NUMBER
        # --------------------------------------------

        p = cells[0].paragraphs[0]

        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        run = p.add_run(qno)

        run.font.size = Pt(11)

        if item.get("mandatory"):
            run.bold = False 

        # --------------------------------------------
        # QUESTION
        # --------------------------------------------

        p = cells[1].paragraphs[0]

        p.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

        run = p.add_run(item["question"])

        run.font.size = Pt(11)

        # --------------------------------------------
        # MARKS
        # --------------------------------------------

        p = cells[2].paragraphs[0]

        p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

        run = p.add_run(str(item["marks"]))

        run.font.size = Pt(8)

        # --------------------------------------------
        # BLOCK START (THICK TOP BORDER)
        # --------------------------------------------

        if item.get("start_block"):

            for cell in cells:

                tcPr = cell._tc.get_or_add_tcPr()

                borders = tcPr.first_child_found_in("w:tcBorders")

                if borders is None:

                    borders = OxmlElement("w:tcBorders")

                    tcPr.append(borders)

                top = OxmlElement("w:top")

                top.set(qn("w:val"), "single")
                top.set(qn("w:sz"), "12")
                top.set(qn("w:color"), "000000")

                borders.append(top)
                from docx.enum.text import WD_TAB_ALIGNMENT

    section = document.sections[0]
    footer = section.footer

    p = footer.paragraphs[0]
    p.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

    # ----------------------------
    # Horizontal line above footer
    # ----------------------------

    pPr = p._p.get_or_add_pPr()

    pBdr = OxmlElement("w:pBdr")
    top = OxmlElement("w:top")

    top.set(qn("w:val"), "single")
    top.set(qn("w:sz"), "8")
    top.set(qn("w:space"), "2")
    top.set(qn("w:color"), "000000")

    pBdr.append(top)
    pPr.append(pBdr)

    # Right tab stop
    tab_stops = p.paragraph_format.tab_stops
    tab_stops.add_tab_stop(Inches(7.1), WD_TAB_ALIGNMENT.RIGHT)

    # Left text
    run = p.add_run("Powered by www.incidos.com")
    run.font.name = "Arial"
    run.font.size = Pt(7)

    # Move to right
    p.add_run("\t")

    # Right text
    run = p.add_run("Page ")
    run.font.name = "Arial"
    run.font.size = Pt(7)

    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)

    run = p.add_run(" of ")
    run.font.name = "Arial"
    run.font.size = Pt(7)

    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "NUMPAGES")
    p._p.append(fld)

    # =====================================================
    # SAVE DOCUMENT
    # =====================================================

    output = io.BytesIO()

    document.save(output)

    output.seek(0)

    # =====================================================
    # RETURN DOCX
    # =====================================================

    return Response(

        content=output.getvalue(),

        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",

        headers={
            "Content-Disposition":
            "attachment; filename=question_paper_report.docx"
        }

    )