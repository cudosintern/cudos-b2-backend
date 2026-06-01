from fastapi import APIRouter, Depends
from sqlalchemy import select, Table, MetaData
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload
from datetime import datetime

from app.core.database import get_db
from app.db.models import IEMSAcademicBatch, IEMProgram, IEMSUsers, IEMSDepartment
from sqlalchemy.orm import joinedload
from app.api.v1.cudo_module.add_curriculum.schema import (
    AcademicBatchCreate,
    AcademicBatchUpdate
)
from app.utils.http_return_helper import returnSuccess, returnException

router = APIRouter()


# =========================================================
# CREATE ACADEMIC BATCH
# =========================================================
from datetime import datetime


@router.post("/curriculum")
def add_curriculum(data: AcademicBatchCreate, db: Session = Depends(get_db)):

    program = db.query(IEMProgram).filter(
        IEMProgram.pgm_id == data.pgm_id,
        IEMProgram.status == 1
    ).first()

    if not program:
        return returnException("Invalid Program Selected")

    new_batch = IEMSAcademicBatch(
        academic_batch_code=data.academic_batch_code,
        academic_batch_desc=data.academic_batch_desc,
        academic_year=data.academic_year,
        regulation_year=data.regulation_year,
        program_duration=data.program_duration,
        dept_id=data.dept_id,
        pgm_id=data.pgm_id,
        org_id=data.org_id,
        total_credits=data.total_credits,
        lateral_entry_credits=data.lateral_entry_credits,
        grade_type=data.grade_type,
        is_tw_course=data.is_tw_course,

        start_year=data.start_year,
        end_year=data.end_year,
        total_terms=data.total_terms,
        academic_batch_owner=data.academic_batch_owner,

        cia_passing_marks=data.cia_passing_marks,
        tee_passing_marks=data.tee_passing_marks,

        import_ref_crclm_id=data.import_ref_crclm_id,
        import_type=data.import_type,

        # status=data.status,
        status=1, #default active
        created_by=data.created_by,
        create_date=datetime.now()
    )

    db.add(new_batch)
    db.commit()
    db.refresh(new_batch)

    return returnSuccess({
        "academic_batch_id": new_batch.academic_batch_id,
        "message": "Academic Batch created successfully"
    })

# =========================================================
# UPDATE ACADEMIC BATCH
# =========================================================
from datetime import datetime


@router.put("/curriculum/{academic_batch_id}")
def update_curriculum(
    academic_batch_id: int,
    data: AcademicBatchUpdate,
    db: Session = Depends(get_db)
):

    batch = db.query(IEMSAcademicBatch).filter(
        IEMSAcademicBatch.academic_batch_id == academic_batch_id
    ).first()

    if not batch:
        return returnException("Academic Batch not found")

    # 🔹 Validate Program if changed
    if data.pgm_id:
        program = db.query(IEMProgram).filter(
            IEMProgram.pgm_id == data.pgm_id,
            IEMProgram.status == 1
        ).first()

        if not program:
            return returnException("Invalid Program Selected")

    # 🔹 Validate Owner if changed
    if data.academic_batch_owner:
        owner = db.query(IEMSUsers).filter(
            IEMSUsers.id == data.academic_batch_owner,
            IEMSUsers.status == 1
        ).first()

        if not owner:
            return returnException("Invalid Academic Batch Owner")

    # 🔹 Update only provided fields
    update_data = data.dict(exclude_unset=True)

    for field, value in update_data.items():
        setattr(batch, field, value)

    batch.modify_date = datetime.now()
    batch.modified_by = data.modified_by

    db.commit()
    db.refresh(batch)

    return returnSuccess({
        "academic_batch_id": batch.academic_batch_id,
        "message": "Academic Batch updated successfully"
    })

# =========================================================
# TOGGLE STATUS
# =========================================================
@router.patch("/curriculum/{academic_batch_id}/toggle-status")
def toggle_curriculum_status(
    academic_batch_id: int,
    modified_by: int,
    db: Session = Depends(get_db)
):

    batch = db.query(IEMSAcademicBatch).filter(
        IEMSAcademicBatch.academic_batch_id == academic_batch_id
    ).first()

    if not batch:
        return returnException("Academic Batch not found")

    old_status = batch.status
    batch.status = 1 if old_status == 0 else 0
    batch.modified_by = modified_by
    batch.modify_date = datetime.now()

    db.commit()
    db.refresh(batch)

    return returnSuccess({
        "academic_batch_id": batch.academic_batch_id,
        "old_status": old_status,
        "new_status": batch.status,
        "message": "Status updated successfully"
    })


# =========================================================
# GET ALL
# =========================================================
@router.get("/curriculum")
def get_all_curriculum(db: Session = Depends(get_db)):

    batches = (
        db.query(IEMSAcademicBatch)
        .options(
            joinedload(IEMSAcademicBatch.program).joinedload(IEMProgram.department),
            joinedload(IEMSAcademicBatch.owner)
        )
        .order_by(IEMSAcademicBatch.academic_batch_id.desc())
        .all()
    )

    result = []

    for b in batches:
        result.append({
            "academic_batch_id": b.academic_batch_id,
            "academic_batch_code": b.academic_batch_code,
            "academic_batch_desc": b.academic_batch_desc,
            "academic_year": b.academic_year,
            "regulation_year": b.regulation_year,
            "start_year": b.start_year,
            "end_year": b.end_year,
            "total_terms": b.total_terms,
            "academic_batch_owner": b.academic_batch_owner,
            "program_owner_name": f"{b.owner.first_name or ''} {b.owner.last_name or ''}".strip() if b.owner else None,
            "dept_name": b.program.department.dept_name if b.program and b.program.department else None,
            "program_name": b.program.pgm_title if b.program else None,
            "cia_passing_marks": b.cia_passing_marks,
            "tee_passing_marks": b.tee_passing_marks,
            "pgm_id": b.pgm_id,
            "dept_id": b.dept_id,
            "status": b.status,
            "created_by": b.created_by,
            "create_date": b.create_date
        })

    return returnSuccess(result)


# =========================================================
# ACTIVE
# =========================================================
@router.get("/curriculum/active")
def get_active_curriculum(db: Session = Depends(get_db)):

    batches = db.query(IEMSAcademicBatch).filter(
        IEMSAcademicBatch.status == 1
    ).all()

    return returnSuccess([
        {
            "academic_batch_id": b.academic_batch_id,
            "academic_batch_code": b.academic_batch_code,
            "academic_year": b.academic_year,
            "pgm_id": b.pgm_id
        }
        for b in batches
    ])


# =========================================================
# INACTIVE
# =========================================================
@router.get("/curriculum/inactive")
def get_inactive_curriculum(db: Session = Depends(get_db)):

    batches = db.query(IEMSAcademicBatch).filter(
        IEMSAcademicBatch.status == 0
    ).all()

    return returnSuccess([
        {
            "academic_batch_id": b.academic_batch_id,
            "academic_batch_code": b.academic_batch_code,
            "academic_year": b.academic_year,
            "pgm_id": b.pgm_id
        }
        for b in batches
    ])


# =========================================================
# BY PROGRAM
# =========================================================
@router.get("/curriculum/by-program/{pgm_id}")
def get_curriculum_by_program(
    pgm_id: int,
    db: Session = Depends(get_db)
):

    batches = db.query(IEMSAcademicBatch).filter(
        IEMSAcademicBatch.pgm_id == pgm_id,
        IEMSAcademicBatch.status == 1
    ).all()

    return returnSuccess([
        {
            "academic_batch_id": b.academic_batch_id,
            "academic_batch_code": b.academic_batch_code,
            "academic_year": b.academic_year,
            "regulation_year": b.regulation_year
        }
        for b in batches
    ])


# =========================================================
# GET BY ID
# =========================================================
@router.get("/curriculum/{academic_batch_id}")
def get_curriculum_by_id(
    academic_batch_id: int,
    db: Session = Depends(get_db)
):

    b = db.query(IEMSAcademicBatch).filter(
        IEMSAcademicBatch.academic_batch_id == academic_batch_id
    ).first()

    if not b:
        return returnException("Academic Batch not found")

    return returnSuccess({
        "academic_batch_id": b.academic_batch_id,
        "academic_batch_code": b.academic_batch_code,
        "academic_batch_desc": b.academic_batch_desc,
        "academic_year": b.academic_year,
        "regulation_year": b.regulation_year,
        "program_duration": b.program_duration,
        "total_credits": b.total_credits,
        "lateral_entry_credits": b.lateral_entry_credits,
        "status": b.status
    })


# =========================================================
# PROGRAM DROPDOWN
# =========================================================
@router.get("/programs")
def get_programs_for_dropdown(db: Session = Depends(get_db)):

    programs = db.query(IEMProgram).filter(
        IEMProgram.status == 1
    ).all()

    programs_list = [
        {
            "pgm_id": p.pgm_id,
            "pgm_title": p.pgm_title
        }
        for p in programs
    ]

    return {
        "status": True,
        "message": "Completed",
        "data": programs_list,
        "programs": programs_list
    }

@router.get("/curriculum/program/{pgm_id}/owners")
def get_program_department_users(
    pgm_id: int,
    db: Session = Depends(get_db)
):
    # 1️⃣ Fetch program
    program = db.query(IEMProgram).filter(
        IEMProgram.pgm_id == pgm_id
    ).first()

    if not program:
        return returnException("Program not found")

    # 2️⃣ Get department id from program
    dept_id = program.dept_id

    # 3️⃣ Fetch users from same department
    users = db.query(IEMSUsers).filter(
        IEMSUsers.user_dept_id == dept_id,
        IEMSUsers.status == 1
    ).all()

    if not users:
        return returnException("No users found for this department")

    # 4️⃣ Return for dropdown
    return returnSuccess([
        {
            "user_id": u.id,
            "user_name": f"{u.first_name or ''} {u.last_name or ''}".strip()
        }
        for u in users
    ])