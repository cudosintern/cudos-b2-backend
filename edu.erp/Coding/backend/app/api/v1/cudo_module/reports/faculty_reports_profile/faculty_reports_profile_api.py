from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db
from app.db.models import IEMOrganisation
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
import re
from openpyxl.styles import Border, Side, Alignment
from openpyxl.drawing.image import Image as XLImage
import requests
from io import BytesIO
import os
from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, OneCellAnchor
from openpyxl.utils.units import pixels_to_EMU
from fastapi.responses import StreamingResponse
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    PageBreak,
    HRFlowable,
    KeepTogether
)

from reportlab.lib import colors
from reportlab.lib import pagesizes
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import enums
from reportlab.lib.units import mm

from jinja2 import Template
from playwright.sync_api import sync_playwright
import base64


router = APIRouter()

# ==========================================
# Department Dropdown
# ==========================================
@router.get("/departments")
def get_departments(db: Session = Depends(get_db)):

    query = text("""
        SELECT dept_id, dept_name
        FROM iems_department
        WHERE status = 1
        ORDER BY dept_name
    """)

    result = db.execute(query).mappings().all()

    return {
        "success": True,
        "data": result
    }


# ==========================================
# User Dropdown
# ==========================================
@router.get("/users/{dept_id}")
def get_users_by_department(
    dept_id: int,
    db: Session = Depends(get_db)
):

    query = text("""
        SELECT
            id,
            CONCAT(first_name,' ',last_name) AS user_name
        FROM iems_users
        WHERE user_dept_id = :dept_id
        ORDER BY first_name
    """)

    result = db.execute(
        query,
        {"dept_id": dept_id}
    ).mappings().all()

    return {
        "success": True,
        "data": result
    }


# ==========================================
# COMMON PROFILE QUERY
# ==========================================
def get_faculty_profile_data(
    db,
    dept_id,
    user_id
):

    query = text("""
        SELECT
            u.id,

            CONCAT(
                u.first_name,
                ' ',
                u.last_name
            ) AS name,

            u.mobile AS contact,
            u.email,
            u.user_website AS website,
            u.DOB AS dob,
            u.blood_group AS bloodGroup,
            u.aadhar_number AS aadhaar,
            u.present_address AS address,

            u.emp_no AS employeeNo,
            u.year_of_joining AS joiningDate,
            u.teach_experiance AS teachingExperience,
            u.indurtrial_experiance AS industrialExperience,
            u.user_experience AS totalExperience,
            u.last_promotion AS lastPromotion,
            u.retirement_date AS retirementDate,

            u.faculty_type AS facultyTypeId,
            u.faculty_serving AS facultyServingId,
            u.heighest_qualification AS highestQualificationId,

            u.research_interrest AS researchInterest,
            u.user_specialization AS specialization,
            u.skills AS skills,

            ft.mt_details_name AS facultyType,
            fs.mt_details_name AS facultyServing,
            q.mt_details_name AS highestQualification,

            COALESCE(
                d1.designation_name,
                d2.mt_details_name
            ) AS designation,

            u.phd_from AS universityName,
            u.superviser AS supervisor,
            u.registration_year AS registrationYear,
            u.phd_topic AS phdTopic,
            u.phd_assessment_year AS assessmentYear,

            u.guidance_within_org AS candidatesWithin,
            u.guidance_outside_org AS candidatesOutside,

            phd.mt_details_name AS phdStatus,

            u.user_pic AS userPic

        FROM iems_users u

        LEFT JOIN cudos_master_type_details ft
            ON u.faculty_type = ft.mt_details_id

        LEFT JOIN cudos_master_type_details fs
            ON u.faculty_serving = fs.mt_details_id

        LEFT JOIN cudos_master_type_details q
            ON u.heighest_qualification = q.mt_details_id

        LEFT JOIN cudos_master_type_details phd
            ON CAST(
                NULLIF(
                    u.phd_status_data,
                    ''
                ) AS UNSIGNED
            ) = phd.mt_details_id

        LEFT JOIN cudos_user_designation d1
            ON u.designation_id = d1.designation_id

        LEFT JOIN cudos_user_designation_list dl
            ON dl.user_id = u.id
            AND dl.dept_id = u.user_dept_id

        LEFT JOIN cudos_master_type_details d2
            ON dl.designation = d2.mt_details_id

        WHERE u.id = :user_id
        AND u.user_dept_id = :dept_id
    """)

    result = db.execute(
        query,
        {
            "dept_id": dept_id,
            "user_id": user_id
        }
    ).mappings().first()

    return result


# ==========================================
# Faculty Profile API
# ==========================================
@router.get("/profile/{dept_id}/{user_id}")
def get_complete_faculty_profile(
    dept_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):

    profile = get_faculty_profile_data(
        db,
        dept_id,
        user_id
    )

    workload = get_faculty_workload(
        db,
        user_id
    )

    publications = get_research_publications(
        db,
        user_id
    )

    sponsored_projects = get_sponsored_projects(
        db,
        user_id
    )

    patents = get_patents(
        db,
        user_id
    )

    consultancy_projects = get_consultancy_projects(
        db,
        user_id
    )

    awards = get_awards_honours(
        db,
        user_id
    )

    fellowships = get_fellowship_scholarship(
        db,
        user_id
    )

    books = get_books_published(
        db,
        user_id
    )
    organized_workshops = get_workshop_organized(
        db,
        user_id
    )

    attended_workshops = get_workshop_attended(
        db,
        user_id
    )

    user_departments = get_user_departments(
        db,
        user_id
    )

    return {
        "success": True,

        "data": {
            **dict(profile),

            "workload": workload,

            "publications": publications,

            "sponsoredProjects": sponsored_projects,

            "patents": patents,

            "consultancyProjects":
                consultancy_projects,

            "awards":
                awards,

            "fellowships":
                fellowships,

            "books":
                books,
            
            "organizedWorkshops":
                organized_workshops,

            "attendedWorkshops":
                attended_workshops,

            "userDepartments":
                user_departments
        }
    }

@router.get("/uploaded-files")
def get_uploaded_files(
    user_id: int,
    table_name: str,
    table_ref_id: int,
    db: Session = Depends(get_db)
):

    try:

        query = text("""
            SELECT
                uload_id,

                file_name,

                description,

                DATE_FORMAT(
                    actual_date,
                    '%d-%m-%Y'
                ) AS actualDate

            FROM cudos_upload_user_data_files

            WHERE user_id = :user_id
            AND table_name = :table_name
            AND table_ref_id = :table_ref_id

            ORDER BY uload_id DESC
        """)

        result = db.execute(
            query,
            {
                "user_id": user_id,
                "table_name": table_name,
                "table_ref_id": table_ref_id
            }
        ).mappings().all()

        files = []

        for row in result:

            file_path = ""

            # ==========================================
            # FILE PATH BASED ON TABLE
            # ==========================================

            if row["file_name"]:

                if table_name == "cudos_sponsored_projects":

                    file_path = (
                        f"http://localhost:8000/uploads/sponsored_projects/"
                        f"{row['file_name']}"
                    )

                elif table_name == "cudos_user_research_journal_publications":

                    file_path = (
                        f"http://localhost:8000/uploads/research_publications/"
                        f"{row['file_name']}"
                    )

                elif table_name == "cudos_user_patent":

                    file_path = (
                        f"http://localhost:8000/uploads/patents/"
                        f"{row['file_name']}"
                    )

                elif table_name == "cudos_consultancy_projects":

                    file_path = (
                        f"http://localhost:8000/uploads/consultancy_projects/"
                        f"{row['file_name']}"
                    )

                elif table_name == "cudos_user_awards_honours":

                    file_path = (
                        f"http://localhost:8000/uploads/awards_honours/"
                        f"{row['file_name']}"
                    )

                elif table_name == "cudos_user_fellowship_scholar":

                    file_path = (
                        f"http://localhost:8000/uploads/fellowship_scholarship/"
                        f"{row['file_name']}"
                    )

                elif table_name == "cudos_user_text_reference_book":

                    file_path = (
                        f"http://localhost:8000/uploads/books/"
                        f"{row['file_name']}"
                    )

                elif table_name == "cudos_user_training_workshop_conference":

                    file_path = (
                        f"http://localhost:8000/uploads/workshop_organized/"
                        f"{row['file_name']}"
                    )

                elif table_name == (
                    "cudos_user_training_workshop_conference_attended"
                ):

                    file_path = (
                        f"http://localhost:8000/uploads/workshop_attended/"
                        f"{row['file_name']}"
                    )

                else:

                    file_path = (
                        f"http://localhost:8000/uploads/"
                        f"{row['file_name']}"
                    )

            files.append({

                "uload_id": row["uload_id"],

                "file_name":
                    row["file_name"].split("_", 1)[-1]
                    if "_" in row["file_name"]
                    else row["file_name"],

                "file_url": file_path,

                "description": row["description"] or "",

                "actualDate": row["actualDate"] or "--"
            })

        return {
            "success": True,
            "data": files
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        } 

def get_faculty_workload(db, user_id):

    query = text("""
        SELECT
            d.dept_name AS department,

            p.pgm_title AS program,

            mw.program_category AS programCategory,

            CONCAT(
                mw.year,
                ' - Semester'
            ) AS semester,

            DATE_FORMAT(
                mw.accademic_year,
                '%d-%m-%Y'
            ) AS academicYear,

            mw.workload_percent AS workloadPercent

        FROM cudos_my_workload mw

        LEFT JOIN iems_department d
            ON mw.dept_id = d.dept_id

        LEFT JOIN iems_program p
            ON mw.program = p.pgm_id

        WHERE mw.user_id = :user_id
    """)

    return db.execute(
        query,
        {"user_id": user_id}
    ).mappings().all()

def get_research_publications(db, user_id):

    query = text("""
        SELECT
            rp.id AS tableRefId,
            'cudos_user_research_journal_publications' AS tableName,

            rp.title AS paperTitle,
            rp.publication_title AS journalTitle,

            -- 👇 Human readable labels (LIKE your /list API style)
            type_tbl.mt_details_name AS publicationTypeName,
            level_tbl.mt_details_name AS publicationLevelName,
            status_tbl.mt_details_name AS statusName,

            rp.co_authors AS authors,
            rp.page_no AS pageNo,
            rp.publication_date AS publicationYear,
            rp.publisher,
            rp.vol_no AS volumeNo,
            rp.issn,

            rp.research_journal AS scopus,
            rp.doi,
            rp.impact_factor AS impactFactor

        FROM cudos_user_research_journal_publications rp

        LEFT JOIN cudos_master_type_details type_tbl
            ON type_tbl.mt_details_id = rp.publication_type

        LEFT JOIN cudos_master_type_details level_tbl
            ON level_tbl.mt_details_id = rp.publication_level

        LEFT JOIN cudos_master_type_details status_tbl
            ON status_tbl.mt_details_id = rp.status

        WHERE rp.user_id = :user_id

        ORDER BY rp.id DESC
    """)

    result = db.execute(
        query,
        {"user_id": user_id}
    ).mappings().all()

    return result


def get_sponsored_projects(db, user_id):

    query = text("""
        SELECT
            s_id AS tableRefId,

            'cudos_sponsored_projects' AS tableName,

            project_title AS projectTitle,

            investigator AS principalInvestigator,

            co_investigator AS coInvestigator,

            spo_oganization AS sponsoringOrganization,

            collaborating_organization AS collaboratingOrganization,

            year,

            m.mt_details_name AS status

        FROM cudos_sponsored_projects sp

        LEFT JOIN cudos_master_type_details m
            ON sp.status = m.mt_details_id

        WHERE user_id = :user_id
    """)

    return db.execute(
        query,
        {"user_id": user_id}
    ).mappings().all()


def get_patents(db, user_id):

    query = text("""
        SELECT
            patent_id AS tableRefId,

            'cudos_user_patent' AS tableName,

            patent_title AS title,

            patent_no AS patentNo,

            DATE_FORMAT(
                year,
                '%Y-%m-%d'
            ) AS year,

            m.mt_details_name AS status

        FROM cudos_user_patent p

        LEFT JOIN cudos_master_type_details m
            ON p.status = m.mt_details_id

        WHERE user_id = :user_id
    """)

    return db.execute(
        query,
        {"user_id": user_id}
    ).mappings().all()

def get_consultancy_projects(db, user_id):

    query = text("""
        SELECT
            c_id AS tableRefId,

            'cudos_consultancy_projects' AS tableName,

            project_title AS projectTitle,

            project_code AS projectCode,

            client,

            consultant,

            co_consultant AS coConsultant,

            DATE_FORMAT(
                year,
                '%Y-%m-%d'
            ) AS commencementYear,

            DATE_FORMAT(
                completion_year,
                '%Y-%m-%d'
            ) AS completionYear,

            m.mt_details_name AS status

        FROM cudos_consultancy_projects cp

        LEFT JOIN cudos_master_type_details m
            ON cp.status = m.mt_details_id

        WHERE user_id = :user_id
    """)

    return db.execute(
        query,
        {"user_id": user_id}
    ).mappings().all()

def get_awards_honours(db, user_id):

    query = text("""
        SELECT
            award_id AS tableRefId,

            'cudos_user_awards_honours' AS tableName,

            award_name AS awardName,

            award_for AS awardFor,

            spo_oganization AS sponsoredOrganization,

            year,

            remarks

        FROM cudos_user_awards_honours

        WHERE user_id = :user_id
    """)

    return db.execute(
        query,
        {"user_id": user_id}
    ).mappings().all()

def get_fellowship_scholarship(db, user_id):

    query = text("""
        SELECT
            scholar_id AS tableRefId,

            'cudos_user_fellowship_scholar' AS tableName,

            fellow_scholar_for AS scholarshipFor,

            awarded_by AS awardedBy,

            DATE_FORMAT(
                year,
                '%d-%m-%Y'
            ) AS date,

            m.mt_details_name AS type

        FROM cudos_user_fellowship_scholar fs

        LEFT JOIN cudos_master_type_details m
            ON fs.type = m.mt_details_id

        WHERE user_id = :user_id
    """)

    return db.execute(
        query,
        {"user_id": user_id}
    ).mappings().all()

def get_books_published(db, user_id):

    query = text("""
        SELECT
            trb.text_ref_id AS tableRefId,
            'cudos_user_text_reference_book' AS tableName,
            trb.book_title AS bookTitle,

            (
                SELECT CONCAT(first_name,' ',last_name)
                FROM iems_users iu
                WHERE iu.id = trb.author_id
                LIMIT 1
            ) AS author,

            trb.co_author AS coAuthors,
            trb.isbn_no AS isbnNo,

            m.mt_details_name AS bookType,

            DATE_FORMAT(
                trb.year_of_publication,
                '%Y-%m-%d'
            ) AS publicationYear

        FROM cudos_user_text_reference_book trb

        LEFT JOIN cudos_master_type_details m
            ON trb.book_type = m.mt_details_id

        WHERE trb.user_id = :user_id
    """)

    return db.execute(query, {"user_id": user_id}).mappings().all()

def get_workshop_organized(db, user_id):

    query = text("""
        SELECT
            twc.twc_id AS tableRefId,

            'cudos_user_training_workshop_conference'
            AS tableName,

            twc.program_title AS programTitle,

            l.mt_details_name AS levelName,

            utr.training_type AS type,

            t.mt_details_name AS typeName,

            twc.event_organizer AS eventOrganizer,

            twc.collaboration,

            CONCAT(
                DATE_FORMAT(twc.from_date, '%d-%m-%Y'),
                ' : ',
                DATE_FORMAT(twc.to_date, '%d-%m-%Y')
            ) AS date,

            twc.sponsored_by AS sponsoredBy,

            twc.user_role AS yourRole

        FROM cudos_user_training_workshop_conference twc

        LEFT JOIN cudos_master_type_details l
            ON twc.level = l.mt_details_id

        LEFT JOIN cudos_user_training_type_role utr
            ON utr.twc_id = twc.twc_id

        LEFT JOIN cudos_master_type_details t
            ON utr.training_type = t.mt_details_id

        WHERE twc.user_id = :user_id
    """)

    return db.execute(
        query,
        {"user_id": user_id}
    ).mappings().all()

def get_workshop_attended(db, user_id):

    query = text("""
        SELECT
            twca.twca_id AS tableRefId,

            'cudos_user_training_workshop_conference_attended'
            AS tableName,

            twca.program_title AS programTitle,

            tt.mt_details_id AS type,

            tt.mt_details_name AS typeName,

            l.mt_details_name AS levelName,

            twca.event_organizer AS eventOrganizer,

            CONCAT(
                DATE_FORMAT(twca.from_date, '%d-%m-%Y'),
                ' : ',
                DATE_FORMAT(twca.to_date, '%d-%m-%Y')
            ) AS date,

            ur.mt_details_name AS yourRole

        FROM cudos_user_training_workshop_conference_attended twca

        LEFT JOIN cudos_master_type_details l
            ON twca.level = l.mt_details_id

        LEFT JOIN cudos_master_type_details ur
            ON twca.user_role = ur.mt_details_id

        LEFT JOIN cudos_master_type_details tt
            ON twca.training_type = tt.mt_details_id

        WHERE twca.user_id = :user_id
    """)

    return db.execute(
        query,
        {"user_id": user_id}
    ).mappings().all()

def get_user_departments(db, user_id):

    query = text("""
        SELECT
            d.dept_name AS department,

            des.designation_name AS designation,

            ud.year

        FROM cudos_user_designation_list ud

        LEFT JOIN iems_department d
            ON ud.dept_id = d.dept_id

        LEFT JOIN cudos_user_designation des
            ON ud.designation = des.designation_id

        WHERE ud.user_id = :user_id

        ORDER BY ud.year
    """)

    return db.execute(
        query,
        {"user_id": user_id}
    ).mappings().all()

def get_organisation(db: Session):
    query = text("""
        SELECT
            org_name,
            profile_image
        FROM cudos_organisation
        LIMIT 1
    """)

    return db.execute(query).mappings().first()

@router.get("/export/pdf")
def export_faculty_profile_pdf(
    dept_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):

    profile = get_faculty_profile_data(db, dept_id, user_id)
    workload = get_faculty_workload(db, user_id)
    publications = get_research_publications(db, user_id)
    sponsored_projects = get_sponsored_projects(db, user_id)
    patents = get_patents(db, user_id)
    consultancy_projects = get_consultancy_projects(db, user_id)
    awards = get_awards_honours(db, user_id)
    fellowships = get_fellowship_scholarship(db, user_id)
    books = get_books_published(db, user_id)
    organized_workshops = get_workshop_organized(db, user_id)
    attended_workshops = get_workshop_attended(db, user_id)
    user_departments = get_user_departments(db, user_id)

    # ✅ FIX: organisation moved INSIDE endpoint
    # ================= ORGANISATION =================
    organisation = db.query(IEMOrganisation).first()

    org_logo = ""
    org_name = "Organisation"

    if organisation:
        org_name = organisation.org_name or "Organisation"

        if organisation.profile_image:
            org_logo = f"http://localhost:8000/uploads/org/{organisation.profile_image}"
    profile_img = profile.get("userPic")
    profile_img_url = (
        f"http://localhost:8000/uploads/profile/{profile_img}"
        if profile_img else ""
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

    selected_department = (
        dept_result["dept_name"]
        if dept_result else ""
    )
    html_template = Template("""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">

<style>
body {
    font-family: Arial;
    font-size: 11px;

    margin: 0;
    padding: 0;

    padding-top: 10px;
    padding-bottom: 10px;
}


/* ================= PAGE CONTENT ================= */

.page-content {
    width: 100%;
}


/* ================= SECTION ================= */

.section-title {
    font-size: 13px;
    font-weight: bold;
    color: #4f7f82;

    margin-top: 18px;
    margin-bottom: 8px;

    page-break-after: avoid;
}


/* ================= PROFILE ================= */

.info-grid {
    display: flex;
    gap: 30px;

    margin-bottom: 12px;

    page-break-inside: avoid;
}

.info-box {
    width: 33%;
}

.row {
    display: flex;
    margin-bottom: 4px;
}

.label {
    width: 100px;
    font-weight: bold;
}

.value {
    flex: 1;
}

.profile-img {
    width: 120px;
    height: 120px;
    object-fit: cover;
    border: 1px solid #ccc;
}


/* ================= TABLE ================= */

table {
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 18px;

    break-inside: auto;
}

thead {
    display: table-header-group;
}

tr {
    break-inside: avoid;
}

th {
    background: #f1f1f1;
    border: 1px solid #ccc;
    padding: 6px;
    text-align: left;
}

td {
    border: 1px solid #ccc;
    padding: 5px;
}


/* IMPORTANT */
.page-break {
    page-break-before: always;
}

</style>

</head>

<body>

<!-- ================= HEADER ================= -->
<table style="width:100%; margin-bottom:15px; border:none;">
    <tr>
        <td style="border:none; padding:0;">
            <span style="font-weight:bold;">
                School:
            </span>

            {{ selected_department }}
        </td>
    </tr>
</table>
<div class="page-content">
<!-- ================= PROFILE ================= -->
<div class="section-title">Profile Details</div>

<div class="info-grid">

    <div>
        {% if profile_img_url %}
            <img class="profile-img" src="{{ profile_img_url }}">
        {% else %}
            <div class="profile-img" style="
                display:flex;
                align-items:center;
                justify-content:center;
                border:1px solid #ccc;
            ">
                Profile Image
            </div>
        {% endif %}
    </div>

    <div class="info-box">
        <div class="row"><div class="label">Name:</div><div class="value">{{ profile.name or '--' }}</div></div>
        <div class="row"><div class="label">Contact:</div><div class="value">{{ profile.contact or '--' }}</div></div>
        <div class="row"><div class="label">Email:</div><div class="value">{{ profile.email or '--' }}</div></div>
        <div class="row"><div class="label">Website:</div><div class="value">{{ profile.website or '--' }}</div></div>
        <div class="row"><div class="label">DOB:</div><div class="value">{{ profile.dob or '--' }}</div></div>
        <div class="row"><div class="label">Blood Group:</div><div class="value">{{ profile.bloodGroup or '--' }}</div></div>
    </div>

    <div class="info-box">
        <div class="row"><div class="label">Aadhaar:</div><div class="value">{{ profile.aadhaar or '--' }}</div></div>
        <div class="row"><div class="label">Address:</div><div class="value">{{ profile.address or '--' }}</div></div>
    </div>

</div>

<!-- ================= PROFESSIONAL ================= -->
<div class="section-title">Professional Details</div>

<div class="info-grid">

    <div class="info-box">
        <div class="row"><div class="label">Employee No:</div><div class="value">{{ profile.employeeNo or '--' }}</div></div>
        <div class="row"><div class="label">Joining Date:</div><div class="value">{{ profile.joiningDate or '--' }}</div></div>
        <div class="row"><div class="label">Teaching Exp:</div><div class="value">{{ profile.teachingExperience or '--' }}</div></div>
        <div class="row"><div class="label">Faculty Serving:</div><div class="value">{{ profile.facultyServing or '--' }}</div></div>
    </div>

    <div class="info-box">
        <div class="row"><div class="label">Faculty Type:</div><div class="value">{{ profile.facultyType or '--' }}</div></div>
        <div class="row"><div class="label">Relieving Date:</div><div class="value">{{ profile.relievingDate or '--' }}</div></div>
        <div class="row"><div class="label">Industrial Exp:</div><div class="value">{{ profile.industrialExperience or '--' }}</div></div>
        <div class="row"><div class="label">Last Promotion:</div><div class="value">{{ profile.lastPromotion or '--' }}</div></div>
    </div>

    <div class="info-box">
        <div class="row"><div class="label">Designation:</div><div class="value">{{ profile.designation or '--' }}</div></div>
        <div class="row"><div class="label">Retirement Date:</div><div class="value">{{ profile.retirementDate or '--' }}</div></div>
        <div class="row"><div class="label">Total Exp:</div><div class="value">{{ profile.totalExperience or '--' }}</div></div>
    </div>

</div>

<!-- ================= QUALIFICATION ================= -->
<div class="section-title">Qualification Details</div>

<div class="info-grid">
    <div class="info-box">
        <div class="row"><div class="label">Highest Qualification:</div><div class="value">{{ profile.highestQualification or '--' }}</div></div>
        <div class="row"><div class="label">Research Interest:</div><div class="value">{{ profile.researchInterest or '--' }}</div></div>
    </div>

    <div class="info-box">
        <div class="row"><div class="label">Specialization:</div><div class="value">{{ profile.specialization or '--' }}</div></div>
        <div class="row"><div class="label">Skills:</div><div class="value">{{ profile.skills or '--' }}</div></div>
    </div>
</div>

<!-- ================= PHD ================= -->
<div class="section-title">PhD Details</div>

<div class="info-grid">
    <div class="info-box">
        <div class="row"><div class="label">University:</div><div class="value">{{ profile.universityName or '--' }}</div></div>
        <div class="row"><div class="label">Supervisor:</div><div class="value">{{ profile.supervisor or '--' }}</div></div>
        <div class="row"><div class="label">Assessment Year:</div><div class="value">{{ profile.assessmentYear or '--' }}</div></div>
    </div>

    <div class="info-box">
        <div class="row"><div class="label">Registration Year:</div><div class="value">{{ profile.registrationYear or '--' }}</div></div>
        <div class="row"><div class="label">Topic:</div><div class="value">{{ profile.phdTopic or '--' }}</div></div>
        <div class="row"><div class="label">Status:</div><div class="value">{{ profile.phdStatus or '--' }}</div></div>
    </div>
</div>

<!-- ================= PHD GUIDANCE ================= -->
<div class="section-title">Ph.D Guidance Detail(s)</div>

<table style="border: none; margin-bottom:10px;">
    <tbody>
        <tr>
            <td style="font-weight:bold; width:300px; border:none; padding:4px 0;">
                Candidate(s) within organization:
            </td>

            <td style="border:none; padding:4px 0;">
                {{ profile.candidatesWithin or '--' }}
            </td>
        </tr>

        <tr>
            <td style="font-weight:bold; border:none; padding:4px 0;">
                Candidate(s) outside organization:
            </td>

            <td style="border:none; padding:4px 0;">
                {{ profile.candidatesOutside or '--' }}
            </td>
        </tr>
    </tbody>
</table>

<!-- WORKLOAD -->
{% if workload and workload|length > 0 %}
<div class="section-title">Faculty Workload</div>

<table>
<thead>
<tr>
<th>Dept</th>
<th>Program</th>
<th>Semester</th>
<th>Year</th>
<th>%</th>
</tr>
</thead>

<tbody>
{% for w in workload %}
<tr>
<td>{{ w.department }}</td>
<td>{{ w.program }}</td>
<td>{{ w.semester }}</td>
<td>{{ w.academicYear }}</td>
<td>{{ w.workloadPercent }}</td>
</tr>
{% endfor %}
</tbody>
</table>
{% endif %}

<!-- PUBLICATIONS -->
{% if publications and publications|length > 0 %}
<div class="section-title">Research Publications</div>

<table>
<thead>
<tr>
<th>Title</th>
<th>Journal</th>
<th>Level</th>
<th>Authors</th>
<th>Year</th>
</tr>
</thead>

<tbody>

{% set grouped_publications = {} %}

{% for p in publications %}
    {% set key = p.publicationLevelName or '--' %}

    {% if key not in grouped_publications %}
        {% set _ = grouped_publications.update({key: []}) %}
    {% endif %}

    {% set _ = grouped_publications[key].append(p) %}
{% endfor %}

{% for level, items in grouped_publications.items() %}

<tr style="background:#e5e7eb; font-weight:bold;">
    <td colspan="5">
        {{ level }}
    </td>
</tr>

{% for p in items %}
<tr>
<td>{{ p.paperTitle }}</td>
<td>{{ p.journalTitle }}</td>
<td>{{ p.publicationLevelName }}</td>
<td>{{ p.authors }}</td>
<td>{{ p.publicationYear }}</td>
</tr>
{% endfor %}

{% endfor %}

</tbody>
</table>
{% endif %}

<!-- ================= SPONSORED ================= -->
{% if sponsored_projects and sponsored_projects|length > 0 %}
<div class="section-title">Sponsored Projects</div>
<table>
<tr><th>Title</th><th>PI</th><th>Co-PI</th><th>Org</th><th>Year</th><th>Status</th></tr>
{% for s in sponsored_projects %}
<tr>
<td>{{ s.projectTitle }}</td>
<td>{{ s.principalInvestigator }}</td>
<td>{{ s.coInvestigator }}</td>
<td>{{ s.sponsoringOrganization }}</td>
<td>{{ s.year }}</td>
<td>{{ s.status }}</td>
</tr>
{% endfor %}
</table>
{% endif %}

<!-- ================= PATENTS ================= -->
{% if patents and patents|length > 0 %}
<div class="section-title">Patents</div>
<table>
<tr><th>Title</th><th>Patent No</th><th>Year</th><th>Status</th></tr>
{% for p in patents %}
<tr>
<td>{{ p.title }}</td>
<td>{{ p.patentNo }}</td>
<td>{{ p.year }}</td>
<td>{{ p.status }}</td>
</tr>
{% endfor %}
</table>
{% endif %}
<!-- ================= CONSULTANCY ================= -->
{% if consultancy_projects and consultancy_projects|length > 0 %}
<div class="section-title">Consultancy Projects</div>
<table>
<tr><th>Title</th><th>Client</th><th>Consultant</th><th>Year</th><th>Status</th></tr>
{% for c in consultancyProjects %}
<tr>
<td>{{ c.projectTitle }}</td>
<td>{{ c.client }}</td>
<td>{{ c.consultant }}</td>
<td>{{ c.commencementYear }}</td>
<td>{{ c.status }}</td>
</tr>
{% endfor %}
</table>
{% endif %}

<!-- ================= AWARDS ================= -->
{% if awards and awards|length > 0 %}
<div class="section-title">Awards & Honours</div>
<table>
<tr><th>Name</th><th>For</th><th>Org</th><th>Year</th><th>Remarks</th></tr>
{% for a in awards %}
<tr>
<td>{{ a.awardName }}</td>
<td>{{ a.awardFor }}</td>
<td>{{ a.sponsoredOrganization }}</td>
<td>{{ a.year }}</td>
<td>{{ a.remarks }}</td>
</tr>
{% endfor %}
</table>
{% endif %}

<!-- ================= FELLOWSHIPS ================= -->
{% if fellowships and fellowships|length > 0 %}
<div class="section-title">Fellowships</div>
<table>
<tr><th>For</th><th>Awarded By</th><th>Date</th><th>Type</th></tr>
{% for f in fellowships %}
<tr>
<td>{{ f.scholarshipFor }}</td>
<td>{{ f.awardedBy }}</td>
<td>{{ f.date }}</td>
<td>{{ f.type }}</td>
</tr>
{% endfor %}
</table>
{% endif %}

<!-- ================= BOOKS ================= -->
{% if books and books|length > 0 %}
<div class="section-title">Books Published</div>

<table>
<tr>
<th>Title</th>
<th>Author</th>
<th>ISBN</th>
<th>Year</th>
</tr>

{% set grouped_books = {} %}

{% for b in books %}
    {% set key = b.bookType or '--' %}

    {% if key not in grouped_books %}
        {% set _ = grouped_books.update({key: []}) %}
    {% endif %}

    {% set _ = grouped_books[key].append(b) %}
{% endfor %}

{% for bookType, items in grouped_books.items() %}

<tr style="background:#e5e7eb; font-weight:bold;">
    <td colspan="4">
        {{ bookType }}
    </td>
</tr>

{% for b in items %}
<tr>
<td>{{ b.bookTitle }}</td>
<td>{{ b.author }}</td>
<td>{{ b.isbnNo }}</td>
<td>{{ b.publicationYear }}</td>
</tr>
{% endfor %}

{% endfor %}

</table>
{% endif %}

<!-- ================= WORKSHOPS ================= -->
{% if (organized_workshops and organized_workshops|length > 0) %}
<div class="section-title">Workshops Organized</div>

<table>
<tr>
<th>Title</th>
<th>Organizer</th>
<th>Date</th>
<th>Role</th>
</tr>

{% set grouped_org = {} %}

{% for w in organized_workshops %}
    {% set key = w.typeName or '--' %}

    {% if key not in grouped_org %}
        {% set _ = grouped_org.update({key: []}) %}
    {% endif %}

    {% set _ = grouped_org[key].append(w) %}
{% endfor %}

{% for level, items in grouped_org.items() %}

<tr style="background:#e5e7eb; font-weight:bold;">
    <td colspan="4">
        {{ level }}
    </td>
</tr>

{% for w in items %}
<tr>
<td>{{ w.programTitle }}</td>
<td>{{ w.eventOrganizer }}</td>
<td>{{ w.date }}</td>
<td>{{ w.yourRole }}</td>
</tr>
{% endfor %}

{% endfor %}

</table>
{% endif %}

{% if attended_workshops and attended_workshops|length == 0 %}
<div class="section-title">Workshops Attended</div>

<table>
<tr>
<th>Title</th>
<th>Organizer</th>
<th>Date</th>
<th>Role</th>
</tr>

{% set grouped_att = {} %}

{% for w in attended_workshops %}
    {% set key = w.typeName or '--' %}

    {% if key not in grouped_att %}
        {% set _ = grouped_att.update({key: []}) %}
    {% endif %}

    {% set _ = grouped_att[key].append(w) %}
{% endfor %}

{% for level, items in grouped_att.items() %}

<tr style="background:#e5e7eb; font-weight:bold;">
    <td colspan="4">
        {{ level }}
    </td>
</tr>

{% for w in items %}
<tr>
<td>{{ w.programTitle }}</td>
<td>{{ w.eventOrganizer }}</td>
<td>{{ w.date }}</td>
<td>{{ w.yourRole }}</td>
</tr>
{% endfor %}

{% endfor %}

</table>
{% endif %}

<!-- ================= DEPARTMENTS ================= -->
{% if userDepartments and userDepartments|length > 0 %}
<div class="section-title">User Departments</div>
<table>
<tr><th>Department</th><th>Designation</th><th>Year</th></tr>
{% for d in userDepartments %}
<tr>
<td>{{ d.department }}</td>
<td>{{ d.designation }}</td>
<td>{{ d.year }}</td>
</tr>
{% endfor %}
</table>
{% endif %}
</div>
</body>
</html>
""")

    html_content = html_template.render(
    selected_department=selected_department,
    profile=profile,
    workload=workload,
    publications=publications,
    books=books,
    sponsored_projects=sponsored_projects,
    patents=patents,
    consultancyProjects=consultancy_projects,
    awards=awards,
    fellowships=fellowships,
    organized_workshops=organized_workshops,
    attended_workshops=attended_workshops,
    userDepartments=user_departments,
    profile_img_url=profile_img_url,
    org_name=org_name,
    org_logo=org_logo
)

    # ✅ Playwright PDF generation
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html_content, wait_until="networkidle")

        pdf_bytes = page.pdf(
    format="A4",
    landscape=True,
    print_background=True,

    margin={
    "top": "95px",
    "bottom": "45px",
    "left": "12mm",
    "right": "12mm"
},

    display_header_footer=True,

    header_template=f"""
<div style="
    width:100%;
    font-size:10px;
    padding:0 10px;
">
    <table style="width:100%; border-collapse:collapse;">
        <tr>

            <td style="width:15%; text-align:left;">
                {
                    f'<img src="{org_logo}" style="height:55px;">'
                    if org_logo else ''
                }
            </td>

            <td style="width:70%; text-align:center;">
                <div style="font-size:18px; font-weight:bold;">
                    {org_name}
                </div>

                <div style="font-size:13px;">
                    {selected_department}
                </div>

                <div style="font-size:13px;">
                    Faculty Profile Report
                </div>
            </td>

            <td style="width:15%;"></td>

        </tr>
    </table>

    <div style="
        border-bottom:1px solid #999;
        margin-top:8px;
    "></div>
</div>
""",

    footer_template="""
<div style="
    width:100%;
    font-size:9px;
    padding:0 10px;
">

    <div style="
        border-top:1px solid #999;
        padding-top:5px;
        width:100%;
        display:flex;
        justify-content:space-between;
    ">

        <span>
            Powered by www.incidos.com
        </span>

        <span>
            Page <span class="pageNumber"></span> of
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
            "Content-Disposition": "inline; filename=faculty_profile.pdf"
        }
    )

def clean_filename(value):
    value = value or "data"
    value = re.sub(r'[\\/*?:"<>|]', "", value)
    value = value.replace(" ", "_")
    return value


# =========================================================
# EXPORT FACULTY PROFILE EXCEL
# =========================================================
@router.get("/export/excel")
def export_faculty_profile_excel(
    dept_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):

    # =====================================================
    # BORDER
    # =====================================================
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin")
    )

    # =====================================================
    # FETCH DATA
    # =====================================================
    profile = get_faculty_profile_data(db, dept_id, user_id) or {}

    workload = get_faculty_workload(db, user_id) or []
    publications = get_research_publications(db, user_id) or []
    sponsored_projects = get_sponsored_projects(db, user_id) or []
    patents = get_patents(db, user_id) or []
    consultancy_projects = get_consultancy_projects(db, user_id) or []
    awards = get_awards_honours(db, user_id) or []
    fellowships = get_fellowship_scholarship(db, user_id) or []
    books = get_books_published(db, user_id) or []
    organized_workshops = get_workshop_organized(db, user_id) or []
    attended_workshops = get_workshop_attended(db, user_id) or []
    user_departments = get_user_departments(db, user_id) or []

    # =====================================================
    # DEPARTMENT
    # =====================================================
    dept_query = text("""
        SELECT dept_name
        FROM iems_department
        WHERE dept_id = :dept_id
    """)

    dept_result = db.execute(
        dept_query,
        {"dept_id": dept_id}
    ).mappings().first()

    selected_department = (
        dept_result["dept_name"]
        if dept_result else "Department"
    )

    # =====================================================
    # USER
    # =====================================================
    user_query = text("""
        SELECT CONCAT(first_name,' ',last_name) AS user_name
        FROM iems_users
        WHERE id = :user_id
    """)

    user_result = db.execute(
        user_query,
        {"user_id": user_id}
    ).mappings().first()

    selected_user = (
        user_result["user_name"]
        if user_result else "User"
    )

    # =====================================================
    # WORKBOOK
    # =====================================================
    wb = Workbook()
    ws = wb.active
    ws.title = "Faculty Profile"

    # =====================================================
    # STYLES
    # =====================================================
    header_fill = PatternFill(
        start_color="4F7F82",
        end_color="4F7F82",
        fill_type="solid"
    )

    header_font = Font(
        bold=True,
        color="FFFFFF"
    )

    section_font = Font(
        bold=True,
        size=13
    )

    bold_font = Font(bold=True)

    center_alignment = Alignment(
        vertical="center",
        wrap_text=True
    )

    row_no = 1

    # =====================================================
    # TITLE
    # =====================================================
    ws.merge_cells(
        start_row=row_no,
        start_column=1,
        end_row=row_no,
        end_column=6
    )

    title_cell = ws.cell(row=row_no, column=1)
    title_cell.value = "Faculty Profile Report"
    title_cell.font = Font(bold=True, size=16)

    row_no += 2

    # =====================================================
    # SCHOOL
    # =====================================================
    ws.cell(row=row_no, column=1).value = "School:"
    ws.cell(row=row_no, column=1).font = bold_font

    ws.cell(row=row_no, column=2).value = selected_department

    row_no += 2

    # =====================================================
    # PROFILE IMAGE
    # =====================================================
    profile_img = profile.get("userPic")

    if profile_img:
        try:

            img_url = f"http://localhost:8000/uploads/profile/{profile_img}"

            response = requests.get(img_url)

            if response.status_code == 200:

                img = XLImage(BytesIO(response.content))

                img.width = 150
                img.height = 150

                ws.add_image(img, "C5")

        except Exception as e:
            print("Image Error:", e)

    # =====================================================
    # PROFILE DETAILS
    # =====================================================
    cell = ws.cell(row=row_no, column=1)
    ws.cell(row=row_no, column=1).value = "Profile Details"
    cell.fill = PatternFill(
        start_color="4F7F82",
        end_color="4F7F82",
        fill_type="solid"
    )

    cell.font = Font(
        bold=True,
        color="FFFFFF"
    )
    ws.cell(row=row_no, column=1).font = section_font

    row_no += 1

    profile_data = [
        ("Name", profile.get("name")),
        ("Contact", profile.get("contact")),
        ("Email", profile.get("email")),
        ("Website", profile.get("website")),
        ("DOB", profile.get("dob")),
        ("Blood Group", profile.get("bloodGroup")),
        ("Aadhaar", profile.get("aadhaar")),
        ("Address", profile.get("address")),
    ]

    for label, value in profile_data:

        c1 = ws.cell(row=row_no, column=1)
        c2 = ws.cell(row=row_no, column=2)

        c1.value = label
        c1.font = bold_font

        c2.value = value or "--"

        c1.border = thin_border
        c2.border = thin_border

        c1.alignment = center_alignment
        c2.alignment = center_alignment

        row_no += 1

    # =====================================================
    # PROFESSIONAL DETAILS
    # =====================================================
    cell = ws.cell(row=row_no, column=1)
    ws.cell(row=row_no, column=1).value = "Professional Details"
    cell.fill = PatternFill(
        start_color="4F7F82",
        end_color="4F7F82",
        fill_type="solid"
    )

    cell.font = Font(
        bold=True,
        color="FFFFFF"
    )
    ws.cell(row=row_no, column=1).font = section_font

    row_no += 1

    professional_data = [
        ("Employee No", profile.get("employeeNo")),
        ("Joining Date", profile.get("joiningDate")),
        ("Teaching Experience", profile.get("teachingExperience")),
        ("Faculty Serving", profile.get("facultyServing")),
        ("Faculty Type", profile.get("facultyType")),
        ("Relieving Date", profile.get("relievingDate")),
        ("Industrial Experience", profile.get("industrialExperience")),
        ("Last Promotion", profile.get("lastPromotion")),
        ("Designation", profile.get("designation")),
        ("Retirement Date", profile.get("retirementDate")),
        ("Total Experience", profile.get("totalExperience")),
    ]

    for label, value in professional_data:

        c1 = ws.cell(row=row_no, column=1)
        c2 = ws.cell(row=row_no, column=2)

        c1.value = label
        c1.font = bold_font

        c2.value = value or "--"

        c1.border = thin_border
        c2.border = thin_border

        c1.alignment = center_alignment
        c2.alignment = center_alignment

        row_no += 1

    row_no += 2

    # =====================================================
    # QUALIFICATION DETAILS
    # =====================================================
    cell = ws.cell(row=row_no, column=1)
    ws.cell(row=row_no, column=1).value = "Qualification Details"
    cell.fill = PatternFill(
        start_color="4F7F82",
        end_color="4F7F82",
        fill_type="solid"
    )

    cell.font = Font(
        bold=True,
        color="FFFFFF"
    )
    ws.cell(row=row_no, column=1).font = section_font

    row_no += 1

    qualification_data = [
        ("Highest Qualification", profile.get("highestQualification")),
        ("Research Interest", profile.get("researchInterest")),
        ("Specialization", profile.get("specialization")),
        ("Skills", profile.get("skills")),
    ]

    for label, value in qualification_data:

        c1 = ws.cell(row=row_no, column=1)
        c2 = ws.cell(row=row_no, column=2)

        c1.value = label
        c1.font = bold_font

        c2.value = value or "--"

        c1.border = thin_border
        c2.border = thin_border

        c1.alignment = center_alignment
        c2.alignment = center_alignment

        row_no += 1

    row_no += 2

    # =====================================================
    # PHD DETAILS
    # =====================================================
    cell = ws.cell(row=row_no, column=1)
    ws.cell(row=row_no, column=1).value = "PhD Details"
    cell.fill = PatternFill(
        start_color="4F7F82",
        end_color="4F7F82",
        fill_type="solid"
    )

    cell.font = Font(
        bold=True,
        color="FFFFFF"
    )
    ws.cell(row=row_no, column=1).font = section_font

    row_no += 1

    phd_data = [
        ("University", profile.get("universityName")),
        ("Supervisor", profile.get("supervisor")),
        ("Assessment Year", profile.get("assessmentYear")),
        ("Registration Year", profile.get("registrationYear")),
        ("Topic", profile.get("phdTopic")),
        ("Status", profile.get("phdStatus")),
    ]

    for label, value in phd_data:

        c1 = ws.cell(row=row_no, column=1)
        c2 = ws.cell(row=row_no, column=2)

        c1.value = label
        c1.font = bold_font

        c2.value = value or "--"

        c1.border = thin_border
        c2.border = thin_border

        c1.alignment = center_alignment
        c2.alignment = center_alignment

        row_no += 1

    row_no += 2

    # =====================================================
    # PHD GUIDANCE DETAILS
    # =====================================================
    cell = ws.cell(row=row_no, column=1)
    ws.cell(row=row_no, column=1).value = "Ph.D Guidance Detail(s)"
    cell.fill = PatternFill(
        start_color="4F7F82",
        end_color="4F7F82",
        fill_type="solid"
    )

    cell.font = Font(
        bold=True,
        color="FFFFFF"
    )
    ws.cell(row=row_no, column=1).font = section_font

    row_no += 1

    guidance_data = [
        (
            "Candidate(s) within organization",
            profile.get("candidatesWithin")
        ),
        (
            "Candidate(s) outside organization",
            profile.get("candidatesOutside")
        ),
    ]

    for label, value in guidance_data:

        c1 = ws.cell(row=row_no, column=1)
        c2 = ws.cell(row=row_no, column=2)

        c1.value = label
        c1.font = bold_font

        c2.value = value or "--"

        c1.border = thin_border
        c2.border = thin_border

        c1.alignment = center_alignment
        c2.alignment = center_alignment

        row_no += 1

    row_no += 2

    # =====================================================
    # TABLE WRITER
    # =====================================================
    def write_table(title, headers, rows):

        nonlocal row_no

        if not rows:
            return

        ws.cell(row=row_no, column=1).value = title
        ws.cell(row=row_no, column=1).font = section_font

        row_no += 1

        # HEADER
        for col_num, header in enumerate(headers, 1):

            cell = ws.cell(row=row_no, column=col_num)

            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.border = thin_border
            cell.alignment = center_alignment

        row_no += 1

        # DATA
        for row in rows:

            for col_num, value in enumerate(row, 1):

                cell = ws.cell(row=row_no, column=col_num)

                cell.value = value or "--"
                cell.border = thin_border
                cell.alignment = center_alignment

            row_no += 1

        row_no += 2

    # =====================================================
    # FACULTY WORKLOAD
    # =====================================================
    write_table(
        "Faculty Workload",
        ["Dept", "Program", "Semester", "Year", "%"],
        [
            [
                w.get("department"),
                w.get("program"),
                w.get("semester"),
                w.get("academicYear"),
                w.get("workloadPercent")
            ]
            for w in workload
        ]
    )

    # =====================================================
    # RESEARCH PUBLICATIONS
    # =====================================================
    write_table(
        "Research Publications",
        ["Title", "Journal", "Level", "Authors", "Year"],
        [
            [
                p.get("paperTitle"),
                p.get("journalTitle"),
                p.get("publicationLevelName"),
                p.get("authors"),
                p.get("publicationYear")
            ]
            for p in publications
        ]
    )

    # =====================================================
    # SPONSORED PROJECTS
    # =====================================================
    write_table(
        "Sponsored Projects",
        ["Title", "PI", "Co-PI", "Organization", "Year", "Status"],
        [
            [
                s.get("projectTitle"),
                s.get("principalInvestigator"),
                s.get("coInvestigator"),
                s.get("sponsoringOrganization"),
                s.get("year"),
                s.get("status")
            ]
            for s in sponsored_projects
        ]
    )

    # =====================================================
    # PATENTS
    # =====================================================
    write_table(
        "Patents",
        ["Title", "Patent No", "Year", "Status"],
        [
            [
                p.get("title"),
                p.get("patentNo"),
                p.get("year"),
                p.get("status")
            ]
            for p in patents
        ]
    )

    # =====================================================
    # CONSULTANCY PROJECTS
    # =====================================================
    write_table(
        "Consultancy Projects",
        ["Title", "Client", "Consultant", "Year", "Status"],
        [
            [
                c.get("projectTitle"),
                c.get("client"),
                c.get("consultant"),
                c.get("commencementYear"),
                c.get("status")
            ]
            for c in consultancy_projects
        ]
    )

    # =====================================================
    # AWARDS
    # =====================================================
    write_table(
        "Awards & Honours",
        ["Name", "For", "Organization", "Year", "Remarks"],
        [
            [
                a.get("awardName"),
                a.get("awardFor"),
                a.get("sponsoredOrganization"),
                a.get("year"),
                a.get("remarks")
            ]
            for a in awards
        ]
    )

    # =====================================================
    # FELLOWSHIPS
    # =====================================================
    write_table(
        "Fellowships",
        ["For", "Awarded By", "Date", "Type"],
        [
            [
                f.get("scholarshipFor"),
                f.get("awardedBy"),
                f.get("date"),
                f.get("type")
            ]
            for f in fellowships
        ]
    )

    # =====================================================
    # BOOKS
    # =====================================================
    write_table(
        "Books Published",
        ["Title", "Author", "ISBN", "Year"],
        [
            [
                b.get("bookTitle"),
                b.get("author"),
                b.get("isbnNo"),
                b.get("publicationYear")
            ]
            for b in books
        ]
    )

    # =====================================================
    # WORKSHOPS ORGANIZED
    # =====================================================
    write_table(
        "Workshops Organized",
        ["Title", "Organizer", "Date", "Role"],
        [
            [
                w.get("programTitle"),
                w.get("eventOrganizer"),
                w.get("date"),
                w.get("yourRole")
            ]
            for w in organized_workshops
        ]
    )

    # =====================================================
    # WORKSHOPS ATTENDED
    # =====================================================
    write_table(
        "Workshops Attended",
        ["Title", "Organizer", "Date", "Role"],
        [
            [
                w.get("programTitle"),
                w.get("eventOrganizer"),
                w.get("date"),
                w.get("yourRole")
            ]
            for w in attended_workshops
        ]
    )

    # =====================================================
    # USER DEPARTMENTS
    # =====================================================
    write_table(
        "User Departments",
        ["Department", "Designation", "Year"],
        [
            [
                d.get("department"),
                d.get("designation"),
                d.get("year")
            ]
            for d in user_departments
        ]
    )

    # =====================================================
    # AUTO WIDTH
    # =====================================================
    for column in ws.iter_cols():

        max_length = 0
        column_letter = get_column_letter(column[0].column)

        for cell in column:

            try:
                if cell.value:
                    max_length = max(
                        max_length,
                        len(str(cell.value))
                    )
            except:
                pass

        adjusted_width = min(max_length + 5, 50)

        ws.column_dimensions[column_letter].width = adjusted_width

    # =====================================================
    # SAVE EXCEL
    # =====================================================
    excel_stream = BytesIO()

    wb.save(excel_stream)

    excel_stream.seek(0)

    user_name = clean_filename(selected_user)
    dept_name = clean_filename(selected_department)

    file_name = f"Profile-{user_name}-{dept_name}.xlsx"

    # =====================================================
    # RESPONSE
    # =====================================================
    return Response(
        content=excel_stream.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition":
                f'attachment; filename="{file_name}"',
            "Access-Control-Expose-Headers":
                "Content-Disposition"
        }
    )