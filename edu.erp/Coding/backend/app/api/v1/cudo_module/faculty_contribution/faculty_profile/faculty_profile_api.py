from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from fastapi import UploadFile, File, Form
import os
import shutil
import uuid
from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException
from app.db.models import MasterTypeDetails
from app.db.models import CudosUserDesignation
from app.db.models import (
    IEMSUsers,
    CudosUserDesignationList,
    CudosFacultyPhdGuidance,
    CudosUploadUserDataFiles
)
from app.db.models import CudosMyQualification
from datetime import datetime
from .schema import FacultyProfileSave
from app.db.models import IEMSDepartment
router = APIRouter() 


@router.get("/master-values")
def get_master_values(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        master_ids = [50, 19, 17, 10, 56]

        data = db.query(MasterTypeDetails).filter(
            MasterTypeDetails.master_type_id.in_(master_ids)
        ).all()

        result = {}

        for d in data:
            mtid = d.master_type_id

            if mtid not in result:
                result[mtid] = []

            result[mtid].append({
                "id": d.mt_details_id,
                "name": d.mt_details_name
            })

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))

@router.get("/designation-list")
def get_designation_list(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        data = db.query(CudosUserDesignation).all()

        result = [
            {
                "id": d.designation_id,   # ✅ correct column
                "name": d.designation_name
            }
            for d in data
        ]

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))
@router.post("/upload-image")
def upload_profile_image(
    user_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        folder = "uploads/profile"
        os.makedirs(folder, exist_ok=True)

        ext = file.filename.split(".")[-1]
        filename = f"user_{user_id}.{ext}"
        filepath = f"{folder}/{filename}"

        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        user = db.query(IEMSUsers).filter(IEMSUsers.id == user_id).first()

        if user:
            user.user_pic = filename
            db.commit()

        return returnSuccess({
            "filename": filename,
            "url": f"http://localhost:8000/uploads/profile/{filename}"
        })

    except Exception as e:
        return returnException(str(e))

@router.post("/save-full")
def save_full_faculty(
    data: FacultyProfileSave,
    db: Session = Depends(get_db)
):
    try:
        print("PAYLOAD:", data.dict())

        user = db.query(IEMSUsers).filter(IEMSUsers.id == data.id).first()

        if not user:
            return returnException("User not found")

        # ================= UPDATE iems_users =================
        logged_user_id = data.id

        user.modified_by = logged_user_id
        user.title = data.title
        user.first_name = data.first_name
        user.last_name = data.last_name
        user.email = data.email
        user.mobile = data.mobile
        user.aadhar_number = data.aadhar_number
        user.DOB = data.DOB

        user.present_address = data.present_address
        user.permanent_address = data.permanent_address
        user.user_website = data.user_website
        user.blood_group = data.blood_group

        user.emp_no = data.emp_no
        user.faculty_type = data.faculty_type
        user.year_of_joining = data.year_of_joining
        user.resign_date = data.resign_date

        user.teach_experiance = data.teach_experiance
        user.indurtrial_experiance = data.indurtrial_experiance
        user.user_experience = data.user_experience

        user.faculty_serving = data.faculty_serving
        user.designation_id = data.designation

        user.salary_pay = data.salary_pay if data.salary_pay is not None else 0
        user.last_promotion = data.last_promotion
        user.retirement_date = data.retirement_date

        user.remarks = data.remarks
        user.responsibilities = data.responsibilities

        user.heighest_qualification = data.heighest_qualification
        user.research_interrest = data.research_interrest
        user.user_specialization = data.user_specialization
        user.skills = data.skills

        user.phd_from = data.phd_from
        user.superviser = data.superviser
        user.phd_topic = data.phd_topic
        user.phd_url = data.phd_url
        user.phd_status = data.phd_status

        user.registration_year = data.registration_year
        user.phd_assessment_year = data.phd_assessment_year
        user.user_dept_id = data.user_dept_id
        user.guidance_within_org = data.guidance_within_org
        user.guidance_outside_org = data.guidance_outside_org
        user.faculty_mode = data.faculty_mode
        user.base_dept_id = data.base_dept_id   # ✅ FIX

        user.university = data.university       # ✅ FIX

        user.user_qualification = data.user_qualification   # ✅ FIX

        user.phd_status_data = data.phd_status_data   # ✅ FIX

        user.modified_by = logged_user_id
        user.modify_date = datetime.now()

        # ================= INSERT INTO cudos_user_designation_list =================
        current_year = datetime.now().year

        existing = db.query(CudosUserDesignationList).filter(
            CudosUserDesignationList.user_id == data.id,
            CudosUserDesignationList.dept_id == data.base_dept_id,
            CudosUserDesignationList.designation == data.designation,
            CudosUserDesignationList.year == current_year
        ).first()

        if not existing:
            new_row = CudosUserDesignationList(
                user_id=data.id,
                dept_id=data.base_dept_id,
                designation=data.designation,
                year=current_year,
                created_by=logged_user_id,
                modified_by=logged_user_id,
                created_date=datetime.now(),
                modified_date=datetime.now()
            )

            db.add(new_row)

        # ================= SAVE ALL =================
        db.commit()

        return returnSuccess("Saved Successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e)) 

@router.get("/details/{user_id}")
def get_faculty_details(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        user = db.query(IEMSUsers).filter(IEMSUsers.id == user_id).first()

        if not user:
            return returnException("User not found")

        return returnSuccess({
            "title": user.title,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "mobile": user.mobile,
            "aadhaar": user.aadhar_number,
            "dob": user.DOB,

            "present_address": user.present_address,
            "permanent_address": user.permanent_address,
            "website": user.user_website,
            "blood_group": user.blood_group,

           "employee_no": user.emp_no,
           "faculty_type": user.faculty_type,
           "year_of_joining": user.year_of_joining,
           "resign_date": user.resign_date,
           "teach_experiance": user.teach_experiance,
           "indurtrial_experiance": user.indurtrial_experiance,
           "user_experience": user.user_experience,

            "faculty_serving": user.faculty_serving,
            "designation": user.designation_id,

            "salary": user.salary_pay,
            "last_promotion": user.last_promotion,
            "retirement_date": user.retirement_date,

            "remarks": user.remarks,
            "responsibilities": user.responsibilities,

            "highest_qualification": user.heighest_qualification,
            "research_interest": user.research_interrest,
            "specialization": user.user_specialization,
            "skills": user.skills,

            "phd_university": user.university,
            "phd_supervisor": user.superviser,
            "phd_topic": user.phd_topic,
            "phd_url": user.phd_url,
            "phd_status": user.phd_status,

            "phd_registration_year": user.registration_year,
            "phd_year": user.phd_assessment_year,
            "university": user.university,
            "phd_inside_count": user.guidance_within_org,
            "phd_outside_count": user.guidance_outside_org,

            "faculty_mode": user.faculty_mode,
            "profile_pic": user.user_pic,
            "profile_pic_url": f"http://localhost:8000/uploads/profile/{user.user_pic}" if user.user_pic else None
        })

    except Exception as e:
        return returnException(str(e))

@router.get("/departments")
def get_departments(db: Session = Depends(get_db)):
    try:
        data = db.query(IEMSDepartment).all()

        return returnSuccess([
            {
                "id": d.dept_id,
                "name": d.dept_name
            }
            for d in data
        ])
    except Exception as e:
        return returnException(str(e))

@router.get("/designation/{user_id}")
def get_user_designation(user_id: int, db: Session = Depends(get_db)):
    try:
        data = db.query(
            CudosUserDesignationList,
            IEMSDepartment.dept_name
        ).join(
            IEMSDepartment,
            IEMSDepartment.dept_id == CudosUserDesignationList.dept_id
        ).filter(
            CudosUserDesignationList.user_id == user_id
        ).all()

        return returnSuccess([
            {
                "id": row.CudosUserDesignationList.user_designation_id,
                "department": row.dept_name,
                "designation": row.CudosUserDesignationList.designation,
                "year": row.CudosUserDesignationList.year
            }
            for row in data
        ])

    except Exception as e:
        return returnException(str(e))

@router.post("/designation/save")
def save_designation(data: dict, db: Session = Depends(get_db)):
    try:
        user_id = data["user_id"]
        dept_id = data["dept_id"]
        designation = data["designation"]
        year = data["year"]

        # 🔴 duplicate check (PHP equivalent)
        existing = db.query(CudosUserDesignationList).filter(
            CudosUserDesignationList.user_id == user_id,
            CudosUserDesignationList.year == year,
            CudosUserDesignationList.designation == designation
        ).first()

        if existing:
            return returnException("Already exists")

        new_row = CudosUserDesignationList(
            user_id=user_id,
            dept_id=dept_id,
            designation=designation,
            year=year,
            created_date=datetime.now(),
            modified_date=datetime.now()
        )

        db.add(new_row)
        db.commit()

        return returnSuccess("Saved Successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.put("/designation/update/{id}")
def update_designation(id: int, data: dict, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosUserDesignationList).filter(
            CudosUserDesignationList.user_designation_id == id
        ).first()

        if not row:
            return returnException("Not found")

        # duplicate check (excluding current row)
        existing = db.query(CudosUserDesignationList).filter(
            CudosUserDesignationList.user_id == data["user_id"],
            CudosUserDesignationList.year == data["year"],
            CudosUserDesignationList.designation == data["designation"],
            CudosUserDesignationList.user_designation_id != id
        ).first()

        if existing:
            return returnException("Already exists")

        row.dept_id = data["dept_id"]
        row.designation = data["designation"]
        row.year = data["year"]
        row.modified_date = datetime.now()

        db.commit()

        return returnSuccess("Updated Successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.delete("/designation/delete/{id}")
def delete_designation(id: int, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosUserDesignationList).filter(
            CudosUserDesignationList.user_designation_id == id
        ).first()

        if not row:
            return returnException("Not found")

        db.delete(row)
        db.commit()

        return returnSuccess("Deleted Successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.get("/phd-guidance/{user_id}")
def get_phd_guidance(user_id: int, db: Session = Depends(get_db)):
    try:
        data = db.query(
            CudosFacultyPhdGuidance,
            MasterTypeDetails.mt_details_name
        ).join(
            MasterTypeDetails,
            MasterTypeDetails.mt_details_id == CudosFacultyPhdGuidance.status
        ).filter(
            CudosFacultyPhdGuidance.guided_faculty == user_id
        ).all()

        return returnSuccess([
            {
                "id": row.CudosFacultyPhdGuidance.g_id,
                "year": row.CudosFacultyPhdGuidance.year,
                "candidate_name": row.CudosFacultyPhdGuidance.candidate_name,
                "university_name": row.CudosFacultyPhdGuidance.university_name,
                "phd_topic": row.CudosFacultyPhdGuidance.phd_topic,
                "status": row.CudosFacultyPhdGuidance.status,
                "status_name": row.mt_details_name
            }
            for row in data
        ])

    except Exception as e:
        return returnException(str(e))

@router.post("/phd-guidance/save")
def save_phd_guidance(data: dict, db: Session = Depends(get_db)):
    try:
        row = CudosFacultyPhdGuidance(
            guided_faculty=data["user_id"],
            year=data["year"],
            candidate_name=data["candidate_name"],
            university_name=data["university_name"],
            phd_topic=data["phd_topic"],
            status=int(data["status"])
        )

        db.add(row)
        db.commit()

        return returnSuccess("Saved Successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.put("/phd-guidance/update/{id}")
def update_phd_guidance(id: int, data: dict, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosFacultyPhdGuidance).filter(
            CudosFacultyPhdGuidance.g_id == id
        ).first()

        if not row:
            return returnException("Not found")

        row.year = data["year"]
        row.candidate_name = data["candidate_name"]
        row.university_name = data["university_name"]
        row.phd_topic = data["phd_topic"]
        row.status = data["status"]

        db.commit()

        return returnSuccess("Updated Successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.delete("/phd-guidance/delete/{id}")
def delete_phd_guidance(id: int, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosFacultyPhdGuidance).filter(
            CudosFacultyPhdGuidance.g_id == id
        ).first()

        if not row:
            return returnException("Not found")

        db.delete(row)
        db.commit()

        return returnSuccess("Deleted Successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.get("/qualification/{user_id}")
def get_qualification(user_id: int, db: Session = Depends(get_db)):
    try:
        data = (
            db.query(
                CudosMyQualification,
                MasterTypeDetails.mt_details_name
            )
            .select_from(CudosMyQualification)
            .outerjoin(
                MasterTypeDetails,
                MasterTypeDetails.mt_details_id == CudosMyQualification.degree
            )
            .filter(
                CudosMyQualification.user_id == user_id
            )
            .all()
        )

        result = []
        for row in data:
            qualification = row[0]
            degree_name = row[1]

            result.append({
                "id": qualification.my_qua_id,
                "degree": qualification.degree,
                "degree_name": degree_name,
                "university": qualification.university,
                "year": qualification.yog,

                # ✅ IMPORTANT
                "specialization": qualification.specialization_detl or ""
            })

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))

@router.post("/qualification/save")
def save_qualification(data: dict, db: Session = Depends(get_db)):
    try:
        row = CudosMyQualification(
            user_id=data["user_id"],
            degree=data["degree"],
            university=data["university"],
            yog=data["year"],

            # ✅ ONLY TEXT FIELD USED
            specialization=None,
            specialization_detl=data.get("specialization"),

            created_date=datetime.now(),
            modified_date=datetime.now()
        )

        db.add(row)
        db.commit()

        return returnSuccess("Saved Successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.put("/qualification/update/{id}")
def update_qualification(id: int, data: dict, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosMyQualification).filter(
            CudosMyQualification.my_qua_id == id
        ).first()

        if not row:
            return returnException("Not found")

        row.degree = data["degree"]
        row.university = data["university"]
        row.yog = data["year"]

        # ✅ FIXED (MATCH SAVE)
        row.specialization = None
        row.specialization_detl = data.get("specialization")

        row.modified_date = datetime.now()

        db.commit()

        return returnSuccess("Updated Successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))

@router.delete("/qualification/delete/{id}")
def delete_qualification(id: int, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosMyQualification).filter(
            CudosMyQualification.my_qua_id == id
        ).first()

        if not row:
            return returnException("Not found")

        db.delete(row)
        db.commit()

        return returnSuccess("Deleted Successfully")

    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.post("/qualification/upload")
def upload_qualification_file(
    user_id: int = Form(...),
    qualification_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        upload_dir = "uploads/qualification"
        os.makedirs(upload_dir, exist_ok=True)

        import uuid

        filename = f"{uuid.uuid4().hex}_{file.filename}"
        file_path = os.path.join(upload_dir, filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        new_file = CudosUploadUserDataFiles(
            user_id=user_id,
            table_ref_id=qualification_id,
            tab_ref_id="qualification",
            table_name="cudos_my_qualification",
            file_name=filename,
            actual_date=datetime.now(),
            created_date=datetime.now(),
            created_by=user_id,
            description=""
        )

        db.add(new_file)
        db.commit()

        return {
            "status": True,
            "message": "Uploaded Successfully"
        }

    except Exception as e:
        db.rollback()
        return {
            "status": False,
            "message": str(e)
        }

@router.get("/qualification/upload-list/{qualification_id}")
def get_upload_list(qualification_id: int, db: Session = Depends(get_db)):
    try:
        data = db.query(CudosUploadUserDataFiles).filter(
            CudosUploadUserDataFiles.table_ref_id == qualification_id,
            CudosUploadUserDataFiles.tab_ref_id == "qualification"
        ).all()

        result = []

        for d in data:
            result.append({
                "id": d.uload_id,   # ✅ FIXED
                "file_name": d.file_name.split("_", 1)[-1] if "_" in d.file_name else d.file_name,
                "file_url": f"http://localhost:8000/uploads/qualification/{d.file_name}",
                "description": d.description or "",
                "actual_date": str(d.actual_date)
            })

        return {
            "status": True,
            "data": result
        }

    except Exception as e:
        return {
            "status": False,
            "message": str(e)
        }

@router.delete("/qualification/upload/{id}")
def delete_upload(id: int, db: Session = Depends(get_db)):
    try:
        row = db.query(CudosUploadUserDataFiles).filter(
            CudosUploadUserDataFiles.uload_id == id
        ).first()

        if not row:
            return {"status": False, "message": "Not found"}

        # delete file from disk
        file_path = f"uploads/qualification/{row.file_name}"
        if os.path.exists(file_path):
            os.remove(file_path)

        db.delete(row)
        db.commit()

        return {"status": True, "message": "Deleted Successfully"}

    except Exception as e:
        db.rollback()
        return {"status": False, "message": str(e)}

@router.put("/qualification/upload/update/{id}")
def update_upload(
    id: int,
    description: str = Form(None),
    actual_date: str = Form(None),
    db: Session = Depends(get_db)
):
    try:
        row = db.query(CudosUploadUserDataFiles).filter(
            CudosUploadUserDataFiles.uload_id == id
        ).first()

        if not row:
            return {"status": False, "message": "Not found"}

        if description is not None:
            row.description = description

        if actual_date:
            try:
                row.actual_date = datetime.strptime(actual_date, "%Y-%m-%d").date()
            except:
                return {"status": False, "message": "Invalid date format"}

        db.commit()

        return {"status": True, "message": "Updated Successfully"}

    except Exception as e:
        db.rollback()
        return {"status": False, "message": str(e)}