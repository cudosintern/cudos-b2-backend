from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import extract, func, distinct
from app.core.database import get_db
from openpyxl import Workbook
from io import BytesIO
from fastapi.responses import StreamingResponse
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter

from app.db.models import (
    IEMSemester,
    IEMSDepartment,
    IEMSUsers,
    CudosUserResearchJournalPublication,
    CudosSponsoredProjects,
    CudosUserPatent,
    CudosConsultancyProjects,
    CudosUserAwardsHonours,
    CudosUserTextReferenceBook,
    CudosBookChapter,
    CudosUserFellowshipScholar,
    UserTrainingWorkshopConference,
    UserTrainingWorkshopConferenceAttended,
    ResearchProjects
)

router = APIRouter()


# =====================================================
# Academic Year Dropdown
# =====================================================

@router.get("/academic-years")
def get_academic_years(db: Session = Depends(get_db)):

    years = (
        db.query(
            IEMSemester.academic_start_year,
            IEMSemester.academic_end_year
        )
        .distinct()
        .order_by(IEMSemester.academic_start_year.desc())
        .all()
    )

    formatted_years = [
        f"{y.academic_start_year}-{y.academic_end_year}"
        for y in years
    ]

    return formatted_years


# =====================================================
# Faculty Contribution Report
# =====================================================

@router.get("/report")
def faculty_contribution_report(
    academic_year: str,
    db: Session = Depends(get_db)
):

    start_year = int(academic_year.split("-")[0])

    # =================================================
    # Fetch Departments
    # =================================================

    department_ids = set()

    tables_to_check = [

        (
            CudosUserResearchJournalPublication,
            CudosUserResearchJournalPublication.user_id,
            extract(
                "year",
                CudosUserResearchJournalPublication.publication_date
            ) == start_year
        ),

        (
            CudosSponsoredProjects,
            CudosSponsoredProjects.user_id,
            CudosSponsoredProjects.year == start_year
        ),

        (
            CudosUserPatent,
            CudosUserPatent.user_id,
            extract(
                "year",
                CudosUserPatent.year
            ) == start_year
        ),

        (
            CudosConsultancyProjects,
            CudosConsultancyProjects.user_id,
            extract(
                "year",
                CudosConsultancyProjects.year
            ) == start_year
        ),

        (
            CudosUserAwardsHonours,
            CudosUserAwardsHonours.user_id,
            CudosUserAwardsHonours.year == start_year
        ),

        (
            CudosUserTextReferenceBook,
            CudosUserTextReferenceBook.user_id,
            extract(
                "year",
                CudosUserTextReferenceBook.year_of_publication
            ) == start_year
        ),

        (
            CudosBookChapter,
            CudosBookChapter.user_id,
            extract(
                "year",
                CudosBookChapter.year
            ) == start_year
        ),

        (
            CudosUserFellowshipScholar,
            CudosUserFellowshipScholar.user_id,
            extract(
                "year",
                CudosUserFellowshipScholar.year
            ) == start_year
        ),

        (
            UserTrainingWorkshopConference,
            UserTrainingWorkshopConference.user_id,
            extract(
                "year",
                UserTrainingWorkshopConference.from_date
            ) == start_year
        ),

        (
            UserTrainingWorkshopConferenceAttended,
            UserTrainingWorkshopConferenceAttended.user_id,
            extract(
                "year",
                UserTrainingWorkshopConferenceAttended.from_date
            ) == start_year
        ),

        (
            ResearchProjects,
            ResearchProjects.user_id,
            extract(
                "year",
                ResearchProjects.sanctioned_date
            ) == start_year
        )
    ]

    for table, user_id_col, condition in tables_to_check:

        dept_data = (
            db.query(IEMSUsers.base_dept_id)
            .join(
                table,
                user_id_col == IEMSUsers.id
            )
            .filter(condition)
            .distinct()
            .all()
        )

        department_ids.update([
            d[0] for d in dept_data if d[0]
        ])

    # =================================================
    # Departments
    # =================================================

    departments = (
        db.query(
            IEMSDepartment.dept_id,
            IEMSDepartment.dept_name
        )
        .filter(
            IEMSDepartment.dept_id.in_(department_ids)
        )
        .order_by(IEMSDepartment.dept_name)
        .all()
    )

    report = []

    for dept in departments:

        dept_id = dept.dept_id

        # =================================================
        # Journal
        # =================================================

        journal_communicated = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 21,
                CudosUserResearchJournalPublication.status == 576,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        journal_published = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 21,
                CudosUserResearchJournalPublication.status == 584,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        journal_accepted = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 21,
                CudosUserResearchJournalPublication.status == 584,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Conference
        # =================================================

        conference_communicated = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 22,
                CudosUserResearchJournalPublication.status == 576,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        conference_published = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 22,
                CudosUserResearchJournalPublication.status == 577,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        conference_accepted = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 22,
                CudosUserResearchJournalPublication.status == 584,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Sponsored
        # =================================================

        sponsored_completed = (
            db.query(
                func.count(
                    distinct(CudosSponsoredProjects.s_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosSponsoredProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosSponsoredProjects.status == 590,
                CudosSponsoredProjects.year == start_year
            )
            .scalar()
        )

        sponsored_ongoing = (
            db.query(
                func.count(
                    distinct(CudosSponsoredProjects.s_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosSponsoredProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosSponsoredProjects.status == 588,
                CudosSponsoredProjects.year == start_year
            )
            .scalar()
        )
        
        sponsored_submitted = (
            db.query(
                func.count(
                    distinct(CudosSponsoredProjects.s_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosSponsoredProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosSponsoredProjects.status == 583,
                CudosSponsoredProjects.year == start_year
            )
            .scalar()
        )

        # =================================================
        # Patent
        # =================================================

        patent_submitted = (
            db.query(
                func.count(
                    distinct(CudosUserPatent.patent_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserPatent.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserPatent.status == 585,
                extract(
                    "year",
                    CudosUserPatent.year
                ) == start_year
            )
            .scalar()
        )

        patent_published = (
            db.query(
                func.count(
                    distinct(CudosUserPatent.patent_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserPatent.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserPatent.status == 586,
                extract(
                    "year",
                    CudosUserPatent.year
                ) == start_year
            )
            .scalar()
        )

        patent_granted = (
            db.query(
                func.count(
                    distinct(CudosUserPatent.patent_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserPatent.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserPatent.status == 587,
                extract(
                    "year",
                    CudosUserPatent.year
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Consultancy
        # =================================================

        consultancy_completed = (
            db.query(
                func.count(
                    distinct(CudosConsultancyProjects.c_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosConsultancyProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosConsultancyProjects.status == 58,
                extract(
                    "year",
                    CudosConsultancyProjects.year
                ) == start_year
            )
            .scalar()
        )

        consultancy_ongoing = (
            db.query(
                func.count(
                    distinct(CudosConsultancyProjects.c_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosConsultancyProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosConsultancyProjects.status == 57,
                extract(
                    "year",
                    CudosConsultancyProjects.year
                ) == start_year
            )
            .scalar()
        )

        consultancy_submitted = (
            db.query(
                func.count(
                    distinct(CudosConsultancyProjects.c_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosConsultancyProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosConsultancyProjects.status == 583,
                extract(
                    "year",
                    CudosConsultancyProjects.year
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Awards
        # =================================================

        awards = (
            db.query(
                func.count(
                    distinct(
                        CudosUserAwardsHonours.award_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserAwardsHonours.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserAwardsHonours.year == start_year
            )
            .scalar()
        )

        # =================================================
        # Books
        # =================================================

        books = (
            db.query(
                func.count(
                    distinct(
                        CudosUserTextReferenceBook.text_ref_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserTextReferenceBook.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    CudosUserTextReferenceBook.year_of_publication
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Book Chapters
        # =================================================

        book_chapters = (
            db.query(
                func.count(
                    distinct(CudosBookChapter.bc_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosBookChapter.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    CudosBookChapter.year
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Scholarships
        # =================================================

        scholarships = (
            db.query(
                func.count(
                    distinct(
                        CudosUserFellowshipScholar.scholar_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserFellowshipScholar.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    CudosUserFellowshipScholar.year
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Workshop Organised
        # =================================================

        workshop_org = (
            db.query(
                func.count(
                    distinct(
                        UserTrainingWorkshopConference.twc_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                UserTrainingWorkshopConference.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    UserTrainingWorkshopConference.from_date
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Workshop Attended
        # =================================================

        workshop_att = (
            db.query(
                func.count(
                    distinct(
                        UserTrainingWorkshopConferenceAttended.twca_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                UserTrainingWorkshopConferenceAttended.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    UserTrainingWorkshopConferenceAttended.from_date
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Research Projects
        # =================================================

        research = (
            db.query(
                func.count(
                    distinct(
                        ResearchProjects.research_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                ResearchProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    ResearchProjects.sanctioned_date
                ) == start_year
            )
            .scalar()
        )

        report.append({

            "department": dept.dept_name,

            "journal_communicated": journal_communicated,
            "journal_published": journal_published,
            "journal_accepted": journal_accepted,

            "conference_communicated": conference_communicated,
            "conference_published": conference_published,
            "conference_accepted": conference_accepted,

            "sponsored_completed": sponsored_completed,
            "sponsored_ongoing": sponsored_ongoing,
            "sponsored_submitted": sponsored_submitted,

            "patent_submitted": patent_submitted,
            "patent_published": patent_published,
            "patent_granted": patent_granted,

            "consultancy_completed": consultancy_completed,
            "consultancy_ongoing": consultancy_ongoing,
            "consultancy_submitted": consultancy_submitted,

            "awards": awards,

            "books": books,

            "book_chapters": book_chapters,

            "scholarships": scholarships,

            "workshop_organised": workshop_org,

            "workshop_attended": workshop_att,

            "research_projects": research
        })

    return report

# =====================================================
# Export Excel
# =====================================================

@router.get("/export/excel")
def export_faculty_contribution_excel(
    academic_year: str,
    db: Session = Depends(get_db)
):

    from io import BytesIO
    from openpyxl import Workbook
    from openpyxl.styles import (
        Font,
        PatternFill,
        Border,
        Side,
        Alignment
    )
    from openpyxl.utils import get_column_letter

    start_year = int(academic_year.split("-")[0])

    # =================================================
    # Fetch Departments
    # =================================================

    department_ids = set()

    tables_to_check = [

        (
            CudosUserResearchJournalPublication,
            CudosUserResearchJournalPublication.user_id,
            extract(
                "year",
                CudosUserResearchJournalPublication.publication_date
            ) == start_year
        ),

        (
            CudosSponsoredProjects,
            CudosSponsoredProjects.user_id,
            CudosSponsoredProjects.year == start_year
        ),

        (
            CudosUserPatent,
            CudosUserPatent.user_id,
            extract(
                "year",
                CudosUserPatent.year
            ) == start_year
        ),

        (
            CudosConsultancyProjects,
            CudosConsultancyProjects.user_id,
            extract(
                "year",
                CudosConsultancyProjects.year
            ) == start_year
        ),

        (
            CudosUserAwardsHonours,
            CudosUserAwardsHonours.user_id,
            CudosUserAwardsHonours.year == start_year
        ),

        (
            CudosUserTextReferenceBook,
            CudosUserTextReferenceBook.user_id,
            extract(
                "year",
                CudosUserTextReferenceBook.year_of_publication
            ) == start_year
        ),

        (
            CudosBookChapter,
            CudosBookChapter.user_id,
            extract(
                "year",
                CudosBookChapter.year
            ) == start_year
        ),

        (
            CudosUserFellowshipScholar,
            CudosUserFellowshipScholar.user_id,
            extract(
                "year",
                CudosUserFellowshipScholar.year
            ) == start_year
        ),

        (
            UserTrainingWorkshopConference,
            UserTrainingWorkshopConference.user_id,
            extract(
                "year",
                UserTrainingWorkshopConference.from_date
            ) == start_year
        ),

        (
            UserTrainingWorkshopConferenceAttended,
            UserTrainingWorkshopConferenceAttended.user_id,
            extract(
                "year",
                UserTrainingWorkshopConferenceAttended.from_date
            ) == start_year
        ),

        (
            ResearchProjects,
            ResearchProjects.user_id,
            extract(
                "year",
                ResearchProjects.sanctioned_date
            ) == start_year
        )
    ]

    for table, user_id_col, condition in tables_to_check:

        dept_data = (
            db.query(IEMSUsers.base_dept_id)
            .join(
                table,
                user_id_col == IEMSUsers.id
            )
            .filter(condition)
            .distinct()
            .all()
        )

        department_ids.update([
            d[0] for d in dept_data if d[0]
        ])

    departments = (
        db.query(
            IEMSDepartment.dept_id,
            IEMSDepartment.dept_name
        )
        .filter(
            IEMSDepartment.dept_id.in_(department_ids)
        )
        .order_by(IEMSDepartment.dept_name)
        .all()
    )

    # =================================================
    # Workbook
    # =================================================

    wb = Workbook()
    ws = wb.active
    ws.title = "Faculty Contribution"

    # =================================================
    # Styles
    # =================================================

    thin = Side(style="thin")

    border = Border(
        left=thin,
        right=thin,
        top=thin,
        bottom=thin
    )

    center = Alignment(
        horizontal="center",
        vertical="center",
        wrap_text=True
    )

    left_align = Alignment(
        horizontal="left",
        vertical="top",
        wrap_text=True
    )

    header_fill = PatternFill(
        start_color="D9D9D9",
        end_color="D9D9D9",
        fill_type="solid"
    )

    header_font = Font(
        bold=True,
        size=12
    )

    title_font = Font(
        bold=True,
        size=14,
        color="800000"
    )

    # =================================================
    # Academic Year Heading
    # =================================================


    ws["A1"] = "Academic Year:"
    ws["A1"].font = title_font
    ws["A1"].alignment = left_align
    ws["A1"].border = border

    ws["B1"] = academic_year
    ws["B1"].font = title_font
    ws["B1"].alignment = left_align
    ws["B1"].border = border

    # =================================================
    # Header Row
    # =================================================

    headers = [

        "Department",

        "Journal Papers",

        "Conference Papers",

        "Sponsored Projects",

        "Patent Innovation",

        "Consultancy/Testing\nProjects",

        "Award & Honors",

        "Book Published",

        "Book Chapter",

        "Fellowship /\nScholarship",

        "FDP / Workshop\nOrganised",

        "FDP / Workshop\nAttended",

        "Research Project"
    ]

    header_row = 4

    for col_num, header in enumerate(headers, 1):

        cell = ws.cell(
            row=header_row,
            column=col_num
        )

        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.border = border
        cell.alignment = center

    # =================================================
    # Data Rows
    # =================================================

    row_no = 5

    for dept in departments:

        dept_id = dept.dept_id

        # =================================================
        # Journal
        # =================================================

        journal_communicated = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 21,
                CudosUserResearchJournalPublication.status == 576,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        journal_published = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 21,
                CudosUserResearchJournalPublication.status == 577,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        journal_accepted = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 21,
                CudosUserResearchJournalPublication.status == 584,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Conference
        # =================================================

        conference_communicated = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 22,
                CudosUserResearchJournalPublication.status == 576,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        conference_published = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 22,
                CudosUserResearchJournalPublication.status == 577,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        conference_accepted = (
            db.query(
                func.count(
                    distinct(
                        CudosUserResearchJournalPublication.id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserResearchJournalPublication.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserResearchJournalPublication.publication_type == 22,
                CudosUserResearchJournalPublication.status == 584,
                extract(
                    "year",
                    CudosUserResearchJournalPublication.publication_date
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Sponsored
        # =================================================

        sponsored_completed = (
            db.query(
                func.count(
                    distinct(CudosSponsoredProjects.s_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosSponsoredProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosSponsoredProjects.status == 58,
                CudosSponsoredProjects.year == start_year
            )
            .scalar()
        )

        sponsored_ongoing = (
            db.query(
                func.count(
                    distinct(CudosSponsoredProjects.s_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosSponsoredProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosSponsoredProjects.status == 57,
                CudosSponsoredProjects.year == start_year
            )
            .scalar()
        )

        sponsored_submitted = (
            db.query(
                func.count(
                    distinct(CudosSponsoredProjects.s_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosSponsoredProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosSponsoredProjects.status == 583,
                CudosSponsoredProjects.year == start_year
            )
            .scalar()
        )

        # =================================================
        # Patent
        # =================================================

        patent_submitted = (
            db.query(
                func.count(
                    distinct(CudosUserPatent.patent_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserPatent.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserPatent.status == 585,
                extract(
                    "year",
                    CudosUserPatent.year
                ) == start_year
            )
            .scalar()
        )

        patent_published = (
            db.query(
                func.count(
                    distinct(CudosUserPatent.patent_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserPatent.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserPatent.status == 586,
                extract(
                    "year",
                    CudosUserPatent.year
                ) == start_year
            )
            .scalar()
        )

        patent_granted = (
            db.query(
                func.count(
                    distinct(CudosUserPatent.patent_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserPatent.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserPatent.status == 587,
                extract(
                    "year",
                    CudosUserPatent.year
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Consultancy
        # =================================================

        consultancy_completed = (
            db.query(
                func.count(
                    distinct(CudosConsultancyProjects.c_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosConsultancyProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosConsultancyProjects.status == 58,
                extract(
                    "year",
                    CudosConsultancyProjects.year
                ) == start_year
            )
            .scalar()
        )

        consultancy_ongoing = (
            db.query(
                func.count(
                    distinct(CudosConsultancyProjects.c_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosConsultancyProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosConsultancyProjects.status == 57,
                extract(
                    "year",
                    CudosConsultancyProjects.year
                ) == start_year
            )
            .scalar()
        )

        consultancy_submitted = (
            db.query(
                func.count(
                    distinct(CudosConsultancyProjects.c_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosConsultancyProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosConsultancyProjects.status == 583,
                extract(
                    "year",
                    CudosConsultancyProjects.year
                ) == start_year
            )
            .scalar()
        )

        awards = (
            db.query(
                func.count(
                    distinct(
                        CudosUserAwardsHonours.award_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserAwardsHonours.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                CudosUserAwardsHonours.year == start_year
            )
            .scalar()
        )

        books = (
            db.query(
                func.count(
                    distinct(
                        CudosUserTextReferenceBook.text_ref_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserTextReferenceBook.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    CudosUserTextReferenceBook.year_of_publication
                ) == start_year
            )
            .scalar()
        )

        book_chapters = (
            db.query(
                func.count(
                    distinct(CudosBookChapter.bc_id)
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosBookChapter.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    CudosBookChapter.year
                ) == start_year
            )
            .scalar()
        )

        scholarships = (
            db.query(
                func.count(
                    distinct(
                        CudosUserFellowshipScholar.scholar_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                CudosUserFellowshipScholar.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    CudosUserFellowshipScholar.year
                ) == start_year
            )
            .scalar()
        )

        workshop_org = (
            db.query(
                func.count(
                    distinct(
                        UserTrainingWorkshopConference.twc_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                UserTrainingWorkshopConference.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    UserTrainingWorkshopConference.from_date
                ) == start_year
            )
            .scalar()
        )

        workshop_att = (
            db.query(
                func.count(
                    distinct(
                        UserTrainingWorkshopConferenceAttended.twca_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                UserTrainingWorkshopConferenceAttended.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    UserTrainingWorkshopConferenceAttended.from_date
                ) == start_year
            )
            .scalar()
        )

        research = (
            db.query(
                func.count(
                    distinct(
                        ResearchProjects.research_id
                    )
                )
            )
            .join(
                IEMSUsers,
                IEMSUsers.id ==
                ResearchProjects.user_id
            )
            .filter(
                IEMSUsers.base_dept_id == dept_id,
                extract(
                    "year",
                    ResearchProjects.sanctioned_date
                ) == start_year
            )
            .scalar()
        )

        # =================================================
        # Merge Department Row
        # =================================================

        ws.merge_cells(
            start_row=row_no,
            start_column=1,
            end_row=row_no + 2,
            end_column=1
        )

        dept_cell = ws.cell(
            row=row_no,
            column=1
        )

        dept_cell.value = dept.dept_name
        dept_cell.alignment = left_align
        dept_cell.border = border

        # =================================================
        # Journal
        # =================================================

        ws.cell(row=row_no, column=2).value = f"Communicated: {journal_communicated or '-'}"
        ws.cell(row=row_no + 1, column=2).value = f"Published: {journal_published or '-'}"
        ws.cell(row=row_no + 2, column=2).value = f"Accepted: {journal_accepted or '-'}"

        # =================================================
        # Conference
        # =================================================

        ws.cell(row=row_no, column=3).value = f"Communicated: {conference_communicated or '-'}"
        ws.cell(row=row_no + 1, column=3).value = f"Published: {conference_published or '-'}"
        ws.cell(row=row_no + 2, column=3).value = f"Accepted: {conference_accepted or '-'}"

        # =================================================
        # Sponsored
        # =================================================

        ws.cell(row=row_no, column=4).value = f"Completed: {sponsored_completed or '-'}"
        ws.cell(row=row_no + 1, column=4).value = f"On Going: {sponsored_ongoing or '-'}"
        ws.cell(row=row_no + 2, column=4).value = f"Submitted: {sponsored_submitted or '-'}"

        # =================================================
        # Patent
        # =================================================

        ws.cell(row=row_no, column=5).value = f"Submitted: {patent_submitted or '-'}"
        ws.cell(row=row_no + 1, column=5).value = f"Published: {patent_published or '-'}"
        ws.cell(row=row_no + 2, column=5).value = f"Granted: {patent_granted or '-'}"

        # =================================================
        # Consultancy
        # =================================================

        ws.cell(row=row_no, column=6).value = f"On Going: {consultancy_ongoing or '-'}"
        ws.cell(row=row_no + 1, column=6).value = f"Completed: {consultancy_completed or '-'}"
        ws.cell(row=row_no + 2, column=6).value = f"Submitted: {consultancy_submitted or '-'}"

        # =================================================
        # Single Value Columns
        # =================================================

        single_columns = [
            awards,
            books,
            book_chapters,
            scholarships,
            workshop_org,
            workshop_att,
            research
        ]

        col_index = 7

        for value in single_columns:

            ws.merge_cells(
                start_row=row_no,
                start_column=col_index,
                end_row=row_no + 2,
                end_column=col_index
            )

            cell = ws.cell(
                row=row_no,
                column=col_index
            )

            cell.value = value if value else "-"
            cell.alignment = center
            cell.border = border

            col_index += 1

        # =================================================
        # Apply Border + Alignment
        # =================================================

        for r in range(row_no, row_no + 3):
            for c in range(1, 14):

                cell = ws.cell(r, c)

                cell.border = border
                cell.alignment = left_align

        row_no += 3

    # =================================================
    # Column Widths
    # =================================================

    widths = {
        1: 35,
        2: 35,
        3: 35,
        4: 35,
        5: 35,
        6: 35,
        7: 20,
        8: 20,
        9: 20,
        10: 25,
        11: 25,
        12: 25,
        13: 20
    }

    for col_num, width in widths.items():

        ws.column_dimensions[
            get_column_letter(col_num)
        ].width = width

    # =================================================
    # Row Height
    # =================================================

    for row in range(5, row_no):
        ws.row_dimensions[row].height = 28

    # =================================================
    # Download
    # =================================================

    output = BytesIO()

    wb.save(output)

    output.seek(0)

    filename = (
        f"Faculty_Contribution_Report_{academic_year}.xlsx"
    )

    headers = {
        "Content-Disposition":
        f'attachment; filename="{filename}"'
    }

    return StreamingResponse(
        output,
        media_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        headers=headers
    )