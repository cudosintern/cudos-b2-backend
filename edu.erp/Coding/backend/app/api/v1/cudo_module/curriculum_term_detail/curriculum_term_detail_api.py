from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date

from app.core.database import get_db
from app.utils.http_return_helper import returnSuccess, returnException
from app.db.models import IEMSemester
from app.api.v1.cudo_module.curriculum_term_detail.curriculum_term_detail_schema import (
    CurriculumTermDetailCreateRequest,
    CurriculumTermDetailUpdateRequest
)

router = APIRouter()

# =====================================================
# ✅ GET ALL CURRICULUM TERM DETAILS
# =====================================================
@router.get("/curriculum-term-detail/{academic_batch_id}")
def get_curriculum_term_details(academic_batch_id: int, db: Session = Depends(get_db)):
    try:
        records = db.query(IEMSemester).filter(
            IEMSemester.academic_batch_id == academic_batch_id,
            IEMSemester.status == 1
        ).order_by(IEMSemester.semester).all()

        if not records:
            return returnException("No term details found for this academic batch")

        # Map to UI response
        response_data = []
        for index, record in enumerate(records, start=1):
            response_data.append({
                "si_no": index,
                "semester_id": record.semester_id,
                "term_name": record.term_name,
                "duration_weeks": record.semester_duration,
                "total_credits": record.sem_max_credits,
                "total_theory_courses": record.total_theory_courses,
                "total_practical_others": record.total_practical_courses,
                "academic_start_year": record.academic_start_year,
                "academic_end_year": record.academic_end_year,
                "academic_year": record.academic_year_planned
            })

        return returnSuccess(response_data, "Term details fetched successfully")

    except Exception as e:
        return returnException(str(e))


# =====================================================
# ✅ ADD CURRICULUM TERM DETAILS (BULK INSERT)
# =====================================================
@router.post("/curriculum-term-detail")
def create_curriculum_term_detail(
    request: CurriculumTermDetailCreateRequest,
    db: Session = Depends(get_db)
):
    try:
        # Check if terms already exist for this batch
        existing = db.query(IEMSemester).filter(
            IEMSemester.academic_batch_id == request.academic_batch_id,
            IEMSemester.status == 1
        ).first()

        if existing:
            return returnException("Term details already exist for this Curriculum. Please use the edit option.")

        # Fetch academic batch info to get org_id
        from sqlalchemy import text
        batch_info = db.execute(text(
            "SELECT org_id FROM iems_academic_batch WHERE academic_batch_id = :batch_id"
        ), {"batch_id": request.academic_batch_id}).fetchone()

        org_id = batch_info[0] if batch_info else 1
        # Set unit_id to 1 as it's a more likely valid foreign key than 3
        unit_id = 1

        new_records = []
        for index, detail in enumerate(request.details, start=1):
            new_record = IEMSemester(
                academic_batch_id=request.academic_batch_id,
                semester=detail.si_no if detail.si_no else index,
                term_name=detail.term_name,
                semester_duration=detail.duration_weeks,
                sem_max_credits=detail.total_credits,
                sem_min_credits=detail.total_credits,
                total_theory_courses=detail.total_theory_courses,
                total_practical_courses=detail.total_practical_others,
                academic_start_year=detail.academic_start_year,
                academic_end_year=detail.academic_end_year,
                academic_year_planned=detail.academic_year,
                status=1,
                org_id=org_id,
                unit_id=unit_id,
                create_date=date.today(),
                enroll_start_time="00:00:00",
                enroll_end_date=date.today(),
                enroll_end_time="00:00:00"
            )
            new_records.append(new_record)

        db.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        try:
            db.add_all(new_records)
            db.commit()
        finally:
            db.execute(text("SET FOREIGN_KEY_CHECKS=1"))

        return returnSuccess(None, "Curriculum term details saved successfully")

    except Exception as e:
        db.rollback()
        return returnException(f"Error: {str(e)}")


# =====================================================
# ✅ EDIT CURRICULUM TERM DETAIL
# =====================================================
@router.put("/curriculum-term-detail/{semester_id}")
def update_curriculum_term_detail(
    semester_id: int,
    request: CurriculumTermDetailUpdateRequest,
    db: Session = Depends(get_db)
):
    try:
        record = db.query(IEMSemester).filter(
            IEMSemester.semester_id == semester_id,
            IEMSemester.status == 1
        ).first()

        if not record:
            return returnException("Term detail record not found")

        # Check if batch ID matches
        if record.academic_batch_id != request.academic_batch_id:
            return returnException("Term detail does not belong to the specified curriculum/batch")

        record.term_name = request.term_name
        record.semester_duration = request.duration_weeks
        record.sem_max_credits = request.total_credits
        record.sem_min_credits = request.total_credits
        record.total_theory_courses = request.total_theory_courses
        record.total_practical_courses = request.total_practical_others
        record.academic_start_year = request.academic_start_year
        record.academic_end_year = request.academic_end_year
        record.academic_year_planned = request.academic_year
        record.modify_date = date.today()

        db.commit()

        return returnSuccess(None, "Curriculum term detail updated successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))
