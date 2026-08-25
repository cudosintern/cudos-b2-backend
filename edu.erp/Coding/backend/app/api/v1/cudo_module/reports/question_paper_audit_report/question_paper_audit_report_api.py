from pydoc import doc
import math
import base64
import tempfile
from playwright.sync_api import sync_playwright
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.orm import Session
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import os
from docx.shared import (
    Pt,
    Inches,
    RGBColor,
)
from docx.enum.text import (
    WD_PARAGRAPH_ALIGNMENT,
)
from docx.enum.table import (
    WD_CELL_VERTICAL_ALIGNMENT,
)
from docx import Document, document
from io import BytesIO
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import table, text
from app import db
from app.access_control.schemas import organisation
from app.core.database import get_db
from fastapi.responses import StreamingResponse
from app.db.models import (
     IEMSAcademicBatch,
    IEMProgram,
    IEMSemester,
    IEMSCourses,
    CudosMapCoursetoCourseInstructor,
    CudosCourseCloOwner,
    IEMSCourseType,
    IEMSAssessmentOccasions,
    IEMSUsers,
    IEMOrganisation
)

router = APIRouter()

# ==========================================================
# ACADEMIC BATCH DROPDOWN
# ==========================================================

@router.get("/academic-batch-dropdown")
def academic_batch_dropdown(
    db: Session = Depends(get_db)
):

    rows = (
        db.query(
            IEMSAcademicBatch.academic_batch_id,
            IEMSAcademicBatch.academic_batch_code,
            IEMProgram.pgm_title,
        )
        .join(
            IEMProgram,
            IEMProgram.pgm_id == IEMSAcademicBatch.pgm_id,
        )
        .filter(
            IEMSAcademicBatch.status == 1,
        )
        .order_by(
            IEMProgram.pgm_title,
            IEMSAcademicBatch.academic_batch_code,
        )
        .all()
    )

    grouped = {}

    for row in rows:

        if row.pgm_title not in grouped:
            grouped[row.pgm_title] = []

        grouped[row.pgm_title].append({
            "value": row.academic_batch_id,
            "label": row.academic_batch_code,
        })

    return {
        "status": True,
        "data": [
            {
                "label": title,
                "options": options,
            }
            for title, options in grouped.items()
        ],
    }


# ==========================================================
# SEMESTER DROPDOWN
# ==========================================================

@router.get("/semester-dropdown")
def semester_dropdown(
    academic_batch_id: int = Query(...),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(
            IEMSemester.semester_id,
            IEMSemester.term_name,
            IEMSemester.semester,
        )
        .filter(
            IEMSemester.academic_batch_id == academic_batch_id,
            IEMSemester.status == 1,
        )
        .order_by(
            IEMSemester.semester
        )
        .all()
    )

    return [
        {
            "value": r.semester_id,
            "label": r.term_name
            if r.term_name
            else f"Semester {r.semester}",
        }
        for r in rows
    ]


# ==========================================================
# CHECK DATABASE CONNECTION
# ==========================================================

@router.get("/test")
def test_connection(
    db: Session = Depends(get_db),
):
    result = db.execute(
        text("SELECT 1")
    ).scalar()

    return {
        "status": "success",
        "database": result,
    }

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


# ==========================================================
# COURSE DETAILS
# ==========================================================

@router.get("/course-details")
def course_details(
    course_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """
    Returns course mode and basic details.

    course_mode:
        0 = Theory
        1 = Lab
    """

    row = (
        db.query(
            IEMSCourses.crs_id,
            IEMSCourses.crs_code,
            IEMSCourses.crs_title,
            IEMSCourses.crs_mode,
            IEMSCourses.credit_hours,
            IEMSCourses.total_credits,
            IEMSCourses.cia_weightage,
            IEMSCourses.see_weightage,
        )
        .filter(
            IEMSCourses.crs_id == course_id
        )
        .first()
    )

    if not row:
        raise HTTPException(
            status_code=404,
            detail="Course not found",
        )

    return {
        "course_id": row.crs_id,
        "course_code": row.crs_code,
        "course_title": row.crs_title,
        "course_mode": row.crs_mode,
        "credit_hours": row.credit_hours,
        "total_credits": row.total_credits,
        "cia_weightage": row.cia_weightage,
        "see_weightage": row.see_weightage,
    }


# ==========================================================
# COURSE MODE ONLY
# ==========================================================

@router.get("/course-mode")
def course_mode(
    course_id: int = Query(...),
    db: Session = Depends(get_db),
):
    """
    Small API if only crs_mode is required.
    """

    mode = (
        db.query(
            IEMSCourses.crs_mode
        )
        .filter(
            IEMSCourses.crs_id == course_id
        )
        .scalar()
    )

    if mode is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found",
        )

    return {
        "course_mode": mode
    }

@router.get("/blooms-distribution")
def blooms_distribution(
    course_id: int = Query(...),
    qpid_list: str = Query(default=""),
    db: Session = Depends(get_db),
):
    """
    Returns Bloom's Level Marks Distribution.

    qpid_list:
        ""      -> All Question Papers
        "12,15" -> Selected Question Papers
    """

    sql = text("""
        CALL cudos_getBloomsLevelMarksDistributionforReport(
            :course_id,
            :qpid_list
        )
    """)

    result = db.execute(
        sql,
        {
            "course_id": course_id,
            "qpid_list": qpid_list,
        },
    )

    rows = result.mappings().all()

    result.close()

    total_weightage = sum(float(r["weightage_marks"] or 0) for r in rows)

    return [
        {
            "bloom_id": r["bloom_id"],
            "name": r["BloomsLevel"],
            "description": r["description"],
            "total_marks": float(r["TotalMarks"] or 0),
            "weightage_marks": float(r["weightage_marks"] or 0),
            "value": round(
                (
                    float(r["weightage_marks"] or 0) * 100 / total_weightage
                ) if total_weightage else 0,
                2,
            ),
        }
        for r in rows
    ]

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

def format_header(cell, text):

    cell.text = str(text)

    for paragraph in cell.paragraphs:

        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

        for run in paragraph.runs:

            run.bold = True
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(0, 0, 0)   # BLACK FONT


    # REMOVE BACKGROUND COLOR
    tcPr = cell._tc.get_or_add_tcPr()

    shd = tcPr.find(qn("w:shd"))

    if shd is not None:
        tcPr.remove(shd)


    cell.vertical_alignment = (
        WD_CELL_VERTICAL_ALIGNMENT.CENTER
    )



def format_cell(cell, text, align="left"):

    cell.text = str(text)


    for paragraph in cell.paragraphs:

        if align == "center":
            paragraph.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER
            )
        else:
            paragraph.alignment = (
                WD_ALIGN_PARAGRAPH.LEFT
            )


        for run in paragraph.runs:

            run.font.size = Pt(9)



    cell.vertical_alignment = (
        WD_CELL_VERTICAL_ALIGNMENT.CENTER
    )

def add_section_row(table, title):
    row = table.add_row()

    merged = row.cells[0].merge(row.cells[1])
    merged = merged.merge(row.cells[2])
    merged = merged.merge(row.cells[3])

    format_cell(merged, title)

    run = merged.paragraphs[0].runs[0]
    run.bold = True
    run.font.size = Pt(11)
def add_question(table, sno, checklist):
    row = table.add_row().cells

    format_cell(row[0], sno, "center")
    format_cell(row[1], checklist)
    format_cell(row[2], "")
    format_cell(row[3], "")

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
    academic_batch_id: int = Query(...),
    semester_id: int = Query(...),
    course_id: int = Query(...),
    db: Session = Depends(get_db),
):

    # ======================================================
    # FETCH COURSE DETAILS
    # ======================================================

    course = (
        db.query(IEMSCourses)
        .filter(
            IEMSCourses.crs_id == course_id
        )
        .first()
    )

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )


    batch = (
        db.query(IEMSAcademicBatch)
        .filter(
            IEMSAcademicBatch.academic_batch_id
            == academic_batch_id
        )
        .first()
    )


    semester = (
        db.query(IEMSemester)
        .filter(
            IEMSemester.semester_id
            == semester_id
        )
        .first()
    )


    department = db.execute(
        text("""
            SELECT
                d.dept_name
            FROM iems_courses c
            INNER JOIN iems_department d
                ON d.dept_id = c.department_id
            WHERE c.crs_id = :course_id
        """),
        {
            "course_id": course_id
        }
    ).scalar()



    # ======================================================
    # ORGANISATION DETAILS
    # ======================================================

    organisation = get_organisation(db)



    # ======================================================
    # BLOOM DISTRIBUTION
    # ======================================================

    bloom_sql = text("""
        CALL cudos_getBloomsLevelMarksDistributionforReport(
            :course_id,
            ''
        )
    """)


    bloom_result = db.execute(
        bloom_sql,
        {
            "course_id": course_id
        }
    )


    bloom_rows = bloom_result.mappings().all()

    bloom_result.close()



    bloom_chart_data = []

    total_marks = 0


    for row in bloom_rows:

        marks = float(
            row["weightage_marks"] or 0
        )

        total_marks += marks


        bloom_chart_data.append(
            {
                "blooms_level": row["BloomsLevel"],
                "marks": marks
            }
        )



    # ======================================================
    # CREATE WORD DOCUMENT
    # ======================================================

    doc = Document()


    section = doc.sections[0]


    section.top_margin = Inches(0.40)
    section.bottom_margin = Inches(0.45)
    section.left_margin = Inches(0.45)
    section.right_margin = Inches(0.45)


    section.header_distance = Inches(0.15)
    section.footer_distance = Inches(0.20)



    # ======================================================
    # HEADER
    # ======================================================

    header = section.header


    if header.paragraphs:
        header.paragraphs[0].text = ""



    header_table = header.add_table(
        rows=1,
        cols=3,
        width=Inches(7.2)
    )


    header_table.alignment = WD_TABLE_ALIGNMENT.CENTER

    header_table.autofit = False



    header_table.columns[0].width = Inches(0.75)
    header_table.columns[1].width = Inches(5.70)
    header_table.columns[2].width = Inches(0.75)



    logo_temp = None


    left_cell = header_table.cell(0, 0)
    center_cell = header_table.cell(0, 1)
    right_cell = header_table.cell(0, 2)



    left_cell.vertical_alignment = (
        WD_CELL_VERTICAL_ALIGNMENT.CENTER
    )

    center_cell.vertical_alignment = (
        WD_CELL_VERTICAL_ALIGNMENT.CENTER
    )

    right_cell.vertical_alignment = (
        WD_CELL_VERTICAL_ALIGNMENT.CENTER
    )



    # ======================================================
    # HEADER LOGO
    # ======================================================

    if organisation.get("logo"):

        logo_temp = decode_image(
            organisation["logo"]
        )


        if logo_temp:

            p = left_cell.paragraphs[0]

            p.alignment = (
                WD_PARAGRAPH_ALIGNMENT.CENTER
            )


            run = p.add_run()

            run.add_picture(
                logo_temp,
                width=Inches(0.65)
            )



    # ======================================================
    # ORGANISATION HEADER TEXT
    # ======================================================

    p = center_cell.paragraphs[0]

    p.alignment = (
        WD_PARAGRAPH_ALIGNMENT.CENTER
    )


    run = p.add_run(
        organisation.get("name", "")
    )

    run.bold = True

    run.font.size = Pt(13)

    run.font.color.rgb = RGBColor(
        79,
        127,
        130
    )


    if department:

        r = p.add_run(
            "\n" + department
        )

        r.bold = True

        r.font.size = Pt(10)

        r.font.color.rgb = RGBColor(
            79,
            127,
            130
        )


    if organisation.get("address1"):

        p.add_run(
            "\n" +
            organisation["address1"]
        )


    if organisation.get("address2"):

        p.add_run(
            "\n" +
            organisation["address2"]
        )


    if organisation.get("phone"):

        p.add_run(
            "\nPhone : " +
            organisation["phone"]
        )


    if organisation.get("email"):

        p.add_run(
            "\nEmail : " +
            organisation["email"]
        )


    if organisation.get("website"):

        p.add_run(
            "\nWebsite : " +
            organisation["website"]
        )



    # ======================================================
    # FOOTER
    # ======================================================

    footer = section.footer

    fp = footer.paragraphs[0]


    fp.alignment = (
        WD_PARAGRAPH_ALIGNMENT.CENTER
    )


    fp.paragraph_format.space_before = Pt(0)

    fp.paragraph_format.space_after = Pt(0)



    pPr = fp._element.get_or_add_pPr()


    pBdr = OxmlElement(
        "w:pBdr"
    )


    top = OxmlElement(
        "w:top"
    )


    top.set(
        qn("w:val"),
        "single"
    )


    top.set(
        qn("w:sz"),
        "6"
    )


    top.set(
        qn("w:color"),
        "C0C0C0"
    )


    pBdr.append(top)

    pPr.append(pBdr)



    run = fp.add_run(
        "Powered by www.incidos.com     Page "
    )


    run.font.size = Pt(8)


    r = run._r


    fld_begin = OxmlElement(
        "w:fldChar"
    )

    fld_begin.set(
        qn("w:fldCharType"),
        "begin"
    )


    instr = OxmlElement(
        "w:instrText"
    )

    instr.set(
        qn("xml:space"),
        "preserve"
    )

    instr.text = " PAGE "


    fld_end = OxmlElement(
        "w:fldChar"
    )

    fld_end.set(
        qn("w:fldCharType"),
        "end"
    )


    r.append(fld_begin)

    r.append(instr)

    r.append(fld_end)
    normal = doc.styles["Normal"]

    normal.font.name = "Calibri"

    normal.font.size = Pt(10)



    # ======================================================
    # REPORT TITLE
    # ======================================================

    title = doc.add_heading(
        "QUESTION PAPER AUDIT REPORT",
        level=1
    )


    title.alignment = (
        WD_PARAGRAPH_ALIGNMENT.LEFT
    )


    title_run = title.runs[0]

    title_run.font.size = Pt(13)

    title_run.bold = True

    title_run.font.color.rgb = RGBColor(
        79,
        127,
        130
    )



    # ======================================================
    # COURSE DETAILS TABLE
    # ======================================================

    details = doc.add_table(
        rows=2,
        cols=3
    )

    details.style = "Table Grid"
    details.alignment = WD_TABLE_ALIGNMENT.CENTER
    details.autofit = False

    details.columns[0].width = Inches(1.5)
    details.columns[1].width = Inches(3.8)
    details.columns[2].width = Inches(2.2)

# ---------------- ROW 1 ----------------

    row1 = details.rows[0].cells

    format_header(
        row1[0],
        "Curriculum"
    )

    format_cell(
        row1[1],
        batch.academic_batch_code if batch else ""
    )

# Semester cell
    row1[2].text = ""

    p = row1[2].paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

    r = p.add_run("Semester : ")
    r.bold = True
    r.font.size = Pt(9)

    r = p.add_run(
        semester.term_name if semester and semester.term_name else ""
    )
    r.font.size = Pt(9)

    row1[2].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

# ---------------- ROW 2 ----------------

    row2 = details.rows[1].cells

    format_header(
        row2[0],
        "Course"
    )

    merged = row2[1].merge(row2[2])

    format_cell(
        merged,
        f"{course.crs_code} - {course.crs_title}"
    )


    doc.add_paragraph()



    # ======================================================
    # THEORY AUDIT FORMAT
    # ======================================================

    if course.crs_mode == 0:


        heading = doc.add_heading(
            "Question Paper Audit Format",
            level=2
        )

        heading.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

        run = heading.runs[0]
        run.bold = True
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(79, 127, 130)



        audit_table = doc.add_table(
            rows=1,
            cols=4
        )


        audit_table.style = "Table Grid"


        audit_table.alignment = (
            WD_TABLE_ALIGNMENT.CENTER
        )



        headers = audit_table.rows[0].cells



        format_header(
            headers[0],
            "Sr. No."
        )


        format_header(
            headers[1],
            "Checklist"
        )


        format_header(
            headers[2],
            "Course Chairperson's Response\n(Yes / No)"
        )


        format_header(
            headers[3],
            "Auditor's Observation\n(Yes / No) with Remarks"
        )



        # ==================================================
        # GENERAL
        # ==================================================

        add_section_row(
            audit_table,
            "General"
        )


        theory_questions = [

            (
                1,
                "Template: Question Paper Template is followed."
            ),

            (
                2,
                "Language: The framing of questions is unambiguous, technically appropriate and grammatically correct."
            ),

            (
                3,
                "Time: The total time provided to attempt the question paper is sufficient."
            ),

            (
                4,
                "Difficulty Levels: The questions represent an appropriate distribution (weightage) among the three difficulty levels (easy, medium and difficult/challenging)."
            ),

            (
                5,
                "Syllabus Coverage: All question papers set for the course together cover all modules/units from the course contents."
            ),

            (
                6,
                "Mark Distribution: Marks for the questions and sub-questions are clearly indicated."
            ),

        ]



        for sno, text_value in theory_questions:

            add_question(
                audit_table,
                sno,
                text_value
            )



        # ==================================================
        # COURSE OUTCOMES
        # ==================================================

        add_section_row(
            audit_table,
            "Related to Course Outcomes (CO)"
        )


        add_question(
            audit_table,
            7,
            "Mapping: Each question appropriately maps with at least one Course Outcome."
        )


        add_question(
            audit_table,
            8,
            "Coverage: All Course Outcomes are covered in the entire evaluation scheme of the course."
        )



        # ==================================================
        # BLOOM LEVEL
        # ==================================================

        add_section_row(
            audit_table,
            "Related to Bloom's Levels (BL)"
        )


        add_question(
            audit_table,
            9,
            "Higher Cognitive Levels: Questions pertaining to Bloom's levels of Analyze / Evaluate are included in the evaluation scheme."
        )


        add_question(
            audit_table,
            10,
            "Weightage: Percentage marks of the higher cognitive levels."
        )



        doc.add_paragraph()



        signature_lines = [

            "Name & Signature of the Course Chairperson : ",

            "Name & Signature of the Departmental Auditor : ",

            "Date of Audit : "

        ]



        for label in signature_lines:

            p = doc.add_paragraph()

            p.add_run(
                label
            ).bold = True


            p.add_run(
                "________________________________________"
            )



        doc.add_page_break()



    # ======================================================
    # LAB AUDIT FORMAT
    # ======================================================

    else:


        heading = doc.add_heading(
            "Lab Audit Format",
            level=2
        )

        heading.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

        run = heading.runs[0]
        run.bold = True
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(79, 127, 130)
        part_a = doc.add_heading(
            "Part A : Distribution of the Laboratory Assignments in Different Autonomy Levels",
            level=2
        )

        part_a.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

        run = part_a.runs[0]
        run.bold = True
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(79, 127, 130)



        lab_table = doc.add_table(
            rows=2,
            cols=8
        )

        lab_table.style = "Table Grid"

        lab_table.alignment = (
            WD_TABLE_ALIGNMENT.CENTER
        )


        hdr1 = lab_table.rows[0].cells
        hdr2 = lab_table.rows[1].cells


        format_header(
            hdr1[0],
            "Autonomy\nLevel"
        )

        format_header(
            hdr1[1],
            "Type of Laboratory Assignment"
        )


        format_header(
            hdr1[2],
            "Stages in Completion"
        )


        hdr1[2].merge(
            hdr1[5]
        )


        format_header(
            hdr1[6],
            "Chairperson"
        )


        format_header(
            hdr1[7],
            "Auditor"
        )



        for index, value in enumerate(
            [
                "Aim",
                "Material",
                "Method",
                "Answer"
            ],
            start=2
        ):

            format_header(
                hdr2[index],
                value
            )



        format_header(
            hdr2[0],
            ""
        )

        format_header(
            hdr2[1],
            ""
        )

        format_header(
            hdr2[6],
            ""
        )

        format_header(
            hdr2[7],
            ""
        )



        lab_rows = [

            (
                "0",
                "Demonstration",
                "Given",
                "Given",
                "Given",
                "Given"
            ),

            (
                "1",
                "Exercise",
                "Given",
                "Given",
                "Given",
                "Open"
            ),

            (
                "2",
                "Structured Enquiry",
                "Given",
                "Given in Part",
                "Open in Part",
                "Open"
            ),

            (
                "3",
                "Open Ended Enquiry",
                "Given",
                "Open",
                "Open",
                "Open"
            ),

        ]



        for item in lab_rows:

            row = lab_table.add_row().cells


            for i, value in enumerate(item):

                format_cell(
                    row[i],
                    value,
                    "center"
                )


            format_cell(
                row[6],
                ""
            )


            format_cell(
                row[7],
                ""
            )



        doc.add_paragraph()



        for label in [

            "Name & Signature of the Course Chairperson : ",

            "Name & Signature of the Departmental Auditor : ",

            "Date of Audit : "

        ]:

            p = doc.add_paragraph()

            p.add_run(label).bold = True

            p.add_run(
                "________________________________________"
            )



        ref = doc.add_paragraph()

        rr = ref.add_run(
            "*Reference : Hazel and Baillie, 1998"
        )

        rr.italic = True
        rr.font.size = Pt(9)



        # ==================================================
        # PART B
        # ==================================================

        heading = doc.add_heading(
            "Part B : List of Laboratory Assignments",
            level=2
        )

        heading.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

        run = heading.runs[0]
        run.bold = True
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(79, 127, 130)



        assignment_table = doc.add_table(
            rows=2,
            cols=4
        )


        assignment_table.style = "Table Grid"


        assignment_table.alignment = (
            WD_TABLE_ALIGNMENT.CENTER
        )



        h1 = assignment_table.rows[0].cells

        h2 = assignment_table.rows[1].cells



        format_header(
            h1[0],
            "Sr. No."
        )


        format_header(
            h1[1],
            "Title of Laboratory Assignment / Experiment"
        )


        format_header(
            h1[2],
            "Autonomy Level"
        )


        h1[2].merge(
            h1[3]
        )



        format_header(
            h2[0],
            ""
        )


        format_header(
            h2[1],
            ""
        )


        format_header(
            h2[2],
            "Chairperson"
        )


        format_header(
            h2[3],
            "Auditor"
        )



        for i in range(1, 11):

            row = assignment_table.add_row().cells


            format_cell(
                row[0],
                i,
                "center"
            )


            format_cell(
                row[1],
                ""
            )


            format_cell(
                row[2],
                ""
            )


            format_cell(
                row[3],
                ""
            )



    

    heading = doc.add_heading(
        "Bloom's Level Marks Distribution based on Actual Weightage %",
        level=2
    )

    heading.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT

    run = heading.runs[0]
    run.bold = True
    run.font.size = Pt(13)
    run.font.color.rgb = RGBColor(79, 127, 130)

    doc.add_paragraph()



    svg_chart = create_svg_pie_chart(
        bloom_chart_data
    )


    chart_path = None


    if svg_chart:

        try:

            chart_path = svg_to_png(
                svg_chart
            )

        except Exception:

            chart_path = None


    outer = doc.add_table(
        rows=1,
        cols=2
    )


    outer.alignment = (
        WD_TABLE_ALIGNMENT.CENTER
    )



    left = outer.cell(0,0)

    right = outer.cell(0,1)



    # ======================================================
    # PIE CHART IMAGE
    # ======================================================

    if chart_path:

        p = left.paragraphs[0]

        p.alignment = (
            WD_PARAGRAPH_ALIGNMENT.CENTER
        )


        p.add_run().add_picture(
            chart_path,
            width=Inches(3)
        )


    else:

        left.text = "Chart unavailable"



    # ======================================================
    # BLOOM TABLE
    # ======================================================

    bloom_table = right.add_table(
        rows=1,
        cols=3
    )


    bloom_table.style = "Table Grid"



    hdr = bloom_table.rows[0].cells


    format_header(
        hdr[0],
        "Bloom's Level"
    )


    format_header(
        hdr[1],
        "Marks Distribution (X)"
    )


    format_header(
        hdr[2],
        "% Distribution"
    )



    for row in bloom_rows:


        marks = float(
            row["weightage_marks"] or 0
        )


        percentage = (

            marks * 100 / total_marks

            if total_marks

            else 0

        )



        cells = bloom_table.add_row().cells



        format_cell(
            cells[0],
            row["BloomsLevel"],
            "center"
        )


        format_cell(
            cells[1],
            f"{marks:.2f}",
            "center"
        )


        format_cell(
            cells[2],
            f"{percentage:.2f} %",
            "center"
        )



    total_row = bloom_table.add_row().cells


    format_header(
        total_row[0],
        "Total"
    )


    format_header(
        total_row[1],
        f"{total_marks:.2f} (Y)"
    )


    format_header(
        total_row[2],
        "100.00 %"
    )



    # ======================================================
    # NOTE SECTION
    # ======================================================

    doc.add_paragraph()


    note_heading = doc.add_heading(
        "Note",
        level=3
    )

    run = note_heading.runs[0]
    run.bold = True
    run.font.size = Pt(13)
    run.font.color.rgb = RGBColor(79, 127, 130)



    doc.add_paragraph(
        "The above pie chart depicts the individual Bloom's Level actual marks percentage distribution as in the question paper."
    )


    doc.add_paragraph(
        "X = Individual Bloom's Level marks"
    )


    doc.add_paragraph(
        "Y = Sum of all Bloom's Level marks"
    )


    doc.add_paragraph(
        "% Distribution = (X / Y) × 100"
    )



    # ======================================================
    # REMOVE TEMP FILES
    # ======================================================

    if chart_path:

        remove_temp_image(
            chart_path
        )


    if logo_temp:

        remove_temp_image(
            logo_temp
        )



    # ======================================================
    # RETURN DOCX FILE
    # ======================================================

    buffer = BytesIO()


    doc.save(
        buffer
    )


    buffer.seek(0)



    return StreamingResponse(

        buffer,

        media_type=
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",

        headers={

            "Content-Disposition":
            "attachment; filename=question_paper_audit_report.docx"

        }

    )