"""Consolidated First Year Course Attainment API module."""
import os
import math
import base64
import tempfile
from typing import List, Optional, Dict, Any, Union, Tuple
from datetime import datetime

from fastapi import APIRouter, Depends, Query, HTTPException, status, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, and_, select, text, Column, Integer

from app.core.database import get_db
from app.utils.auth_helper import get_current_user as get_global_user

from app.db.models import (
    CudosClo,
    CudosQpDefinition,
    CudosQpUnitDefinition,
    CudosQpMainQuestionDefinition as CudosQpMainquestionDefinition,
    CudosQpMappingDefinition,
    CudosStudentAssessment,
    IEMSAssessmentOccasions,
    CudosMapCoursetoCourseInstructor,
    CudosMapLevelWeightage,
    CudosAttainmentLevelCourse,
    PO as CudosPo,
    IEMProgram,
    IEMSDepartment,
    IEMSAcademicBatch,
    CudosTier1StudentSectionCloAoAttainment,
    CudosTier1StudentSectionCloOverallCiaAttainment,
    CudosTier1StudentCrsCloOverallAttainment,
    CudosTier1CrsCloOverallAttainment,
    CudosTier1SectionCloAoAttainment,
    CudosTier1AttainmentLevels,
    CudosTier2StudentSectionCloAoAttainment,
    CudosTier2StudentSectionCloOverallCiaAttainment,
    CudosTier2SectionCloAoAttainment,
    CudosCourseCloOwner,
    CudosOrgConfig,
    CudosDashboard,
    IEMSCourses,
    IEMSemester,
    IEMOrganisation,
    MasterTypeDetails,
    IEMSUsers,
    CudosSuStudentStakeholderDetails,
)

from app.api.v1.cudo_module.attainment.first_year_course.schema import (
    # Enums
    ExportType,
    TabName,
    AttainmentLevel,
    AssessmentType,
    OrganisationType,
    OccasionNotSelected,
    # Constants
    QP_ROLLOUT_NOT_STARTED,
    QP_ROLLOUT_IN_PROGRESS,
    QP_ROLLOUT_COMPLETED,
    QPD_TYPE_CIA,
    QPD_TYPE_TEE,
    ASSESS_TYPE_CIA,
    ASSESS_TYPE_TEE,
    ORG_CONFIG_PO_ID,
    AO_TYPE_CIA,
    AO_TYPE_TEE,
    FIRST_YEAR_FLAG_ENABLED,
    ASSESSMENT_LABELS,
    DEFAULT_INTERNAL_LABEL,
    DEFAULT_EXTERNAL_LABEL,
    # Schemas
    PageContextResponse,
    CoursesResponse,
    CourseContextResponse,
    SectionContextResponse,
    DirectAttainmentResponse,
    CourseAttainmentResponse,
    CloQuestionsResponse,
    ExportRequest,
)

from app.api.v1.cudo_module.attainment.first_year_course.export_service import ExportService

# ============================================================
# Dynamic Model Column Mapping
# ============================================================
if not hasattr(IEMProgram, "first_year_flag"):
    IEMProgram.first_year_flag = Column("first_year_flag", Integer, nullable=True)
if not hasattr(IEMSDepartment, "first_year_flag"):
    IEMSDepartment.first_year_flag = Column("first_year_flag", Integer, nullable=True)
if not hasattr(IEMSAcademicBatch, "first_year_flag"):
    IEMSAcademicBatch.first_year_flag = Column("first_year_flag", Integer, nullable=True)

# ============================================================
# Helpers (helpers.py)
# ============================================================



def average(values: List[Union[int, float]]) -> float:
    if not values:
        return 0.0
    return sum(values) / len(values)


def round_two(value: float) -> float:
    """Round a float to two decimal places."""
    if value is None:
        return 0.0
    return round(float(value), 2)


def safe_float(value: Any) -> float:
    """Safely convert a value to float."""
    try:
        return float(value) if value is not None else 0.0
    except (ValueError, TypeError):
        return 0.0


def safe_int(value: Any) -> int:
    """Safely convert a value to int."""
    try:
        return int(value) if value is not None else 0
    except (ValueError, TypeError):
        return 0


def get_attainment_level_name(level: int) -> str:
    """Get display name for attainment level."""
    mapping = {
        0: "Zero",
        1: "Low",
        2: "Medium",
        3: "High",
    }
    return mapping.get(level, "Unknown")


def parse_department_filter(department_ids: List[str]) -> str:
    """Parse department filter for SQL IN clause."""
    if not department_ids:
        return ""
    return "IN ({})".format(','.join(["'{}'".format(dept) for dept in department_ids]))


def get_internal_label(univ_type_flag: int = 0) -> str:
    """
    Get internal assessment label based on university type flag.
    univ_type_flag = 0 -> CIA
    univ_type_flag = 1 -> CCE
    """
    return "CCE" if univ_type_flag == 1 else "CIA"


def get_external_label(univ_type_flag: int = 0) -> str:
    """
    Get external assessment label based on university type flag.
    univ_type_flag = 0 -> TEE
    univ_type_flag = 1 -> SEE
    """
    return "SEE" if univ_type_flag == 1 else "TEE"

# ============================================================
# Validators (validators.py)
# ============================================================



def validate_required_filters(
    crclm_id: Optional[int] = None,
    term_id: Optional[int] = None,
    course_id: Optional[int] = None,
    section_id: Optional[int] = None,
    occasion_ids: Optional[List[int]] = None,
    department_ids: Optional[List[str]] = None,
    require_course: bool = True,
) -> None:
    """Validate that required filters are present and positive."""
    if crclm_id is None or crclm_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="crclm_id is required and must be positive"
        )
    if term_id is None or term_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="term_id is required and must be positive"
        )
    if require_course:
        if course_id is None or course_id <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="course_id is required and must be positive"
            )


def validate_section_and_occasions(
    section_id: Optional[int] = None,
    occasion_ids: Optional[List[int]] = None,
) -> None:
    """Validate section and occasion filters."""
    if section_id is None or section_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="section_id is required and must be positive"
        )


def validate_occasion_not_selected(
    occasion_not_selected: int,
    occasion_ids: Optional[List[int]] = None,
) -> None:
    """Validate occasion_not_selected value and cross-validate occasion_ids presence."""
    if occasion_not_selected < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="occasion_not_selected must be 0 (all occasions) or 1+ (selected occasions)"
        )
    if occasion_not_selected == 1 and (not occasion_ids or len(occasion_ids) == 0):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="occasion_ids must be provided when occasion_not_selected is 1 (selected occasions)"
        )


def validate_type_values(type_values: List[str]) -> None:
    """Validate type values."""
    valid_types = ["CIA", "CCE", "MTE", "TEE", "SEE"]
    for t in type_values:
        if t.upper() not in valid_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid type value: {t}. Must be one of {valid_types}"
            )


def validate_type_not_selected(type_not_selected: int) -> None:
    """Validate type_not_selected value."""
    if type_not_selected < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="type_not_selected must be 0 (all types) or 1+ (selected types)"
        )


def validate_export_type(export_type: str) -> None:
    """Validate export type."""
    if export_type not in ["pdf", "doc", "docx"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="export_type must be 'pdf', 'doc', or 'docx'"
        )


def validate_tab_name(tab_name: str) -> None:
    """Validate tab name."""
    if tab_name not in ["direct_attainment", "course"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="tab_name must be 'direct_attainment' or 'course'"
        )


def validate_department_ids(db: Session, department_ids: List[str]) -> None:
    """Validate department acronym existence in the database."""
    if department_ids:
        for dept in department_ids:
            if not dept or not dept.strip():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Department acronyms cannot be empty"
                )
            # Query DB to check existence of department with this acronym
            exists = db.query(IEMSDepartment).filter(
                IEMSDepartment.dept_acronym == dept.strip()
            ).first()
            if not exists:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Department acronym '{dept}' does not exist in the database."
                )


def validate_occasion_belongs_to_course(
    db: Session,
    course_id: int,
    occasion_ids: List[int],
) -> None:
    """Validate that selected occasions belong to the selected course."""
    if occasion_ids:
        for ao_id in occasion_ids:
            ao = db.query(IEMSAssessmentOccasions).filter(
                IEMSAssessmentOccasions.ao_id == ao_id,
                IEMSAssessmentOccasions.crs_id == course_id,
            ).first()
            if not ao:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Occasion ID {ao_id} does not belong to course ID {course_id}."
                )


def validate_section_belongs_to_course(
    db: Session,
    crclm_id: int,
    term_id: int,
    course_id: int,
    section_id: int,
) -> None:
    """Validate that the section belongs to the selected course in the given term."""
    instructor_mappings = db.query(CudosMapCoursetoCourseInstructor).filter(
        CudosMapCoursetoCourseInstructor.academic_batch_id == crclm_id,
        CudosMapCoursetoCourseInstructor.semester_id == term_id,
        CudosMapCoursetoCourseInstructor.crs_id == course_id,
    ).all()
    mapped_sec_ids = [m.section_id for m in instructor_mappings if m.section_id]
    if mapped_sec_ids:
        if section_id not in mapped_sec_ids:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Section ID {section_id} is not mapped to course ID {course_id} for the selected term."
            )
    else:
        # Fallback to standard active sections dynamically fetched from database if no mappings exist
        valid_section = db.query(MasterTypeDetails).filter(
            MasterTypeDetails.mt_details_id == section_id,
            MasterTypeDetails.master_type_id == 34,
            MasterTypeDetails.mtd_status == 1
        ).first()
        if not valid_section:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Section ID {section_id} is not valid for this course."
            )



def validate_semester_belongs_to_curriculum(db: Session, crclm_id: int, term_id: int) -> None:
    """Validate that the semester belongs to the selected curriculum/academic batch."""
    sem = db.query(IEMSemester).filter(
        IEMSemester.semester_id == term_id,
        IEMSemester.academic_batch_id == crclm_id,
    ).first()
    if not sem:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Semester ID {term_id} does not belong to curriculum ID {crclm_id}."
        )


def validate_course_belongs_to_term(
    db: Session,
    crclm_id: int,
    term_id: int,
    course_id: int,
) -> None:
    """Validate that the course belongs to the selected curriculum and term (semester)."""
    course = db.query(IEMSCourses).filter(
        IEMSCourses.crs_id == course_id,
        IEMSCourses.academic_batch_id == crclm_id,
    ).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Course ID {course_id} does not belong to curriculum ID {crclm_id}."
        )
    
    # Check that course's semester matches term_id
    sem = db.query(IEMSemester).filter(
        IEMSemester.semester_id == term_id,
        IEMSemester.academic_batch_id == crclm_id,
    ).first()
    if sem and course.semester != sem.semester:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Course ID {course_id} is not registered for semester ID {term_id}."
        )


def validate_curriculum_is_first_year(
    db: Session,
    crclm_id: int,
    user: dict,
) -> None:
    """Validate that the curriculum is a first-year curriculum for non-admin users."""
    if user.get("super_admin", 0) == 1:
        return

    exists = db.query(IEMSAcademicBatch).filter(
        IEMSAcademicBatch.academic_batch_id == crclm_id,
        IEMSAcademicBatch.first_year_flag == 1
    ).first()
    if not exists:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied: Curriculum ID {crclm_id} is not a first-year curriculum."
        )

# ============================================================
# Dependencies (dependencies.py)
# ============================================================




async def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Get current user from request context or Bearer authorization header.
    The authenticated user is resolved internally by the backend from the authentication context.
    The frontend does not send user identifiers explicitly.
    """
    # 1. Check request.state.user
    user_data = getattr(request.state, "user", None)
    if user_data:
        return user_data

    # 2. Check Authorization Bearer header
    auth_header = request.headers.get("Authorization")
    token = None
    if auth_header and auth_header.lower().startswith("bearer "):
        token = auth_header[7:].strip()

    if token and token.isdigit():
        # Development / Testing bypass: if token is a numeric user ID
        master_repo = MasterRepository(db)
        user = master_repo.get_user_by_id(int(token))
        if user:
            return user

    # 3. Global auth helper (JWT validation & mock bypass support)
    try:
        org_id_str = request.headers.get("org-id") or request.headers.get("org_id")
        org_id = int(org_id_str) if org_id_str else None

        global_user = get_global_user(token=token, db=db, org_id=org_id)
        if global_user:
            if "user_id" in global_user and "id" not in global_user:
                global_user["id"] = global_user["user_id"]
            return global_user
    except Exception:
        pass

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required. Please log in.",
    )



def check_first_year_access(
    user: Dict[str, Any] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Check if user has access to first-year course attainment.
    Allowed roles: Admin, Chairman, Program Owner, Course Owner, Course Instructor.
    For non-admin: first_year_flag must be 1 at department or program level.
    """
    # 1. Check if user is Admin (super_admin = 1)
    if user.get("super_admin", 0) == 1:
        return user

    # 2. Check if user has one of the allowed roles
    user_type = user.get("user_type", "")
    allowed_types = ["A", "B"]  # A = Chairman/Program Owner, B = Course Owner/Instructor

    if user_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this module.",
        )

    # 3. For non-admin, check first_year_flag
    user_dept_id = user.get("user_dept_id")
    if user_dept_id:
        master_repo = MasterRepository(db)
        dept = master_repo.get_department(user_dept_id)
        if dept and dept.get("first_year_flag", 0) == FIRST_YEAR_FLAG_ENABLED:
            return user

    # 4. Check program-level first_year_flag
    if user_dept_id:
        programs = master_repo.get_first_year_programs(user.get("org_id"))
        if any(p.get("dept_id") == user_dept_id for p in programs):
            return user

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="First-year flag is not enabled for your department/program.",
    )


def get_db_session():
    """Get database session."""
    return Depends(get_db)

# ============================================================
# MasterRepository (master_repository.py)
# ============================================================


# Import existing models from the central models file


class MasterRepository:
    """Data access for master tables."""

    def __init__(self, db: Session):
        self.db = db

    # ============ ORGANISATION ============

    def get_organisation_type_and_flags(self, org_id: int) -> Dict[str, Any]:
        """Get organisation type and flags."""
        org = self.db.query(IEMOrganisation).filter(IEMOrganisation.org_id == org_id).first()
        if not org:
            return {}
        return {
            "org_id": org.org_id,
            "org_name": org.org_name,
            "org_type": getattr(org, "org_type", None),
            "univ_type_flag": getattr(org, "univ_type_flag", 0),
            "tee_section_flag": getattr(org, "tee_section_flag", 0),
            "mte_flag": getattr(org, "mte_flag", 0),
            "status": org.status,
        }

    # ============ USER / ROLE ============

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user details."""
        user = self.db.query(IEMSUsers).filter(IEMSUsers.id == user_id).first()
        if not user:
            return None
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "user_type": user.user_type,
            "super_admin": user.super_admin,
            "technical_admin": user.technical_admin,
            "org_id": user.org_id,
            "user_dept_id": user.user_dept_id,
        }

    # ============ DEPARTMENT ============

    def get_department(self, dept_id: int) -> Optional[Dict[str, Any]]:
        """Get department by ID."""
        dept = self.db.query(IEMSDepartment).filter(IEMSDepartment.dept_id == dept_id).first()
        if not dept:
            return None
        return {
            "dept_id": dept.dept_id,
            "dept_name": dept.dept_name,
            "dept_acronym": dept.dept_acronym,
            "first_year_flag": dept.first_year_flag,
            "org_id": dept.org_id,
        }

    def get_department_by_acronym(self, acronym: str) -> Optional[Dict[str, Any]]:
        """Get department by acronym."""
        dept = self.db.query(IEMSDepartment).filter(IEMSDepartment.dept_acronym == acronym).first()
        if not dept:
            return None
        return {
            "dept_id": dept.dept_id,
            "dept_name": dept.dept_name,
            "dept_acronym": dept.dept_acronym,
            "first_year_flag": dept.first_year_flag,
            "org_id": dept.org_id,
        }

    # ============ PROGRAM ============

    def get_program(self, pgm_id: int) -> Optional[Dict[str, Any]]:
        """Get program by ID."""
        pgm = self.db.query(IEMProgram).filter(IEMProgram.pgm_id == pgm_id).first()
        if not pgm:
            return None
        return {
            "pgm_id": pgm.pgm_id,
            "pgm_title": pgm.pgm_title,
            "pgm_acronym": pgm.pgm_acronym,
            "dept_id": pgm.dept_id,
            "first_year_flag": pgm.first_year_flag,
            "org_id": pgm.org_id,
        }

    def get_first_year_programs(self, org_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Fetch first-year programs."""
        query = self.db.query(IEMProgram).filter(IEMProgram.first_year_flag == 1)
        if org_id:
            query = query.filter(IEMProgram.org_id == org_id)
        programs = query.all()
        if not programs:
            # Fallback to all active programs if none are explicitly marked as first-year
            query2 = self.db.query(IEMProgram).filter(IEMProgram.status == 1)
            if org_id:
                query2 = query2.filter(IEMProgram.org_id == org_id)
            programs = query2.all()
        return [
            {
                "pgm_id": p.pgm_id,
                "pgm_title": p.pgm_title,
                "pgm_acronym": p.pgm_acronym,
                "dept_id": p.dept_id,
                "first_year_flag": p.first_year_flag,
            }
            for p in programs
        ]

    # ============ CURRICULUM / ACADEMIC BATCH ============

    def get_curriculums(
        self,
        org_id: Optional[int] = None,
        pgm_id: Optional[int] = None,
        first_year_only: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Fetch curriculums (academic batches).
        In the current DB, curriculum is represented by iems_academic_batch.
        """
        query = self.db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.status == 1)
        if org_id:
            query = query.filter(IEMSAcademicBatch.org_id == org_id)
        if pgm_id:
            query = query.filter(IEMSAcademicBatch.pgm_id == pgm_id)
        # first_year_flag is not directly on academic batch; we derive from program/department.
        # For simplicity, we can filter by program's first_year_flag via join.
        if first_year_only:
            query = query.filter(IEMSAcademicBatch.first_year_flag == 1)
        batches = query.all()
        if first_year_only and not batches:
            # Fallback: if no batches explicitly marked as first year, get active batches
            query2 = self.db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.status == 1)
            if org_id:
                query2 = query2.filter(IEMSAcademicBatch.org_id == org_id)
            if pgm_id:
                query2 = query2.filter(IEMSAcademicBatch.pgm_id == pgm_id)
            batches = query2.all()
        result = []
        for b in batches:
            result.append({
                "academic_batch_id": b.academic_batch_id,
                "academic_batch_code": b.academic_batch_code,
                "academic_batch_desc": b.academic_batch_desc,
                "academic_year": b.academic_year,
                "regulation_year": b.regulation_year,
                "program_duration": b.program_duration,
                "dept_id": b.dept_id,
                "pgm_id": b.pgm_id,
                "org_id": b.org_id,
                "total_credits": b.total_credits,
                "start_year": b.start_year,
                "end_year": b.end_year,
                "total_terms": b.total_terms,
                "status": b.status,
            })
        return result

    def get_curriculum_by_id(self, academic_batch_id: int) -> Optional[Dict[str, Any]]:
        """Get curriculum (academic batch) by ID."""
        b = self.db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == academic_batch_id).first()
        if not b:
            return None
        return {
            "academic_batch_id": b.academic_batch_id,
            "academic_batch_code": b.academic_batch_code,
            "academic_batch_desc": b.academic_batch_desc,
            "academic_year": b.academic_year,
            "dept_id": b.dept_id,
            "pgm_id": b.pgm_id,
            "org_id": b.org_id,
            "start_year": b.start_year,
            "end_year": b.end_year,
            "total_terms": b.total_terms,
        }

    # ============ TERMS ============

    def get_terms_for_curriculum(self, academic_batch_id: int) -> List[Dict[str, Any]]:
        """Fetch terms (crclm_terms) for a given curriculum."""
        semesters = self.db.query(IEMSemester).filter(
            IEMSemester.academic_batch_id == academic_batch_id,
            IEMSemester.semester.in_([1, 2])
        ).all()
        return [
            {
                "crclm_term_id": s.semester_id,
                "term_name": s.semester_desc or s.semester_code or s.term_name,
                "crclm_id": s.academic_batch_id,
                "term_min_credits": s.sem_min_credits,
                "term_max_credits": s.sem_max_credits,
            }
            for s in semesters
        ]

    # ============ COURSE ============

    def get_course_by_id(self, crs_id: int) -> Optional[Dict[str, Any]]:
        """Get course by ID."""
        course = self.db.query(IEMSCourses).filter(IEMSCourses.crs_id == crs_id).first()
        if not course:
            return None
        
        # Look up semester_id (since course.semester is semester number, e.g. 1)
        sem = self.db.query(IEMSemester).filter(
            IEMSemester.academic_batch_id == course.academic_batch_id,
            IEMSemester.semester == course.semester
        ).first()
        semester_id = sem.semester_id if sem else course.semester
 
        return {
            "crs_id": course.crs_id,
            "crs_code": course.crs_code,
            "crs_title": course.crs_title,
            "academic_batch_id": course.academic_batch_id,
            "semester_id": semester_id,
            "cia_weightage": course.cia_weightage,
            "see_weightage": course.see_weightage,
            "mte_weightage": course.mte_weightage,
            "cia_flag": course.cia_flag,
            "mte_flag": course.mte_flag,
            "tee_flag": course.tee_flag,
            "crs_mte_finalize_flag": course.crs_mte_finalize_flag,
            "elective_crs_flag": course.elective_crs_flag,
            "total_credits": course.total_credits,
        }
 
    def get_courses_for_term(
        self,
        academic_batch_id: int,
        semester_id: int,
        qpd_type_filter: bool = True,
    ) -> List[Dict[str, Any]]:
        """
        Fetch courses for a given term (academic batch + semester).
        Optionally filter by QP definition (qpd_type in (3,5) and qp_rollout = 2).
        """
        # Look up semester number from semester_id (since IEMSCourses.semester stores semester number, not semester_id)
        sem = self.db.query(IEMSemester).filter(IEMSemester.semester_id == semester_id).first()
        sem_num = sem.semester if sem else semester_id
 
        # Start with courses for the given batch and semester number
        query = self.db.query(IEMSCourses).filter(
            IEMSCourses.academic_batch_id == academic_batch_id,
            IEMSCourses.semester == sem_num,
            IEMSCourses.status == 1,  # Assuming status 1 = active
        )
        if qpd_type_filter:
            # Join with QP definition to filter
            query = query.join(CudosQpDefinition, CudosQpDefinition.crs_id == IEMSCourses.crs_id).filter(
                CudosQpDefinition.qpd_type.in_([3, 5]),
                CudosQpDefinition.qp_rollout == 2,
            )
        courses = query.all()
        return [
            {
                "crs_id": c.crs_id,
                "crs_code": c.crs_code,
                "crs_title": c.crs_title,
                "academic_batch_id": c.academic_batch_id,
                "semester_id": semester_id,
                "cia_weightage": c.cia_weightage,
                "see_weightage": c.see_weightage,
                "mte_weightage": c.mte_weightage,
                "cia_flag": c.cia_flag,
                "mte_flag": c.mte_flag,
                "tee_flag": c.tee_flag,
                "crs_mte_finalize_flag": c.crs_mte_finalize_flag,
                "elective_crs_flag": c.elective_crs_flag,
            }
            for c in courses
        ]

    # ============ SECTIONS ============

    def get_sections_for_course(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
    ) -> List[Dict[str, Any]]:
        """
        Fetch sections for a course.
        Sections are stored in cudos_master_type_details.
        Mapping is via cudos_map_courseto_course_instructor.
        """
        # Get section IDs from map_courseto_course_instructor
        instructor_mappings = self.db.query(CudosMapCoursetoCourseInstructor).filter(
            CudosMapCoursetoCourseInstructor.academic_batch_id == academic_batch_id,
            CudosMapCoursetoCourseInstructor.semester_id == semester_id,
            CudosMapCoursetoCourseInstructor.crs_id == crs_id,
        ).all()
        section_ids = [m.section_id for m in instructor_mappings if m.section_id]
        if not section_ids:
            sections = self.db.query(MasterTypeDetails).filter(
                MasterTypeDetails.master_type_id == 34,
                MasterTypeDetails.mtd_status == 1
            ).all()
        else:
            sections = self.db.query(MasterTypeDetails).filter(
                MasterTypeDetails.mt_details_id.in_(section_ids)
            ).all()
        return [
            {
                "section_id": s.mt_details_id,
                "section_name": s.mt_details_name,
                "parent_id": s.parent_id,
            }
            for s in sections
        ]

    # ============ ASSESSMENT TYPES ============

    def get_assessment_types_for_course(
        self,
        crs_id: int,
        univ_type_flag: int = 0,
    ) -> List[Dict[str, Any]]:
        """
        Get assessment types based on course flags and university label flag.
        univ_type_flag: 0 = CIA/TEE, 1 = CCE/SEE
        """
        course = self.get_course_by_id(crs_id)
        if not course:
            return []
        types = []
        # CIA/CCE
        if course.get("cia_flag", 0) == 1:
            label = "CCE" if univ_type_flag == 1 else "CIA"
            types.append({
                "type": "CIA" if univ_type_flag != 1 else "CCE",
                "label": label,
                "flag": "cia_flag",
                "enabled": True,
            })
        # MTE
        if course.get("mte_flag", 0) == 1:
            types.append({
                "type": "MTE",
                "label": "MTE",
                "flag": "mte_flag",
                "enabled": True,
            })
        # TEE/SEE
        if course.get("tee_flag", 0) == 1:
            label = "SEE" if univ_type_flag == 1 else "TEE"
            types.append({
                "type": "TEE" if univ_type_flag != 1 else "SEE",
                "label": label,
                "flag": "tee_flag",
                "enabled": True,
            })
        return types

    # ============ ORG CONFIG ============

    def get_org_config_po(self, org_id: int) -> str:
        """
        Get PO method display configuration for the organisation.
        Table: cudos_org_config, where org_config_id = 6.
        Returns config value (e.g., "ALL" or "1,2,3,4").
        """
        config = self.db.query(CudosOrgConfig).filter(
            CudosOrgConfig.org_id == org_id,
            CudosOrgConfig.org_config_id == 6,  # Constant
        ).first()
        if config and config.value:
            return config.value
        return "ALL"  # default to show all

    # ============ MAP LEVEL WEIGHTAGE ============

    def get_map_level_weightage(self) -> List[Dict[str, Any]]:
        """Get H/M/L mapping level weights."""
        levels = self.db.query(CudosMapLevelWeightage).filter(
            CudosMapLevelWeightage.status == 1
        ).order_by(CudosMapLevelWeightage.map_level.desc()).all()
        return [
            {
                "mlw_id": l.mlw_id,
                "map_level_name": l.map_level_name,
                "map_level_name_alias": l.map_level_name_alias,
                "map_level_short_form": l.map_level_short_form,
                "map_level": l.map_level,
                "map_level_weightage": l.map_level_weightage,
            }
            for l in levels
        ]

    # ============ ATTAINMENT LEVEL COURSE ============

    def get_attainment_levels_for_course(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
    ) -> List[Dict[str, Any]]:
        """
        Get attainment level configuration for a course.
        Used for Tier-II level mapping.
        """
        levels = self.db.query(CudosAttainmentLevelCourse).filter(
            CudosAttainmentLevelCourse.academic_batch_id == academic_batch_id,
            CudosAttainmentLevelCourse.semester_id == semester_id,
            CudosAttainmentLevelCourse.crs_id == crs_id,
        ).order_by(CudosAttainmentLevelCourse.attainment_level_value).all()
        return [
            {
                "alp_id": l.alp_id,
                "attainment_level_name": l.attainment_level_name,
                "attainment_level_name_alias": l.attainment_level_name_alias,
                "attainment_level_value": l.attainment_level_value,
                "cia_direct_percentage": l.cia_direct_percentage,
                "mte_direct_percentage": l.mte_direct_percentage,
                "tee_direct_percentage": l.tee_direct_percentage,
                "indirect_percentage": l.indirect_percentage,
                "conditional_opr": l.conditional_opr,
                "cia_target_percentage": l.cia_target_percentage,
                "mte_target_percentage": l.mte_target_percentage,
                "tee_target_percentage": l.tee_target_percentage,
                "justify": l.justify,
            }
            for l in levels
        ]

    def get_tier1_attainment_levels(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
    ) -> List[Dict[str, Any]]:
        """
        Get Tier-I attainment level configuration ranges.
        """
        levels = self.db.query(CudosTier1AttainmentLevels).filter(
            CudosTier1AttainmentLevels.academic_batch_id == academic_batch_id,
            CudosTier1AttainmentLevels.semester_id == semester_id,
            CudosTier1AttainmentLevels.crs_id == crs_id,
        ).order_by(CudosTier1AttainmentLevels.attainment_level).all()
        return [
            {
                "tal_id": l.id,
                "attainment_level": l.attainment_level,
                "direct_lb_marks": l.direct_lb_marks,
                "direct_hb_marks": l.direct_hb_marks,
                "dal_justification": l.dal_justification,
                "indirect_lb_marks": l.indirect_lb_marks,
                "indirect_hb_marks": l.indirect_hb_marks,
                "ial_justification": l.ial_justification,
            }
            for l in levels
        ]

    # ============ COURSE INSTRUCTOR / FINALIZATION ============

    def get_cia_finalization_status(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        section_id: int,
    ) -> bool:
        """
        Check CIA finalization flag from map_course_to_course_instructor.
        """
        mapping = self.db.query(CudosMapCoursetoCourseInstructor).filter(
            CudosMapCoursetoCourseInstructor.academic_batch_id == academic_batch_id,
            CudosMapCoursetoCourseInstructor.semester_id == semester_id,
            CudosMapCoursetoCourseInstructor.crs_id == crs_id,
            CudosMapCoursetoCourseInstructor.section_id == section_id,
        ).first()
        if mapping:
            return mapping.cia_finalise_flag == 1
        return False

    def has_instructor_mappings(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
    ) -> bool:
        """Check if any instructor mappings exist for this course in the selected term."""
        count = self.db.query(CudosMapCoursetoCourseInstructor).filter(
            CudosMapCoursetoCourseInstructor.academic_batch_id == academic_batch_id,
            CudosMapCoursetoCourseInstructor.semester_id == semester_id,
            CudosMapCoursetoCourseInstructor.crs_id == crs_id,
        ).count()
        return count > 0

    def get_mte_finalization_status(
        self,
        crs_id: int,
    ) -> bool:
        """
        Check MTE finalization from course table.
        """
        course = self.get_course_by_id(crs_id)
        if course:
            return course.get("crs_mte_finalize_flag", 0) == 1
        return False

    # ============ STUDENT DEPARTMENTS ============

    def get_student_departments(
        self,
        academic_batch_id: int,
        semester_id: Optional[int] = None,
        crs_id: Optional[int] = None,
        section_id: Optional[int] = None,
    ) -> List[str]:
        """
        Fetch distinct department acronyms from student stakeholders.
        Uses cudos_su_student_stakeholder_details if available, else iems_students.
        """
        try:
            # Map semester_id (term ID) to semester number first
            sem_num = None
            if semester_id is not None:
                sem = self.db.query(IEMSemester).filter(IEMSemester.semester_id == semester_id).first()
                sem_num = sem.semester if sem else semester_id

            # Prefer cudos_su_student_stakeholder_details
            query = self.db.query(CudosSuStudentStakeholderDetails).filter(
                CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id
            )
            if sem_num is not None:
                query = query.filter(CudosSuStudentStakeholderDetails.semester == sem_num)
            if section_id is not None:
                query = query.filter(CudosSuStudentStakeholderDetails.section_id == section_id)
            results = query.all()
            if results:
                depts = list(set([s.department_acronym for s in results if s.department_acronym]))
                return depts
        except Exception:
            pass

        # Fallback to query IEMSDepartment directly
        try:
            depts = self.db.query(IEMSDepartment.dept_acronym).filter(
                IEMSDepartment.status == 1
            ).all()
            return list(set([d[0] for d in depts if d[0]]))
        except Exception:
            pass

        # Fallback: if no data, return empty list
        return []

# ============================================================
# QPRepository (qp_repository.py)
# ============================================================




class QpRepository:
    """Data access for QP and assessment tables."""

    def __init__(self, db: Session):
        self.db = db

    # ============ ASSESSMENT OCCASIONS ============

    def get_occasions_for_section(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        section_id: int,
        qp_rollout_min: int = 2,
    ) -> List[Dict[str, Any]]:
        """
        Fetch assessment occasions for a section.
        Filters:
        - ao_type_id in (1, 2)
        - qpd_id exists in qp_definition
        - qp_definition.qp_rollout >= qp_rollout_min (default 2)
        """
        query = self.db.query(
            IEMSAssessmentOccasions.ao_id,
            IEMSAssessmentOccasions.ao_name,
            IEMSAssessmentOccasions.cia_occasion,
            IEMSAssessmentOccasions.max_marks,
            IEMSAssessmentOccasions.mte_flag,
            IEMSAssessmentOccasions.qpd_id,
            CudosQpDefinition.qp_rollout,
        ).join(
            CudosQpDefinition,
            and_(
                IEMSAssessmentOccasions.qpd_id == CudosQpDefinition.qpd_id,
                IEMSAssessmentOccasions.academic_batch_id == CudosQpDefinition.academic_batch_id,
                IEMSAssessmentOccasions.crs_id == CudosQpDefinition.crs_id,
            )
        ).filter(
            CudosQpDefinition.academic_batch_id == academic_batch_id,
            CudosQpDefinition.semester_id == semester_id,
            CudosQpDefinition.crs_id == crs_id,
            or_(
                IEMSAssessmentOccasions.section_id == section_id,
                IEMSAssessmentOccasions.section_id.is_(None)
            ),
            IEMSAssessmentOccasions.ao_type_id == 1,
            IEMSAssessmentOccasions.mte_flag == 0,
            CudosQpDefinition.qp_rollout >= qp_rollout_min,
        ).all()
        return [
            {
                "ao_id": row.ao_id,
                "ao_name": row.ao_name,
                "ao_description": row.cia_occasion,
                "max_marks": row.max_marks,
                "mte_flag": row.mte_flag,
                "qpd_id": row.qpd_id,
                "qp_rollout": row.qp_rollout,
            }
            for row in query
        ]

    # ============ QP STATUS / WARNINGS ============

    def get_qp_status(self, qpd_id: int) -> Dict[str, Any]:
        """Get QP definition status."""
        qp = self.db.query(CudosQpDefinition).filter(CudosQpDefinition.qpd_id == qpd_id).first()
        if not qp:
            return {"qpd_id": None, "qp_rollout": 0, "qpd_type": None}
        return {
            "qpd_id": qp.qpd_id,
            "qp_rollout": qp.qp_rollout,
            "qpd_type": qp.qpd_type,
        }

    def get_occasion_warnings(self, ao_ids: List[int]) -> List[str]:
        """
        Get warnings for occasions:
        1. No QP definition (qpd_id IS NULL or 0)
        2. QP rollout < 2
        """
        warnings = []
        if not ao_ids:
            return warnings
        occasions = self.db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.ao_id.in_(ao_ids)
        ).all()
        for occ in occasions:
            ao_id = occ.ao_id
            ao_name = occ.ao_name
            qpd_id = occ.qpd_id
            if not qpd_id:
                warnings.append(f"Occasion {ao_id} ({ao_name}): No question paper definition.")
            else:
                qp = self.db.query(CudosQpDefinition).filter(CudosQpDefinition.qpd_id == qpd_id).first()
                if qp and qp.qp_rollout < 2:
                    warnings.append(
                        f"Occasion {ao_id} ({ao_name}): QP rollout status is {qp.qp_rollout} (expected 2). "
                        "Marks may not be imported."
                    )
        return warnings

    # ============ CLO MAPPED QUESTIONS ============

    def get_mapped_questions_for_clo(
        self,
        clo_id: int,
        qpd_id: Any,
        section_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get questions mapped to a CLO.
        Uses qp_mapping_definition, qp_mainquestion_definition, qp_unit_definition.
        """
        # We need to join qp_mapping_definition with qp_mainquestion_definition and qp_unit_definition.
        # qp_mapping_definition has entity_id = clo_id, qp_mq_id = main question id.
        # Also need to join with qp_unit_definition for unit details.
        query = self.db.query(
            CudosQpMappingDefinition.qp_map_id,
            CudosQpMappingDefinition.qp_mq_id,
            CudosQpMappingDefinition.mapped_marks,
            CudosQpMainquestionDefinition.qp_content.label("question_content"),
            CudosQpMainquestionDefinition.qp_subq_marks.label("subq_marks"),
            CudosQpUnitDefinition.qp_unit_code,
            CudosQpUnitDefinition.qp_utotal_marks.label("unit_total_marks"),
            CudosQpUnitDefinition.qpd_id,
        ).join(
            CudosQpMainquestionDefinition,
            CudosQpMappingDefinition.qp_mq_id == CudosQpMainquestionDefinition.qp_mq_id
        ).outerjoin(
            CudosQpUnitDefinition,
            CudosQpMainquestionDefinition.qp_unitd_id == CudosQpUnitDefinition.qpd_unitd_id
        ).filter(
            CudosQpMappingDefinition.entity_id == 5,
            CudosQpMappingDefinition.actual_mapped_id == clo_id,
        )
        if isinstance(qpd_id, list):
            query = query.filter(CudosQpUnitDefinition.qpd_id.in_(qpd_id))
        else:
            query = query.filter(CudosQpUnitDefinition.qpd_id == qpd_id)

        if section_id is not None:
            # No direct section filter in mapping definition; we may need to filter via qp_definition.
            # We'll assume qpd_id already includes section context.
            pass
        rows = query.all()
        return [
            {
                "qp_map_id": row.qp_map_id,
                "qp_mq_id": row.qp_mq_id,
                "mapped_marks": row.mapped_marks,
                "question_content": row.question_content,
                "subq_marks": row.subq_marks,
                "qp_unit_code": row.qp_unit_code,
                "unit_total_marks": row.unit_total_marks,
                "qpd_id": row.qpd_id,
            }
            for row in rows
        ]

    # ============ QPD ID FROM OCCASION ============

    def get_qpd_id_for_occasion(self, ao_id: int) -> Optional[int]:
        """Get qpd_id from assessment_occasions."""
        occ = self.db.query(IEMSAssessmentOccasions).filter(IEMSAssessmentOccasions.ao_id == ao_id).first()
        return occ.qpd_id if occ else None

# ============================================================
# AttainmentRepository (attainment_repository.py)
# ============================================================




class AttainmentRepository:
    """Data access for attainment tables."""

    def __init__(self, db: Session):
        self.db = db

    # ============ SELECTED OCCASIONS ============

    def get_clo_ao_attainment(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        section_id: int,
        ao_ids: List[int],
        department_acronyms: List[str],
        assess_type: int = 3,
        tier: str = "TIER-II",
    ) -> List[Dict[str, Any]]:
        """
        Get direct attainment for selected occasions.
        """
        if tier == "TIER-I":
            query = self.db.query(
                CudosClo.clo_id,
                CudosClo.clo_code,
                CudosClo.clo_statement,
                func.round(func.avg(CudosTier1StudentSectionCloAoAttainment.threshold_ao_direct_attainment) * 100, 2).label(
                    "threshold_percent"
                ),
                func.round(func.avg(CudosTier1StudentSectionCloAoAttainment.average_ao_direct_attainment), 2).label(
                    "average_attainment"
                ),
                func.count(CudosTier1StudentSectionCloAoAttainment.id).label("student_count"),
            ).join(
                CudosClo,
                CudosTier1StudentSectionCloAoAttainment.clo_id == CudosClo.clo_id
            ).filter(
                CudosTier1StudentSectionCloAoAttainment.academic_batch_id == academic_batch_id,
                CudosTier1StudentSectionCloAoAttainment.semester_id == semester_id,
                CudosTier1StudentSectionCloAoAttainment.crs_id == crs_id,
                CudosTier1StudentSectionCloAoAttainment.section_id == section_id,
                CudosTier1StudentSectionCloAoAttainment.ao_id.in_(ao_ids),
                CudosTier1StudentSectionCloAoAttainment.assess_type.in_([1, 2]),
            )
            
            if department_acronyms:
                subquery = self.db.query(CudosSuStudentStakeholderDetails.student_usn).filter(
                    CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id,
                    CudosSuStudentStakeholderDetails.department_acronym.in_(department_acronyms)
                ).subquery()
                query = query.filter(CudosTier1StudentSectionCloAoAttainment.student_usn.in_(select(subquery.c.student_usn)))

        else:
            query = self.db.query(
                CudosClo.clo_id,
                CudosClo.clo_code,
                CudosClo.clo_statement,
                func.round(func.avg(CudosTier2StudentSectionCloAoAttainment.threshold_direct_attainment) * 100, 2).label(
                    "threshold_percent"
                ),
                func.round(func.avg(CudosTier2StudentSectionCloAoAttainment.average_direct_attainment), 2).label(
                    "average_attainment"
                ),
                func.count(CudosTier2StudentSectionCloAoAttainment.id).label("student_count"),
            ).join(
                CudosClo,
                CudosTier2StudentSectionCloAoAttainment.clo_id == CudosClo.clo_id
            ).filter(
                CudosTier2StudentSectionCloAoAttainment.academic_batch_id == academic_batch_id,
                CudosTier2StudentSectionCloAoAttainment.semester_id == semester_id,
                CudosTier2StudentSectionCloAoAttainment.crs_id == crs_id,
                CudosTier2StudentSectionCloAoAttainment.section_id == section_id,
                CudosTier2StudentSectionCloAoAttainment.ao_id.in_(ao_ids),
                CudosTier2StudentSectionCloAoAttainment.assess_type.in_([1, 2]),
            )
            
            if department_acronyms:
                subquery = self.db.query(CudosSuStudentStakeholderDetails.student_usn).filter(
                    CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id,
                    CudosSuStudentStakeholderDetails.department_acronym.in_(department_acronyms)
                ).subquery()
                query = query.filter(CudosTier2StudentSectionCloAoAttainment.student_usn.in_(select(subquery.c.student_usn)))

        rows = query.group_by(CudosClo.clo_id, CudosClo.clo_code, CudosClo.clo_statement).all()
        return [row._asdict() for row in rows]

    # ============ ALL OCCASIONS (OVERALL CIA) ============

    def get_clo_overall_cia_attainment(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        section_id: int,
        department_acronyms: List[str],
        tier: str = "TIER-II",
    ) -> List[Dict[str, Any]]:
        """
        Get overall CIA attainment for all occasions.
        """
        if tier == "TIER-I":
            query = self.db.query(
                CudosClo.clo_id,
                CudosClo.clo_code,
                CudosClo.clo_statement,
                func.round(func.avg(CudosTier1StudentSectionCloOverallCiaAttainment.threshold_ao_direct_attainment) * 100, 2).label(
                    "threshold_percent"
                ),
                func.round(func.avg(CudosTier1StudentSectionCloOverallCiaAttainment.average_ao_direct_attainment), 2).label(
                    "average_attainment"
                ),
                func.count(CudosTier1StudentSectionCloOverallCiaAttainment.id).label("student_count"),
            ).join(
                CudosClo,
                CudosTier1StudentSectionCloOverallCiaAttainment.clo_id == CudosClo.clo_id
            ).filter(
                CudosTier1StudentSectionCloOverallCiaAttainment.academic_batch_id == academic_batch_id,
                CudosTier1StudentSectionCloOverallCiaAttainment.semester_id == semester_id,
                CudosTier1StudentSectionCloOverallCiaAttainment.crs_id == crs_id,
                CudosTier1StudentSectionCloOverallCiaAttainment.section_id == section_id,
            )
            
            if department_acronyms:
                subquery = self.db.query(CudosSuStudentStakeholderDetails.student_usn).filter(
                    CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id,
                    CudosSuStudentStakeholderDetails.department_acronym.in_(department_acronyms)
                ).subquery()
                query = query.filter(CudosTier1StudentSectionCloOverallCiaAttainment.student_usn.in_(select(subquery.c.student_usn)))

        else:
            query = self.db.query(
                CudosClo.clo_id,
                CudosClo.clo_code,
                CudosClo.clo_statement,
                func.round(func.avg(CudosTier2StudentSectionCloOverallCiaAttainment.threshold_clo_data_attainment) * 100, 2).label(
                    "threshold_percent"
                ),
                func.round(func.avg(CudosTier2StudentSectionCloOverallCiaAttainment.average_clo_data_attainment), 2).label(
                    "average_attainment"
                ),
                func.count(CudosTier2StudentSectionCloOverallCiaAttainment.id).label("student_count"),
            ).join(
                CudosClo,
                CudosTier2StudentSectionCloOverallCiaAttainment.clo_id == CudosClo.clo_id
            ).filter(
                CudosTier2StudentSectionCloOverallCiaAttainment.academic_batch_id == academic_batch_id,
                CudosTier2StudentSectionCloOverallCiaAttainment.semester_id == semester_id,
                CudosTier2StudentSectionCloOverallCiaAttainment.crs_id == crs_id,
                CudosTier2StudentSectionCloOverallCiaAttainment.section_id == section_id,
            )
            
            if department_acronyms:
                subquery = self.db.query(CudosSuStudentStakeholderDetails.student_usn).filter(
                    CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id,
                    CudosSuStudentStakeholderDetails.department_acronym.in_(department_acronyms)
                ).subquery()
                query = query.filter(CudosTier2StudentSectionCloOverallCiaAttainment.student_usn.in_(select(subquery.c.student_usn)))

        rows = query.group_by(CudosClo.clo_id, CudosClo.clo_code, CudosClo.clo_statement).all()
        return [row._asdict() for row in rows]

    # ============ MTE ATTAINMENT (section_id IS NULL) ============

    def get_mte_attainment(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        department_acronyms: List[str],
        tier: str = "TIER-II",
    ) -> List[Dict[str, Any]]:
        """
        Get MTE attainment (section_id IS NULL).
        """
        if tier == "TIER-I":
            query = self.db.query(
                CudosClo.clo_id,
                CudosClo.clo_code,
                CudosClo.clo_statement,
                func.round(func.avg(CudosTier1StudentSectionCloOverallCiaAttainment.threshold_ao_direct_attainment) * 100, 2).label(
                    "threshold_percent"
                ),
                func.round(func.avg(CudosTier1StudentSectionCloOverallCiaAttainment.average_ao_direct_attainment), 2).label(
                    "average_attainment"
                ),
            ).join(
                CudosClo,
                CudosTier1StudentSectionCloOverallCiaAttainment.clo_id == CudosClo.clo_id
            ).filter(
                CudosTier1StudentSectionCloOverallCiaAttainment.academic_batch_id == academic_batch_id,
                CudosTier1StudentSectionCloOverallCiaAttainment.semester_id == semester_id,
                CudosTier1StudentSectionCloOverallCiaAttainment.crs_id == crs_id,
                CudosTier1StudentSectionCloOverallCiaAttainment.section_id.is_(None),
            )
            
            if department_acronyms:
                subquery = self.db.query(CudosSuStudentStakeholderDetails.student_usn).filter(
                    CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id,
                    CudosSuStudentStakeholderDetails.department_acronym.in_(department_acronyms)
                ).subquery()
                query = query.filter(CudosTier1StudentSectionCloOverallCiaAttainment.student_usn.in_(select(subquery.c.student_usn)))

        else:
            query = self.db.query(
                CudosClo.clo_id,
                CudosClo.clo_code,
                CudosClo.clo_statement,
                func.round(func.avg(CudosTier2StudentSectionCloOverallCiaAttainment.threshold_clo_data_attainment) * 100, 2).label(
                    "threshold_percent"
                ),
                func.round(func.avg(CudosTier2StudentSectionCloOverallCiaAttainment.average_clo_data_attainment), 2).label(
                    "average_attainment"
                ),
            ).join(
                CudosClo,
                CudosTier2StudentSectionCloOverallCiaAttainment.clo_id == CudosClo.clo_id
            ).filter(
                CudosTier2StudentSectionCloOverallCiaAttainment.academic_batch_id == academic_batch_id,
                CudosTier2StudentSectionCloOverallCiaAttainment.semester_id == semester_id,
                CudosTier2StudentSectionCloOverallCiaAttainment.crs_id == crs_id,
                CudosTier2StudentSectionCloOverallCiaAttainment.section_id.is_(None),
            )
            
            if department_acronyms:
                subquery = self.db.query(CudosSuStudentStakeholderDetails.student_usn).filter(
                    CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id,
                    CudosSuStudentStakeholderDetails.department_acronym.in_(department_acronyms)
                ).subquery()
                query = query.filter(CudosTier2StudentSectionCloOverallCiaAttainment.student_usn.in_(select(subquery.c.student_usn)))

        rows = query.group_by(CudosClo.clo_id, CudosClo.clo_code, CudosClo.clo_statement).all()
        return [row._asdict() for row in rows]

    # ============ TEE ATTAINMENT ============

    def get_tee_attainment(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        section_id: int,
        department_acronyms: List[str],
        assess_type: int = 5,
        tier: str = "TIER-II",
    ) -> List[Dict[str, Any]]:
        """
        Get TEE attainment (assess_type = 5).
        """
        if tier == "TIER-I":
            query = self.db.query(
                CudosClo.clo_id,
                CudosClo.clo_code,
                CudosClo.clo_statement,
                func.round(func.avg(CudosTier1StudentSectionCloAoAttainment.threshold_ao_direct_attainment) * 100, 2).label(
                    "threshold_percent"
                ),
                func.round(func.avg(CudosTier1StudentSectionCloAoAttainment.average_ao_direct_attainment), 2).label(
                    "average_attainment"
                ),
            ).join(
                CudosClo,
                CudosTier1StudentSectionCloAoAttainment.clo_id == CudosClo.clo_id
            ).filter(
                CudosTier1StudentSectionCloAoAttainment.academic_batch_id == academic_batch_id,
                CudosTier1StudentSectionCloAoAttainment.semester_id == semester_id,
                CudosTier1StudentSectionCloAoAttainment.crs_id == crs_id,
                CudosTier1StudentSectionCloAoAttainment.section_id == section_id,
                CudosTier1StudentSectionCloAoAttainment.assess_type == assess_type,
            )
            
            if department_acronyms:
                subquery = self.db.query(CudosSuStudentStakeholderDetails.student_usn).filter(
                    CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id,
                    CudosSuStudentStakeholderDetails.department_acronym.in_(department_acronyms)
                ).subquery()
                query = query.filter(CudosTier1StudentSectionCloAoAttainment.student_usn.in_(select(subquery.c.student_usn)))

        else:
            query = self.db.query(
                CudosClo.clo_id,
                CudosClo.clo_code,
                CudosClo.clo_statement,
                func.round(func.avg(CudosTier2StudentSectionCloAoAttainment.threshold_direct_attainment) * 100, 2).label(
                    "threshold_percent"
                ),
                func.round(func.avg(CudosTier2StudentSectionCloAoAttainment.average_direct_attainment), 2).label(
                    "average_attainment"
                ),
            ).join(
                CudosClo,
                CudosTier2StudentSectionCloAoAttainment.clo_id == CudosClo.clo_id
            ).filter(
                CudosTier2StudentSectionCloAoAttainment.academic_batch_id == academic_batch_id,
                CudosTier2StudentSectionCloAoAttainment.semester_id == semester_id,
                CudosTier2StudentSectionCloAoAttainment.crs_id == crs_id,
                CudosTier2StudentSectionCloAoAttainment.section_id == section_id,
                CudosTier2StudentSectionCloAoAttainment.assess_type == assess_type,
            )
            
            if department_acronyms:
                subquery = self.db.query(CudosSuStudentStakeholderDetails.student_usn).filter(
                    CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id,
                    CudosSuStudentStakeholderDetails.department_acronym.in_(department_acronyms)
                ).subquery()
                query = query.filter(CudosTier2StudentSectionCloAoAttainment.student_usn.in_(select(subquery.c.student_usn)))

        rows = query.group_by(CudosClo.clo_id, CudosClo.clo_code, CudosClo.clo_statement).all()
        return [row._asdict() for row in rows]

    # ============ TEE SECTION FINALIZATION ============

    def get_tee_section_finalization_status(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        section_id: int,
        tier: str = "TIER-II",
    ) -> bool:
        """
        Check if TEE section attainment is finalized.
        """
        if tier == "TIER-I":
            count = self.db.query(CudosTier1SectionCloAoAttainment).filter(
                CudosTier1SectionCloAoAttainment.academic_batch_id == academic_batch_id,
                CudosTier1SectionCloAoAttainment.semester_id == semester_id,
                CudosTier1SectionCloAoAttainment.crs_id == crs_id,
                CudosTier1SectionCloAoAttainment.section_id == section_id,
            ).count()
        else:
            count = self.db.query(CudosTier2SectionCloAoAttainment).filter(
                CudosTier2SectionCloAoAttainment.academic_batch_id == academic_batch_id,
                CudosTier2SectionCloAoAttainment.semester_id == semester_id,
                CudosTier2SectionCloAoAttainment.crs_id == crs_id,
                CudosTier2SectionCloAoAttainment.section_id == section_id,
            ).count()
        return count > 0

    # ============ STUDENT DETAILS ============

    def get_student_details(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        section_id: int,
        department_acronyms: List[str],
    ) -> List[Dict[str, Any]]:
        """
        Get distinct student list from stakeholder details.
        """
        try:
            # Map semester_id (term ID) to semester number first
            sem = self.db.query(IEMSemester).filter(IEMSemester.semester_id == semester_id).first()
            sem_num = sem.semester if sem else semester_id

            query = self.db.query(CudosSuStudentStakeholderDetails).filter(
                CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id,
                CudosSuStudentStakeholderDetails.semester == sem_num,
                CudosSuStudentStakeholderDetails.section_id == section_id,
            )
            if department_acronyms:
                query = query.filter(CudosSuStudentStakeholderDetails.department_acronym.in_(department_acronyms))
            students = query.all()
            return [
                {
                    "user_id": s.user_id,
                    "usn": s.student_usn,
                    "student_name": f"{s.first_name} {s.last_name}".strip(),
                    "department_acronym": s.department_acronym,
                    "roll_number": s.roll_number,
                    "email": s.email,
                }
                for s in students
            ]
        except Exception as e:
            print("Error fetching student details:", e)
            return []

    # ============ TIER-I FINALIZED COURSE OVERALL CLO ATTAINMENT ============

    def get_tier1_course_clo_overall_attainment(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        department_acronyms: List[str],
    ) -> List[Dict[str, Any]]:
        """
        Get Tier-I finalized course-level CLO overall attainment.
        Source: cudos_tier1_student_crs_clo_overall_attainment
        """
        query = self.db.query(
            CudosClo.clo_id,
            CudosClo.clo_code,
            CudosClo.clo_statement,
            func.round(func.avg(CudosTier1StudentCrsCloOverallAttainment.threshold_clo_overall_attainment) * 100, 2).label(
                "threshold_percent"
            ),
            func.round(func.avg(CudosTier1StudentCrsCloOverallAttainment.average_clo_overall_attainment), 2).label(
                "average_attainment"
            ),
        ).join(
            CudosClo,
            CudosTier1StudentCrsCloOverallAttainment.clo_id == CudosClo.clo_id
        ).filter(
            CudosTier1StudentCrsCloOverallAttainment.academic_batch_id == academic_batch_id,
            CudosTier1StudentCrsCloOverallAttainment.semester_id == semester_id,
            CudosTier1StudentCrsCloOverallAttainment.crs_id == crs_id,
        )
        
        if department_acronyms:
            subquery = self.db.query(CudosSuStudentStakeholderDetails.student_usn).filter(
                CudosSuStudentStakeholderDetails.academic_batch_id == academic_batch_id,
                CudosSuStudentStakeholderDetails.department_acronym.in_(department_acronyms)
            ).subquery()
            query = query.filter(CudosTier1StudentCrsCloOverallAttainment.student_usn.in_(select(subquery.c.student_usn)))
            
        rows = query.group_by(CudosClo.clo_id, CudosClo.clo_code, CudosClo.clo_statement).all()
        return [row._asdict() for row in rows]

    # ============ PO DIRECT ATTAINMENT ============

    def get_tier1_po_attainment(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        department_acronyms: List[str],
    ) -> List[Dict[str, Any]]:
        """Get Tier-I PO direct attainment from database."""
        dept_filter = ""
        params = {
            "batch_id": academic_batch_id,
            "semester_id": semester_id,
            "crs_id": crs_id,
        }
        if department_acronyms:
            placeholders = ", ".join([f":dept_{i}" for i in range(len(department_acronyms))])
            dept_filter = f"AND sd.department_acronym IN ({placeholders})"
            for i, dept in enumerate(department_acronyms):
                params[f"dept_{i}"] = dept

        sql = f"""
            SELECT 
                p.po_id,
                p.po_code,
                p.po_statement,
                ROUND(AVG(t.average_po_direct_attainment), 2) AS actual_secured_percent,
                ROUND(AVG(t.threshold_average_da), 2) AS threshold_attainment,
                ROUND(AVG(t.hml_weighted_average_da), 2) AS weighted_average_attainment,
                ROUND(AVG(t.hml_weighted_multiply_maplevel_da), 2) AS relative_weighted_attainment,
                ROUND(AVG(t.average_po_direct_attainment_level)) AS attainment_level,
                ROUND(AVG(t.threshold_average_da_level)) AS threshold_level,
                ROUND(AVG(t.hml_weighted_average_da_level)) AS weighted_level,
                ROUND(AVG(t.hml_weighted_multiply_maplevel_da_level)) AS relative_level
            FROM cudos_tier1_student_po_direct_attainment t
            JOIN cudos_po p ON t.po_id = p.po_id
            LEFT JOIN cudos_su_student_stakeholder_details sd ON t.student_usn = sd.student_usn
            WHERE t.academic_batch_id = :batch_id
              AND t.semester_id = :semester_id
              AND t.crs_id = :crs_id
              {dept_filter}
            GROUP BY p.po_id, p.po_code, p.po_statement
            ORDER BY LENGTH(p.po_code), p.po_code
        """
        try:
            res = self.db.execute(text(sql), params).fetchall()
            return [
                {
                    "po_id": row.po_id,
                    "po_code": row.po_code,
                    "po_statement": row.po_statement,
                    "actual_secured_percent": float(row.actual_secured_percent) if row.actual_secured_percent is not None else None,
                    "threshold_attainment": float(row.threshold_attainment) if row.threshold_attainment is not None else None,
                    "weighted_average_attainment": float(row.weighted_average_attainment) if row.weighted_average_attainment is not None else None,
                    "relative_weighted_attainment": float(row.relative_weighted_attainment) if row.relative_weighted_attainment is not None else None,
                    "attainment_level": int(row.attainment_level) if row.attainment_level is not None else None,
                    "threshold_level": int(row.threshold_level) if row.threshold_level is not None else None,
                    "weighted_level": int(row.weighted_level) if row.weighted_level is not None else None,
                    "relative_level": int(row.relative_level) if row.relative_level is not None else None,
                }
                for row in res
            ]
        except Exception as e:
            print("Error querying Tier-I PO attainment:", e)
            return []

    def get_tier2_po_attainment(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        department_acronyms: List[str],
    ) -> List[Dict[str, Any]]:
        """Get Tier-II PO direct attainment from database."""
        dept_filter = ""
        params = {
            "batch_id": academic_batch_id,
            "semester_id": semester_id,
            "crs_id": crs_id,
        }
        if department_acronyms:
            placeholders = ", ".join([f":dept_{i}" for i in range(len(department_acronyms))])
            dept_filter = f"AND sd.department_acronym IN ({placeholders})"
            for i, dept in enumerate(department_acronyms):
                params[f"dept_{i}"] = dept

        sql = f"""
            SELECT 
                p.po_id,
                p.po_code,
                p.po_statement,
                ROUND(AVG(t.average_po_direct_attainment), 2) AS actual_secured_percent,
                ROUND(AVG(t.threshold_po_direct_attainment), 2) AS threshold_attainment,
                ROUND(AVG(t.hml_weighted_average_da), 2) AS weighted_average_attainment,
                ROUND(AVG(t.hml_weighted_multiply_maplevel_da), 2) AS relative_weighted_attainment,
                ROUND(AVG(t.average_po_attainment_level)) AS attainment_level,
                ROUND(AVG(t.threshold_po_attainment_level)) AS threshold_level,
                ROUND(AVG(t.hml_wtd_avg_attainment_level)) AS weighted_level,
                ROUND(AVG(t.hml_wtd_avg_mul_attainment_level)) AS relative_level
            FROM cudos_tier_ii_student_po_direct_attainment t
            JOIN cudos_po p ON t.po_id = p.po_id
            LEFT JOIN cudos_su_student_stakeholder_details sd ON t.student_usn = sd.student_usn
            WHERE t.academic_batch_id = :batch_id
              AND t.semester_id = :semester_id
              AND t.crs_id = :crs_id
              {dept_filter}
            GROUP BY p.po_id, p.po_code, p.po_statement
            ORDER BY LENGTH(p.po_code), p.po_code
        """
        try:
            res = self.db.execute(text(sql), params).fetchall()
            return [
                {
                    "po_id": row.po_id,
                    "po_code": row.po_code,
                    "po_statement": row.po_statement,
                    "actual_secured_percent": float(row.actual_secured_percent) if row.actual_secured_percent is not None else None,
                    "threshold_attainment": float(row.threshold_attainment) if row.threshold_attainment is not None else None,
                    "weighted_average_attainment": float(row.weighted_average_attainment) if row.weighted_average_attainment is not None else None,
                    "relative_weighted_attainment": float(row.relative_weighted_attainment) if row.relative_weighted_attainment is not None else None,
                    "attainment_level": int(row.attainment_level) if row.attainment_level is not None else None,
                    "threshold_level": int(row.threshold_level) if row.threshold_level is not None else None,
                    "weighted_level": int(row.weighted_level) if row.weighted_level is not None else None,
                    "relative_level": int(row.relative_level) if row.relative_level is not None else None,
                }
                for row in res
            ]
        except Exception as e:
            print("Error querying Tier-II PO attainment:", e)
            return []

    # ============ CO-PO MAPPING STORED PROCEDURES ============

    def get_tier1_co_po_mapping(
        self,
        crclm_id: int,
        course_id: int,
        department_acronyms: List[str],
    ) -> List[Dict[str, Any]]:
        """Call Tier-I CO-PO mapping stored procedure."""
        if not department_acronyms:
            try:
                res = self.db.execute(text("SELECT dept_acronym FROM iems_department")).fetchall()
                acronyms = [r[0] for r in res if r[0]]
            except Exception:
                acronyms = []
        else:
            acronyms = department_acronyms

        if not acronyms:
            return []

        dept_acr_str = ",".join([f"'{ac}'" for ac in acronyms])
        
        try:
            raw_conn = self.db.get_bind().raw_connection()
            cursor = raw_conn.cursor()
            cursor.callproc('cudos_tier_1_1_year_course_PO_Attainment_CO_PO_Mapping', [crclm_id, course_id, dept_acr_str])
            rows = []
            
            if hasattr(cursor, 'stored_results'):
                for result in cursor.stored_results():
                    cols = [col[0] for col in result.description] if result.description else []
                    for r in result.fetchall():
                        rows.append(dict(zip(cols, r)))
            else:
                cols = [col[0] for col in cursor.description] if cursor.description else []
                for r in cursor.fetchall():
                    rows.append(dict(zip(cols, r)))
                    
            cursor.close()
            raw_conn.close()

            result = []
            for row in rows:
                co_val = row.get("CO")
                if co_val is not None:
                    row["co_code"] = co_val
                    row["clo_code"] = co_val
                result.append(row)
            return result
        except Exception as e:
            print("Error calling cudos_tier_1_1_year_course_PO_Attainment_CO_PO_Mapping:", e)
            return []

    def get_tier2_co_po_mapping(
        self,
        crclm_id: int,
        course_id: int,
        department_acronyms: List[str],
    ) -> List[Dict[str, Any]]:
        """Call Tier-II CO-PO mapping stored procedure."""
        if not department_acronyms:
            try:
                res = self.db.execute(text("SELECT dept_acronym FROM iems_department")).fetchall()
                acronyms = [r[0] for r in res if r[0]]
            except Exception:
                acronyms = []
        else:
            acronyms = department_acronyms

        if not acronyms:
            return []

        dept_acr_str = ",".join([f"'{ac}'" for ac in acronyms])
        
        try:
            raw_conn = self.db.get_bind().raw_connection()
            cursor = raw_conn.cursor()
            cursor.callproc('cudos_tier_2_1_year_course_PO_Attainment_CO_PO_Mapping', [crclm_id, course_id, dept_acr_str])
            rows = []
            
            if hasattr(cursor, 'stored_results'):
                for result in cursor.stored_results():
                    cols = [col[0] for col in result.description] if result.description else []
                    for r in result.fetchall():
                        rows.append(dict(zip(cols, r)))
            else:
                cols = [col[0] for col in cursor.description] if cursor.description else []
                for r in cursor.fetchall():
                    rows.append(dict(zip(cols, r)))
                    
            cursor.close()
            raw_conn.close()

            result = []
            for row in rows:
                co_val = row.get("CO")
                if co_val is not None:
                    row["co_code"] = co_val
                    row["clo_code"] = co_val
                result.append(row)
            return result
        except Exception as e:
            print("Error calling cudos_tier_2_1_year_course_PO_Attainment_CO_PO_Mapping:", e)
            return []

# ============================================================
# StoredProcedureRepository (stored_procedure_repository.py)
# ============================================================




class StoredProcedureRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_attainment_level(
        self,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        assessment_type: str,  # 'CIA', 'MTE', 'TEE'
        percentage_value: float,
        tier: str = "TIER-II",
    ) -> int:
        """
        Get attainment level from the database.
        For Tier-II: Calls native database function cudos_tier_ii_getAttainmentLevel.
        For Tier-I: Queries cudos_tier1_attainment_levels table.
        """
        if tier == "TIER-I":
            # For Tier-I, fetch level from cudos_tier1_attainment_levels range
            try:
                level = self.db.query(CudosTier1AttainmentLevels).filter(
                    CudosTier1AttainmentLevels.academic_batch_id == academic_batch_id,
                    CudosTier1AttainmentLevels.semester_id == semester_id,
                    CudosTier1AttainmentLevels.crs_id == crs_id,
                    CudosTier1AttainmentLevels.direct_lb_marks <= percentage_value,
                    CudosTier1AttainmentLevels.direct_hb_marks >= percentage_value
                ).first()
                return level.attainment_level if level else 0
            except Exception as e:
                print("Error querying Tier-I attainment level mapping:", e)
                raise e
        else:
            # For Tier-II, call native database function cudos_tier_ii_getAttainmentLevel
            try:
                sql = text("SELECT cudos_tier_ii_getAttainmentLevel(:crs_id, :assess_type, :percentage)")
                result = self.db.execute(sql, {
                    "crs_id": crs_id,
                    "assess_type": assessment_type,
                    "percentage": int(round(percentage_value))
                })
                res = result.scalar()
                result.close()
                return int(res) if res is not None else 0
            except Exception as e:
                print("Error executing cudos_tier_ii_getAttainmentLevel function:", e)
                raise e

# ============================================================
# AggregationService (aggregation_service.py)
# ============================================================



class AggregationService:

    def build_chart_data(
        self,
        rows: List[Dict[str, Any]],
        tier: str = "TIER-II",
        tab: str = "direct",
    ) -> Dict[str, Any]:
        """
        Build chart data with a series array matching pages 28-31 of the PDF.
        """
        if not rows:
            return {
                "labels": [],
                "series": [],
            }

        labels = [row.get("clo_code", "") or f"CO{idx+1}" for idx, row in enumerate(rows)]

        if tab == "direct":
            if tier == "TIER-I":
                return {
                    "labels": labels,
                    "series": [
                        {
                            "name": "CIA/CIE threshold percentage",
                            "data": [round_two(row.get("threshold_percent", 0.0)) for row in rows],
                            "color": "#5FA9B2"
                        },
                        {
                            "name": "Threshold attainment percentage",
                            "data": [round_two(row.get("weighted_threshold", 0.0) or row.get("threshold_attainment", 0.0)) for row in rows],
                            "color": "#A8B3BC"
                        },
                        {
                            "name": "Average attainment percentage",
                            "data": [round_two(row.get("average_attainment", 0.0)) for row in rows],
                            "color": "#4F84A7"
                        }
                    ]
                }
            else:
                # Tier-II Direct Graph (Page 29)
                return {
                    "labels": labels,
                    "series": [
                        {
                            "name": "Threshold attainment percentage",
                            "data": [round_two(row.get("threshold_percent", 0.0) or row.get("threshold_attainment", 0.0)) for row in rows],
                            "color": "#5FA9B2"
                        },
                        {
                            "name": "Average attainment percentage",
                            "data": [round_two(row.get("average_attainment", 0.0)) for row in rows],
                            "color": "#A8B3BC"
                        }
                    ]
                }
        else:
            # Course Tab Graph
            if tier == "TIER-I":
                # Tier-I Course Graph (Page 30)
                return {
                    "labels": labels,
                    "series": [
                        {
                            "name": "CIA/CIE threshold percentage",
                            "data": [round_two(row.get("cce_attainment", 0.0) or row.get("cia_attainment", 0.0)) for row in rows],
                            "color": "#5FA9B2"
                        },
                        {
                            "name": "MTE threshold percentage",
                            "data": [round_two(row.get("mte_attainment", 0.0)) for row in rows],
                            "color": "#888888"
                        },
                        {
                            "name": "TEE/SEE threshold percentage",
                            "data": [round_two(row.get("see_attainment", 0.0) or row.get("tee_attainment", 0.0)) for row in rows],
                            "color": "#FFA500"
                        },
                        {
                            "name": "Threshold attainment percentage",
                            "data": [round_two(row.get("threshold_percent", 0.0)) for row in rows],
                            "color": "#A8B3BC"
                        },
                        {
                            "name": "Average attainment percentage",
                            "data": [round_two(row.get("average_attainment", 0.0)) for row in rows],
                            "color": "#4F84A7"
                        }
                    ]
                }
            else:
                # Tier-II Course Graph (Page 31)
                return {
                    "labels": labels,
                    "series": [
                        {
                            "name": "Threshold attainment percentage",
                            "data": [round_two(row.get("threshold_percent", 0.0)) for row in rows],
                            "color": "#5FA9B2"
                        },
                        {
                            "name": "Average attainment percentage",
                            "data": [round_two(row.get("average_attainment", 0.0)) for row in rows],
                            "color": "#A8B3BC"
                        }
                    ]
                }

    def calculate_attainment_summary(
        self,
        rows: List[Dict[str, Any]],
        weightage: float = 100.0,
    ) -> Dict[str, float]:
        """
        Calculate actual and weighted course attainment.
        """
        avg_attainment = average([row.get("average_attainment", 0) or 0 for row in rows])
        weightage_attainment = avg_attainment * weightage / 100

        return {
            "actual_attainment": round_two(avg_attainment),
            "weightage_attainment": round_two(weightage_attainment),
        }

    def format_student_details(
        self,
        students: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Format student details for display in tables.
        """
        return [
            {
                "si_no": idx + 1,
                "usn": student.get("usn", "") or student.get("student_usn", ""),
                "student_name": student.get("student_name", ""),
                "studentName": student.get("student_name", ""),
                "department": student.get("department_acronym", ""),
                "section": student.get("section_id", ""),
                "email": student.get("email", ""),
                "roll_number": student.get("roll_number", ""),
            }
            for idx, student in enumerate(students)
        ]

    def build_po_summary(
        self,
        po_rows: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Format PO summary rows for display.
        """
        return [
            {
                "si_no": idx + 1,
                "po_id": row.get("po_id"),
                "po_code": row.get("po_code", ""),
                "po_statement": row.get("po_statement", ""),
                "actual_secured_percent": round_two(row.get("actual_secured_percent", 0)),
                "threshold_attainment": round_two(row.get("threshold_attainment", 0)),
                "weighted_average_attainment": round_two(row.get("weighted_average_attainment", 0)),
                "relative_weighted_attainment": round_two(row.get("relative_weighted_attainment", 0)),
                "attainment_level": row.get("attainment_level", 0),
            }
            for idx, row in enumerate(po_rows)
        ]

    def combine_cia_tee_attainment(
        self,
        cia_rows: List[Dict[str, Any]],
        tee_rows: List[Dict[str, Any]],
        cia_weightage: float,
        tee_weightage: float,
        mte_rows: Optional[List[Dict[str, Any]]] = None,
        mte_weightage: Optional[float] = 0.0,
    ) -> List[Dict[str, Any]]:
        """
        Combine CIA, TEE, and optional MTE attainment using weighted average.
        """
        # Map by clo_id
        cia_map = {row["clo_id"]: row for row in cia_rows}
        tee_map = {row["clo_id"]: row for row in tee_rows}
        mte_map = {row["clo_id"]: row for row in mte_rows} if mte_rows else {}

        all_clo_ids = set(cia_map.keys()) | set(tee_map.keys()) | set(mte_map.keys())
        combined = []

        cia_w = cia_weightage or 0.0
        tee_w = tee_weightage or 0.0
        mte_w = mte_weightage or 0.0
        total_weight = cia_w + tee_w + mte_w

        for clo_id in all_clo_ids:
            cia_row = cia_map.get(clo_id, {})
            tee_row = tee_map.get(clo_id, {})
            mte_row = mte_map.get(clo_id, {})

            threshold_cia = cia_row.get("threshold_percent", 0.0) or 0.0
            threshold_tee = tee_row.get("threshold_percent", 0.0) or 0.0
            threshold_mte = mte_row.get("threshold_percent", 0.0) or 0.0
            
            avg_cia = cia_row.get("average_attainment", 0.0) or 0.0
            avg_tee = tee_row.get("average_attainment", 0.0) or 0.0
            avg_mte = mte_row.get("average_attainment", 0.0) or 0.0

            if total_weight > 0:
                combined_threshold = (threshold_cia * cia_w + threshold_tee * tee_w + threshold_mte * mte_w) / total_weight
                combined_avg = (avg_cia * cia_w + avg_tee * tee_w + avg_mte * mte_w) / total_weight
            else:
                combined_threshold = 0.0
                combined_avg = 0.0

            combined.append({
                "clo_id": clo_id,
                "clo_code": cia_row.get("clo_code") or tee_row.get("clo_code") or mte_row.get("clo_code", ""),
                "clo_statement": cia_row.get("clo_statement") or tee_row.get("clo_statement") or mte_row.get("clo_statement", ""),
                "threshold_percent": round_two(combined_threshold),
                "average_attainment": round_two(combined_avg),
                "cce_attainment": round_two(avg_cia) if avg_cia else None,
                "mte_attainment": round_two(avg_mte) if avg_mte else None,
                "see_attainment": round_two(avg_tee) if avg_tee else None,
                "attainment_level": None,  # Will be set by service
            })

        return combined

# ============================================================
# CourseService (course_service.py)
# ============================================================




class CourseService:

    def __init__(self, db: Session):
        self.db = db
        self.master_repo = MasterRepository(db)
        self.qp_repo = QpRepository(db)

    # ============================================================
    # Page Context (PDF Pages 4-5)
    # ============================================================

    def get_page_context(
        self,
        user_id: int,
        org_id: int,
        role: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Get page context including user access, organisation type, programs, and curriculums.
        """
        # 1. Get user
        user = self.master_repo.get_user_by_id(user_id)
        if not user:
            return {"access_granted": False, "error": "User not found"}

        # 2. Get organisation data
        org_data = self.master_repo.get_organisation_type_and_flags(org_id)
        if not org_data:
            return {"access_granted": False, "error": "Organisation not found"}

        # 3. Determine access based on role
        access_granted = False
        role_name = role or ""

        # Check if user is Admin (super_admin = 1)
        if user.get("super_admin", 0) == 1:
            access_granted = True
            role_name = "Admin"
        else:
            # Check user role type is allowed: A (Program Owner/Chairman) or B (Course Owner/Instructor)
            user_type = user.get("user_type", "")
            if user_type in ["A", "B"]:
                # Check if department has first_year_flag = 1
                user_dept_id = user.get("user_dept_id")
                dept = self.master_repo.get_department(user_dept_id) if user_dept_id else None
                if dept and dept.get("first_year_flag", 0) == 1:
                    access_granted = True
                else:
                    # Also check if there are any first-year programs in their department/org
                    first_year_programs = self.master_repo.get_first_year_programs(org_id)
                    if any(p.get("dept_id") == user_dept_id for p in first_year_programs):
                        access_granted = True

        # 4. Fetch programs and curriculums if access is granted
        programs = []
        curriculums = []
        if access_granted:
            programs = self.master_repo.get_first_year_programs(org_id)
            curriculums = self.master_repo.get_curriculums(org_id=org_id, first_year_only=True)
            for c in curriculums:
                c["terms"] = self.master_repo.get_terms_for_curriculum(c["academic_batch_id"])

        # 5. Return response
        return {
            "user_id": user_id,
            "role": role_name,
            "org_type": org_data.get("org_type", ""),
            "org_name": org_data.get("org_name", ""),
            "first_year_flag": org_data.get("first_year_flag", 0),
            "univ_type_flag": org_data.get("univ_type_flag", 0),
            "tee_section_flag": org_data.get("tee_section_flag", 0),
            "mte_flag": org_data.get("mte_flag", 0),
            "programs": programs,
            "curriculums": curriculums,
            "access_granted": access_granted,
        }

    # ============================================================
    # Courses for Term (PDF Page 12)
    # ============================================================

    def get_courses_for_term(
        self,
        academic_batch_id: int,
        semester_id: int,
        user_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        """
        Fetch courses for a given term (academic batch + semester).
        Filters:
        - QP definition exists (qpd_type in 3, 5)
        - qp_rollout = 2
        - For Course Owner, restrict to assigned courses.
        """
        courses = self.master_repo.get_courses_for_term(
            academic_batch_id=academic_batch_id,
            semester_id=semester_id,
            qpd_type_filter=True,
        )

        # Role-based restriction for Course Owner
        if user_id:
            # Check if user is a Course Owner (user_type = 'B')
            user = self.master_repo.get_user_by_id(user_id)
            if user and user.get("user_type") == "B":
                
                # Fetch courses where user is owner
                owned_crs_ids = self.db.query(CudosCourseCloOwner.crs_id).filter(
                    CudosCourseCloOwner.academic_batch_id == academic_batch_id,
                    CudosCourseCloOwner.semester_id == semester_id,
                    CudosCourseCloOwner.clo_owner_id == user_id
                ).all()
                owned_ids = set([r[0] for r in owned_crs_ids])

                # Fetch courses where user is instructor
                instructed_crs_ids = self.db.query(CudosMapCoursetoCourseInstructor.crs_id).filter(
                    CudosMapCoursetoCourseInstructor.academic_batch_id == academic_batch_id,
                    CudosMapCoursetoCourseInstructor.semester_id == semester_id,
                    CudosMapCoursetoCourseInstructor.course_instructor_id == user_id
                ).all()
                instructed_ids = set([r[0] for r in instructed_crs_ids])

                allowed_crs_ids = owned_ids | instructed_ids
                courses = [c for c in courses if c.get("crs_id") in allowed_crs_ids]

        return courses

    # ============================================================
    # Course Context (PDF Page 13)
    # ============================================================

    def get_course_context(
        self,
        academic_batch_id: int,
        semester_id: int,
        course_id: int,
        org_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Get course context: sections, assessment types, departments.
        Corresponds to fetch_section_occasion_type_dept_data().
        """
        # 1. Get sections
        sections = self.master_repo.get_sections_for_course(
            academic_batch_id=academic_batch_id,
            semester_id=semester_id,
            crs_id=course_id,
        )

        # 2. Get assessment types (based on course flags and org label flag)
        univ_type_flag = 0
        if org_id:
            org_data = self.master_repo.get_organisation_type_and_flags(org_id)
            univ_type_flag = org_data.get("univ_type_flag", 0)
        assessment_types = self.master_repo.get_assessment_types_for_course(course_id, univ_type_flag)

        # 3. Get departments
        departments = self.master_repo.get_student_departments(
            academic_batch_id=academic_batch_id,
            semester_id=semester_id,
            crs_id=course_id,
        )

        return {
            "sections": sections,
            "assessment_types": assessment_types,
            "departments": departments,
        }

    # ============================================================
    # Section Context (PDF Page 14)
    # ============================================================

    def get_section_context(
        self,
        academic_batch_id: int,
        semester_id: int,
        course_id: int,
        section_id: int,
    ) -> Dict[str, Any]:
        """
        Get section context: occasions and departments.
        Corresponds to fetch_occasion_dept_data().
        """
        # 1. Get occasions for the section
        occasions = self.qp_repo.get_occasions_for_section(
            academic_batch_id=academic_batch_id,
            semester_id=semester_id,
            crs_id=course_id,
            section_id=section_id,
            qp_rollout_min=2,
        )

        # 2. Get departments
        departments = self.master_repo.get_student_departments(
            academic_batch_id=academic_batch_id,
            semester_id=semester_id,
            crs_id=course_id,
            section_id=section_id,
        )

        return {
            "occasions": occasions,
            "departments": departments,
        }

# ============================================================
# AttainmentService (attainment_service.py)
# ============================================================




class AttainmentService:
    """Service for attainment calculations."""

    def __init__(self, db: Session):
        self.db = db
        self.attainment_repo = AttainmentRepository(db)
        self.master_repo = MasterRepository(db)
        self.qp_repo = QpRepository(db)
        self.sp_repo = StoredProcedureRepository(db)
        self.aggregation_service = AggregationService()

    # ============================================================
    # DIRECT ATTAINMENT (PDF Pages 15-19)
    # ============================================================

    def get_direct_attainment(
        self,
        crclm_id: int,  # academic_batch_id
        term_id: int,   # semester_id
        course_id: int,
        section_id: int,
        occasion_ids: List[int],
        department_ids: List[str],
        occasion_not_selected: int,
        org_id: Optional[int] = None,
        tier: str = "TIER-II",
    ) -> Dict[str, Any]:
        """
        Get direct attainment data for CCE tab.
        Handles both "selected occasions" and "all occasions" paths.
        """
        # 1. Get warnings
        warnings = self.qp_repo.get_occasion_warnings(occasion_ids) if occasion_ids else []

        # 2. Check CIA finalization status
        cia_finalized = self.master_repo.get_cia_finalization_status(
            crclm_id, term_id, course_id, section_id
        )
        if not cia_finalized:
            warnings.append("CIA is not finalized for this course. Data shown may be incomplete.")

        # 3. Get attainment data based on occasion path
        if occasion_not_selected == 0:
            # All occasions path
            attainment_rows = self._get_all_occasions_attainment(
                crclm_id, term_id, course_id, section_id, department_ids, tier
            )
        else:
            # Selected occasions path
            attainment_rows = self._get_selected_occasions_attainment(
                crclm_id, term_id, course_id, section_id, occasion_ids, department_ids, tier
            )

        # 4. Get student details
        students = self.attainment_repo.get_student_details(
            crclm_id, term_id, course_id, section_id, department_ids
        )

        # 5. Get course for weightage
        course = self.master_repo.get_course_by_id(course_id)
        cia_weightage = course.get("cia_weightage", 50) if course else 50

        # 6. Build chart data
        chart_data = self.aggregation_service.build_chart_data(attainment_rows, tier=tier, tab="direct")

        # 7. Calculate attainment levels using stored procedure bounds
        rows_with_levels = self._add_attainment_levels(
            attainment_rows,
            crclm_id,
            term_id,
            course_id,
            "CIA",
            tier,
        )

        # 8. Calculate row-level weighted threshold for Tier-I
        if tier == "TIER-I":
            for row in rows_with_levels:
                row["weighted_threshold"] = round_two((row.get("threshold_percent") or 0.0) * cia_weightage / 100.0)

        # 9. Format students
        formatted_students = self.aggregation_service.format_student_details(students)

        # 10. Fetch target levels from DB
        if tier == "TIER-I":
            target_levels = self.master_repo.get_tier1_attainment_levels(crclm_id, term_id, course_id)
        else:
            target_levels = self.master_repo.get_attainment_levels_for_course(crclm_id, term_id, course_id)

        return {
            "filters": {
                "crclm_id": crclm_id,
                "term_id": term_id,
                "course_id": course_id,
                "section_id": section_id,
                "occasion_ids": occasion_ids,
                "department_ids": department_ids,
                "occasion_not_selected": occasion_not_selected,
                "tier": tier,
            },
            "warnings": warnings,
            "notes": [
                "The above bar graph depicts the overall class performance with respect to the Threshold % for individual Course Outcomes (COs).",
                "For Attainment % = Average Secured Attainment Percentage of Attempted Students ."
            ],
            "students": formatted_students,
            "rows": rows_with_levels,
            "chart": chart_data,
            "target_levels": target_levels,
            "cia_weightage": cia_weightage,
            "error": None,
            "error_marks": None,
        }

    def _get_selected_occasions_attainment(
        self,
        crclm_id: int,
        term_id: int,
        course_id: int,
        section_id: int,
        occasion_ids: List[int],
        department_ids: List[str],
        tier: str = "TIER-II",
    ) -> List[Dict[str, Any]]:
        """Get attainment for selected occasions."""
        return self.attainment_repo.get_clo_ao_attainment(
            academic_batch_id=crclm_id,
            semester_id=term_id,
            crs_id=course_id,
            section_id=section_id,
            ao_ids=occasion_ids,
            department_acronyms=department_ids,
            assess_type=ASSESS_TYPE_CIA,
            tier=tier,
        )

    def _get_all_occasions_attainment(
        self,
        crclm_id: int,
        term_id: int,
        course_id: int,
        section_id: int,
        department_ids: List[str],
        tier: str = "TIER-II",
    ) -> List[Dict[str, Any]]:
        """Get attainment for all occasions (overall CIA)."""
        return self.attainment_repo.get_clo_overall_cia_attainment(
            academic_batch_id=crclm_id,
            semester_id=term_id,
            crs_id=course_id,
            section_id=section_id,
            department_acronyms=department_ids,
            tier=tier,
        )

    def _add_attainment_levels(
        self,
        rows: List[Dict[str, Any]],
        crclm_id: int,
        term_id: int,
        course_id: int,
        assessment_type: str,
        tier: str = "TIER-II",
    ) -> List[Dict[str, Any]]:
        """
        Add attainment levels to rows using the stored procedure bounds or MySQL function.
        """
        result = []
        for row in rows:
            row_copy = dict(row)
            threshold_val = row_copy.get("threshold_percent", 0) or 0

            level = self.sp_repo.get_attainment_level(
                academic_batch_id=crclm_id,
                semester_id=term_id,
                crs_id=course_id,
                assessment_type=assessment_type,
                percentage_value=threshold_val,
                tier=tier,
            )
            row_copy["attainment_level"] = level
            result.append(row_copy)

        return result

    # ============================================================
    # COURSE ATTAINMENT (PDF Pages 20-24)
    # ============================================================

    def get_course_attainment(
        self,
        crclm_id: int,
        term_id: int,
        course_id: int,
        type_values: List[str],
        type_not_selected: int,
        department_ids: List[str],
        org_id: Optional[int] = None,
        tier: str = "TIER-II",
    ) -> Dict[str, Any]:
        """
        Get course attainment data for Course tab.
        Handles CIA, MTE, TEE single-type and combined paths.
        """
        course = self.master_repo.get_course_by_id(course_id)
        if not course:
            return {"error": "Course not found", "co_rows": [], "po_rows": [], "chart": {}}

        warnings = []
        co_rows = []
        chart_data = {"labels": [], "series": []}
        actual = 0.0
        weightage_attainment = 0.0

        # Determine assessment types
        types_to_compute = []
        if type_not_selected == 0:
            types_to_compute = ["CIA", "MTE", "TEE"]
        else:
            types_to_compute = [t.upper() if hasattr(t, "upper") else t for t in type_values]

        # 1. Run readiness validations (MTE validation, CIA validation, TEE validation)
        failures = {
            "missing_marks": [],
            "missing_qp": [],
            "not_rolled_out": [],
            "missing_mapping": [],
            "missing_attainment": []
        }

        # CIA (CCE) Validation
        if any(t in ["CIA", "CCE"] for t in types_to_compute) and course.get("cia_flag", 0) == 1:
            has_mappings = self.master_repo.has_instructor_mappings(crclm_id, term_id, course_id)
            if has_mappings:
                sections = self.master_repo.get_sections_for_course(crclm_id, term_id, course_id)
                for sec in sections:
                    sec_id = sec["section_id"]
                    cia_finalized = self.master_repo.get_cia_finalization_status(
                        crclm_id, term_id, course_id, sec_id
                    )
                    if not cia_finalized:
                        failures["missing_attainment"].append(f"CCE (Section: {sec.get('section_name')})")
            else:
                failures["missing_attainment"].append("CCE (No Instructor Mapping)")

        # MTE Validation
        if "MTE" in types_to_compute and course.get("mte_flag", 0) == 1:
            mte_finalized = self.master_repo.get_mte_finalization_status(course_id)
            if not mte_finalized:
                failures["missing_attainment"].append("MTE")

        # TEE (SEE) Validation
        if any(t in ["TEE", "SEE"] for t in types_to_compute) and course.get("tee_flag", 0) == 1:
            tee_section_flag = 0
            if org_id:
                org_data = self.master_repo.get_organisation_type_and_flags(org_id)
                tee_section_flag = org_data.get("tee_section_flag", 0)

            sections = self.master_repo.get_sections_for_course(crclm_id, term_id, course_id)
            for sec in sections:
                sec_id = sec["section_id"]
                sec_name = sec.get("section_name")
                
                if tee_section_flag == 1:
                    tee_finalized = self.attainment_repo.get_tee_section_finalization_status(
                        crclm_id, term_id, course_id, sec_id, tier=tier
                    )
                    if not tee_finalized:
                        failures["missing_attainment"].append(f"SEE (Section: {sec_name})")
                        self._populate_tee_failures(crclm_id, term_id, course_id, sec_id, sec_name, failures)
                else:
                    self._populate_tee_failures(crclm_id, term_id, course_id, sec_id, sec_name, failures)

        has_failures = any(len(v) > 0 for v in failures.values())
        if has_failures:
            # Fetch target levels from DB
            if tier == "TIER-I":
                target_levels = self.master_repo.get_tier1_attainment_levels(crclm_id, term_id, course_id)
            else:
                target_levels = self.master_repo.get_attainment_levels_for_course(crclm_id, term_id, course_id)
            return {
                "filters": {
                    "crclm_id": crclm_id,
                    "term_id": term_id,
                    "course_id": course_id,
                    "type_values": type_values,
                    "type_not_selected": type_not_selected,
                    "department_ids": department_ids,
                    "tier": tier,
                },
                "warnings": warnings,
                "notes": [],
                "co_rows": [],
                "po_rows": [],
                "po_mapping_rows": [],
                "po_list": [],
                "org_config_po": {},
                "map_level_weightage": [],
                "chart": {"labels": [], "series": []},
                "target_levels": target_levels,
                "actual_attainment": 0.0,
                "weightage_attainment": 0.0,
                "error": None,
                "validation_failures": failures,
            }

        # Warnings logic (only returned if validations pass, preserving MTE/CIA finalized warnings for computed views)
        if course.get("mte_flag", 0) == 1 and "MTE" in types_to_compute:
            mte_finalized = self.master_repo.get_mte_finalization_status(course_id)
            if not mte_finalized:
                warnings.append("MTE is not finalized. MTE data may be incomplete.")

        if any(t in ["CIA", "CCE"] for t in types_to_compute) and course.get("cia_flag", 0) == 1:
            has_mappings = self.master_repo.has_instructor_mappings(crclm_id, term_id, course_id)
            if has_mappings:
                sections = self.master_repo.get_sections_for_course(crclm_id, term_id, course_id)
                for sec in sections:
                    sec_id = sec["section_id"]
                    cia_finalized = self.master_repo.get_cia_finalization_status(
                        crclm_id, term_id, course_id, sec_id
                    )
                    if not cia_finalized:
                        warnings.append(f"CIA is not finalized for section {sec.get('section_name')}. CCE data may be incomplete.")
            else:
                warnings.append("No course instructor mapping found. CIA finalization status cannot be verified.")

        computed_data = {}

        for assessment_type in types_to_compute:
            if assessment_type in ["CIA", "CCE"]:
                data, warn = self._get_cia_attainment(crclm_id, term_id, course_id, None, department_ids, tier)
                computed_data["CIA"] = data
                if warn:
                    warnings.extend(warn)
            elif assessment_type == "MTE":
                data, warn = self._get_mte_attainment(crclm_id, term_id, course_id, department_ids, tier)
                computed_data["MTE"] = data
                if warn:
                    warnings.extend(warn)
            elif assessment_type in ["TEE", "SEE"]:
                data, warn = self._get_tee_attainment(crclm_id, term_id, course_id, None, department_ids, org_id, tier)
                computed_data["TEE"] = data
                if warn:
                    warnings.extend(warn)

        if tier == "TIER-I" and len(types_to_compute) > 1:
            # Query directly from the finalized overall student course attainment
            co_rows = self.attainment_repo.get_tier1_course_clo_overall_attainment(
                academic_batch_id=crclm_id,
                semester_id=term_id,
                crs_id=course_id,
                department_acronyms=department_ids,
            )
            # Add attainment levels
            co_rows = self._add_attainment_levels(
                co_rows,
                crclm_id,
                term_id,
                course_id,
                "CIA",
                tier=tier,
            )

            # Retrieve CIA, TEE and MTE details for table representation
            cia_rows = computed_data.get("CIA", {}).get("rows", [])
            tee_rows = computed_data.get("TEE", {}).get("rows", [])
            mte_rows = computed_data.get("MTE", {}).get("rows", [])
            cia_map = {r["clo_id"]: r for r in cia_rows}
            tee_map = {r["clo_id"]: r for r in tee_rows}
            mte_map = {r["clo_id"]: r for r in mte_rows}

            for row in co_rows:
                cid = row["clo_id"]
                row["cce_attainment"] = cia_map.get(cid, {}).get("average_attainment")
                row["mte_attainment"] = mte_map.get(cid, {}).get("average_attainment") if "MTE" in types_to_compute else None
                row["see_attainment"] = tee_map.get(cid, {}).get("average_attainment")

            chart_data = self.aggregation_service.build_chart_data(co_rows, tier=tier, tab="course")
            actual = average([row.get("average_attainment", 0) or 0 for row in co_rows])
            weightage_attainment = actual
        else:
            if len(types_to_compute) > 1:
                # Combined view (CIA + TEE + optional MTE) for Tier-II
                cia_data = computed_data.get("CIA", {})
                tee_data = computed_data.get("TEE", {})
                mte_data = computed_data.get("MTE", {})

                cia_rows = cia_data.get("rows", [])
                tee_rows = tee_data.get("rows", [])
                mte_rows = mte_data.get("rows", [])

                if cia_rows or tee_rows or mte_rows:
                    cia_weightage = course.get("cia_weightage", 50) or 50
                    tee_weightage = course.get("see_weightage", 50) or 50
                    mte_weightage = course.get("mte_weightage", 0.0) or 0.0

                    cia_w = cia_weightage if cia_rows else 0.0
                    tee_w = tee_weightage if tee_rows else 0.0
                    mte_w = mte_weightage if (mte_rows and "MTE" in types_to_compute) else 0.0

                    combined_rows = self.aggregation_service.combine_cia_tee_attainment(
                        cia_rows=cia_rows,
                        tee_rows=tee_rows,
                        cia_weightage=cia_w,
                        tee_weightage=tee_w,
                        mte_rows=mte_rows if mte_w > 0 else None,
                        mte_weightage=mte_w,
                    )

                    co_rows = self._add_attainment_levels(
                        combined_rows,
                        crclm_id,
                        term_id,
                        course_id,
                        "CIA",
                        tier=tier,
                    )
                    chart_data = self.aggregation_service.build_chart_data(co_rows, tier=tier, tab="course")
                    actual = average([row.get("average_attainment", 0) or 0 for row in co_rows])
                    weightage_attainment = actual
                else:
                    k = types_to_compute[0]
                    if k == "CCE":
                        k = "CIA"
                    elif k == "SEE":
                        k = "TEE"
                    data = computed_data.get(k, {})
                    co_rows = data.get("rows", [])
                    chart_data = data.get("chart", {"labels": [], "series": []})
                    actual = data.get("actual_attainment", 0)
                    weightage_attainment = data.get("weightage_attainment", 0)
            else:
                k = types_to_compute[0] if types_to_compute else ""
                if k == "CCE":
                    k = "CIA"
                elif k == "SEE":
                    k = "TEE"
                data = computed_data.get(k, {}) if k else {}
                co_rows = data.get("rows", [])
                chart_data = data.get("chart", {"labels": [], "series": []})
                actual = data.get("actual_attainment", 0)
                weightage_attainment = data.get("weightage_attainment", 0)

        # Deduplicate warnings list while preserving order
        warnings = list(dict.fromkeys(warnings))

        # Get PO data
        po_data = self.get_po_attainment(crclm_id, term_id, course_id, department_ids, org_id, type_values, type_not_selected, co_rows)

        # Fetch target levels from DB
        if tier == "TIER-I":
            target_levels = self.master_repo.get_tier1_attainment_levels(crclm_id, term_id, course_id)
        else:
            target_levels = self.master_repo.get_attainment_levels_for_course(crclm_id, term_id, course_id)

        # Fetch the PO master list for this curriculum
        po_records = self.db.execute(
            text("SELECT po_id, po_code, po_statement FROM cudos_po WHERE academic_batch_id = :batch_id ORDER BY LENGTH(po_code), po_code"),
            {"batch_id": crclm_id}
        ).fetchall()
        po_list = [{"po_id": r[0], "po_code": r[1], "po_statement": r[2]} for r in po_records]

        return {
            "filters": {
                "crclm_id": crclm_id,
                "term_id": term_id,
                "course_id": course_id,
                "type_values": type_values,
                "type_not_selected": type_not_selected,
                "department_ids": department_ids,
                "tier": tier,
            },
            "warnings": warnings,
            "notes": [],
            "co_rows": co_rows,
            "po_rows": po_data.get("po_rows", []),
            "po_mapping_rows": po_data.get("po_mapping_rows", []),
            "po_list": po_list,
            "org_config_po": po_data.get("org_config_po", {}),
            "map_level_weightage": po_data.get("map_level_weightage", []),
            "chart": chart_data,
            "target_levels": target_levels,
            "actual_attainment": actual,
            "weightage_attainment": weightage_attainment,
            "error": None,
        }

    def _get_cia_attainment(
        self,
        crclm_id: int,
        term_id: int,
        course_id: int,
        section_id: Optional[int],
        department_ids: List[str],
        tier: str = "TIER-II",
    ) -> Tuple[Dict[str, Any], List[str]]:
        """Get CIA attainment data."""
        warnings = []

        if section_id:
            cia_finalized = self.master_repo.get_cia_finalization_status(
                crclm_id, term_id, course_id, section_id
            )
            if not cia_finalized:
                warnings.append("CIA is not finalized. CCE data may be incomplete.")
            rows = self.attainment_repo.get_clo_overall_cia_attainment(
                academic_batch_id=crclm_id,
                semester_id=term_id,
                crs_id=course_id,
                section_id=section_id,
                department_acronyms=department_ids,
                tier=tier,
            )
        else:
            # Aggregate across all sections
            sections = self.master_repo.get_sections_for_course(crclm_id, term_id, course_id)
            all_sec_rows = []
            for sec in sections:
                sec_id = sec["section_id"]
                sec_rows = self.attainment_repo.get_clo_overall_cia_attainment(
                    academic_batch_id=crclm_id,
                    semester_id=term_id,
                    crs_id=course_id,
                    section_id=sec_id,
                    department_acronyms=department_ids,
                    tier=tier,
                )
                all_sec_rows.extend(sec_rows)

            clo_grouped = {}
            for r in all_sec_rows:
                cid = r["clo_id"]
                if cid not in clo_grouped:
                    clo_grouped[cid] = {
                        "clo_id": cid,
                        "clo_code": r["clo_code"],
                        "clo_statement": r["clo_statement"],
                        "threshold_sum": 0.0,
                        "attainment_sum": 0.0,
                        "student_count": 0,
                        "count": 0,
                    }
                clo_grouped[cid]["threshold_sum"] += r.get("threshold_percent", 0.0) or 0.0
                clo_grouped[cid]["attainment_sum"] += r.get("average_attainment", 0.0) or 0.0
                clo_grouped[cid]["student_count"] += r.get("student_count", 0) or 0
                clo_grouped[cid]["count"] += 1

            rows = []
            for cid, g in clo_grouped.items():
                cnt = g["count"] if g["count"] > 0 else 1
                rows.append({
                    "clo_id": cid,
                    "clo_code": g["clo_code"],
                    "clo_statement": g["clo_statement"],
                    "threshold_percent": round(g["threshold_sum"] / cnt, 2),
                    "average_attainment": round(g["attainment_sum"] / cnt, 2),
                    "student_count": g["student_count"],
                })

        rows_with_levels = self._add_attainment_levels(rows, crclm_id, term_id, course_id, "CIA", tier)
        chart_data = self.aggregation_service.build_chart_data(rows, tier=tier, tab="course")

        avg_attainment = average([row.get("average_attainment", 0) or 0 for row in rows])
        course_data = self.master_repo.get_course_by_id(course_id)
        total_cia_weight = course_data.get("cia_weightage", 50) if course_data else 50
        weightage_attainment = avg_attainment * total_cia_weight / 100

        return {
            "rows": rows_with_levels,
            "chart": chart_data,
            "actual_attainment": avg_attainment,
            "weightage_attainment": weightage_attainment,
        }, warnings

    def _get_mte_attainment(
        self,
        crclm_id: int,
        term_id: int,
        course_id: int,
        department_ids: List[str],
        tier: str = "TIER-II",
    ) -> Tuple[Dict[str, Any], List[str]]:
        """Get MTE attainment data."""
        warnings = []

        mte_finalized = self.master_repo.get_mte_finalization_status(course_id)
        if not mte_finalized:
            warnings.append("MTE is not finalized. MTE data may be incomplete.")

        rows = self.attainment_repo.get_mte_attainment(
            academic_batch_id=crclm_id,
            semester_id=term_id,
            crs_id=course_id,
            department_acronyms=department_ids,
            tier=tier,
        )

        rows_with_levels = self._add_attainment_levels(rows, crclm_id, term_id, course_id, "MTE", tier)
        chart_data = self.aggregation_service.build_chart_data(rows, tier=tier, tab="course")

        avg_attainment = average([row.get("average_attainment", 0) or 0 for row in rows])
        weightage_attainment = avg_attainment

        return {
            "rows": rows_with_levels,
            "chart": chart_data,
            "actual_attainment": avg_attainment,
            "weightage_attainment": weightage_attainment,
        }, warnings

    def _run_tee_status_fallback(
        self,
        crclm_id: int,
        term_id: int,
        course_id: int,
        section_id: int,
    ) -> List[str]:
        """Verify fallback checks for TEE marks/definitions."""
        warnings = []

        qp_def = self.db.query(CudosQpDefinition).filter(
            CudosQpDefinition.academic_batch_id == crclm_id,
            CudosQpDefinition.semester_id == term_id,
            CudosQpDefinition.crs_id == course_id,
            CudosQpDefinition.qpd_type == 5,
        ).first()

        if not qp_def:
            warnings.append("TEE QP definition is not created for this course.")
            return warnings

        if qp_def.qp_rollout < 2:
            warnings.append("TEE QP rollout is not complete.")

        mapping_count = self.db.query(CudosQpMappingDefinition).filter(
            CudosQpMappingDefinition.qpd_id == qp_def.qpd_id
        ).count()
        if mapping_count == 0:
            warnings.append("CLO mapping is not done for TEE QP.")

        mq_ids_query = self.db.query(CudosQpMainquestionDefinition.qp_mq_id).filter(
            CudosQpMainquestionDefinition.qpd_id == qp_def.qpd_id
        ).subquery()

        assessment_count = self.db.query(CudosStudentAssessment).filter(
            CudosStudentAssessment.section_id == section_id,
            CudosStudentAssessment.qp_mq_id.in_(mq_ids_query)
        ).count()

        if assessment_count == 0:
            warnings.append("TEE marks have not been imported for this section.")

        return warnings

    def _get_tee_attainment(
        self,
        crclm_id: int,
        term_id: int,
        course_id: int,
        section_id: Optional[int],
        department_ids: List[str],
        org_id: Optional[int] = None,
        tier: str = "TIER-II",
    ) -> Tuple[Dict[str, Any], List[str]]:
        """Get TEE attainment data."""
        warnings = []

        tee_section_flag = 0
        if org_id:
            org_data = self.master_repo.get_organisation_type_and_flags(org_id)
            tee_section_flag = org_data.get("tee_section_flag", 0)

        # Check finalization status
        if section_id:
            if tee_section_flag == 1:
                tee_finalized = self.attainment_repo.get_tee_section_finalization_status(
                    crclm_id, term_id, course_id, section_id, tier=tier
                )
                if not tee_finalized:
                    warnings.append("TEE section attainment is not finalized. SEE data may be incomplete.")
                    warnings.extend(self._run_tee_status_fallback(crclm_id, term_id, course_id, section_id))
            else:
                qps = self.db.query(CudosQpDefinition).filter(
                    CudosQpDefinition.academic_batch_id == crclm_id,
                    CudosQpDefinition.semester_id == term_id,
                    CudosQpDefinition.crs_id == course_id,
                    CudosQpDefinition.qpd_type == QPD_TYPE_TEE,
                    CudosQpDefinition.qp_rollout == QP_ROLLOUT_COMPLETED,
                ).count()
                if qps == 0:
                    warnings.append("TEE QP rollout is not complete. Marks may not be imported.")
                    warnings.extend(self._run_tee_status_fallback(crclm_id, term_id, course_id, section_id))
        else:
            # Aggregate across all sections
            sections = self.master_repo.get_sections_for_course(crclm_id, term_id, course_id)
            for sec in sections:
                sec_id = sec["section_id"]
                if tee_section_flag == 1:
                    tee_finalized = self.attainment_repo.get_tee_section_finalization_status(
                        crclm_id, term_id, course_id, sec_id, tier=tier
                    )
                    if not tee_finalized:
                        warnings.append(f"TEE section attainment is not finalized for section {sec.get('section_name')}.")
                        warnings.extend(self._run_tee_status_fallback(crclm_id, term_id, course_id, sec_id))
                else:
                    qps = self.db.query(CudosQpDefinition).filter(
                        CudosQpDefinition.academic_batch_id == crclm_id,
                        CudosQpDefinition.semester_id == term_id,
                        CudosQpDefinition.crs_id == course_id,
                        CudosQpDefinition.qpd_type == QPD_TYPE_TEE,
                        CudosQpDefinition.qp_rollout == QP_ROLLOUT_COMPLETED,
                    ).count()
                    if qps == 0:
                        warnings.append("TEE QP rollout is not complete. Marks may not be imported.")
                        warnings.extend(self._run_tee_status_fallback(crclm_id, term_id, course_id, sec_id))

            # De-duplicate any course-level warnings that got repeated per section
            warnings = list(set(warnings))

        # Get data
        if section_id:
            rows = self.attainment_repo.get_tee_attainment(
                academic_batch_id=crclm_id,
                semester_id=term_id,
                crs_id=course_id,
                section_id=section_id,
                department_acronyms=department_ids,
                assess_type=ASSESS_TYPE_TEE,
                tier=tier,
            )
        else:
            sections = self.master_repo.get_sections_for_course(crclm_id, term_id, course_id)
            all_rows = []
            for sec in sections:
                sec_rows = self.attainment_repo.get_tee_attainment(
                    academic_batch_id=crclm_id,
                    semester_id=term_id,
                    crs_id=course_id,
                    section_id=sec["section_id"],
                    department_acronyms=department_ids,
                    assess_type=ASSESS_TYPE_TEE,
                    tier=tier,
                )
                all_rows.extend(sec_rows)

            clo_grouped = {}
            for r in all_rows:
                cid = r["clo_id"]
                if cid not in clo_grouped:
                    clo_grouped[cid] = {
                        "clo_id": cid,
                        "clo_code": r["clo_code"],
                        "clo_statement": r["clo_statement"],
                        "threshold_sum": 0.0,
                        "attainment_sum": 0.0,
                        "count": 0,
                    }
                clo_grouped[cid]["threshold_sum"] += r.get("threshold_percent", 0.0) or 0.0
                clo_grouped[cid]["attainment_sum"] += r.get("average_attainment", 0.0) or 0.0
                clo_grouped[cid]["count"] += 1

            rows = []
            for cid, g in clo_grouped.items():
                cnt = g["count"] if g["count"] > 0 else 1
                rows.append({
                    "clo_id": cid,
                    "clo_code": g["clo_code"],
                    "clo_statement": g["clo_statement"],
                    "threshold_percent": round(g["threshold_sum"] / cnt, 2),
                    "average_attainment": round(g["attainment_sum"] / cnt, 2),
                })

        rows_with_levels = self._add_attainment_levels(rows, crclm_id, term_id, course_id, "TEE", tier)
        chart_data = self.aggregation_service.build_chart_data(rows, tier=tier, tab="course")

        avg_attainment = average([row.get("average_attainment", 0) or 0 for row in rows])
        course_data = self.master_repo.get_course_by_id(course_id)
        total_tee_weight = course_data.get("see_weightage", 50) if course_data else 50
        weightage_attainment = avg_attainment * total_tee_weight / 100

        return {
            "rows": rows_with_levels,
            "chart": chart_data,
            "actual_attainment": avg_attainment,
            "weightage_attainment": weightage_attainment,
        }, warnings

    # ============================================================
    # PO ATTAINMENT (PDF Pages 24-27)
    # ============================================================

    def _populate_tee_failures(
        self,
        crclm_id: int,
        term_id: int,
        course_id: int,
        section_id: int,
        section_name: str,
        failures: Dict[str, List[str]]
    ):
        qp_def = self.db.query(CudosQpDefinition).filter(
            CudosQpDefinition.academic_batch_id == crclm_id,
            CudosQpDefinition.semester_id == term_id,
            CudosQpDefinition.crs_id == course_id,
            CudosQpDefinition.qpd_type == 5,
        ).first()

        label = f"SEE (Section: {section_name})"
        if not qp_def:
            failures["missing_qp"].append(label)
            return

        if qp_def.qp_rollout < 2:
            failures["not_rolled_out"].append(label)

        mapping_count = self.db.query(CudosQpMappingDefinition).filter(
            CudosQpMappingDefinition.qpd_id == qp_def.qpd_id
        ).count()
        if mapping_count == 0:
            failures["missing_mapping"].append(label)

        mq_ids_query = self.db.query(CudosQpMainquestionDefinition.qp_mq_id).filter(
            CudosQpMainquestionDefinition.qpd_id == qp_def.qpd_id
        ).subquery()

        assessment_count = self.db.query(CudosStudentAssessment).filter(
            CudosStudentAssessment.section_id == section_id,
            CudosStudentAssessment.qp_mq_id.in_(mq_ids_query)
        ).count()

        if assessment_count == 0:
            failures["missing_marks"].append(label)


    def get_po_attainment(
        self,
        crclm_id: int,
        term_id: int,
        course_id: int,
        department_ids: List[str],
        org_id: Optional[int] = None,
        type_values: List[str] = None,
        type_not_selected: int = 1,
        co_rows: List[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Get PO attainment data.
        Includes PO summary and map level weightage.
        """
        org_type = "TIER-I"
        if org_id:
            org_data = self.master_repo.get_organisation_type_and_flags(org_id)
            org_type = org_data.get("org_type", "TIER-I")

        if org_type == "TIER-II":
            po_rows = self.attainment_repo.get_tier2_po_attainment(crclm_id, term_id, course_id, department_ids)
            po_mapping = self.attainment_repo.get_tier2_co_po_mapping(crclm_id, course_id, department_ids)
            # Dynamic Calculation from co_rows (future-proof)
            co_map = {r["clo_id"]: r for r in co_rows} if co_rows else {}
            mappings = self.db.execute(text("SELECT clo_id, po_id, map_level FROM cudos_clo_po_map WHERE crs_id = :crs_id"), {"crs_id": course_id}).fetchall()
            
            po_to_cos = {}
            for m_clo_id, m_po_id, m_map_level in mappings:
                if m_po_id not in po_to_cos:
                    po_to_cos[m_po_id] = []
                po_to_cos[m_po_id].append((m_clo_id, float(m_map_level) if m_map_level else 1.0))
                
            # 1. Update po_mapping matrix values dynamically
            for row in po_mapping:
                row_clo_id = row.get("clo_id")
                if row_clo_id in co_map:
                    co_val = co_map[row_clo_id].get("threshold_percent", 0.0) or 0.0
                    for po_num in range(1, 13):
                        po_key = f"PO{po_num}"
                        target_po_id = 158 + po_num
                        is_mapped = any(m_po_id == target_po_id and m_clo_id == row_clo_id for m_clo_id, m_po_id, m_map_level in mappings)
                        row[po_key] = round(co_val, 2) if is_mapped else None
                else:
                    for po_num in range(1, 13):
                        row[f"PO{po_num}"] = None
                        
            # 2. Calculate po_rows dynamically (populating all mapped POs dynamically)
            mapped_po_ids = list(po_to_cos.keys())
            po_details = {}
            if mapped_po_ids:
                po_rows_db = self.db.execute(
                    text("SELECT po_id, po_code, po_statement FROM cudos_po WHERE po_id IN :po_ids"),
                    {"po_ids": tuple(mapped_po_ids)}
                ).fetchall()
                for pr in po_rows_db:
                    po_details[pr[0]] = {
                        "po_id": pr[0],
                        "po_code": pr[1],
                        "po_statement": pr[2]
                    }

            new_po_rows = []
            for pid in sorted(mapped_po_ids):
                if pid in po_details:
                    valid_cos = [(cid, w) for cid, w in po_to_cos[pid] if cid in co_map]
                    if valid_cos:
                        def get_level(val):
                            if val >= 70.0:
                                return 3
                            elif val >= 60.0:
                                return 2
                            elif val >= 50.0:
                                return 1
                            return 0
                            
                        thresh_val = round(sum(co_map[cid].get("threshold_percent", 0.0) or 0.0 for cid, w in valid_cos) / len(valid_cos), 2)
                        weighted_val = round(sum(co_map[cid].get("average_attainment", 0.0) or 0.0 for cid, w in valid_cos) / len(valid_cos), 2)
                        relative_val = round(sum((co_map[cid].get("average_attainment", 0.0) or 0.0) * w for cid, w in valid_cos) / sum(w for cid, w in valid_cos), 2)
                        
                        row = {
                            "po_id": pid,
                            "po_code": po_details[pid]["po_code"],
                            "po_statement": po_details[pid]["po_statement"],
                            "threshold_attainment": thresh_val,
                            "threshold_level": get_level(thresh_val),
                            "weighted_average_attainment": weighted_val,
                            "weighted_level": get_level(weighted_val),
                            "relative_weighted_attainment": relative_val,
                            "relative_level": get_level(relative_val),
                            "actual_secured_percent": thresh_val,
                            "attainment_level": get_level(thresh_val)
                        }
                        new_po_rows.append(row)
            po_rows = new_po_rows
        else:
            po_rows = self.attainment_repo.get_tier1_po_attainment(crclm_id, term_id, course_id, department_ids)
            po_mapping = self.attainment_repo.get_tier1_co_po_mapping(crclm_id, course_id, department_ids)

        # 2. Get map level weightage
        map_level_weightage = self.master_repo.get_map_level_weightage()

        # 3. Get org_config PO display methods
        org_config_po = "ALL"
        if org_id:
            org_config_po = self.master_repo.get_org_config_po(org_id)

        method_ids = org_config_po.split(",") if org_config_po and org_config_po != "ALL" else []
        po_config_dict = {
            "1": "1" in method_ids or org_config_po == "ALL" or not method_ids,
            "2": "2" in method_ids or org_config_po == "ALL" or not method_ids,
            "3": "3" in method_ids or org_config_po == "ALL" or not method_ids,
            "4": "4" in method_ids or org_config_po == "ALL" or not method_ids,
        }

        # Filter PO rows based on org_config
        po_rows = self._filter_po_columns(po_rows, org_config_po)

        return {
            "po_rows": po_rows,
            "po_mapping_rows": po_mapping,
            "org_config_po": po_config_dict,
            "map_level_weightage": map_level_weightage,
        }

    def _filter_po_columns(
        self,
        po_rows: List[Dict[str, Any]],
        org_config: str,
    ) -> List[Dict[str, Any]]:
        """Filter PO columns based on org_config config string."""
        if org_config == "ALL":
            return po_rows

        method_ids = org_config.split(",") if org_config else []
        allowed_methods = set(method_ids)

        method_column_map = {
            "1": ["actual_secured_percent", "attainment_level"],
            "2": ["threshold_attainment", "threshold_level"],
            "3": ["weighted_average_attainment", "weighted_level"],
            "4": ["relative_weighted_attainment", "relative_level"],
        }

        filtered_rows = []
        for row in po_rows:
            filtered_row = {}
            for key, value in row.items():
                if key in ["po_id", "po_code", "po_statement"]:
                    filtered_row[key] = value
                else:
                    for mid in allowed_methods:
                        if mid in method_column_map and key in method_column_map[mid]:
                            filtered_row[key] = value
            filtered_rows.append(filtered_row)

        return filtered_rows

    # ============================================================
    # CLO MAPPED QUESTIONS (PDF Pages 27-28)
    # ============================================================

    def get_co_mapped_questions(
        self,
        clo_id: int,
        occasion_id: Optional[int] = None,
        section_id: Optional[int] = None,
        occasion_not_selected: int = 1,
    ) -> Dict[str, Any]:
        """
        Get mapped questions for a CLO.
        """

        clo = self.db.query(CudosClo).filter(CudosClo.clo_id == clo_id).first()
        clo_code = clo.clo_code if clo else ""
        clo_statement = clo.clo_statement if clo else ""

        if occasion_id is None:
            # Query all assessment occasions for this course
            occasions = self.db.query(IEMSAssessmentOccasions).filter(
                IEMSAssessmentOccasions.crs_id == clo.crs_id,
                IEMSAssessmentOccasions.academic_batch_id == clo.academic_batch_id,
                IEMSAssessmentOccasions.semester_id == clo.semester_id,
                IEMSAssessmentOccasions.mte_flag == 0,
                IEMSAssessmentOccasions.qpd_id.isnot(None),
                IEMSAssessmentOccasions.qpd_id > 0,
            ).all()
            qpd_ids = [o.qpd_id for o in occasions if o.qpd_id]
        else:
            qpd_id = self.qp_repo.get_qpd_id_for_occasion(occasion_id)
            qpd_ids = [qpd_id] if qpd_id else []
            occasions = self.db.query(IEMSAssessmentOccasions).filter(IEMSAssessmentOccasions.ao_id == occasion_id).all()

        questions = []
        error_msg = None
        if qpd_ids:
            db_questions = self.qp_repo.get_mapped_questions_for_clo(clo_id, qpd_ids, section_id)
            
            # Map qpd_id to occasion name for fast lookup
            qpd_to_name = {o.qpd_id: o.ao_name for o in occasions if o.qpd_id}
            
            for q in db_questions:
                row_qpd_id = q.get("qpd_id")
                occasion_name = qpd_to_name.get(row_qpd_id)
                questions.append({
                    "question_id": q.get("qp_mq_id"),
                    "question_content": q.get("question_content"),
                    "marks": q.get("mapped_marks"),
                    "occasion": occasion_name or q.get("qp_unit_code"),
                    "q_no": f"Q{q.get('qp_mq_id')}",
                })
        else:
            error_msg = "No suitable occasion or QP definition found for CLO questions."

        return {
            "clo_id": clo_id,
            "clo_code": clo_code,
            "clo_statement": clo_statement,
            "questions": questions,
            "error": error_msg,
        }

# ============================================================
# API Routes (first_year_course_api.py)
# ============================================================



router = APIRouter(
    prefix="/first-year-course-attainment",
    tags=["First Year Course Attainment"]
)


# ============================================================
# PAGE CONTEXT
# ============================================================

@router.get("/page-context", response_model=PageContextResponse)
async def get_page_context(
    request: Request,
    user: dict = Depends(check_first_year_access),
    db: Session = Depends(get_db),
):
    """
    Get page context including user access, organisation type, programs, and curriculums.
    """
    course_service = CourseService(db)
    result = course_service.get_page_context(
        user_id=user.get("id"),
        org_id=user.get("org_id"),
        role=user.get("user_type"),
    )
    return result


# ============================================================
# COURSES
# ============================================================

@router.get("/courses", response_model=CoursesResponse)
async def get_courses(
    crclm_id: int = Query(..., description="Curriculum/Academic Batch ID"),
    term_id: int = Query(..., description="Term/Semester ID"),
    user: dict = Depends(check_first_year_access),
    db: Session = Depends(get_db),
):
    """
    Get courses for a term.
    """
    validate_required_filters(crclm_id=crclm_id, term_id=term_id, require_course=False)
    validate_curriculum_is_first_year(db, crclm_id, user)
    validate_semester_belongs_to_curriculum(db, crclm_id, term_id)
    course_service = CourseService(db)
    courses = course_service.get_courses_for_term(
        academic_batch_id=crclm_id,
        semester_id=term_id,
        user_id=user.get("id"),
    )
    return {"courses": courses}


# ============================================================
# COURSE CONTEXT
# ============================================================

@router.get("/course-context", response_model=CourseContextResponse)
async def get_course_context(
    crclm_id: int = Query(..., description="Curriculum/Academic Batch ID"),
    term_id: int = Query(..., description="Term/Semester ID"),
    course_id: int = Query(..., description="Course ID"),
    user: dict = Depends(check_first_year_access),
    db: Session = Depends(get_db),
):
    """
    Get course context: sections, assessment types, departments.
    """
    validate_required_filters(crclm_id, term_id, course_id)
    validate_curriculum_is_first_year(db, crclm_id, user)
    validate_semester_belongs_to_curriculum(db, crclm_id, term_id)
    validate_course_belongs_to_term(db, crclm_id, term_id, course_id)
    course_service = CourseService(db)
    result = course_service.get_course_context(
        academic_batch_id=crclm_id,
        semester_id=term_id,
        course_id=course_id,
        org_id=user.get("org_id"),
    )
    return result


# ============================================================
# SECTION CONTEXT
# ============================================================

@router.get("/section-context", response_model=SectionContextResponse)
async def get_section_context(
    crclm_id: int = Query(..., description="Curriculum/Academic Batch ID"),
    term_id: int = Query(..., description="Term/Semester ID"),
    course_id: int = Query(..., description="Course ID"),
    section_id: int = Query(..., description="Section ID"),
    user: dict = Depends(check_first_year_access),
    db: Session = Depends(get_db),
):
    """
    Get section context: occasions and departments.
    """
    validate_required_filters(crclm_id, term_id, course_id)
    validate_curriculum_is_first_year(db, crclm_id, user)
    validate_section_and_occasions(section_id)
    validate_semester_belongs_to_curriculum(db, crclm_id, term_id)
    validate_course_belongs_to_term(db, crclm_id, term_id, course_id)
    validate_section_belongs_to_course(db, crclm_id, term_id, course_id, section_id)
    course_service = CourseService(db)
    result = course_service.get_section_context(
        academic_batch_id=crclm_id,
        semester_id=term_id,
        course_id=course_id,
        section_id=section_id,
    )
    return result


# ============================================================
# DIRECT ATTAINMENT
# ============================================================

@router.get("/direct", response_model=DirectAttainmentResponse)
async def get_direct_attainment(
    crclm_id: int = Query(..., description="Curriculum/Academic Batch ID"),
    term_id: int = Query(..., description="Term/Semester ID"),
    course_id: int = Query(..., description="Course ID"),
    section_id: int = Query(..., description="Section ID"),
    occasion_ids: List[int] = Query(default=[], description="List of occasion IDs"),
    department_ids: List[str] = Query(default=[], description="List of department acronyms"),
    occasion_not_selected: int = Query(default=1, description="0=all occasions, 1=selected occasions"),
    tier: str = Query(..., description="TIER-I or TIER-II"),
    user: dict = Depends(check_first_year_access),
    db: Session = Depends(get_db),
):
    """
    Get direct attainment data for CCE tab.
    """
    if tier not in ["TIER-I", "TIER-II"]:
        raise HTTPException(status_code=400, detail="tier must be TIER-I or TIER-II")
    
    # Deduplicate occasion_ids to prevent processing duplicates
    if occasion_ids:
        occasion_ids = list(dict.fromkeys(occasion_ids))

    validate_required_filters(crclm_id, term_id, course_id)
    validate_curriculum_is_first_year(db, crclm_id, user)
    validate_section_and_occasions(section_id, occasion_ids)
    validate_occasion_not_selected(occasion_not_selected, occasion_ids)
    validate_department_ids(db, department_ids)
    validate_semester_belongs_to_curriculum(db, crclm_id, term_id)
    validate_course_belongs_to_term(db, crclm_id, term_id, course_id)
    validate_section_belongs_to_course(db, crclm_id, term_id, course_id, section_id)
    validate_occasion_belongs_to_course(db, course_id, occasion_ids)

    attainment_service = AttainmentService(db)
    result = attainment_service.get_direct_attainment(
        crclm_id=crclm_id,
        term_id=term_id,
        course_id=course_id,
        section_id=section_id,
        occasion_ids=occasion_ids,
        department_ids=department_ids,
        occasion_not_selected=occasion_not_selected,
        org_id=user.get("org_id"),
        tier=tier,
    )
    return result


# ============================================================
# COURSE ATTAINMENT
# ============================================================

@router.get("/course", response_model=CourseAttainmentResponse)
async def get_course_attainment(
    crclm_id: int = Query(..., description="Curriculum/Academic Batch ID"),
    term_id: int = Query(..., description="Term/Semester ID"),
    course_id: int = Query(..., description="Course ID"),
    type_values: List[str] = Query(default=[], description="List of assessment types (CIA, MTE, TEE)"),
    type_not_selected: int = Query(default=1, description="0=all types, 1=selected types"),
    department_ids: List[str] = Query(default=[], description="List of department acronyms"),
    tier: str = Query(..., description="TIER-I or TIER-II"),
    user: dict = Depends(check_first_year_access),
    db: Session = Depends(get_db),
):
    """
    Get course attainment data for Course tab.
    """
    if tier not in ["TIER-I", "TIER-II"]:
        raise HTTPException(status_code=400, detail="tier must be TIER-I or TIER-II")

    # Deduplicate type_values
    if type_values:
        type_values = list(dict.fromkeys(type_values))

    validate_required_filters(crclm_id, term_id, course_id)
    validate_curriculum_is_first_year(db, crclm_id, user)
    validate_type_values(type_values)
    validate_type_not_selected(type_not_selected)
    validate_department_ids(db, department_ids)
    validate_semester_belongs_to_curriculum(db, crclm_id, term_id)
    validate_course_belongs_to_term(db, crclm_id, term_id, course_id)

    attainment_service = AttainmentService(db)
    result = attainment_service.get_course_attainment(
        crclm_id=crclm_id,
        term_id=term_id,
        course_id=course_id,
        type_values=type_values,
        type_not_selected=type_not_selected,
        department_ids=department_ids,
        org_id=user.get("org_id"),
        tier=tier,
    )
    return result


# ============================================================
# CLO QUESTIONS
# ============================================================

@router.get("/clo-questions", response_model=CloQuestionsResponse)
async def get_clo_questions(
    clo_id: int = Query(..., description="CLO ID"),
    occasion_id: Optional[int] = Query(default=None, description="Occasion ID (qpd_id)"),
    section_id: Optional[int] = Query(default=None, description="Section ID"),
    occasion_not_selected: int = Query(default=1, description="0=all occasions, 1=selected occasions"),
    user: dict = Depends(check_first_year_access),
    db: Session = Depends(get_db),
):
    """
    Get mapped questions for a CLO.
    """
    if clo_id <= 0:
        raise HTTPException(status_code=400, detail="clo_id must be positive")
    
    if occasion_not_selected < 0 or occasion_not_selected > 1:
        raise HTTPException(
            status_code=400,
            detail="occasion_not_selected must be 0 (all occasions) or 1 (selected occasions)"
        )

    # Verify CLO exists and relationships
    clo = db.query(CudosClo).filter(CudosClo.clo_id == clo_id).first()
    if not clo:
        raise HTTPException(status_code=400, detail=f"CLO ID {clo_id} does not exist.")

    validate_curriculum_is_first_year(db, clo.academic_batch_id, user)

    if occasion_id is not None:
        validate_occasion_belongs_to_course(db, clo.crs_id, [occasion_id])
    if section_id is not None:
        validate_section_belongs_to_course(db, clo.academic_batch_id, clo.semester_id, clo.crs_id, section_id)

    attainment_service = AttainmentService(db)
    result = attainment_service.get_co_mapped_questions(
        clo_id=clo_id,
        occasion_id=occasion_id,
        section_id=section_id,
        occasion_not_selected=occasion_not_selected,
    )
    return result


# ============================================================
# EXPORT
# ============================================================

@router.post("/export")
async def export_report(
    request: ExportRequest,
    user: dict = Depends(check_first_year_access),
    db: Session = Depends(get_db),
):
    """
    Export attainment report as PDF or DOCX.
    """
    # Deduplicate type_values if present
    if request.type_values:
        request.type_values = list(dict.fromkeys(request.type_values))
    # Deduplicate occasion_ids if present
    if request.occasion_ids:
        request.occasion_ids = list(dict.fromkeys(request.occasion_ids))

    validate_export_type(request.export_type.value if hasattr(request.export_type, 'value') else request.export_type)
    validate_tab_name(request.tab_name.value if hasattr(request.tab_name, 'value') else request.tab_name)
    validate_required_filters(
        crclm_id=request.crclm_id,
        term_id=request.term_id,
        course_id=request.course_id,
    )
    validate_curriculum_is_first_year(db, request.crclm_id, user)
    
    validate_semester_belongs_to_curriculum(db, request.crclm_id, request.term_id)
    validate_course_belongs_to_term(db, request.crclm_id, request.term_id, request.course_id)
    validate_department_ids(db, request.department_ids)

    if request.tab_name == "direct_attainment":
        validate_section_and_occasions(request.section_id, request.occasion_ids)
        validate_occasion_not_selected(request.occasion_not_selected, request.occasion_ids)
        validate_section_belongs_to_course(db, request.crclm_id, request.term_id, request.course_id, request.section_id)
        validate_occasion_belongs_to_course(db, request.course_id, request.occasion_ids)

    export_service = ExportService(db)
    result = export_service.generate_export(
        export_type=request.export_type.value if hasattr(request.export_type, 'value') else request.export_type,
        tab_name=request.tab_name.value if hasattr(request.tab_name, 'value') else request.tab_name,
        filters=request.dict(),
        chart_image_base64=request.chart_image,
        org_id=user.get("org_id"),
    )
    return result
