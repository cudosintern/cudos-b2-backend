from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, date
from app.db.models import IEMSUsers
from app.core.database import get_db
from app.utils.http_return_helper import returnSuccess, returnException

from app.db.models import (
    IEMSDepartment,
    IEMProgramType,
    IEMProgram,
    IEMSAcademicBatch,
    MasterTypeDetails,
    CudosMyWorkLoad,
    IEMSemester
)

from .schema import FacultyWorkloadSave

router = APIRouter()

@router.get("/dropdowns/{user_id}")
def get_dropdowns(user_id: int, db: Session = Depends(get_db)):
    try:
        user = db.query(IEMSUsers).filter(
            IEMSUsers.id == user_id
        ).first()

        if not user:
            return returnException("User not found")

        user_dept_id = (
            user.base_dept_id
            if user.base_dept_id
            else user.user_dept_id
        )

        print("USER ID:", user_id)
        print("USER_DEPT_ID:", user.user_dept_id)
        print("BASE_DEPT_ID:", user.base_dept_id)

        departments = db.query(IEMSDepartment).all()
        program_types = db.query(IEMProgramType).all()
        programs = db.query(IEMProgram).all()
        years = db.query(IEMSAcademicBatch.academic_year).all()

        work_types = db.query(MasterTypeDetails).filter(
            MasterTypeDetails.master_type_id == 36
        ).all()

        program_categories = db.query(MasterTypeDetails).filter(
            MasterTypeDetails.master_type_id == 16
        ).all()

        semesters = db.query(IEMSemester).all()

        return returnSuccess({
            "user_dept_id": user_dept_id,

            "departments": [{"id": d.dept_id, "name": d.dept_name} for d in departments],
            "program_types": [{"id": p.pgmtype_id, "name": p.pgmtype_name} for p in program_types],
            "programs": [
                {"id": p.pgm_id, "name": p.pgm_title, "dept_id": p.dept_id}
                for p in programs
            ],
            "years": [
                {"year": str(y.academic_year).split("-")[0] if y.academic_year else ""}
                for y in years
            ],
            "work_types": [{"id": w.mt_details_id, "name": w.mt_details_name} for w in work_types],
            "program_categories": [{"id": c.mt_details_id, "name": c.mt_details_name} for c in program_categories],
            "semesters": [
                {"id": s.semester_id, "name": f"{s.semester} - Semester"}
                for s in semesters
            ]
        })

    except Exception as e:
        return returnException(str(e))

# -----------------------------
# FORMAT YEAR
# -----------------------------
def format_academic_year(date_value):
    if not date_value:
        return ""

    try:
        # If already date
        if isinstance(date_value, date):
            year = date_value.year

        # If string → try parsing safely
        elif isinstance(date_value, str):
            try:
                parsed = datetime.strptime(date_value, "%Y-%m-%d")
            except:
                parsed = datetime.fromisoformat(date_value)

            year = parsed.year

        else:
            return ""

        return f"{year}-{year + 1}"

    except Exception as e:
        print("FORMAT YEAR ERROR:", e, date_value)
        return ""

# -----------------------------
# PARSE YEAR (for saving to DB)
# -----------------------------
def parse_academic_year(year_str):
    if not year_str:
        return None

    try:
        # handle "2023-2024"
        if "-" in year_str:
            year_str = year_str.split("-")[0]

        return date(int(year_str), 1, 1)

    except Exception as e:
        print("PARSE YEAR ERROR:", e, year_str)
        return None

# -----------------------------
# LIST API
# -----------------------------
@router.get("/list/{user_id}")
def get_list(user_id: int, db: Session = Depends(get_db)):
    try:
        rows = (
            db.query(
                CudosMyWorkLoad,
                IEMSDepartment.dept_name,
                IEMProgramType.pgmtype_name,
                IEMProgram.pgm_title,
                MasterTypeDetails.mt_details_name.label("category_name"),
                IEMSemester.semester.label("semester_name")
            )
            .join(IEMSDepartment, CudosMyWorkLoad.dept_id == IEMSDepartment.dept_id)
            .join(IEMProgramType, CudosMyWorkLoad.program_type == IEMProgramType.pgmtype_id)
            .join(IEMProgram, CudosMyWorkLoad.program == IEMProgram.pgm_id)
            .outerjoin(MasterTypeDetails, CudosMyWorkLoad.program_category == MasterTypeDetails.mt_details_id)
            .outerjoin(IEMSemester, CudosMyWorkLoad.year == IEMSemester.semester_id)
            .filter(CudosMyWorkLoad.user_id == user_id)
            .all()
        )

        result = []

        for (
            row,
            dept_name,
            pgmtype_name,
            program_name,
            category_name,
            semester_name
        ) in rows:

            result.append({
                "my_wid": row.my_wid,

                # IDs (for edit)
                "dept_id": row.dept_id,
                "program_type": row.program_type,
                "program_id": row.program,
                "category_id": row.program_category,
                "semester_id": row.year,
                "work_type": row.work_type,   # ✅ IMPORTANT (ID)

                # Display values
                "school": dept_name,
                "programType": pgmtype_name,
                "program": program_name,
                "category": category_name or "",
                "semester": f"{semester_name} - Semester" if semester_name else "",
                "workType": row.type_of_work,  # ✅ NAME (for table)

                # Academic year → ONLY YEAR STRING
                "academic_year": format_academic_year(row.accademic_year),

                "workloadPercent": row.workload_percent,
                "workloadHrs": row.workload_hours,
            })

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))


# -----------------------------
# SAVE API
# -----------------------------
@router.post("/save")
def save_data(payload: FacultyWorkloadSave, db: Session = Depends(get_db)):
    try:
        data = payload.dict()

        row = CudosMyWorkLoad(
            user_id=data["user_id"],
            dept_id=data["dept_id"],
            program_type=data["program_type"],
            program=data["program"],
            program_category=data["program_category"],
            work_type=data["work_type"],
            type_of_work=data["type_of_work"],
            workload_percent=data["workload_percent"],
            workload_hours=data["workload_hours"],
            accademic_year=parse_academic_year(data["academic_year"]),
            year = data["semester"],
            created_by=data["user_id"],
            created_date=datetime.now()
        )

        db.add(row)
        db.commit()

        return returnSuccess("Saved Successfully")

    except Exception as e:
        return returnException(str(e))


# -----------------------------
# UPDATE API
# -----------------------------
@router.put("/update/{id}")
def update_data(id: int, payload: FacultyWorkloadSave, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosMyWorkLoad).filter(
            CudosMyWorkLoad.my_wid == id
        ).first()

        data = payload.dict()

        row.dept_id = data["dept_id"]
        row.program_type = data["program_type"]
        row.program = data["program"]
        row.program_category = data["program_category"]
        row.work_type = data["work_type"]
        row.type_of_work = data["type_of_work"]
        row.workload_percent = data["workload_percent"]
        row.workload_hours = data["workload_hours"]
        row.accademic_year = parse_academic_year(data["academic_year"])
        row.year = data["semester"]

        row.modified_by = data["user_id"]
        row.modified_date = datetime.now()

        db.commit()

        return returnSuccess("Updated Successfully")

    except Exception as e:
        return returnException(str(e))


# -----------------------------
# DELETE API
# -----------------------------
@router.delete("/delete/{id}")
def delete_data(id: int, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosMyWorkLoad).filter(
            CudosMyWorkLoad.my_wid == id
        ).first()

        db.delete(row)
        db.commit()

        return returnSuccess("Deleted Successfully")

    except Exception as e:
        return returnException(str(e))