from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from datetime import datetime
from typing import Optional, List

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.db.models import *
from app.utils.http_return_helper import returnSuccess, returnException
from app.api.v1.cudo_module.assessments.manage_cia_occasion.schema import (
    CreateMainOccasionSchema, UpdateMainOccasionSchema, 
    CreateAOSchema, UpdateAOSchema, ImportOccasionSchema,
    CiaFinalizeSchema
)



router = APIRouter()


# ==============================
# FETCH DROPDOWNS
# ==============================

@router.get("/ao-methods")
def get_ao_methods(db: Session = Depends(get_db)):
    return returnSuccess(db.query(AOMethod).all())


@router.get("/assessment-types")
def get_assessment_types(db: Session = Depends(get_db)):
    try:
        items = (
            db.query(MasterTypeDetails)
            .filter(MasterTypeDetails.master_type_id == 1)
            .all()
        )
        result = [
            {
                "assessment_type_id": item.mt_details_id,
                "assessment_type_name": item.mt_details_name,
            }
            for item in items
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/co")
def get_co(course_id: int, db: Session = Depends(get_db)):
    return returnSuccess(
        db.query(CudosClo).filter(CudosClo.crs_id == course_id).all()
    )


@router.get("/cia-occasion-types")
def get_cia_occasion_types(db: Session = Depends(get_db)):
    try:
        items = db.query(OrgMainOccasionType).all()
        result = [
            {
                "cia_occasion_type_id": item.mot_id,
                "cia_occasion_type_code": item.mot_name,
            }
            for item in items
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))

@router.get("/sub-occasion-types")
def get_sub_occasion_types(
    mot_id: int = Query(..., description="Main Occasion Type ID is required"),
    course_id: Optional[int] = Query(None),
    section_id: Optional[int] = Query(None),
    current_ao_id: Optional[int] = Query(None, description="Current AO ID being edited - its sot_id will remain available"),
    db: Session = Depends(get_db)
):
    try:
        query = db.query(OrgSubOccasionType).filter(OrgSubOccasionType.mot_id == mot_id)
        
        if course_id is not None:
            # Filter out sub occasions already used for this course (any section)
            # Since assessments are replicated across all sections, exclude course-wide
            subquery = db.query(IEMSAssessmentOccasions.sot_id).filter(
                IEMSAssessmentOccasions.crs_id == course_id,
                IEMSAssessmentOccasions.status == 1,
                IEMSAssessmentOccasions.sot_id != None
            )
            # If section_id is provided and non-zero, filter by that specific section only
            if section_id is not None and section_id != 0:
                subquery = subquery.filter(IEMSAssessmentOccasions.section_id == section_id)
            # Exclude current record's ao_id from the "used" list (for edit mode)
            if current_ao_id is not None:
                subquery = subquery.filter(IEMSAssessmentOccasions.ao_id != current_ao_id)

            used_sot_ids = [r[0] for r in subquery.all()]
            if used_sot_ids:
                query = query.filter(~OrgSubOccasionType.sot_id.in_(used_sot_ids))

        items = query.all()
        result = [
            {
                "sub_occasion_type_id": item.sot_id,
                "sub_occasion_type_name": item.sot_name,
            }
            for item in items
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/bloom-level")
def get_bloom_levels(db: Session = Depends(get_db)):
    return returnSuccess(
        db.query(BloomLevel).all()
    )


@router.get("/schools")
def school_dropdown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    org_id: Optional[int] = Header(None)
):
    try:
        query = db.query(IEMSDepartment)
        if org_id is not None:
            query = query.filter(or_(IEMSDepartment.org_id == org_id, IEMSDepartment.org_id == None))
        query = query.filter(IEMSDepartment.status == 1)
        items = query.order_by(IEMSDepartment.dept_name).all()

        result = [
            {"dept_id": item.dept_id, "dept_name": item.dept_name}
            for item in items
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/departments")
def departments_dropdown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    org_id: Optional[int] = Header(None)
):
    try:
        query = db.query(IEMSDepartment)
        if org_id is not None:
            query = query.filter(or_(IEMSDepartment.org_id == org_id, IEMSDepartment.org_id == None))
        query = query.filter(IEMSDepartment.status == 1)
        items = query.order_by(IEMSDepartment.dept_name).all()

        result = [
            {"dept_id": item.dept_id, "dept_name": item.dept_name}
            for item in items
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))

@router.get("/programs")
def get_programs_for_dropdown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    dept_id: int = Query(..., description="Department ID is required")
):
    try:
        programs = (
            db.query(IEMProgram)
            .filter(IEMProgram.dept_id == dept_id, IEMProgram.status == 1)
            .order_by(IEMProgram.pgm_title)
            .all()
        )

        programs_list = [
            {
                "pgm_id": p.pgm_id,
                "pgm_title": p.pgm_title
            }
            for p in programs
        ]

        return returnSuccess(programs_list)

    except Exception as e:
        return returnException(str(e))



@router.get("/curriculum")
def get_curriculum_for_dropdown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    pgm_id: int = Query(..., description="Program ID is required")
):
    try:
        batches = (
            db.query(IEMSAcademicBatch)
            .filter(IEMSAcademicBatch.pgm_id == pgm_id, IEMSAcademicBatch.status == 1)
            .order_by(IEMSAcademicBatch.academic_batch_id.desc())
            .all()
        )

        result = [
            {
                "academic_batch_id": b.academic_batch_id,
                "academic_batch_code": b.academic_batch_code
            }
            for b in batches
        ]

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))


@router.get("/terms")
def get_terms_for_dropdown(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    academic_batch_id: int = Query(..., description="Academic Batch (Curriculum) ID is required")
):
    try:
        terms = (
            db.query(IEMSemester)
            .filter(IEMSemester.academic_batch_id == academic_batch_id, IEMSemester.status == 1)
            .order_by(IEMSemester.semester)
            .all()
        )

        result = [
            {
                "semester_id": t.semester_id,
                "term_name": t.term_name
            }
            for t in terms
        ]

        return returnSuccess(result)

    except Exception as e:
        return returnException(str(e))


@router.get("/course-dropdown")
def get_course_dropdown(
    semester_id: int = Query(..., description="Semester ID is required"),
    db: Session = Depends(get_db)
):
    try:
        # Verify the term exists
        sem = db.query(IEMSemester).filter(
            IEMSemester.semester_id == semester_id,
            IEMSemester.status == 1
        ).first()
        if not sem:
            return returnException("Term not found")

        # Get distinct course IDs mapped to this semester via the mapping table
        mapped_crs_ids = (
            db.query(CudosMapCoursetoCourseInstructor.crs_id)
            .filter(CudosMapCoursetoCourseInstructor.semester_id == semester_id)
            .distinct()
            .all()
        )
        crs_id_list = [row[0] for row in mapped_crs_ids]

        if not crs_id_list:
            return returnSuccess([])

        # Fetch the course details for those IDs
        courses = (
            db.query(IEMSCourses)
            .filter(
                IEMSCourses.crs_id.in_(crs_id_list),
                IEMSCourses.status == 1
            )
            .order_by(IEMSCourses.crs_code)
            .all()
        )

        result = [
            {
                "crs_id": c.crs_id,
                "crs_code": c.crs_code,
                "crs_title": c.crs_title
            }
            for c in courses
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/sections")
def get_sections(
    semester_id: int = Query(..., description="Semester ID is required to filter sections"), 
    course_id: int = Query(..., description="Course ID is required to filter sections"),
    db: Session = Depends(get_db)
):
    try:
        query = (
            db.query(MasterTypeDetails)
            .filter(MasterTypeDetails.master_type_id == 34)
            .join(
                CudosMapCoursetoCourseInstructor,
                CudosMapCoursetoCourseInstructor.section_id == MasterTypeDetails.mt_details_id
            )
            .filter(
                CudosMapCoursetoCourseInstructor.semester_id == semester_id,
                CudosMapCoursetoCourseInstructor.crs_id == course_id
            )
            .distinct()
        )

        items = query.all()
        result = [
            {
                "section_id": item.mt_details_id,
                "section_name": item.mt_details_name,
            }
            for item in items
        ]
        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))


@router.get("/courses")
def get_courses_by_term(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    semester_id: int = Query(..., description="Semester (Term) ID from IEMSemester is required"),
    crs_id: Optional[int] = Query(None),
    section_id: Optional[int] = Query(None)
):
    try:
        # Fetch mappings for this semester
        query = (
            db.query(
                IEMSCourses,
                IEMSCourseType,
                IEMSUsers,
                MasterTypeDetails.mt_details_name,
                CudosMapCoursetoCourseInstructor.section_id
            )
            .join(
                CudosMapCoursetoCourseInstructor,
                CudosMapCoursetoCourseInstructor.crs_id == IEMSCourses.crs_id
            )
            .outerjoin(
                IEMSCourseType,
                IEMSCourses.course_type_id == IEMSCourseType.course_type_id
            )
            .outerjoin(
                IEMSUsers,
                CudosMapCoursetoCourseInstructor.course_instructor_id == IEMSUsers.id
            )
            .outerjoin(
                MasterTypeDetails,
                CudosMapCoursetoCourseInstructor.section_id == MasterTypeDetails.mt_details_id
            )
            .filter(
                CudosMapCoursetoCourseInstructor.semester_id == semester_id,
                IEMSCourses.status == 1
            )
        )

        if crs_id:
            query = query.filter(IEMSCourses.crs_id == crs_id)
        if section_id:
            query = query.filter(CudosMapCoursetoCourseInstructor.section_id == section_id)

        courses = query.order_by(IEMSCourses.crs_order).all()

        result = []
        for index, (course, course_type, instructor, section_name, row_section_id) in enumerate(courses, start=1):
            instructor_name = None
            if instructor:
                parts = [p for p in [getattr(instructor, attr, None) for attr in ['title', 'first_name', 'middle_name', 'last_name']] if p]
                instructor_name = " ".join(parts) if parts else getattr(instructor, 'username', getattr(instructor, 'user_full_name', "Unknown"))

            result.append({
                "crs_id": course.crs_id,
                "sl_no": index,
                "section": section_name,
                "section_id": row_section_id,
                "code": course.crs_code,
                "course_title": course.crs_title,
                "mode": course.crs_mode,
                "course_type": course_type.course_type_desc if course_type else None,
                "instructor": instructor_name,
                "satus": course.status,
                "see_weightage": course.see_weightage,
                "cee_weightage": course.cia_weightage
            })

        return returnSuccess(result)
    except Exception as e:
        return returnException(str(e))




# ==============================
# MAIN OCCASION APIS
# ==============================

@router.get("/main-occasion/next-slno")
def get_main_occasion_next_slno(
    course_id: int = Query(..., description="Course ID"),
    db: Session = Depends(get_db)
):
    try:
        count = db.query(CudosMapCrsMainOccasionType).filter(
            CudosMapCrsMainOccasionType.crs_id == course_id
        ).count()
        return returnSuccess({"next_sl_no": count + 1})

    except Exception as e:
        return returnException(str(e))

@router.get("/main-occasion/grid-data")
def get_main_occasion_grid(
    course_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),

    current_user: dict = Depends(get_current_user)
):
    try:
        query = db.query(
            CudosMapCrsMainOccasionType, 
            OrgMainOccasionType
        ).join(
            OrgMainOccasionType, 
            CudosMapCrsMainOccasionType.mot_id == OrgMainOccasionType.mot_id
        )
        
        if course_id:
            query = query.filter(CudosMapCrsMainOccasionType.crs_id == course_id)


        results = query.all()
        grid_data = []
        for index, (r, o_type) in enumerate(results, start=1):
            grid_data.append({
                "sl_no": index,
                "cmot_id": r.cmot_id,
                "cia_occasion_type_id": r.mot_id,
                "occasions": o_type.mot_name if o_type else None,
                "max_marks": float(r.max_mks) if r.max_mks else 0.0,
                "min_marks": float(r.min_mks) if r.min_mks else 0.0,
                "weightage": float(r.weightage) if r.weightage else 0.0,
                "edit": True,
                "delete": True
            })

        return returnSuccess(grid_data)
    except Exception as e:
        return returnException(str(e))


@router.post("/main-occasion/create")
def create_main_occasion(data: CreateMainOccasionSchema, db: Session = Depends(get_db)):
    try:
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == data.course_id).first()
        if not course:
            return returnException("Course not found")

        # Basic uniqueness check
        existing = db.query(CudosMapCrsMainOccasionType).filter(
            CudosMapCrsMainOccasionType.crs_id == data.course_id,
            CudosMapCrsMainOccasionType.mot_id == data.cia_occasion_type_id
        ).first()

        if existing:
            return returnException("This Occasion Type is already mapped for this course")

        # Sum of existing max marks for that course
        total_existing_marks = float(db.query(func.sum(CudosMapCrsMainOccasionType.max_mks)).filter(
            CudosMapCrsMainOccasionType.crs_id == data.course_id
        ).scalar() or 0)

        if total_existing_marks + data.max_marks > (course.cia_max_marks or 0):
            return returnException(f"Total Main Occasion marks ({total_existing_marks + data.max_marks}) exceeds Course CIA Max Marks ({course.cia_max_marks}) for this section.")

        # Check no_of_cia limit
        current_count = db.query(CudosMapCrsMainOccasionType).filter(
            CudosMapCrsMainOccasionType.crs_id == data.course_id
        ).count()
        if current_count >= (course.no_of_cia or 0):
            return returnException(f"Maximum of {course.no_of_cia} Main Occasions allowed for this course.")

        new_mapping = CudosMapCrsMainOccasionType(
            mot_id=data.cia_occasion_type_id,
            crs_id=data.course_id,
            max_mks=data.max_marks,
            min_mks=data.min_marks, 
            weightage=data.weightage,
            created_by=1,
            modified_by=1,
            created_date=datetime.now().date(),
            modified_date=datetime.now().date()
        )
        db.add(new_mapping)
        db.commit()

        return returnSuccess("Main Occasion Created Successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.put("/main-occasion/update/{cmot_id}")
def update_main_occasion(cmot_id: int, data: UpdateMainOccasionSchema, db: Session = Depends(get_db)):
    try:
        mapping = db.query(CudosMapCrsMainOccasionType).filter(
            CudosMapCrsMainOccasionType.cmot_id == cmot_id
        ).first()

        if not mapping:
            return returnException("Main Occasion mapping not found")

        if data.cia_occasion_type_id is not None:
            mapping.mot_id = data.cia_occasion_type_id
        if data.max_marks is not None:
            # Sum of other max marks for that course
            total_other_marks = float(db.query(func.sum(CudosMapCrsMainOccasionType.max_mks)).filter(
                CudosMapCrsMainOccasionType.crs_id == mapping.crs_id,
                CudosMapCrsMainOccasionType.cmot_id != cmot_id
            ).scalar() or 0)

            
            course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == mapping.crs_id).first()
            if course and total_other_marks + data.max_marks > (course.cia_max_marks or 0):
                return returnException(f"Total Main Occasion marks ({total_other_marks + data.max_marks}) exceeds Course CIA Max Marks ({course.cia_max_marks}) for this section.")
            
            mapping.max_mks = data.max_marks
        if data.min_marks is not None:
            mapping.min_mks = data.min_marks
        if data.weightage is not None:
            mapping.weightage = data.weightage
            
        mapping.modified_date = datetime.now().date()
        db.commit()

        return returnSuccess("Main Occasion Updated Successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.delete("/main-occasion/delete/{cmot_id}")
def delete_main_occasion(cmot_id: int, db: Session = Depends(get_db)):
    try:
        mapping = db.query(CudosMapCrsMainOccasionType).filter(
            CudosMapCrsMainOccasionType.cmot_id == cmot_id
        ).first()

        if not mapping:
            return returnException("Main Occasion mapping not found")

        db.delete(mapping)
        db.commit()

        return returnSuccess("Main Occasion Mapping Deleted Successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


# ==============================
# ASSESSMENT OCCASION (AO) APIS
# ==============================

@router.get("/assessment-occasion/next-slno")
def get_ao_next_slno(
    course_id: int = Query(..., description="Course ID"),
    section_id: int = Query(..., description="Section ID"),
    db: Session = Depends(get_db)
):
    try:
        count = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.crs_id == course_id,
            IEMSAssessmentOccasions.section_id == section_id,
            IEMSAssessmentOccasions.status == 1
        ).count()
        return returnSuccess({"next_sl_no": count + 1})

    except Exception as e:
        return returnException(str(e))


@router.get("/assessment-occasion/grid-data")
def get_assessment_occasion_grid(
    course_id: Optional[int] = Query(None),
    section_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),

    current_user: dict = Depends(get_current_user)
):
    try:
        # 1. Base Query for AOs
        query = db.query(
            IEMSAssessmentOccasions, 
            OrgMainOccasionType, 
            AOMethod, 
            MasterTypeDetails
        ).outerjoin(
            CudosMapCrsMainOccasionType, 
            IEMSAssessmentOccasions.cmot_id == CudosMapCrsMainOccasionType.cmot_id
        ).outerjoin(
            OrgMainOccasionType, 
            CudosMapCrsMainOccasionType.mot_id == OrgMainOccasionType.mot_id
        ).outerjoin(
            AOMethod, 
            IEMSAssessmentOccasions.ao_method_id == AOMethod.ao_method_id
        ).outerjoin(
            MasterTypeDetails, 
            (IEMSAssessmentOccasions.ao_type_id == MasterTypeDetails.mt_details_id) & 
            (MasterTypeDetails.master_type_id == 1)
        ).filter(
            IEMSAssessmentOccasions.status == 1
        )

        if course_id:
            course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == course_id).first()
            if course:
                query = query.filter(
                    or_(
                        IEMSAssessmentOccasions.crs_id == course_id,
                        IEMSAssessmentOccasions.crs_code == course.crs_code
                    )
                )
            else:
                query = query.filter(IEMSAssessmentOccasions.crs_id == course_id)
        
        if section_id:
            query = query.filter(IEMSAssessmentOccasions.section_id == section_id)


        results = query.all()
        grid_data = []

        for index, (ao, main_occ, method, a_type) in enumerate(results, start=1):
            
            # Fetch CO Mapping
            co_mappings_list = (
                db.query(CudosClo.clo_code)
                .join(QPMappingDefinition, CudosClo.clo_id == QPMappingDefinition.actual_mapped_id)
                .join(QPMainQuestionDefinition, QPMappingDefinition.qp_mq_id == QPMainQuestionDefinition.qp_mq_id)
                .join(QPUnitDefinition, QPMainQuestionDefinition.qp_unitd_id == QPUnitDefinition.qpd_unitd_id)
                .filter(
                    QPUnitDefinition.qpd_id == ao.qpd_id,
                    QPMappingDefinition.entity_id == 11
                ).all()
            )
            co_mapping_str = ", ".join([r[0] for r in co_mappings_list]) if co_mappings_list else "CO Mapping Pending"

            # Fetch Bloom Level Mapping
            bl_mappings_list = (
                db.query(BloomLevel.level)
                .join(QPMappingDefinition, BloomLevel.bloom_id == QPMappingDefinition.actual_mapped_id)
                .join(QPMainQuestionDefinition, QPMappingDefinition.qp_mq_id == QPMainQuestionDefinition.qp_mq_id)
                .join(QPUnitDefinition, QPMainQuestionDefinition.qp_unitd_id == QPUnitDefinition.qpd_unitd_id)
                .filter(
                    QPUnitDefinition.qpd_id == ao.qpd_id,
                    QPMappingDefinition.entity_id == 23
                ).all()
            )
            bl_mapping_str = ", ".join([r[0] for r in bl_mappings_list]) if bl_mappings_list else "BL Mapping Pending"

            grid_data.append({
                "ao_id": ao.ao_id,
                "sl_no": index,
                "qpd_id": ao.qpd_id,
                "main_occasion_type": main_occ.mot_name if main_occ else "N/A",
                "sub_occasion_type": ao.ao_name,
                "ao_method": method.ao_method_name if method else "Internal Assessment",
                "assessment_type": a_type.mt_details_name if a_type else "N/A",
                "co_mapping": co_mapping_str,
                "bl_mapping": bl_mapping_str,
                "max_marks": float(ao.max_marks) if ao.max_marks else 0.0,
                "direct_indirect": "Direct" if ao.direct_method == 1 else "Indirect",
                "edit": True,
                "delete": True
            })

        return returnSuccess(grid_data)
    except Exception as e:
        return returnException(str(e))


@router.post("/assessment-occasion/create")
def create_assessment_occasion(data: CreateAOSchema, db: Session = Depends(get_db)):
    try:
        count = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.crs_id == data.course_id,
            IEMSAssessmentOccasions.section_id == data.section_id,
            IEMSAssessmentOccasions.status == 1
        ).count()

        if count >= 20:
            return returnException("Maximum 20 Assessment Occasions allowed for this section")

            
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == data.course_id).first()
        if not course:
            return returnException("Course not found")

        # EMS Mode check
        if course.edu_sys_flag == 1:
            if not data.cmot_id:
                return returnException("Main Occasion (cmot_id) is mandatory in EMS mode")
            if not data.sot_id:
                return returnException("Sub Occasion (sot_id) is mandatory in EMS mode")

        # Duplicate Check
        existing_ao = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.crs_id == data.course_id,
            IEMSAssessmentOccasions.section_id == data.section_id,
            IEMSAssessmentOccasions.sot_id == data.sot_id,
            IEMSAssessmentOccasions.status == 1
        ).first()
        if existing_ao and data.sot_id is not None:
            return returnException("This Sub Occasion is already mapped for this course and section.")

        # Fetch AO Method Name if ao_name is not provided
        ao_name = data.ao_name
        
        # Priority 1: Use Sub-Occasion name if sot_id is provided
        if data.sot_id:
            sub_occ = db.query(OrgSubOccasionType).filter(OrgSubOccasionType.sot_id == data.sot_id).first()
            if sub_occ:
                ao_name = sub_occ.sot_name
        
        # Priority 2: Use Method name if still no name
        if not ao_name:
            method = db.query(AOMethod).filter(AOMethod.ao_method_id == data.ao_method_id).first()
            if method:
                ao_name = method.ao_method_name
            else:
                ao_name = "Assessment"

        qp_def = QPDefinition(
            qpd_type=data.assessment_type_id,
            qp_rollout=1,
            qpd_title=ao_name,
            qpd_max_marks=data.max_marks,
            ao_method_id=data.ao_method_id,
            crs_id=data.course_id,
            created_date=datetime.now().date()
        )
        db.add(qp_def)
        db.flush()

        # Compute next sl_no for IEMSAssessmentOccasions per section
        ao_count = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.crs_id == data.course_id,
            IEMSAssessmentOccasions.section_id == data.section_id,
            IEMSAssessmentOccasions.status == 1
        ).count()
        next_sl_no = str(ao_count + 1)

        
        # Store data for assessment (sub) occasion into IEMSAssessmentOccasions
        ao_record = IEMSAssessmentOccasions(
            ao_sl_no=next_sl_no,
            ao_name=ao_name,
            cia_occasion=(ao_name[:15]),
            max_marks=data.max_marks,
            min_marks=0, 
            crs_code=course.crs_code,
            weightage="0",
            bestof=False,
            org_id=1,
            status=1,
            created_by=1,
            modified_by=1,
            create_date=datetime.now(),
            modify_date=datetime.now(),
            
            qpd_id=qp_def.qpd_id,
            ao_method_id=data.ao_method_id,
            ao_type_id=data.assessment_type_id,
            direct_method=data.direct,
            cmot_id=data.cmot_id,
            crs_id=data.course_id,
            academic_batch_id=course.academic_batch_id,
            semester_id=course.semester,
            section_id=data.section_id,
            sot_id=data.sot_id
        )
        db.add(ao_record)
        db.flush()

        qp_unit = QPUnitDefinition(
            qpd_id=qp_def.qpd_id,
            qp_unit_code="Unit-I",
            qp_utotal_marks=data.max_marks,
            FM=1,
            created_date=datetime.now().date()
        )
        db.add(qp_unit)
        db.flush()

        qp_mq = QPMainQuestionDefinition(
            qp_unitd_id=qp_unit.qpd_unitd_id,
            qp_subq_marks=data.max_marks,
            created_date=datetime.now().date()
        )
        db.add(qp_mq)
        db.flush()



        # Map COs and Bloom Levels ONLY for 'Individual' type (ID 2)
        if data.assessment_type_id == 2:
            # Map COs (entity_id 11)
            if data.co_ids:
                for co_id in data.co_ids:
                    db.add(QPMappingDefinition(
                        qp_mq_id=qp_mq.qp_mq_id,
                        entity_id=11,
                        actual_mapped_id=co_id,
                        mapped_marks=data.max_marks,
                        mapped_percentage=100,
                        created_date=datetime.now().date()
                    ))
            
            # Map Bloom Levels (entity_id 23)
            if data.bloom_levels:
                for bloom_id in data.bloom_levels:
                    db.add(QPMappingDefinition(
                        qp_mq_id=qp_mq.qp_mq_id,
                        entity_id=23,
                        actual_mapped_id=bloom_id,
                        mapped_marks=data.max_marks,
                        mapped_percentage=100,
                        created_date=datetime.now().date()
                    ))

        db.commit()
        return returnSuccess("Assessment Occasion Created Successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.put("/assessment-occasion/update/{ao_id}")
def update_assessment_occasion(ao_id: int, data: UpdateAOSchema, db: Session = Depends(get_db)):
    try:
        # Find AO Record first
        ao_record = db.query(IEMSAssessmentOccasions).filter(IEMSAssessmentOccasions.ao_id == ao_id).first()
        if not ao_record:
            return returnException("Assessment occasion not found")

        # Duplicate Check if sot_id or section_id changes
        check_sot = data.sot_id if data.sot_id is not None else ao_record.sot_id
        check_section = data.section_id if hasattr(data, 'section_id') and data.section_id is not None else ao_record.section_id
        
        if data.sot_id is not None or (hasattr(data, 'section_id') and data.section_id is not None):
            existing_ao = db.query(IEMSAssessmentOccasions).filter(
                IEMSAssessmentOccasions.crs_id == ao_record.crs_id,
                IEMSAssessmentOccasions.section_id == check_section,
                IEMSAssessmentOccasions.sot_id == check_sot,
                IEMSAssessmentOccasions.ao_id != ao_id,
                IEMSAssessmentOccasions.status == 1
            ).first()
            if existing_ao:
                return returnException("This Sub Occasion is already mapped for this course and section.")

        # Find linked QPDefinition
        qp_def = db.query(QPDefinition).filter(QPDefinition.qpd_id == ao_record.qpd_id).first()
        
        # Identify the name to use (explicit, from sub-occasion, or from method)
        ao_name = data.ao_name
        
        if not ao_name:
            if data.sot_id is not None:
                sub_occ = db.query(OrgSubOccasionType).filter(OrgSubOccasionType.sot_id == data.sot_id).first()
                if sub_occ:
                    ao_name = sub_occ.sot_name
            elif data.ao_method_id is not None:
                 # If ao_method_id changed and ao_name not provided, update ao_name from method
                method = db.query(AOMethod).filter(AOMethod.ao_method_id == data.ao_method_id).first()
                if method:
                    ao_name = method.ao_method_name

        if ao_name:
            if qp_def: qp_def.qpd_title = ao_name
            ao_record.ao_name = ao_name
            ao_record.cia_occasion = ao_name[:15]

        if data.max_marks is not None:
            if qp_def: qp_def.qpd_max_marks = data.max_marks
            ao_record.max_marks = data.max_marks
            
            # Update Mark chains
            if qp_def:
                qp_unit = db.query(QPUnitDefinition).filter(QPUnitDefinition.qpd_id == qp_def.qpd_id).first()
                if qp_unit:
                    qp_unit.qp_utotal_marks = data.max_marks
                    qp_mq = db.query(QPMainQuestionDefinition).filter(QPMainQuestionDefinition.qp_unitd_id == qp_unit.qpd_unitd_id).first()
                    if qp_mq:
                        qp_mq.qp_subq_marks = data.max_marks

        if data.ao_method_id is not None:
            if qp_def: qp_def.ao_method_id = data.ao_method_id
            ao_record.ao_method_id = data.ao_method_id
            
        if data.assessment_type_id is not None:
            if qp_def: qp_def.qpd_type = data.assessment_type_id
            ao_record.ao_type_id = data.assessment_type_id

        if data.cmot_id is not None:
            ao_record.cmot_id = data.cmot_id

        if data.sot_id is not None:
            ao_record.sot_id = data.sot_id

        if data.direct is not None:
            ao_record.direct_method = data.direct
            
        if qp_def: qp_def.modified_date = datetime.now().date()
        ao_record.modify_date = datetime.now()

        # Update Mappings (CO and Bloom Levels)
        # ONLY if final type is 'Individual' (ID 2). Otherwise, strictly remove any mappings.
        final_type_id = ao_record.ao_type_id
        
        # Find qp_mq_id for these mappings
        qp_mq = (
            db.query(QPMainQuestionDefinition)
            .join(QPUnitDefinition, QPMainQuestionDefinition.qp_unitd_id == QPUnitDefinition.qpd_unitd_id)
            .filter(QPUnitDefinition.qpd_id == ao_record.qpd_id)
            .first()
        )
        
        if qp_mq and final_type_id == 2:
            # Update COs (11) if they were provided in the request
            if data.co_ids is not None:
                db.query(QPMappingDefinition).filter(
                    QPMappingDefinition.qp_mq_id == qp_mq.qp_mq_id,
                    QPMappingDefinition.entity_id == 11
                ).delete()
                for co_id in data.co_ids:
                    db.add(QPMappingDefinition(
                        qp_mq_id=qp_mq.qp_mq_id,
                        entity_id=11,
                        actual_mapped_id=co_id,
                        mapped_marks=ao_record.max_marks,
                        mapped_percentage=100,
                        created_date=datetime.now().date()
                    ))
            
            # Update Bloom Levels (12) if they were provided in the request
            if data.bloom_levels is not None:
                db.query(QPMappingDefinition).filter(
                    QPMappingDefinition.qp_mq_id == qp_mq.qp_mq_id,
                    QPMappingDefinition.entity_id == 23
                ).delete()
                for bloom_id in data.bloom_levels:
                    db.add(QPMappingDefinition(
                        qp_mq_id=qp_mq.qp_mq_id,
                        entity_id=23,
                        actual_mapped_id=bloom_id,
                        mapped_marks=ao_record.max_marks,
                        mapped_percentage=100,
                        created_date=datetime.now().date()
                    ))
        # Note: If type is NOT 2 (e.g., QP or Rubrics), we skip this block to preserve existing mappings.

        db.commit()
        return returnSuccess("Assessment Occasion Updated Successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.delete("/assessment-occasion/delete/{ao_id}")
def delete_assessment_occasion(ao_id: int, db: Session = Depends(get_db)):
    try:
        ao_record = db.query(IEMSAssessmentOccasions).filter(IEMSAssessmentOccasions.ao_id == ao_id).first()
        if not ao_record:
            return returnException("Assessment occasion not found")

        # Soft delete AO record
        ao_record.status = 0
        ao_record.modify_date = datetime.now()

        # Hard Delete dependent QP structures
        if ao_record.qpd_id:
            qp_def = db.query(QPDefinition).filter(QPDefinition.qpd_id == ao_record.qpd_id).first()
            if qp_def:
                # Find units
                units = db.query(QPUnitDefinition).filter(QPUnitDefinition.qpd_id == qp_def.qpd_id).all()
                for unit in units:
                    # Find main questions
                    m_questions = db.query(QPMainQuestionDefinition).filter(QPMainQuestionDefinition.qp_unitd_id == unit.qpd_unitd_id).all()
                    for mq in m_questions:
                        # Hard delete mappings
                        db.query(QPMappingDefinition).filter(QPMappingDefinition.qp_mq_id == mq.qp_mq_id).delete()
                        # Hard delete main question
                        db.delete(mq)
                    # Hard delete unit
                    db.delete(unit)
                # Hard delete main definition
                db.delete(qp_def)

        db.commit()
        return returnSuccess("Assessment Occasion Deleted Successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


# ==============================
# LIST OCCASIONS FOR IMPORT MODAL
# ==============================

@router.get("/list-occasions-for-import")
def list_occasions_for_import(
    semester_id: int = Query(..., description="Source semester ID"),
    course_id: int = Query(..., description="Source course ID"),
    section_id: Optional[int] = Query(..., description="Source section ID is required"),
    db: Session = Depends(get_db)
):
    try:
        query = (
            db.query(
                IEMSAssessmentOccasions,
                OrgMainOccasionType,
                AOMethod,
                MasterTypeDetails,
                CudosMapCrsMainOccasionType,
                MasterTypeDetails
            )
            .outerjoin(
                CudosMapCrsMainOccasionType,
                IEMSAssessmentOccasions.cmot_id == CudosMapCrsMainOccasionType.cmot_id
            )
            .outerjoin(
                OrgMainOccasionType,
                CudosMapCrsMainOccasionType.mot_id == OrgMainOccasionType.mot_id
            )
            .outerjoin(
                AOMethod,
                IEMSAssessmentOccasions.ao_method_id == AOMethod.ao_method_id
            )
            .outerjoin(
                MasterTypeDetails,
                (IEMSAssessmentOccasions.ao_type_id == MasterTypeDetails.mt_details_id) &
                (MasterTypeDetails.master_type_id == 1)
            )
            .filter(
                IEMSAssessmentOccasions.crs_id == course_id,
                IEMSAssessmentOccasions.status == 1
            )
        )

        # When a specific section is requested, include:
        #   1. Occasions explicitly stored for that section
        #   2. Course-wide occasions stored with section_id = 0 or NULL
        # This ensures all relevant occasions are visible regardless of how they were saved.
        query = query.filter(
            or_(
                IEMSAssessmentOccasions.section_id == section_id,
                IEMSAssessmentOccasions.section_id == 0,
                IEMSAssessmentOccasions.section_id == None
            )
        )

        results = query.all()

        # Build section name map from MasterTypeDetails (master_type_id=34)
        section_ids_found = list({ao.section_id for ao, *_ in results if ao.section_id})
        section_map = {}
        if section_ids_found:
            sec_rows = (
                db.query(MasterTypeDetails)
                .filter(
                    MasterTypeDetails.master_type_id == 34,
                    MasterTypeDetails.mt_details_id.in_(section_ids_found)
                )
                .all()
            )
            section_map = {r.mt_details_id: r.mt_details_name for r in sec_rows}

        # Resolve requested section name for display
        requested_section_name = "All"
        if section_id:
            sec_row = db.query(MasterTypeDetails).filter(
                MasterTypeDetails.master_type_id == 34,
                MasterTypeDetails.mt_details_id == section_id
            ).first()
            if sec_row:
                requested_section_name = sec_row.mt_details_name

        data = []
        for ao, main_occ, method, a_type, cmot, *_ in results:
            # Show the requested section name for display grouping
            if ao.section_id and ao.section_id == section_id:
                display_section = section_map.get(ao.section_id, requested_section_name)
            else:
                # Course-wide occasion (section_id = 0 or NULL) — label it under requested section
                display_section = requested_section_name

            data.append({
                "ao_id": ao.ao_id,
                "ao_name": ao.ao_name,
                "ao_method": method.ao_method_name if method else "Internal Assessment",
                "assessment_type": a_type.mt_details_name if a_type else "N/A",
                "max_marks": float(ao.max_marks) if ao.max_marks else 0.0,
                "main_occasion_name": main_occ.mot_name if main_occ else None,
                "main_occasion_type_id": cmot.mot_id if cmot else None,
                "cmot_id": ao.cmot_id,
                "section_id": ao.section_id,
                "section_name": display_section,
            })

        return returnSuccess(data)
    except Exception as e:
        return returnException(str(e))


# ==============================
# IMPORT CIA
# ==============================

@router.post("/import")
def import_cia_occasions(
    data: ImportOccasionSchema,
    db: Session = Depends(get_db)
):
    try:
        target_course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == data.course_id).first()
        if not target_course:
            return returnException("Target course not found")

        source_aos = db.query(IEMSAssessmentOccasions).filter(
            IEMSAssessmentOccasions.ao_id.in_(data.occasion_ids)
        ).all()

        # Cache: source cmot_id -> new target cmot_id (avoid duplicate main occasions)
        cmot_map: dict = {}

        for s_ao in source_aos:
            # ── 1. Ensure main occasion exists on target course ──────────────────
            target_cmot_id = None
            if s_ao.cmot_id:
                if s_ao.cmot_id in cmot_map:
                    target_cmot_id = cmot_map[s_ao.cmot_id]
                else:
                    # Get source main occasion record
                    s_cmot = db.query(CudosMapCrsMainOccasionType).filter(
                        CudosMapCrsMainOccasionType.cmot_id == s_ao.cmot_id
                    ).first()

                    if s_cmot:
                        # Check if target course already has same mot_id
                        existing_cmot = db.query(CudosMapCrsMainOccasionType).filter(
                            CudosMapCrsMainOccasionType.crs_id == data.course_id,
                            CudosMapCrsMainOccasionType.mot_id == s_cmot.mot_id
                        ).first()

                        if existing_cmot:
                            target_cmot_id = existing_cmot.cmot_id
                        else:
                            # Create a new main occasion for target course
                            new_cmot = CudosMapCrsMainOccasionType(
                                mot_id=s_cmot.mot_id,
                                crs_id=data.course_id,
                                max_mks=s_cmot.max_mks,
                                min_mks=s_cmot.min_mks,
                                weightage=s_cmot.weightage,
                                created_by=1,
                                modified_by=1,
                                created_date=datetime.now().date(),
                                modified_date=datetime.now().date()
                            )
                            db.add(new_cmot)
                            db.flush()
                            target_cmot_id = new_cmot.cmot_id

                        cmot_map[s_ao.cmot_id] = target_cmot_id

            # ── 2. Clone QPDefinition ────────────────────────────────────────────
            s_qp = db.query(QPDefinition).filter(QPDefinition.qpd_id == s_ao.qpd_id).first()
            if not s_qp:
                continue

            new_qp = QPDefinition(
                qpd_type=s_qp.qpd_type,
                qp_rollout=s_qp.qp_rollout,
                qpd_title=s_qp.qpd_title,
                qpd_max_marks=s_qp.qpd_max_marks,
                ao_method_id=s_qp.ao_method_id,
                crs_id=data.course_id,
                created_date=datetime.now().date()
            )
            db.add(new_qp)
            db.flush()

            # ── 3. Clone Units and Questions ─────────────────────────────────────
            s_units = db.query(QPUnitDefinition).filter(QPUnitDefinition.qpd_id == s_qp.qpd_id).all()
            for s_unit in s_units:
                new_unit = QPUnitDefinition(
                    qpd_id=new_qp.qpd_id,
                    qp_unit_code=s_unit.qp_unit_code,
                    qp_utotal_marks=s_unit.qp_utotal_marks,
                    FM=s_unit.FM,
                    created_date=datetime.now().date()
                )
                db.add(new_unit)
                db.flush()

                s_mqs = db.query(QPMainQuestionDefinition).filter(
                    QPMainQuestionDefinition.qp_unitd_id == s_unit.qpd_unitd_id
                ).all()
                for s_mq in s_mqs:
                    new_mq = QPMainQuestionDefinition(
                        qp_unitd_id=new_unit.qpd_unitd_id,
                        qp_subq_marks=s_mq.qp_subq_marks,
                        created_date=datetime.now().date()
                    )
                    db.add(new_mq)
                    db.flush()

                    # Clone CO/Bloom mappings
                    for s_map in db.query(QPMappingDefinition).filter(
                        QPMappingDefinition.qp_mq_id == s_mq.qp_mq_id
                    ).all():
                        db.add(QPMappingDefinition(
                            qp_mq_id=new_mq.qp_mq_id,
                            entity_id=s_map.entity_id,
                            actual_mapped_id=s_map.actual_mapped_id,
                            mapped_marks=s_map.mapped_marks,
                            mapped_percentage=s_map.mapped_percentage,
                            created_date=datetime.now().date()
                        ))

            # ── 4. Create new Assessment Occasion on target course ───────────────
            ao_count = db.query(IEMSAssessmentOccasions).filter(
                IEMSAssessmentOccasions.crs_id == data.course_id,
                IEMSAssessmentOccasions.section_id == data.section_id,
                IEMSAssessmentOccasions.status == 1
            ).count()

            new_ao = IEMSAssessmentOccasions(
                ao_sl_no=str(ao_count + 1),
                ao_name=s_ao.ao_name,
                cia_occasion=s_ao.cia_occasion,
                max_marks=s_ao.max_marks,
                min_marks=s_ao.min_marks,
                crs_code=target_course.crs_code,
                weightage=s_ao.weightage,
                bestof=s_ao.bestof,
                org_id=s_ao.org_id,
                status=1,
                created_by=1,
                modified_by=1,
                create_date=datetime.now(),
                modify_date=datetime.now(),
                qpd_id=new_qp.qpd_id,
                ao_method_id=s_ao.ao_method_id,
                ao_type_id=s_ao.ao_type_id,
                direct_method=s_ao.direct_method,
                cmot_id=target_cmot_id,
                crs_id=data.course_id,
                academic_batch_id=target_course.academic_batch_id,
                semester_id=target_course.semester,
                section_id=data.section_id,
                sot_id=s_ao.sot_id
            )
            db.add(new_ao)

        db.commit()
        return returnSuccess("Occasions imported successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


# ==============================
# FINALIZE / ROLLBACK
# ==============================

@router.post("/finalize")
def finalize_cia(data: CiaFinalizeSchema, db: Session = Depends(get_db)):
    try:
        # If section_id is provided, finalize per section in CudosMapCoursetoCourseInstructor
        if data.section_id:
            mapping = db.query(CudosMapCoursetoCourseInstructor).filter(
                CudosMapCoursetoCourseInstructor.crs_id == data.course_id,
                CudosMapCoursetoCourseInstructor.section_id == data.section_id
            ).first()
            if mapping:
                mapping.cia_finalise_flag = 1 if data.finalize else 0
                mapping.modified_date = datetime.now().date()
            else:
                return returnException("Course-Section mapping not found")
        else:
            # Fallback to course level finalize if no section is specified
            course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == data.course_id).first()
            if not course:
                return returnException("Course not found")
            course.crs_ovrl_cia_finalise_flag = 1 if data.finalize else 0
            course.modify_date = datetime.now()
        
        db.commit()
        
        msg = "CIA Finalized successfully" if data.finalize else "CIA Rollback successful"
        return returnSuccess(msg)
    except Exception as e:
        db.rollback()
        return returnException(str(e))