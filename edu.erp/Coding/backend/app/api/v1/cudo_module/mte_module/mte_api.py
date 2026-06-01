from typing import Optional, List
from typing import Optional, List, Union

from fastapi import APIRouter, Depends, Query, UploadFile, File, Form
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from datetime import datetime, date
import os
import shutil
import datetime as dt

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnException, returnSuccess
from app.db.models import (
    IEMSCourses,
    IEMSUserCourseMgmt,
    IEMSUsers,
    IEMSemester,
    IEMSAcademicBatch,
    IEMSAssessmentOccasions,
    QPFramework,
    QPFUnit,
    QPFMQuestion,
    QPMainQuestionDefinition,
    QPMappingDefinition,
    CudosEntity,
    QPOrMappingDefinition,
    QPDefinition,
    QPUnitDefinition,
    CudosClo,
    BloomLevel,
    AOMethod,
    QPUpload
)

router = APIRouter(
    tags=["MTE"],
    dependencies=[Depends(get_current_user)],
)

# Constants for Entity Mapping
CO_ENTITY_ID = 5
BLOOM_ENTITY_ID = 6


def compute_percentage(marks, denom_val):
    try:
        if denom_val and float(denom_val) != 0:
            return int(round((float(marks) / float(denom_val)) * 100))
    except Exception:
        pass
    return 0


def find_ao_method(db: Session, academic_batch_id: int, semester_id: int, crs_id: int):
    """Find ao_method_id trying multiple possible semester/term column names and a fallback without semester."""
    # Resolve semester_id to actual semester number
    sem_num = db.query(IEMSemester.semester).filter(
        IEMSemester.semester_id == semester_id,
        IEMSemester.academic_batch_id == academic_batch_id
    ).scalar()
   
    # Use numerical value for filtering if mapping exists, else fallback to original ID
    #sem_val = sem_num if sem_num is not None else semester_id
    sem_val = semester_id

    cols = ["semester_id", "term_id", "crclm_term_id", "crclm_term"]
    for col in cols:
        try:
            sql = f"SELECT ao_method_id FROM cudos_ao_method WHERE academic_batch_id = :ab AND {col} = :sem AND crs_id = :crs ORDER BY ao_method_id DESC LIMIT 1"
            res = db.execute(text(sql), {"ab": academic_batch_id, "sem": sem_val, "crs": crs_id}).scalar()
            if res:
                return res
        except OperationalError:
            continue
    try:
        return db.execute(text("SELECT ao_method_id FROM cudos_ao_method WHERE academic_batch_id = :ab AND crs_id = :crs ORDER BY ao_method_id DESC LIMIT 1"), {"ab": academic_batch_id, "crs": crs_id}).scalar()
    except Exception:
        return None


class QPFUnitCreate(BaseModel):
    unit_name: str
    no_of_questions: int
    unit_max_marks: float


class MTEFrameworkCreate(BaseModel):
    question_paper_title: str
    total_duration: str
    course_code: str
    maximum_marks: float
    grand_total: float
    note: Optional[str] = None
    qpf_type: str = "MTE"
    units: List[QPFUnitCreate]
    ao_id: Optional[int] = None  # Assessment Occasion ID for cudos_qp_definition linkage


class MTEFrameworkUpdate(BaseModel):
    question_paper_title: Optional[str] = None
    total_duration: Optional[str] = None
    maximum_marks: Optional[float] = None
    grand_total: Optional[float] = None
    note: Optional[str] = None


class QPFUnitUpdate(BaseModel):
    qpf_unit_id: int
    unit_name: Optional[str] = None
    no_of_questions: Optional[int] = None
    unit_max_marks: Optional[float] = None


class QPFUnitAdd(BaseModel):
    unit_name: str
    no_of_questions: int
    unit_max_marks: float


class AddQuestionRequest(BaseModel):
    qpf_id: int
    qpf_unit_id: int
    unit_name: str
    main_question_no: int
    sub_question_no: Optional[str] = None
    question_text: str
    course_outcome_id: Optional[int] = None
    bloom_level_id: Optional[int] = None
    marks: float
    is_mandatory: int = 0
    qpf_mq_id: Optional[int] = None  # Needed for Edit


class ORMappingRow(BaseModel):
    question_one: Union[List[int], str]
    question_two: Union[List[int], str]
    or_type: Optional[int] = 0


class ORMappingRequest(BaseModel):
    qpd_id: int
    mappings: List[ORMappingRow]


@router.get("/course-detail")
def get_course_detail_and_owner(
    iems_department: int = Query(..., description="Department ID"),
    iems_program: int = Query(..., description="Program ID"),
    iems_academic_batch: int = Query(..., description="Academic Batch ID"),
    iems_semester: int = Query(..., description="Semester ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        # Resolve semester_id to actual semester number (include batch for precision)
        semester_num = db.query(IEMSemester.semester).filter(
            IEMSemester.semester_id == iems_semester,
            IEMSemester.academic_batch_id == iems_academic_batch
        ).scalar()
        # Use numerical value for filtering if mapping exists, else fallback to original ID
        semester_to_filter = semester_num if semester_num is not None else iems_semester

        # Fetch from IEMSCourses (master list) and outer join with IEMSUserCourseMgmt (allocations)
        # This ensures courses show up even if not yet assigned to a specific faculty member.
        result = db.query(
            IEMSCourses,
            IEMSUserCourseMgmt
        ).outerjoin(
            IEMSUserCourseMgmt,
            and_(
                IEMSCourses.crs_id == IEMSUserCourseMgmt.crs_id,
                IEMSUserCourseMgmt.status == 1
            )
        ).filter(
            and_(
                IEMSCourses.department_id == iems_department,
                IEMSCourses.program_id == iems_program,
                IEMSCourses.academic_batch_id == iems_academic_batch,
                IEMSCourses.semester == semester_to_filter,
                or_(IEMSCourses.status == 1, IEMSCourses.status == None)
            )
        ).all()
         
        courses = []
        for course in result:
             # course is a tuple (IEMSCourses, IEMSUserCourseMgmt or None)
             owner = None
             if course.IEMSUserCourseMgmt:
                 owner_rec = db.query(IEMSUsers).filter(IEMSUsers.id == course.IEMSUserCourseMgmt.user_id).first()
                 if owner_rec:
                     owner = f"{owner_rec.first_name} {owner_rec.last_name}"
             
             course_info = {
                 "crs_id": course.IEMSCourses.crs_id,
                 "crs_code": course.IEMSCourses.crs_code,
                 "crs_title": course.IEMSCourses.crs_title,
                 "elective_crs_flag": course.IEMSCourses.elective_crs_flag,
                 "course_owner": owner,
                 "crs_mode": course.IEMSCourses.crs_mode
             }
             courses.append(course_info)
       
        return returnSuccess(courses)
    except Exception as exc:
        return returnException(str(exc))



@router.get("/rubrics/list")
def rubrics_list(
    academic_batch_id: int = Query(..., description="Academic Batch ID"),
    term_id: int = Query(..., description="Term ID"),
    crs_id: int = Query(..., description="Course ID"),
        db: Session = Depends(get_db),
        current_user: dict = Depends(get_current_user),
    ):
        """Return rubrics for the AO method associated with the selected course.

        Searches `cudos_ao_method` for a matching row and returns its rubrics,
        ranges and descriptions.
        """
        try:
            # find ao_method for this course/term/batch (pick latest if several)
            ao = find_ao_method(db, academic_batch_id, term_id, crs_id)

            if not ao:
                return returnSuccess({"rubrics": []})

            # fetch criteria
            crit_rows = db.execute(
                text("SELECT rubrics_criteria_id, criteria FROM cudos_ao_rubrics_criteria WHERE ao_method_id = :ao ORDER BY rubrics_criteria_id"),
                {"ao": ao},
            ).mappings().all()

            rubrics = []
            for c in crit_rows:
                ranges = db.execute(
                    text(
                        "SELECT rubrics_range_id, criteria_range_name, criteria_range FROM cudos_ao_rubrics_range WHERE ao_method_id = :ao AND rubrics_criteria_id = :cid ORDER BY rubrics_range_id"
                    ),
                    {"ao": ao, "cid": c["rubrics_criteria_id"]},
                ).mappings().all()

                descs = db.execute(
                    text(
                        "SELECT criteria_description_id, rubrics_range_id, criteria_description FROM cudos_ao_rubrics_criteria_desc WHERE rubrics_criteria_id = :cid ORDER BY criteria_description_id"
                    ),
                    {"cid": c["rubrics_criteria_id"]},
                ).mappings().all()

                rubrics.append({"criteria_id": c["rubrics_criteria_id"], "criteria": c["criteria"], "ranges": ranges, "descriptions": descs})

            return returnSuccess({"rubrics": rubrics, "ao_method_id": ao})
        except Exception as exc:
            return returnException(str(exc))


class RubricRangeItem(BaseModel):
    criteria_range_name: str
    criteria_range: str
    description: Optional[str] = None


class CriteriaRequest(BaseModel):
    ao_method_id: int
    criteria_type: Optional[str] = None  # 'custom' or 'co'
    criteria_text: Optional[str] = None
    co_id: Optional[int] = None
    ranges: List[RubricRangeItem]
    # 🔥 Add course context for auto-creation
    crs_id: Optional[int] = None
    academic_batch_id: Optional[int] = None
    term_id: Optional[int] = None


# @router.post("/rubrics/criteria")
# def criteria_create(
#     request: CriteriaRequest,
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_user),
# ):
#     """Create a rubric criteria. Supports custom text or CO-as-criteria.

#     - `criteria_type` = 'custom' uses `criteria_text`.
#     - `criteria_type` = 'co' uses `co_id` and stores the CO code as criteria.
#     """
#     try:
#         user_id = current_user.get("user_id")

#         # determine criteria value
#         criteria_value = None
#         if request.criteria_type == 'co':
#             if not request.co_id:
#                 return returnException("co_id is required when criteria_type is 'co'")
#             clo = db.query(CudosClo).filter(CudosClo.clo_id == request.co_id).first()
#             if not clo:
#                 return returnException("Course outcome (CO) not found")
#             criteria_value = clo.clo_code if getattr(clo, 'clo_code', None) else (clo.clo_statement[:200] if getattr(clo, 'clo_statement', None) else f"CO{clo.clo_id}")
#         else:
#             if not request.criteria_text:
#                 return returnException("criteria_text is required when criteria_type is 'custom'")
#             criteria_value = request.criteria_text

#         # insert criteria
#         db.execute(
#             text("INSERT INTO cudos_ao_rubrics_criteria(ao_method_id, criteria, created_by, modified_by, created_date, modified_date) VALUES(:ao, :crit, :cb, :mb, :cd, :md)"),
#             {"ao": request.ao_method_id, "crit": criteria_value, "cb": user_id, "mb": user_id, "cd": date.today(), "md": date.today()},
#         )
#         db.commit()
#         crit_id = int(db.execute(text("SELECT LAST_INSERT_ID() as id")).scalar())

#         # insert ranges and descriptions
#         for r in request.ranges:
#             db.execute(
#                 text("INSERT INTO cudos_ao_rubrics_range(ao_method_id, rubrics_criteria_id, criteria_range_name, criteria_range, created_by, modified_by, created_date, modified_date) VALUES(:ao, :cid, :name, :rng, :cb, :mb, :cd, :md)"),
#                 {"ao": request.ao_method_id, "cid": crit_id, "name": r.criteria_range_name, "rng": r.criteria_range, "cb": user_id, "mb": user_id, "cd": date.today(), "md": date.today()},
#             )
#             db.commit()
#             range_id = int(db.execute(text("SELECT LAST_INSERT_ID() as id")).scalar())
#             if r.description:
#                 db.execute(
#                     text("INSERT INTO cudos_ao_rubrics_criteria_desc(rubrics_range_id, rubrics_criteria_id, criteria_description, created_by, modified_by, created_date, modified_date) VALUES(:rid, :cid, :desc, :cb, :mb, :cd, :md)"),
#                     {"rid": range_id, "cid": crit_id, "desc": r.description, "cb": user_id, "mb": user_id, "cd": date.today(), "md": date.today()},
#                 )
#                 db.commit()

#         return returnSuccess({"rubrics_criteria_id": crit_id, "message": "Criteria created"})
#     except Exception as exc:
#         db.rollback()
#         return returnException(str(exc))

@router.post("/rubrics/criteria")
def criteria_create(
    request: CriteriaRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")

        # determine criteria value
        criteria_value = None

        if request.criteria_type == 'co':
            if not request.co_id:
                return returnException("co_id is required when criteria_type is 'co'")

            clo = db.query(CudosClo).filter(CudosClo.clo_id == request.co_id).first()

            if not clo:
                return returnException("Course outcome (CO) not found")

            criteria_value = (
                clo.clo_code
                if getattr(clo, 'clo_code', None)
                else (
                    clo.clo_statement[:200]
                    if getattr(clo, 'clo_statement', None)
                    else f"CO{clo.clo_id}"
                )
            )

        else:
            if not request.criteria_text:
                return returnException("criteria_text is required when criteria_type is 'custom'")

            criteria_value = request.criteria_text

        # ==========================================
        # ✅ RESOLVE OR CREATE AO_METHOD_ID (FIXED)
        # ==========================================
        ao_mid = request.ao_method_id
       
        # If ID is invalid (0 or 1), try to find it from context
        if ao_mid <= 1 and request.crs_id and request.academic_batch_id:
            # try to find existing
            ao_mid = find_ao_method(db, request.academic_batch_id, request.term_id or 0, request.crs_id)
           
            # if still not found, CREATE IT
            if not ao_mid:
                new_ao = AOMethod(
                    academic_batch_id=request.academic_batch_id,
                    term_id=request.term_id or 0,
                    crs_id=request.crs_id,
                    ao_method_name=f"MTE Rubrics Method - {request.crs_id}",
                    ao_method_description="Automatically created for rubrics definition",
                    created_by=user_id,
                    modified_by=user_id,
                    created_date=date.today(),
                    modified_date=date.today()
                )
                db.add(new_ao)
                db.commit()
                db.refresh(new_ao)
                ao_mid = new_ao.ao_method_id

        if not ao_mid:
             return returnException("Unable to resolve or create Assessment Method (ao_method_id missing)")

        # ============================
        # ✅ INSERT CRITERIA (FIXED)
        # ============================
        result = db.execute(
            text("""
                INSERT INTO cudos_ao_rubrics_criteria
                (ao_method_id, criteria, created_by, modified_by, created_date, modified_date)
                VALUES(:ao, :crit, :cb, :mb, :cd, :md)
            """),
            {
                "ao": ao_mid,
                "crit": criteria_value,
                "cb": user_id,
                "mb": user_id,
                "cd": date.today(),
                "md": date.today()
            },
        )

        db.flush()  # 🔥 IMPORTANT

        crit_id = result.lastrowid  # ✅ SAFE ID

        db.commit()  # keep existing behavior

        # ============================
        # ✅ INSERT RANGES (FIXED)
        # ============================
        for r in request.ranges:
            result = db.execute(
                text("""
                    INSERT INTO cudos_ao_rubrics_range
                    (ao_method_id, rubrics_criteria_id, criteria_range_name, criteria_range,
                     created_by, modified_by, created_date, modified_date)
                    VALUES(:ao, :cid, :name, :rng, :cb, :mb, :cd, :md)
                """),
                {
                    "ao": ao_mid,
                    "cid": crit_id,  # ✅ correct FK
                    "name": r.criteria_range_name,
                    "rng": r.criteria_range,
                    "cb": user_id,
                    "mb": user_id,
                    "cd": date.today(),
                    "md": date.today()
                },
            )

            db.flush()  # 🔥 IMPORTANT

            range_id = result.lastrowid  # ✅ SAFE ID

            db.commit()  # keep existing behavior

            # ============================
            # ✅ INSERT DESCRIPTION
            # ============================
            if r.description:
                db.execute(
                    text("""
                        INSERT INTO cudos_ao_rubrics_criteria_desc
                        (rubrics_range_id, rubrics_criteria_id, criteria_description,
                         created_by, modified_by, created_date, modified_date)
                        VALUES(:rid, :cid, :desc, :cb, :mb, :cd, :md)
                    """),
                    {
                        "rid": range_id,
                        "cid": crit_id,
                        "desc": r.description,
                        "cb": user_id,
                        "mb": user_id,
                        "cd": date.today(),
                        "md": date.today()
                    },
                )

                db.commit()  # keep existing behavior

        return returnSuccess({
            "rubrics_criteria_id": crit_id,
            "message": "Criteria created"
        })

    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


@router.put("/rubrics/criteria/{criteria_id}")
def criteria_update(
    criteria_id: int,
    request: CriteriaRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Edit an existing criteria and replace its ranges/descriptions."""
    try:
        user_id = current_user.get("user_id")

        # ensure criteria exists and read current criteria text + ao_method
        existing = db.execute(text("SELECT rubrics_criteria_id, ao_method_id, criteria FROM cudos_ao_rubrics_criteria WHERE rubrics_criteria_id = :id"), {"id": criteria_id}).mappings().first()
        if not existing:
            return returnException("Criteria not found")

        # determine new criteria value
        criteria_value = None
        # If caller explicitly requests CO-based criteria, use that
        if request.criteria_type == 'co' or (request.criteria_type is None and request.co_id):
            if not request.co_id:
                return returnException("co_id is required when criteria_type is 'co'")
            clo = db.query(CudosClo).filter(CudosClo.clo_id == request.co_id).first()
            if not clo:
                return returnException("Course outcome (CO) not found")
            criteria_value = clo.clo_code if getattr(clo, 'clo_code', None) else (clo.clo_statement[:200] if getattr(clo, 'clo_statement', None) else f"CO{clo.clo_id}")
        # If caller explicitly provides custom text, use that
        elif request.criteria_type == 'custom' or (request.criteria_type is None and request.criteria_text):
            if not request.criteria_text:
                return returnException("criteria_text is required when criteria_type is 'custom'")
            criteria_value = request.criteria_text
        # No new criteria provided: preserve existing criteria value
        else:
            criteria_value = existing.get('criteria')

        # update criteria text and modified_by/date
        db.execute(text("UPDATE cudos_ao_rubrics_criteria SET criteria = :crit, modified_by = :mb, modified_date = :md WHERE rubrics_criteria_id = :id"), {"crit": criteria_value, "mb": user_id, "md": date.today(), "id": criteria_id})

        # delete existing descriptions and ranges for this criteria
        db.execute(text("DELETE FROM cudos_ao_rubrics_criteria_desc WHERE rubrics_criteria_id = :id"), {"id": criteria_id})
        db.execute(text("DELETE FROM cudos_ao_rubrics_range WHERE rubrics_criteria_id = :id"), {"id": criteria_id})
        db.commit()

        # insert new ranges and descriptions
        ao_for_inserts = request.ao_method_id if getattr(request, 'ao_method_id', None) else existing.get('ao_method_id')

        for r in request.ranges:
            result = db.execute(
                text("INSERT INTO cudos_ao_rubrics_range(ao_method_id, rubrics_criteria_id, criteria_range_name, criteria_range, created_by, modified_by, created_date, modified_date) VALUES(:ao, :cid, :name, :rng, :cb, :mb, :cd, :md)"),
                {"ao": ao_for_inserts, "cid": criteria_id, "name": r.criteria_range_name, "rng": r.criteria_range, "cb": user_id, "mb": user_id, "cd": date.today(), "md": date.today()},
            )
            db.flush()
            range_id = result.lastrowid
            if r.description:
                db.execute(
                    text("INSERT INTO cudos_ao_rubrics_criteria_desc(rubrics_range_id, rubrics_criteria_id, criteria_description, created_by, modified_by, created_date, modified_date) VALUES(:rid, :cid, :desc, :cb, :mb, :cd, :md)"),
                    {"rid": range_id, "cid": criteria_id, "desc": r.description, "cb": user_id, "mb": user_id, "cd": date.today(), "md": date.today()},
                )
                db.flush()

        db.commit()

        return returnSuccess({"rubrics_criteria_id": criteria_id, "message": "Criteria updated"})
    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


@router.delete("/rubrics/criteria/{criteria_id}")
def delete_rubrics_criteria(
    criteria_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Delete rubrics criteria and its ranges."""
    try:
        # Delete descriptions
        db.execute(
            text("DELETE FROM cudos_ao_rubrics_criteria_desc WHERE rubrics_criteria_id = :cid"),
            {"cid": criteria_id}
        )
        # Delete ranges
        db.execute(
            text("DELETE FROM cudos_ao_rubrics_range WHERE rubrics_criteria_id = :cid"),
            {"cid": criteria_id}
        )
        # Delete criteria
        db.execute(
            text("DELETE FROM cudos_ao_rubrics_criteria WHERE rubrics_criteria_id = :cid"),
            {"cid": criteria_id}
        )
        db.commit()
        return returnSuccess({"message": "Criteria deleted successfully"})
    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


class ImportRubricsRequest(BaseModel):
    academic_batch_id: int
    term_id: int
    crs_id: int
    target_ao_method_id: Optional[int] = None
    target_crs_id: Optional[int] = None
    target_academic_batch_id: Optional[int] = None
    target_term_id: Optional[int] = None
    import_clo: Optional[bool] = False


@router.post("/rubrics/import")
def import_rubrics(
        request: ImportRubricsRequest,
        db: Session = Depends(get_db),
        current_user: dict = Depends(get_current_user),
    ):
        """Import rubrics from an existing AO method for the selected source course.

        If `target_ao_method_id` (or target context) is provided, copies the source rubrics into the target AO method transactionally.
        Otherwise returns the source rubrics for preview.
        """
        try:
            user_id = current_user.get("user_id")
            # Resolve source semester_id to actual semester number
            sem_num = db.query(IEMSemester.semester).filter(
                IEMSemester.semester_id == request.term_id,
                IEMSemester.academic_batch_id == request.academic_batch_id
            ).scalar()
            sem_val = sem_num if sem_num is not None else request.term_id

            src_ao = find_ao_method(db, request.academic_batch_id, sem_val, request.crs_id)

            if not src_ao:
                return returnException("No source AO method found to import from")

            # read source rubrics
            crit_rows = db.execute(
                text("SELECT rubrics_criteria_id, criteria FROM cudos_ao_rubrics_criteria WHERE ao_method_id = :ao ORDER BY rubrics_criteria_id"),
                {"ao": src_ao},
            ).mappings().all()

            rubrics = []
            for c in crit_rows:
                ranges = db.execute(
                    text(
                        "SELECT rubrics_range_id, criteria_range_name, criteria_range FROM cudos_ao_rubrics_range WHERE ao_method_id = :ao AND rubrics_criteria_id = :cid ORDER BY rubrics_range_id"
                    ),
                    {"ao": src_ao, "cid": c["rubrics_criteria_id"]},
                ).mappings().all()

                descs = db.execute(
                    text(
                        "SELECT criteria_description_id, rubrics_range_id, criteria_description FROM cudos_ao_rubrics_criteria_desc WHERE rubrics_criteria_id = :cid ORDER BY criteria_description_id"
                    ),
                    {"cid": c["rubrics_criteria_id"]},
                ).mappings().all()

                rubrics.append({"criteria_id": c["rubrics_criteria_id"], "criteria": c["criteria"], "ranges": ranges, "descriptions": descs})

            if len(rubrics) == 0:
                return returnException("No rubrics found in the selected source course to import.")

            # Resolve Target AO Method explicitly and thoroughly
            target_ao_mid = request.target_ao_method_id
            if (target_ao_mid is None or target_ao_mid <= 0) and request.target_crs_id and request.target_academic_batch_id:
                sem_val_target = request.target_term_id
                target_sem_num = db.query(IEMSemester.semester).filter(
                    IEMSemester.semester_id == request.target_term_id,
                    IEMSemester.academic_batch_id == request.target_academic_batch_id
                ).scalar()
               
                resolved_target_sem = target_sem_num if target_sem_num is not None else sem_val_target
                found_ao = find_ao_method(db, request.target_academic_batch_id, resolved_target_sem or 0, request.target_crs_id)
               
                if found_ao:
                    target_ao_mid = found_ao
                else:
                    new_ao = AOMethod(
                        academic_batch_id=request.target_academic_batch_id,
                        term_id=request.target_term_id or 0,
                        crs_id=request.target_crs_id,
                        ao_method_name=f"MTE Rubrics Method - {request.target_crs_id}",
                        ao_method_description="Automatically created for rubrics definition",
                        created_by=user_id,
                        modified_by=user_id,
                        created_date=date.today(),
                        modified_date=date.today()
                    )
                    db.add(new_ao)
                    db.commit() # STRICT COMMIT TO REFRESH UNIQUE IDENTIFIER
                    db.refresh(new_ao)
                    target_ao_mid = new_ao.ao_method_id

            if target_ao_mid is not None and target_ao_mid > 0:
                # Target AO is valid. OVERWRITE EVERYTHING IN TARGET AO!
                existing_criteria = db.execute(
                    text("SELECT rubrics_criteria_id FROM cudos_ao_rubrics_criteria WHERE ao_method_id = :ao"),
                    {"ao": target_ao_mid}
                ).scalars().all()

                for cid in existing_criteria:
                    db.execute(text("DELETE FROM cudos_ao_rubrics_criteria_desc WHERE rubrics_criteria_id = :cid"), {"cid": cid})
                    db.execute(text("DELETE FROM cudos_ao_rubrics_range WHERE rubrics_criteria_id = :cid"), {"cid": cid})
                    db.execute(text("DELETE FROM cudos_ao_rubrics_criteria WHERE rubrics_criteria_id = :cid"), {"cid": cid})
               
                db.flush()

                created = []
                for r in rubrics:
                    res_crit = db.execute(
                        text("INSERT INTO cudos_ao_rubrics_criteria(ao_method_id, criteria, created_by, modified_by, created_date, modified_date) VALUES(:ao, :crit, :cb, :mb, :cd, :md)"),
                        {"ao": target_ao_mid, "crit": r["criteria"], "cb": user_id, "mb": user_id, "cd": date.today(), "md": date.today()},
                    )
                    db.flush()
                    new_crit_id = res_crit.lastrowid

                    if new_crit_id:
                        for rg in r["ranges"]:
                            res_range = db.execute(
                                text("INSERT INTO cudos_ao_rubrics_range(ao_method_id, rubrics_criteria_id, criteria_range_name, criteria_range, created_by, modified_by, created_date, modified_date) VALUES(:ao, :cid, :name, :rng, :cb, :mb, :cd, :md)"),
                                {"ao": target_ao_mid, "cid": new_crit_id, "name": rg["criteria_range_name"], "rng": rg["criteria_range"], "cb": user_id, "mb": user_id, "cd": date.today(), "md": date.today()},
                            )
                            db.flush()
                            new_range_id = res_range.lastrowid

                            if new_range_id:
                                src_descs = [d for d in r["descriptions"] if d["rubrics_range_id"] == rg["rubrics_range_id"]]
                                for sd in src_descs:
                                    db.execute(
                                        text("INSERT INTO cudos_ao_rubrics_criteria_desc(rubrics_range_id, rubrics_criteria_id, criteria_description, created_by, modified_by, created_date, modified_date) VALUES(:rid, :cid, :desc, :cb, :mb, :cd, :md)"),
                                        {"rid": new_range_id, "cid": new_crit_id, "desc": sd["criteria_description"], "cb": user_id, "mb": user_id, "cd": date.today(), "md": date.today()},
                                    )
                                    db.flush()

                        created.append(new_crit_id)

                db.commit()
                return returnSuccess({"imported_ids": created, "message": "Rubrics imported successfully"})

            return returnSuccess({"source_ao_method_id": src_ao, "rubrics": rubrics, "message": "Rubrics fetched without target bindings."})
        except Exception as exc:
            db.rollback()
            return returnException(str(exc))


@router.get("/assessment-occasions")
def get_assessment_occasions(
    academic_batch_id: int = Query(..., description="Academic Batch ID"),
    semester_id: int = Query(..., description="Semester ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        from sqlalchemy.orm import aliased
        from app.db.models import IEMSAssessmentOccasions, IEMSUsers

        User = aliased(IEMSUsers)

        # ✅ Use FULL model (IMPORTANT)
        query = db.query(
            IEMSAssessmentOccasions,
            User.first_name,
            User.last_name
        ).outerjoin(
            User,
          IEMSAssessmentOccasions.created_by == User.id
        )

        # ✅ Apply filters BEFORE executing
        if academic_batch_id is not None:
            query = query.filter(IEMSAssessmentOccasions.academic_batch_id == academic_batch_id)

        if semester_id is not None:
            # Resolve semester_id to actual semester number
            sem_num = db.query(IEMSemester.semester).filter(
                IEMSemester.semester_id == semester_id,
                IEMSemester.academic_batch_id == academic_batch_id
            ).scalar()
            sem_val = sem_num if sem_num is not None else semester_id
            query = query.filter(IEMSAssessmentOccasions.semester_id == sem_val)

        query = query.order_by(IEMSAssessmentOccasions.create_date.desc())

        rows = query.all()

        data = []

        # ✅ Correct loop
        for occasion, first_name, last_name in rows:
            creator_name = None

            if first_name or last_name:
                creator_name = " ".join(
                    part for part in [first_name, last_name] if part
                ).strip()

            # data.append({
            #     "ao_id": occasion.ao_id,
            #     "ao_name": occasion.ao_name,
            #     "ao_description": occasion.ao_description,
            #     "created_by": occasion.created_by,
            #     "created_by_name": creator_name,
            #     "created_date": occasion.created_date,
            # })
            data.append({
            "ao_id": occasion.ao_id,
            "ao_name": occasion.ao_name,
            "ao_description": occasion.ao_name,   # ✅ mapped
            "created_by": occasion.created_by,
            "created_by_name": creator_name,
            "created_date": occasion.create_date,  # ✅ correct field
})

        return returnSuccess(data)

    except Exception as exc:
        return returnException(str(exc))


@router.post("/add-mte-framework")
def add_mte_framework(
    request: MTEFrameworkCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")

        # --- Validation ---
        if not request.course_code or not request.course_code.strip():
            return returnException("course_code is required")
        if not request.units or len(request.units) == 0:
            return returnException("At least one unit is required")
        if not request.ao_id:
            print("WARNING: ao_id not provided; cudos_qp_definition link will be skipped")

        # Fetch course details using course_code
        course = db.query(IEMSCourses).filter(
            IEMSCourses.crs_code == request.course_code,
            IEMSCourses.status == 1
        ).first()
        if not course:
            return returnException("Course not found or inactive")
        print("DEBUG add-mte-framework: course.crs_code=", course.crs_code, "program_id=", course.program_id)

        # Create MTE Framework
        mte_framework = QPFramework(
            pgm_id=course.program_id,
            qpf_type=request.qpf_type,
            qpf_title=request.question_paper_title,
            qpf_num_units=len(request.units),
            qpf_gt_marks=request.grand_total,
            qpf_max_marks=request.maximum_marks,
            qpf_notes=request.note,
            qpf_instructions=f"Total Duration: {request.total_duration}",
            created_by=user_id,
            created_date=date.today(),
        )

        db.add(mte_framework)
        db.flush()  # get qpf_id
        qpf_id = mte_framework.qpf_id
        print("DEBUG add-mte-framework: created qpf_id=", qpf_id)

        # Create units for each section
        units_created = []
        for idx, unit in enumerate(request.units, start=1):
            qpf_unit = QPFUnit(
                qpf_id=qpf_id,
                qpf_unit_code=unit.unit_name,
                qpf_num_mquestions=unit.no_of_questions,
                qpf_utotal_marks=unit.unit_max_marks,
                created_by=user_id,
                created_date=date.today(),
            )
            db.add(qpf_unit)
            db.flush()

            units_created.append({
                "qpf_unit_id": qpf_unit.qpf_unit_id,
                "unit_name": qpf_unit.qpf_unit_code,
                "no_of_questions": qpf_unit.qpf_num_mquestions,
                "unit_max_marks": qpf_unit.qpf_utotal_marks,
            })

        db.commit()
        db.refresh(mte_framework)

        # --- Link qpf_id to cudos_qp_definition via ao_id ---
        # After commit, use raw SQL to upsert the qpd linkage.
        if request.ao_id:
            try:
                # Step 1: resolve qpd_id from iems_assessment_occasions
                qpd_row = db.execute(
                    text("SELECT qpd_id FROM iems_assessment_occasions WHERE ao_id = :ao_id LIMIT 1"),
                    {"ao_id": request.ao_id}
                ).fetchone()

                qpd_id = qpd_row[0] if qpd_row else None
                print("DEBUG add-mte-framework: ao_id=", request.ao_id, "qpd_id=", qpd_id, "qpf_id=", qpf_id)

                if qpd_id:
                    # Step 2: check if cudos_qp_definition row exists for this qpd_id
                    existing_qpd = db.execute(
                        text("SELECT qpd_id FROM cudos_qp_definition WHERE qpd_id = :qpd_id LIMIT 1"),
                        {"qpd_id": qpd_id}
                    ).fetchone()

                    if existing_qpd:
                        # UPDATE existing row to link the new qpf_id
                        db.execute(
                            text("""
                                UPDATE cudos_qp_definition
                                SET qpf_id = :qpf_id,
                                    modified_by = :mb,
                                    modified_date = :md
                                WHERE qpd_id = :qpd_id
                            """),
                            {"qpf_id": qpf_id, "mb": user_id, "md": date.today(), "qpd_id": qpd_id}
                        )
                        print("DEBUG add-mte-framework: UPDATED cudos_qp_definition qpd_id=", qpd_id, "-> qpf_id=", qpf_id)
                    else:
                        # INSERT a minimal row into cudos_qp_definition
                        db.execute(
                            text("""
                                INSERT INTO cudos_qp_definition
                                    (qpd_id, qpf_id, qpd_type, crs_id, qpd_title,
                                     qpd_gt_marks, qpd_max_marks, created_by, created_date)
                                VALUES
                                    (:qpd_id, :qpf_id, 2, :crs_id, :title,
                                     :gt, :mx, :cb, :cd)
                            """),
                            {
                                "qpd_id": qpd_id,
                                "qpf_id": qpf_id,
                                "crs_id": course.crs_id,
                                "title": request.question_paper_title,
                                "gt": request.grand_total,
                                "mx": request.maximum_marks,
                                "cb": user_id,
                                "cd": date.today(),
                            }
                        )
                        print("DEBUG add-mte-framework: INSERTED cudos_qp_definition qpd_id=", qpd_id, "qpf_id=", qpf_id)

                    db.commit()
                else:
                    print("WARNING: ao_id=", request.ao_id, "has no qpd_id in iems_assessment_occasions; skipping qp_definition link")
            except Exception as link_exc:
                # Non-fatal: log but do not fail the overall request
                db.rollback()
                print("WARNING: Failed to link qpf_id to cudos_qp_definition:", str(link_exc))

        return returnSuccess({
            "qpf_id": mte_framework.qpf_id,
            "question_paper_title": mte_framework.qpf_title,
            "qpf_type": mte_framework.qpf_type,
            "maximum_marks": mte_framework.qpf_max_marks,
            "grand_total": mte_framework.qpf_gt_marks,
            "total_duration": request.total_duration,
            "course_code": request.course_code,
            "ao_id": request.ao_id,
            "num_units": mte_framework.qpf_num_units,
            "units": units_created,
            "created_by": user_id,
            "created_date": str(mte_framework.created_date),
            "message": "MTE Framework created successfully"
        })

    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


@router.get("/framework_id")
def get_framework_id(
    ao_id: int = Query(..., description="Assessment occasion ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Return qpf_id for a given AO id via raw SQL.

    Lookup:
    1. iems_assessment_occasions.qpd_id  WHERE ao_id = :ao_id
    2. cudos_qp_definition.qpf_id        WHERE qpd_id = :qpd_id
    """
    try:
        # Step 1: get qpd_id from iems_assessment_occasions using raw SQL
        ao_row = db.execute(
            text("SELECT qpd_id FROM iems_assessment_occasions WHERE ao_id = :ao_id LIMIT 1"),
            {"ao_id": ao_id}
        ).fetchone()

        print("DEBUG /framework_id: ao_id=", ao_id, "ao_row=", ao_row)

        if not ao_row or ao_row[0] is None:
            print("DEBUG /framework_id: no qpd_id found for ao_id=", ao_id)
            return returnSuccess({"qpf_id": 0})

        qpd_id = ao_row[0]
        print("DEBUG /framework_id: qpd_id=", qpd_id)

        # Step 2: get qpf_id from cudos_qp_definition using raw SQL
        qpd_row = db.execute(
            text("SELECT qpf_id FROM cudos_qp_definition WHERE qpd_id = :qpd_id LIMIT 1"),
            {"qpd_id": qpd_id}
        ).fetchone()

        print("DEBUG /framework_id: qpd_row=", qpd_row)

        if qpd_row and qpd_row[0]:
            print("DEBUG /framework_id: resolved qpf_id=", qpd_row[0])
            return returnSuccess({"qpf_id": qpd_row[0], "qpd_id": qpd_id})

        return returnSuccess({"qpf_id": 0, "qpd_id": qpd_id})
    except Exception as exc:
        return returnException(str(exc))


@router.get("/framework/{qpf_id}")
def get_framework_details(
    qpf_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Return MTE framework and its units for given qpf_id including curriculum details."""
    try:
        # Joined query to get descriptive names
        fw_data = db.query(
            QPFramework,
            IEMSCourses.crs_title,
            IEMSCourses.crs_code,
            IEMSemester.semester,
            IEMSAcademicBatch.academic_batch_code
        ).outerjoin(
            QPDefinition, QPFramework.qpf_id == QPDefinition.qpf_id
        ).outerjoin(
            IEMSCourses, QPDefinition.crs_id == IEMSCourses.crs_id
        ).outerjoin(
            IEMSemester, QPDefinition.semester_id == IEMSemester.semester_id
        ).outerjoin(
            IEMSAcademicBatch, QPDefinition.academic_batch_id == IEMSAcademicBatch.academic_batch_id
        ).filter(QPFramework.qpf_id == qpf_id).first()

        if not fw_data:
            return returnException("MTE Framework not found")

        fw = fw_data.QPFramework
       
        units = db.query(QPFUnit).filter(QPFUnit.qpf_id == qpf_id).all()
        units_list = []
        for u in units:
            units_list.append({
                "qpf_unit_id": u.qpf_unit_id,
                "unit_name": u.qpf_unit_code,
                "no_of_questions": u.qpf_num_mquestions,
                "unit_max_marks": u.qpf_utotal_marks,
            })

        response = {
            "qpf_id": fw.qpf_id,
            "question_paper_title": fw.qpf_title,
            "qpf_type": fw.qpf_type,
            "maximum_marks": fw.qpf_max_marks,
            "grand_total": fw.qpf_gt_marks,
            "total_duration": fw.qpf_instructions,
            "note": fw.qpf_notes,
            "num_units": fw.qpf_num_units,
            "units": units_list,
            # Enhanced fields for UI
            "crs_title": fw_data.crs_title,
            "crs_code": fw_data.crs_code,
            "semester_name": f"Semester {fw_data.semester}" if fw_data.semester else None,
            "academic_batch_code": fw_data.academic_batch_code
        }
        return returnSuccess(response)
    except Exception as exc:
        return returnException(str(exc))


# @router.get("/framework_questions/{qpf_id}")
# def get_framework_questions(
#     qpf_id: int,
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_user),
# ):
#     try:
#         rows = db.query(QPFMQuestion).filter(QPFMQuestion.qpf_id == qpf_id).all()
#         items = []

#         co_entity = db.query(CudosEntity).filter(
#             or_(
#                 CudosEntity.alias_entity_name.ilike('%clo%'),
#                 CudosEntity.entity_name.ilike('%clo%'),
#                 CudosEntity.alias_entity_name.ilike('%co%'),
#                 CudosEntity.entity_name.ilike('%co%'),
#             )
#         ).first()

#         bloom_entity = db.query(CudosEntity).filter(
#             or_(
#                 CudosEntity.alias_entity_name.ilike('%bloom%'),
#                 CudosEntity.entity_name.ilike('%bloom%')
#             )
#         ).first()

# #         import re

# #         # ✅ FIXED LOOP
# #         for r in rows:

# #             # main_q = db.query(QPMainQuestionDefinition).filter(
# #             #     QPMainQuestionDefinition.qp_mq_code == r.qpf_mq_code
# #             # ).first()

# #             main_q = db.query(QPMainQuestionDefinition).filter(
# #     QPMainQuestionDefinition.qp_mq_code == r.qpf_mq_code
# # ).order_by(QPMainQuestionDefinition.qp_mq_id.desc()).first()

           

# #             question_text = re.sub('<.*?>', '', main_q.qp_content) if main_q else ""

# #             # CO mapping
# #             clo_id = None
# #             if co_entity and main_q:
# #                 clo_map = db.query(QPMappingDefinition).filter(
# #                     QPMappingDefinition.qp_mq_id == main_q.qp_mq_id,
# #                     QPMappingDefinition.entity_id == co_entity.entity_id
# #                 ).first()
# #                 if clo_map:
# #                     clo_id = clo_map.actual_mapped_id

# #             # Bloom mapping
# #             bloom_id = None
# #             if bloom_entity and main_q:
# #                 # bloom_map = db.query(QPMappingDefinition).filter(
# #                 #     QPMappingDefinition.qp_mq_id == main_q.qp_mq_id,
# #                 #     QPMappingDefinition.entity_id == bloom_entity.entity_id
# #                 # ).first()

# #                 bloom_map = db.query(QPMappingDefinition).filter(
# #     QPMappingDefinition.qp_mq_id == main_q.qp_mq_id
# # ).filter(
# #     QPMappingDefinition.entity_id == bloom_entity.entity_id
# # ).order_by(QPMappingDefinition.qp_map_id.desc()).first()
# #                 if bloom_map:
# #                     bloom_id = bloom_map.actual_mapped_id

# #             # CO name
# #             co_name = None
# #             if clo_id:
# #                 co_obj = db.query(CudosClo).filter(
# #                     CudosClo.clo_id == clo_id
# #                 ).first()
# #                 if co_obj:
# #                     co_name = co_obj.clo_code

# #             # Bloom name
# #             bloom_name = None
# #             if bloom_id:
# #                 from app.db.models import BloomLevel
# #                 bloom_obj = db.query(BloomLevel).filter(
# #                     BloomLevel.bloom_id == bloom_id
# #                 ).first()
# #                 if bloom_obj:
# #                     bloom_name = bloom_obj.level

# #             # ✅ FINAL APPEND (INSIDE LOOP)
# #             items.append({
# #                 "qpf_mq_id": r.qpf_mq_id,
# #                 "question_text": question_text,
# #                 "marks": float(r.qpf_mtotal_marks) if r.qpf_mtotal_marks else None,

# #                 "course_outcome_id": clo_id,
# #                 "bloom_level_id": bloom_id,

# #                 "course_outcome": co_name,
# #                 "bloom_level": bloom_name,

# #                 "qpf_unit_id": r.qpf_unit_id,
# #                 "qpf_unit_code": r.qpf_unit_code,
# #             })


       

#         return returnSuccess(items)

#     except Exception as exc:
#         return returnException(str(exc))



@router.get("/framework_questions/{qpf_id}")
def get_framework_questions(
    qpf_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        rows = db.query(QPFMQuestion).filter(QPFMQuestion.qpf_id == qpf_id).all()
        items = []

        co_entity = db.query(CudosEntity).filter(
            or_(
                CudosEntity.alias_entity_name.ilike('%clo%'),
                CudosEntity.entity_name.ilike('%clo%'),
                CudosEntity.alias_entity_name.ilike('%co%'),
                CudosEntity.entity_name.ilike('%co%'),
            )
        ).first()
       
        bloom_entity = db.query(CudosEntity).filter(
            or_(
                CudosEntity.alias_entity_name.ilike('%bloom%'),
                CudosEntity.entity_name.ilike('%bloom%')
            )
        ).first()

        import re

        for r in rows:
            # ✅ RESOLVE Main Question Definition record using qpf_mq_code
            main_q = db.query(QPMainQuestionDefinition).filter(
                QPMainQuestionDefinition.qp_mq_code == r.qpf_mq_code
            ).order_by(QPMainQuestionDefinition.qp_mq_id.desc()).first()

            if not main_q:
                items.append({
                    "qpf_mq_id": r.qpf_mq_id,
                    "question_text": "",
                    "marks": float(r.qpf_mtotal_marks) if r.qpf_mtotal_marks else None,
                    "course_outcome_id": None,
                    "bloom_level_id": None,
                    "co_code": None,
                    "bloom_code": None,
                    "qpf_unit_id": r.qpf_unit_id,
                    "qpf_unit_code": r.qpf_unit_code,
                    "main_question_no": None,
                    "sub_question_no": None,
                })
                continue
           
            # ✅ EXTRACTION logic for question numbers
            main_q_no = None
            sub_q_no = main_q.qp_subq_code
           
            # Try to extract main_question_no from qpf_mq_code (e.g., "Unit 1-Q1.a")
            # We look for "-Q" followed by digits
            mq_match = re.search(r'-Q(\d+)', r.qpf_mq_code or "")
            if mq_match:
                main_q_no = mq_match.group(1)

            question_text = re.sub('<.*?>', '', main_q.qp_content or "")

            # ✅ CO mapping + name (Hardcoded ID 5)
            clo_id = None
            co_code = None
            clo_map = db.query(QPMappingDefinition).filter(
                QPMappingDefinition.qp_mq_id == main_q.qp_mq_id,
                QPMappingDefinition.entity_id == CO_ENTITY_ID
            ).order_by(QPMappingDefinition.qp_map_id.desc()).first()

            if clo_map:
                clo_id = clo_map.actual_mapped_id
                co_obj = db.query(CudosClo).filter(CudosClo.clo_id == clo_id).first()
                co_code = co_obj.clo_code if co_obj else f"CO{clo_id}"

            # ✅ Bloom mapping + name (Hardcoded ID 6)
            bloom_id = None
            bloom_code = None
            bloom_map = db.query(QPMappingDefinition).filter(
                QPMappingDefinition.qp_mq_id == main_q.qp_mq_id,
                QPMappingDefinition.entity_id == BLOOM_ENTITY_ID
            ).order_by(QPMappingDefinition.qp_map_id.desc()).first()

            if bloom_map:
                bloom_id = bloom_map.actual_mapped_id
                bloom_obj = db.query(BloomLevel).filter(BloomLevel.bloom_id == bloom_id).first()
                bloom_code = bloom_obj.level if bloom_obj else f"L{bloom_id}"

            items.append({
                "qpf_mq_id": r.qpf_mq_id,
                "question_text": question_text,
                "marks": float(r.qpf_mtotal_marks) if r.qpf_mtotal_marks else 0.0,
                "course_outcome_id": clo_id,
                "bloom_level_id": bloom_id,
                "co_code": co_code,  
                "bloom_code": bloom_code,  
                "qpf_unit_id": r.qpf_unit_id,
                "qpf_unit_code": r.qpf_unit_code,
                "main_question_no": main_q_no,
                "sub_question_no": sub_q_no,
                "is_mandatory": 1 if main_q.qp_mq_flag == 1 else 0,
            })

        return returnSuccess(items)

    except Exception as exc:
        return returnException(str(exc))
   
# @router.get("/questions")
# def list_questions(
#     mode: str = Query(..., description="Type: review | assignment | bank"),
#     crs_id: Optional[int] = Query(None, description="Course id (crs_id)"),
#     search: Optional[str] = Query(None, description="Search keyword"),
#     page: int = Query(1),
#     page_size: int = Query(20),
#     db: Session = Depends(get_db),
#     current_user: dict = Depends(get_current_user),
# ):
#     """Fetch questions list from cudos_topic_question (review/assignment) or question_bank (bank).

#     Simplified: only `crs_id`, `search`, `page` and `page_size` are used.
#     """
#     try:
#         offset = (page - 1) * page_size

#         if mode not in ("review", "assignment", "bank"):
#             return returnException("Invalid mode. Use 'review', 'assignment' or 'bank'.")

#         like = f"%{search}%" if search else None

#         if mode in ("review", "assignment"):
#             # Build SQL for cudos_topic_question
#             field = "review_question" if mode == "review" else "assignment_question"
#             where_clauses = []
#             params = {}
#             if crs_id is not None:
#                 where_clauses.append("crs_id = :crs_id")
#                 params['crs_id'] = crs_id
#             if like:
#                 where_clauses.append(f"{field} LIKE :like")
#                 params['like'] = like

#             where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

#             count_sql = text(f"SELECT COUNT(*) AS cnt FROM cudos_topic_question WHERE {where_sql}")
#             total = int(db.execute(count_sql, params).scalar() or 0)

#             query_sql = text(f"SELECT question_id, {field} AS question_text, crs_id, topic_id, bloom_id FROM cudos_topic_question WHERE {where_sql} ORDER BY question_id LIMIT :limit OFFSET :offset")
#             params.update({'limit': page_size, 'offset': offset})
#             rows = db.execute(query_sql, params).mappings().all()

#             items = []
#             for r in rows:
#                 items.append({
#                     "id": r['question_id'],
#                     "question_text": r['question_text'],
#                     "crs_id": r['crs_id'],
#                     "topic_id": r['topic_id'],
#                     "bloom_id": r['bloom_id'],
#                 })

#             return returnSuccess({"total": total, "page": page, "page_size": page_size, "items": items})

#         # mode == bank
#         # Use question_bank table
#         params = {}
#         where = []
#         if crs_id is not None:
#             where.append("crs_id = :crs_id")
#             params['crs_id'] = crs_id
#         if like:
#             where.append("question_content LIKE :like")
#             params['like'] = like

#         where_sql = " AND ".join(where) if where else "1=1"
#         count_sql = text(f"SELECT COUNT(*) AS cnt FROM question_bank WHERE {where_sql}")
#         total = int(db.execute(count_sql, params).scalar() or 0)

#         query_sql = text(f"SELECT qb_id, question_content, crs_id, difficulty_level FROM question_bank WHERE {where_sql} ORDER BY qb_id LIMIT :limit OFFSET :offset")
#         params.update({'limit': page_size, 'offset': offset})
#         rows = db.execute(query_sql, params).mappings().all()

#         items = []
#         for r in rows:
#             items.append({
#                 "id": r['qb_id'],
#                 "question_text": r['question_content'],
#                 "crs_id": r['crs_id'],
#                 "difficulty_level": r.get('difficulty_level') if 'difficulty_level' in r.keys() else None,
#             })

#         return returnSuccess({"total": total, "page": page, "page_size": page_size, "items": items})

#     except Exception as exc:
#         return returnException(str(exc))

@router.get("/questions")
def list_questions(
    mode: str = Query(..., description="Type: review | assignment | bank"),
    crs_id: Optional[int] = Query(None, description="Course id (crs_id)"),
    search: Optional[str] = Query(None, description="Search keyword"),
    page: int = Query(1),
    page_size: int = Query(20),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        offset = (page - 1) * page_size

        if mode not in ("review", "assignment", "bank"):
            return returnException("Invalid mode. Use 'review', 'assignment' or 'bank'.")

        # Make course mandatory only for bank
        if mode == "bank":
            if crs_id is None:
                return returnException("Course (crs_id) is mandatory for bank mode.")

        like = f"%{search}%" if search else None

        if mode in ("review", "assignment"):
            field = "review_question" if mode == "review" else "assignment_question"
            where_clauses = []
            params = {}

            if crs_id is not None:
                where_clauses.append("crs_id = :crs_id")
                params['crs_id'] = crs_id

            if like:
                where_clauses.append(f"{field} LIKE :like")
                params['like'] = like

            where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

            count_sql = text(f"""
                SELECT COUNT(*) AS cnt
                FROM cudos_topic_question
                WHERE {where_sql}
            """)
            total = int(db.execute(count_sql, params).scalar() or 0)

            query_sql = text(f"""
                SELECT question_id, {field} AS question_text, crs_id, topic_id, bloom_id
                FROM cudos_topic_question
                WHERE {where_sql}
                ORDER BY question_id
                LIMIT :limit OFFSET :offset
            """)

            params.update({'limit': page_size, 'offset': offset})
            rows = db.execute(query_sql, params).mappings().all()

            items = [{
                "id": r["question_id"],
                "question_text": r["question_text"],
                "crs_id": r["crs_id"],
                "topic_id": r["topic_id"],
                "bloom_id": r["bloom_id"],
            } for r in rows]

            return returnSuccess({
                "total": total,
                "page": page,
                "page_size": page_size,
                "items": items
            })

        # Bank mode
        params = {"crs_id": crs_id}   # crs_id guaranteed here
        where = ["crs_id = :crs_id"]

        if like:
            where.append("question_content LIKE :like")
            params["like"] = like

        where_sql = " AND ".join(where)

        count_sql = text(f"SELECT COUNT(*) FROM question_bank WHERE {where_sql}")
        total = int(db.execute(count_sql, params).scalar() or 0)

        query_sql = text(f"""
            SELECT qb_id, question_content, crs_id, difficulty_level
            FROM question_bank
            WHERE {where_sql}
            ORDER BY qb_id
            LIMIT :limit OFFSET :offset
        """)

        params.update({"limit": page_size, "offset": offset})
        rows = db.execute(query_sql, params).mappings().all()

        items = [{
            "id": r["qb_id"],
            "question_text": r["question_content"],
            "crs_id": r["crs_id"],
            "difficulty_level": r["difficulty_level"]
        } for r in rows]

        return returnSuccess({
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": items
        })

    except Exception as exc:
        return returnException(str(exc))

@router.put("/edit-mte-framework/{qpf_id}")
def edit_mte_framework(
    qpf_id: int,
    request: MTEFrameworkUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
       
        # Fetch existing framework
        framework = db.query(QPFramework).filter(QPFramework.qpf_id == qpf_id).first()
        if not framework:
            return returnException("MTE Framework not found")
       
        # Update framework fields
        update_data = request.dict(exclude_unset=True)
       
        if "question_paper_title" in update_data:
            framework.qpf_title = update_data["question_paper_title"]
       
        if "maximum_marks" in update_data:
            framework.qpf_max_marks = update_data["maximum_marks"]
       
        if "grand_total" in update_data:
            framework.qpf_gt_marks = update_data["grand_total"]
       
        if "note" in update_data:
            framework.qpf_notes = update_data["note"]
       
        if "total_duration" in update_data:
            framework.qpf_instructions = f"Total Duration: {update_data['total_duration']}"
       
        framework.modified_by = user_id
        framework.modified_date = date.today()
       
        db.commit()
        db.refresh(framework)
       
        return returnSuccess({
            "qpf_id": framework.qpf_id,
            "question_paper_title": framework.qpf_title,
            "maximum_marks": framework.qpf_max_marks,
            "grand_total": framework.qpf_gt_marks,
            "note": framework.qpf_notes,
            "total_duration": request.total_duration if request.total_duration else None,
            "modified_by": user_id,
            "modified_date": str(framework.modified_date),
            "message": "MTE Framework updated successfully"
        })
   
    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


@router.put("/edit-mte-framework-units/{qpf_id}")
def edit_mte_framework_units(
    qpf_id: int,
    units: List[QPFUnitUpdate],
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
       
        # Verify framework exists
        framework = db.query(QPFramework).filter(QPFramework.qpf_id == qpf_id).first()
        if not framework:
            return returnException("MTE Framework not found")
       
        updated_units = []
       
        for unit_update in units:
            unit = db.query(QPFUnit).filter(
                QPFUnit.qpf_unit_id == unit_update.qpf_unit_id,
                QPFUnit.qpf_id == qpf_id
            ).first()
           
            if not unit:
                return returnException(f"Unit with ID {unit_update.qpf_unit_id} not found in this framework")
           
            # Update unit fields
            if unit_update.unit_name is not None:
                unit.qpf_unit_code = unit_update.unit_name
           
            if unit_update.no_of_questions is not None:
                unit.qpf_num_mquestions = unit_update.no_of_questions
           
            if unit_update.unit_max_marks is not None:
                unit.qpf_utotal_marks = unit_update.unit_max_marks
           
            unit.modified_by = user_id
            unit.modified_date = date.today()
           
            updated_units.append({
                "qpf_unit_id": unit.qpf_unit_id,
                "unit_name": unit.qpf_unit_code,
                "no_of_questions": unit.qpf_num_mquestions,
                "unit_max_marks": unit.qpf_utotal_marks,
            })
       
        # Update total units count in framework
        total_units = db.query(QPFUnit).filter(QPFUnit.qpf_id == qpf_id).count()
        framework.qpf_num_units = total_units
        framework.modified_by = user_id
        framework.modified_date = date.today()
       
        db.commit()
       
        return returnSuccess({
            "qpf_id": qpf_id,
            "units": updated_units,
            "total_units": total_units,
            "message": "MTE Framework units updated successfully"
        })
   
    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


@router.post("/add-mte-framework-units/{qpf_id}")
def add_mte_framework_units(
    qpf_id: int,
    units: List[QPFUnitAdd],
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")
       
        # Verify framework exists
        framework = db.query(QPFramework).filter(QPFramework.qpf_id == qpf_id).first()
        if not framework:
            return returnException("MTE Framework not found")
       
        added_units = []
       
        for unit_data in units:
            new_unit = QPFUnit(
                qpf_id=qpf_id,
                qpf_unit_code=unit_data.unit_name,
                qpf_num_mquestions=unit_data.no_of_questions,
                qpf_utotal_marks=unit_data.unit_max_marks,
                created_by=user_id,
                created_date=date.today(),
            )
           
            db.add(new_unit)
            db.flush()
           
            added_units.append({
                "qpf_unit_id": new_unit.qpf_unit_id,
                "unit_name": new_unit.qpf_unit_code,
                "no_of_questions": new_unit.qpf_num_mquestions,
                "unit_max_marks": new_unit.qpf_utotal_marks,
            })
       
        # Update total units count in framework
        total_units = db.query(QPFUnit).filter(QPFUnit.qpf_id == qpf_id).count()
        framework.qpf_num_units = total_units
        framework.modified_by = user_id
        framework.modified_date = date.today()
       
        db.commit()
       
        return returnSuccess({
            "qpf_id": qpf_id,
            "added_units": added_units,
            "total_units": total_units,
            "message": "New units added to MTE Framework successfully"
        })
   
    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


@router.delete("/framework-unit/{qpf_id}/{qpf_unit_id}")
def delete_mte_framework_unit(
    qpf_id: int,
    qpf_unit_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Delete a unit from framework."""
    try:
        user_id = current_user.get("user_id")
       
        # check if it has questions
        q_count = db.query(QPFMQuestion).filter(QPFMQuestion.qpf_unit_id == qpf_unit_id).count()
        if q_count > 0:
            return returnException("Cannot delete unit that contains questions. Delete questions first.")

        # delete unit
        db.query(QPFUnit).filter(
            QPFUnit.qpf_unit_id == qpf_unit_id,
            QPFUnit.qpf_id == qpf_id
        ).delete()
       
        # Update total units count in framework
        framework = db.query(QPFramework).filter(QPFramework.qpf_id == qpf_id).first()
        if framework:
            total_units = db.query(QPFUnit).filter(QPFUnit.qpf_id == qpf_id).count()
            framework.qpf_num_units = total_units
            framework.modified_by = user_id
            framework.modified_date = date.today()
           
        db.commit()
        return returnSuccess({"message": "Unit deleted successfully"})
    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


@router.post("/add-question/{qpf_id}/{qpf_unit_id}")
def add_question(
    qpf_id: int,
    qpf_unit_id: int,
    request: AddQuestionRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")

         # ✅ ADD THIS BLOCK HERE
        if request.marks == 0:
         return returnException("Marks coming as 0 — fix frontend")

        if not request.question_text:
         return returnException("Question text missing")
       
        # Verify framework exists
        framework = db.query(QPFramework).filter(QPFramework.qpf_id == qpf_id).first()
        if not framework:
            return returnException("MTE Framework not found")
       
        # Verify unit exists and belongs to framework
        unit = db.query(QPFUnit).filter(
            QPFUnit.qpf_unit_id == qpf_unit_id,
            QPFUnit.qpf_id == qpf_id
        ).first()
       
        if not unit:
            return returnException("Unit not found in this framework")
       
        # Create question in the framework question table (QPFMQuestion)
        # to ensure it can be fetched by get_framework_questions endpoint.
        # question = QPFMQuestion(
        #     qpf_id=qpf_id,
        #     qpf_unit_id=qpf_unit_id,
        #     qpf_unit_code=request.unit_name,
        #     #qpf_mq_code=f"{request.unit_name}-Q{request.main_question_no}" + (f".{request.sub_question_no}" if request.sub_question_no else ""),
        #     qpf_mq_code=request.question_text + (f".{request.sub_question_no}" if request.sub_question_no else ""),
        #     qpf_mtotal_marks=request.marks,
        #     #qp_content=request.question_text,   # ✅ ADD THIS (TEXT FIX)
        #     #bloom_level_id=request.bloom_level_id,
        #     #is_mandatory=request.is_mandatory,
        #     #main_question_no=request.main_question_no,
        #     #sub_question_no=request.sub_question_no,
        #     created_by=user_id,
        #     created_date=date.today(),
        # )

        # ✅ CREATE QUESTION (MAIN TABLE FOR UI)
        question = QPFMQuestion(
              qpf_id=qpf_id,
              qpf_unit_id=qpf_unit_id,
              qpf_unit_code=request.unit_name,
              qpf_mq_code=f"{request.unit_name}-Q{request.main_question_no}" + (
              f".{request.sub_question_no}" if request.sub_question_no else ""
              ),
              qpf_mtotal_marks=request.marks,
              #qp_content=request.question_text,   # ✅ VERY IMPORTANT
              created_by=user_id,
              created_date=date.today(),
           )
       

        db.add(question)
        db.flush()

          # ✅ STEP 1: create main question (REQUIRED for mapping)
        main_question = QPMainQuestionDefinition(
            qp_unitd_id=None,
            #qp_mq_flag=0,
            qp_mq_flag=1 if request.is_mandatory else 0,
            qp_mq_code=question.qpf_mq_code,
            qp_subq_code=request.sub_question_no,
            qp_content=request.question_text,
            qp_subq_marks=request.marks,
            created_by=user_id,
            created_date=date.today(),
        )

        db.add(main_question)
        db.flush()
        total_marks = framework.qpf_gt_marks if framework.qpf_gt_marks else request.marks

        # CO mapping (Fixed ID 5)
        if request.course_outcome_id:
            db.add(QPMappingDefinition(
                qp_mq_id=main_question.qp_mq_id,
                entity_id=CO_ENTITY_ID,
                actual_mapped_id=request.course_outcome_id,
                mapped_marks=request.marks,
                mapped_percentage=compute_percentage(request.marks, total_marks),
                created_by=user_id,
                created_date=date.today(),
            ))

        # Bloom mapping (Fixed ID 6)
        if request.bloom_level_id:
            db.add(QPMappingDefinition(
                qp_mq_id=main_question.qp_mq_id,
                entity_id=BLOOM_ENTITY_ID,
                actual_mapped_id=request.bloom_level_id,
                mapped_marks=request.marks,
                mapped_percentage=compute_percentage(request.marks, total_marks),
                created_by=user_id,
                created_date=date.today(),
            ))
       

        # # Create mapping entries for CLO / Bloom (if provided)
        # # Using entity ids as per system: CO=11, Bloom=23
        # mapping_entries = []

        # # compute denominator for percentage from framework grand total if available
        # denom = None
        # try:
        #     denom = framework.qpf_gt_marks if framework and getattr(framework, 'qpf_gt_marks', None) else None
        # except Exception:
        #     denom = None

        # warnings = []

        # if request.course_outcome_id:
        #     # lookup entity id for CLO/CO dynamically
        #     co_entity = db.query(CudosEntity).filter(
        #         or_(
        #             CudosEntity.alias_entity_name.ilike('%clo%'),
        #             CudosEntity.entity_name.ilike('%clo%'),
        #             CudosEntity.alias_entity_name.ilike('%co%'),
        #             CudosEntity.entity_name.ilike('%co%'),
        #         )
        #     ).first()

        #     # validate the provided CLO exists
        #     clo_obj = db.query(CudosClo).filter(CudosClo.clo_id == request.course_outcome_id).first()
        #     if not clo_obj:
        #         warnings.append('Provided Course Outcome not found; CLO mapping skipped')
        #     else:
        #         if co_entity:
        #             map_co = QPMappingDefinition(
        #                 qp_mq_id=question.qpf_mq_id,
        #                 entity_id=co_entity.entity_id,
        #                 actual_mapped_id=request.course_outcome_id,
        #                 mapped_marks=request.marks,
        #                 mapped_percentage=compute_percentage(request.marks, denom),
        #                 created_by=user_id,
        #                 created_date=date.today(),
        #             )
        #             db.add(map_co)
        #             mapping_entries.append(map_co)
        #         else:
        #             warnings.append('CLO/CO entity not found; mapping skipped')

        # if request.bloom_level_id:
        #     bloom_entity = db.query(CudosEntity).filter(
        #         or_(
        #             CudosEntity.alias_entity_name.ilike('%bloom%'),
        #             CudosEntity.entity_name.ilike('%bloom%')
        #         )
        #     ).first()

        #     if bloom_entity:
        #         map_bloom = QPMappingDefinition(
        #             #qp_mq_id=question.qp_mq_id,
        #             qp_mq_id=question.qpf_mq_id,
        #             entity_id=bloom_entity.entity_id,
        #             actual_mapped_id=request.bloom_level_id,
        #             mapped_marks=request.marks,
        #             mapped_percentage=compute_percentage(request.marks, denom),
        #             created_by=user_id,
        #             created_date=date.today(),
        #         )
        #         db.add(map_bloom)
        #         mapping_entries.append(map_bloom)
        #     else:
        #         warnings.append('Bloom entity not found; mapping skipped')

        db.commit()
        db.refresh(question)
        # attach any mapping warnings to response
        mapping_warnings = warnings if 'warnings' in locals() else []
       
        # Prepare response
        response_data = {
            "qpf_mq_id": question.qpf_mq_id,
            "qpf_unit_id": question.qpf_unit_id,
            "unit_name": request.unit_name,
            "question_code": question.qpf_mq_code,
            "question_text": request.question_text,
            "marks": float(question.qpf_mtotal_marks) if question.qpf_mtotal_marks is not None else None,
            "created_by": user_id,
            "created_date": str(question.created_date),
        }
       
        # include mapping warnings if any
        if mapping_warnings:
            response_data["mapping_warnings"] = mapping_warnings

        # Check if Bloom's level was selected and add notification/warning
        warning_message = None
        if request.bloom_level_id:
            warning_message = "Bloom's Level A1 selected is not relevant/incorrect for the defined Question. Kindly verify the Question and select the relevant Bloom's level by referring the Suggestion from IonCUDOS"
       
        if warning_message:
            response_data["warning"] = warning_message
            response_data["message"] = "Question created successfully with Bloom's Level verification"
        else:
            response_data["message"] = "Question created successfully"
       
        return returnSuccess(response_data)
   
   
    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


@router.put("/edit-question/{qpf_id}/{qpf_unit_id}")
def edit_question(
    qpf_id: int,
    qpf_unit_id: int,
    request: AddQuestionRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Edit MTE question and update its mappings across multiple tables."""
    try:
        user_id = current_user.get("user_id")
        qpf_mq_id = request.qpf_mq_id
       
        if not qpf_mq_id:
            return returnException("Question ID (qpf_mq_id) is required for editing")

        # 1. Update Framework Question (the one shown in UI list)
        q = db.query(QPFMQuestion).filter(QPFMQuestion.qpf_mq_id == qpf_mq_id).first()
        if not q:
            return returnException("Framework Question not found")

        old_code = q.qpf_mq_code
        new_code = f"{request.unit_name}-Q{request.main_question_no}" + (
            f".{request.sub_question_no}" if request.sub_question_no else ""
        )

        q.qpf_id = request.qpf_id
        q.qpf_unit_id = request.qpf_unit_id
        q.qpf_unit_code = request.unit_name
        q.qpf_mq_code = new_code
        q.qpf_mtotal_marks = request.marks
        q.qpf_is_mandatory = request.is_mandatory
        q.modify_by = user_id
        q.modify_date = datetime.now()

        # 2. Update Main Question Definition
        main_q = db.query(QPMainQuestionDefinition).filter(
            QPMainQuestionDefinition.qp_mq_code == old_code
        ).order_by(QPMainQuestionDefinition.qp_mq_id.desc()).first()

        if main_q:
            main_q.qp_mq_code = new_code
            main_q.qp_subq_code = request.sub_question_no
            main_q.qp_content = request.question_text
            main_q.qp_mq_flag = 1 if request.is_mandatory else 0
            main_q.qp_subq_marks = request.marks
            main_q.modify_by = user_id
            main_q.modify_date = datetime.now()
           
            # 3. Update Mappings (linked to main_q.qp_mq_id)
            # Remove old mappings for this definition
            db.query(QPMappingDefinition).filter(QPMappingDefinition.qp_mq_id == main_q.qp_mq_id).delete()

            # Add new mappings
            framework = db.query(QPFramework).filter(QPFramework.qpf_id == qpf_id).first()
            total_marks = framework.qpf_gt_marks if framework and framework.qpf_gt_marks else request.marks

            if request.course_outcome_id:
                db.add(QPMappingDefinition(
                    qp_mq_id=main_q.qp_mq_id,
                    entity_id=CO_ENTITY_ID,
                    actual_mapped_id=request.course_outcome_id,
                    mapped_marks=request.marks,
                    mapped_percentage=compute_percentage(request.marks, total_marks),
                    created_by=user_id,
                    created_date=datetime.now(),
                ))

            if request.bloom_level_id:
                db.add(QPMappingDefinition(
                    qp_mq_id=main_q.qp_mq_id,
                    entity_id=BLOOM_ENTITY_ID,
                    actual_mapped_id=request.bloom_level_id,
                    mapped_marks=request.marks,
                    mapped_percentage=compute_percentage(request.marks, total_marks),
                    created_by=user_id,
                    created_date=datetime.now(),
                ))

        db.commit()
        return returnSuccess({"message": "Question updated successfully"})
    except Exception as exc:
        db.rollback()
        return returnException(str(exc))

@router.delete("/framework_questions/{qpf_mq_id}")
def delete_framework_question(
    qpf_mq_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Delete framework question and its mappings."""
    try:
        # Find the question in framework table
        q = db.query(QPFMQuestion).filter(QPFMQuestion.qpf_mq_id == qpf_mq_id).first()
        if not q:
            return returnException("Question not found")
           
        # Also find in main definition table via code
        main_q = db.query(QPMainQuestionDefinition).filter(
            QPMainQuestionDefinition.qp_mq_code == q.qpf_mq_code
        ).order_by(QPMainQuestionDefinition.qp_mq_id.desc()).first()
       
        if main_q:
            # Delete mappings
            db.query(QPMappingDefinition).filter(QPMappingDefinition.qp_mq_id == main_q.qp_mq_id).delete(synchronize_session=False)
           
            # Delete or mapping if exists
            db.execute(
                text(f"DELETE FROM {QPOrMappingDefinition.__tablename__} WHERE FIND_IN_SET(:qid, question_one) OR FIND_IN_SET(:qid, question_two)"),
                {"qid": main_q.qp_mq_id}
            )
            # Delete from main def
            db.delete(main_q)
           
        # Delete from framework table
        db.delete(q)
       
        db.commit()
        return returnSuccess({"message": "Question deleted successfully"})
    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


@router.get("/or-mappings/{qpd_id}")
def get_or_mappings(
    qpd_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        mappings = db.query(QPOrMappingDefinition).filter(
            QPOrMappingDefinition.qpd_id == qpd_id
        ).all()
       
        result = []
        for m in mappings:
            result.append({
                "qp_or_map_id": m.qp_or_map_id,
                "question_one": [int(x) for x in m.question_one.split(",") if x.strip()] if m.question_one else [],
                "question_two": [int(x) for x in m.question_two.split(",") if x.strip()] if m.question_two else [],
                "or_type": m.or_type
            })
           
        return returnSuccess(result)
    except Exception as exc:
        return returnException(str(exc))


@router.post("/or-mapping")
def map_or_questions(
    request: ORMappingRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    try:
        user_id = current_user.get("user_id")

        # delete old mappings for this qpd_id to support overwrite
        db.query(QPOrMappingDefinition).filter(
            QPOrMappingDefinition.qpd_id == request.qpd_id
        ).delete(synchronize_session=False)

        # validate qpd exists

        # validate qpd exists
        from app.db.models import QPDefinition
        qpd = db.query(QPDefinition).filter(QPDefinition.qpd_id == request.qpd_id).first()
        # Ensure parent paper exists
        if not qpd:
            return returnException(f"Question Paper Definition with ID {request.qpd_id} not found.")

        inserted = []
        for row in request.mappings:
            # parse IDs (allow list or comma-separated string)
            def parse_ids(val):
                if isinstance(val, list):
                    return [int(x) for x in val]
                if isinstance(val, str):
                    parts = [p.strip() for p in val.split(",") if p.strip()]
                    return [int(x) for x in parts]
                return []

            q1 = parse_ids(row.question_one)
            q2 = parse_ids(row.question_two)

            # error if same question selected in both sets
            common = set(q1).intersection(set(q2))
            if common:
                return returnException("ERROR: You have selected same questions in Question Set - I and Question Set - II")

            # mandatory questions not allowed
            if q1 or q2:
                qids = list(set(q1) | set(q2))
                mand_rows = db.query(QPMainQuestionDefinition).filter(
                    QPMainQuestionDefinition.qp_mq_id.in_(qids),
                    QPMainQuestionDefinition.qp_mq_flag == 1,
                ).all()
                if mand_rows:
                    # Deduplicate by id and present code (fallback to id)
                    seen = set()
                    formatted = []
                    for r in mand_rows:
                        if r.qp_mq_id in seen:
                            continue
                        seen.add(r.qp_mq_id)
                        label = (r.qp_mq_code or str(r.qp_mq_id)).strip()
                        formatted.append(label)
                    return returnException(
                        "Mandatory questions are not allowed to be mapped with OR option. Mandatory questions are: "
                        + ",".join(formatted)
                    )

            # store as comma-separated strings
            q1_str = ",".join(str(x) for x in q1) if q1 else None
            q2_str = ",".join(str(x) for x in q2) if q2 else None

            # ensure created_by exists in iems_users, otherwise store NULL and warn
            user_exists = db.query(IEMSUsers).filter(IEMSUsers.id == user_id).first()
            cb = user_id if user_exists else None
            if not user_exists:
                # collect warning to inform caller
                if 'or_warnings' not in locals():
                    or_warnings = []
                or_warnings.append('Current user not found in users table; created_by set to NULL')

            or_row = QPOrMappingDefinition(
                qpd_id=request.qpd_id,
                question_one=q1_str,
                question_two=q2_str,
                or_type=row.or_type or 0,
                created_by=cb,
                created_date=date.today(),
            )
            db.add(or_row)
            db.flush()
            inserted.append(or_row.qp_or_map_id)

        db.commit()

        return returnSuccess({"mapped_ids": inserted, "message": "OR mappings created successfully"})

    except Exception as exc:
        db.rollback()
        return returnException(str(exc))


@router.get("/qp-analysis")
def qp_analysis(
    qpd_id: Optional[int] = Query(None, description="Question paper definition ID (qpd_id)"),
    qpf_id: Optional[int] = Query(None, description="Question paper framework ID (qpf_id)"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """Perform analysis on either a QPD (Definition) or a QPF (Framework)."""
    try:
        # 1. Determine baseline data (Total Marks and Questions)
        total_marks = 0
        questions = []
       
        if qpf_id:
            # Analyze Framework
            fw = db.query(QPFramework).filter(QPFramework.qpf_id == qpf_id).first()
            if not fw:
                return returnException("Framework not found")
            total_marks = fw.qpf_gt_marks or fw.qpf_max_marks or 0
            questions = db.query(QPFMQuestion).filter(QPFMQuestion.qpf_id == qpf_id).all()
        elif qpd_id:
            # Analyze Definition
            qpd = db.query(QPDefinition).filter(QPDefinition.qpd_id == qpd_id).first()
            if not qpd:
                return returnException("Question paper definition not found")
            total_marks = qpd.qpd_gt_marks or qpd.qpd_max_marks or 0
            # get unit ids
            unit_ids = [u.qpd_unitd_id for u in db.query(QPUnitDefinition).filter(QPUnitDefinition.qpd_id == qpd_id).all()]
            questions = db.query(QPMainQuestionDefinition).filter(QPMainQuestionDefinition.qp_unitd_id.in_(unit_ids)).all() if unit_ids else []
        else:
            return returnException("Either qpd_id or qpf_id is required")

        total_questions = len(questions)
        equal_mark_per_question = float(total_marks) / total_questions if total_marks and total_questions else 0

        co_distribution = {}  # {id: marks}
        bloom_distribution = {}  # {id: marks}
        bloom_qcount = {}  # {id: count}

        for q in questions:
            q_marks = float(getattr(q, 'qpf_mtotal_marks', None) or getattr(q, 'qp_subq_marks', None) or 0)

            # For framework (QPF) questions, read mappings from QPMappingDefinition
            clo_id = None
            bl_id = None
           
            # Resolve main_q once for this question
            main_q = db.query(QPMainQuestionDefinition).filter(
                QPMainQuestionDefinition.qp_mq_code == getattr(q, 'qpf_mq_code', None)
            ).order_by(QPMainQuestionDefinition.qp_mq_id.desc()).first()

            if main_q:
                # Resolve CO mapping (Fixed ID 5)
                clo_map = db.query(QPMappingDefinition).filter(
                    QPMappingDefinition.qp_mq_id == main_q.qp_mq_id,
                    QPMappingDefinition.entity_id == CO_ENTITY_ID
                ).order_by(QPMappingDefinition.qp_map_id.desc()).first()
                if clo_map:
                    clo_id = clo_map.actual_mapped_id

                # Resolve Bloom mapping (Fixed ID 6)
                bl_map = db.query(QPMappingDefinition).filter(
                    QPMappingDefinition.qp_mq_id == main_q.qp_mq_id,
                    QPMappingDefinition.entity_id == BLOOM_ENTITY_ID
                ).order_by(QPMappingDefinition.qp_map_id.desc()).first()
                if bl_map:
                    bl_id = bl_map.actual_mapped_id

            if clo_id:
                co_distribution[clo_id] = co_distribution.get(clo_id, 0.0) + q_marks

            if bl_id:
                bloom_distribution[bl_id] = bloom_distribution.get(bl_id, 0.0) + q_marks
                bloom_qcount[bl_id] = bloom_qcount.get(bl_id, 0) + 1

        # Format results
        co_data = []
        total_co_marks = sum(co_distribution.values())
        for cid, mks in co_distribution.items():
            co_obj = db.query(CudosClo).filter(CudosClo.clo_id == cid).first()
            co_data.append({
                'co_id': cid,
                'co_code': co_obj.clo_code if co_obj else f"CO{cid}",
                'marks': mks,
                'percent': (mks * 100.0 / total_co_marks) if total_co_marks else 0
            })

        bloom_actual = []
        total_bl_marks = sum(bloom_distribution.values())
        for bid, mks in bloom_distribution.items():
            bl_obj = db.query(BloomLevel).filter(BloomLevel.bloom_id == bid).first()
            bloom_actual.append({
                'bloom_id': bid,
                'bloom_level': bl_obj.level if bl_obj else f"L{bid}",
                'marks': mks,
                'percent': (mks * 100.0 / total_bl_marks) if total_bl_marks else 0
            })

        bloom_equal = []
        total_qcount = sum(bloom_qcount.values())
        for bid, count in bloom_qcount.items():
            bl_obj = db.query(BloomLevel).filter(BloomLevel.bloom_id == bid).first()
            mks = float(count) * equal_mark_per_question
            bloom_equal.append({
                'bloom_id': bid,
                'bloom_level': bl_obj.level if bl_obj else f"L{bid}",
                'question_count': count,
                'marks': mks,
                'percent': (mks * 100.0 / (equal_mark_per_question * total_qcount)) if total_qcount and equal_mark_per_question else 0
            })

        return returnSuccess({
            'bloom_equal': bloom_equal,
            'bloom_actual': bloom_actual,
            'co_distribution': co_data,
            'total_questions': total_questions,
            'equal_mark_per_question': equal_mark_per_question
        })

    except Exception as exc:
        return returnException(str(exc))
   



# --- 9. File Management APIs --------------------------------------------------
UPLOAD_DIR = os.path.join("uploads", "qp")
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@router.post("/upload-qp-file")
async def upload_qp_file(
    file: UploadFile = File(...),
    academic_batch_id: Optional[int] = Form(None),
    semester_id: Optional[int] = Form(None),
    crs_id: Optional[int] = Form(None),
    qpd_type: Optional[int] = Form(None),
    section_id: Optional[int] = Form(None),
    ao_id: Optional[int] = Form(None),
    qpd_id: Optional[int] = Form(None),
    upload_by: Optional[int] = Form(None),
    db: Session = Depends(get_db)
):
    file_path = ""
    try:
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        unique_filename = f"{timestamp}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        new_upload = QPUpload(
            academic_batch_id=academic_batch_id,
            semester_id=semester_id,
            crs_id=crs_id,
            qpd_type=qpd_type,
            section_id=section_id,
            ao_id=ao_id,
            qpd_id=qpd_id,
            file_name=unique_filename,
            upload_by=upload_by or 1,
            uplaod_date=dt.date.today()
        )
        db.add(new_upload)
        db.commit()
        return returnSuccess({"doc_id": new_upload.doc_id, "file_name": unique_filename})
    except Exception as e:
        db.rollback()
        if file_path and os.path.exists(file_path): os.remove(file_path)
        return returnException(str(e))