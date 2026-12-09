from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.db.models import IEMSemester

from app.api.v1.cudo_module.attainment.mte_co_attainment.schema.mte_schema import (
    CurriculumResponse,
    TermResponse,
    CourseResponse,
    OccasionResponse,
    AttainmentLevelResponse,
    MTECalculateRequest,
    MTECalculationResponse,
    MappedQuestionResponse,
    DrilldownResponse,
    MTEFinalizeRequest,
    MTEFinalizeResponse,
    MTEExportRequest,
)

from app.api.v1.cudo_module.attainment.mte_co_attainment.service.mte_service import (
    MTEService
)
from app.api.v1.cudo_module.attainment.mte_co_attainment.repository.mte_repository import (
    MTERepository
)

router = APIRouter(
    prefix="/mte-co-attainment",
    tags=["MTE CO Attainment"]
)

MTE_ALLOWED_ROLES = {"admin", "chairman", "program_owner", "course_owner"}


def _enforce_mte_access(
    db: Session,
    current_user: dict,
    curriculum_id: Optional[int] = None,
    course_id: Optional[int] = None,
) -> str:
    user_role = MTERepository.resolve_mte_user_role(
        db=db,
        user_id=current_user.get("user_id", 1),
        super_admin=bool(current_user.get("super_admin")),
        curriculum_id=curriculum_id,
        course_id=course_id,
    )
    if not user_role or user_role not in MTE_ALLOWED_ROLES:
        raise HTTPException(
            status_code=403,
            detail="Access denied. MTE CO attainment is not available for this user role.",
        )
    return user_role


# ======================================
# CURRICULA DROPDOWN
# ======================================
@router.get("/curricula", response_model=List[CurriculumResponse])
def get_curricula(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    _enforce_mte_access(db, current_user)
    org_id = current_user.get("org_id", 1)
    return MTEService.get_curricula(db, org_id)


# ======================================
# TERMS DROPDOWN
# ======================================
@router.get("/terms", response_model=List[TermResponse])
def get_terms(
    curriculum_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    _enforce_mte_access(db, current_user, curriculum_id=curriculum_id)
    return MTEService.get_terms(db, curriculum_id)


# ======================================
# COURSE DROPDOWN
# ======================================
@router.get("/courses", response_model=List[CourseResponse])
def get_courses(
    term_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    sems = db.query(IEMSemester).filter(IEMSemester.semester_id == term_id).first()
    curriculum_id = sems.academic_batch_id if sems else None
    user_role = _enforce_mte_access(db, current_user, curriculum_id=curriculum_id)
    user_id = current_user.get("user_id", 1)
    return MTEService.get_courses(
        db=db,
        term_id=term_id,
        user_id=user_id,
        user_role=user_role
    )


# ======================================
# MTE OCCASIONS
# ======================================
@router.get("/occasions", response_model=List[OccasionResponse])
def get_occasions(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    course_id: int = Query(...),
    section_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    _enforce_mte_access(db, current_user, curriculum_id=curriculum_id, course_id=course_id)
    return MTEService.get_mte_occasions(
        db=db,
        curriculum_id=curriculum_id,
        term_id=term_id,
        course_id=course_id,
        section_id=section_id
    )


# ======================================
# COURSE LEVELS
# ======================================
@router.get("/course-levels", response_model=List[AttainmentLevelResponse])
def get_course_levels(
    course_id: int = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    _enforce_mte_access(db, current_user, course_id=course_id)
    return MTEService.get_course_levels(db, course_id)


# ======================================
# CALCULATE MTE
# ======================================
@router.post("/calculate", response_model=MTECalculationResponse)
def calculate_mte(
    request: MTECalculateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    _enforce_mte_access(
        db,
        current_user,
        curriculum_id=request.curriculum_id,
        course_id=request.course_id,
    )
    user_id = current_user.get("user_id", 1)
    return MTEService.calculate_mte(
        db=db,
        curriculum_id=request.curriculum_id,
        term_id=request.term_id,
        course_id=request.course_id,
        section_id=request.section_id,
        selected_occasion_ids=request.selected_occasion_ids,
        user_id=user_id
    )


# ======================================
# MAPPED QUESTIONS MODAL
# ======================================
@router.get("/co/{clo_id}/questions", response_model=List[MappedQuestionResponse])
def get_mapped_questions(
    clo_id: int,
    course_id: int = Query(...),
    selected_occasion_ids: str = Query(...),
    section_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    _enforce_mte_access(db, current_user, course_id=course_id)
    try:
        occasion_ids = [int(x.strip()) for x in selected_occasion_ids.split(",") if x.strip()]
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid selected_occasion_ids format. Must be comma separated integers."
        )
    return MTEService.get_mapped_questions(
        db=db,
        clo_id=clo_id,
        course_id=course_id,
        selected_occasion_ids=occasion_ids,
        section_id=section_id
    )


# ======================================
# CO DRILLDOWN MODAL
# ======================================
@router.get("/co/{clo_id}/drilldown", response_model=List[DrilldownResponse])
def get_co_drilldown(
    clo_id: int,
    course_id: int = Query(...),
    selected_occasion_ids: str = Query(...),
    section_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    _enforce_mte_access(db, current_user, course_id=course_id)
    try:
        occasion_ids = [int(x.strip()) for x in selected_occasion_ids.split(",") if x.strip()]
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid selected_occasion_ids format. Must be comma separated integers."
        )
    return MTEService.get_co_drilldown(
        db=db,
        clo_id=clo_id,
        course_id=course_id,
        selected_occasion_ids=occasion_ids,
        section_id=section_id
    )


# ======================================
# FINALIZE MTE
# ======================================
@router.post("/finalize", response_model=MTEFinalizeResponse)
def finalize_mte(
    request: MTEFinalizeRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    _enforce_mte_access(
        db,
        current_user,
        curriculum_id=request.curriculum_id,
        course_id=request.course_id,
    )
    user_id = current_user.get("user_id", 1)
    return MTEService.finalize_mte(
        db=db,
        curriculum_id=request.curriculum_id,
        term_id=request.term_id,
        course_id=request.course_id,
        section_id=request.section_id,
        selected_occasion_ids=request.selected_occasion_ids,
        user_id=user_id
    )


# ======================================
# FINALIZED DATA
# ======================================
@router.get("/finalized")
def get_finalized_mte(
    curriculum_id: int = Query(...),
    term_id: int = Query(...),
    course_id: int = Query(...),
    section_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    _enforce_mte_access(db, current_user, curriculum_id=curriculum_id, course_id=course_id)
    return MTEService.get_finalized_mte(
        db=db,
        curriculum_id=curriculum_id,
        term_id=term_id,
        course_id=course_id,
        section_id=section_id
    )


# ======================================
# REPORT EXPORT
# ======================================
@router.post("/export")
def export_report(
    request: MTEExportRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    _enforce_mte_access(
        db,
        current_user,
        curriculum_id=request.curriculum_id,
        course_id=request.course_id,
    )
    return MTEService.export_report_new(
        db=db,
        request=request
    )
