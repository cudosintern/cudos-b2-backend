import io
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import datetime
from typing import List, Optional

from app.api.v1.cudo_module.attainment.mte_co_attainment.repository.mte_repository import MTERepository
from app.api.v1.cudo_module.attainment.mte_co_attainment.service.mte_calculator import MTECalculator
from app.db.models import (
    IEMSemester,
    IEMSCourses,
    CudosClo,
    IEMSAssessmentOccasions,
    IEMSAcademicBatch,
    CudosAttainmentLevelCourse,
    CudosTierIISectionCloOverallCiaAttainment,
    CudosTierIIStudentSectionCloOverallCiaAttainment,
    CudosTierIISectionCloAoAttainment,
    CudosTierIIStudentSectionCloAoAttainment,
)

class MTEService:

    # ==================================
    # CURRICULA DROPDOWN
    # ==================================
    @staticmethod
    def get_curricula(db: Session, org_id: int):
        from app.db.models import IEMSAcademicBatch, IEMProgram
        curricula_with_pgm = (
            db.query(IEMSAcademicBatch, IEMProgram.pgm_title)
            .outerjoin(IEMProgram, IEMSAcademicBatch.pgm_id == IEMProgram.pgm_id)
            .filter(
                IEMSAcademicBatch.org_id == org_id,
                IEMSAcademicBatch.status == 1
            )
            .all()
        )
        return [
            {
                "academic_batch_id": c.academic_batch_id,
                "academic_batch": f"{c.academic_batch_code} - {c.academic_batch_desc}",
                "pgm_title": pgm_title
            }
            for c, pgm_title in curricula_with_pgm
        ]

    # ==================================
    # TERMS DROPDOWN
    # ==================================
    @staticmethod
    def get_terms(db: Session, curriculum_id: int):
        terms = MTERepository.get_terms(db, curriculum_id)
        return [
            {
                "semester_id": t.semester_id,
                "semester": t.term_name or f"Semester {t.semester}"
            }
            for t in terms
        ]

    # ==================================
    # COURSE DROPDOWN
    # ==================================
    @staticmethod
    def get_courses(
        db: Session,
        term_id: int,
        user_id: int,
        user_role: str
    ):
        sems = db.query(IEMSemester).filter(IEMSemester.semester_id == term_id).first()
        if not sems:
            raise HTTPException(status_code=404, detail="Term (semester) not found.")
            
        courses = MTERepository.get_courses(
            db=db,
            academic_batch_id=sems.academic_batch_id,
            semester_num=sems.semester,
            user_id=user_id,
            user_role=user_role
        )

        return [
            {
                "course_id": c.crs_id,
                "course_code": c.crs_code,
                "course_name": c.crs_title or "",
                "total_mte_weightage": float(c.mte_weightage or 0.0)
            }
            for c in courses
        ]

    # ==================================
    # MTE OCCASIONS
    # ==================================
    @staticmethod
    def get_mte_occasions(
        db: Session,
        curriculum_id: int,
        term_id: int,
        course_id: int,
        section_id: Optional[int] = None
    ):
        sems = db.query(IEMSemester).filter(IEMSemester.semester_id == term_id).first()
        semester_num = sems.semester if sems else term_id
        
        occasions = MTERepository.get_mte_occasions(
            db=db,
            academic_batch_id=curriculum_id,
            semester_id=term_id,
            crs_id=course_id
        )
        
        qpd_ids = [o.qpd_id for o in occasions if o.qpd_id is not None]
        qp_rollout_map = {}
        if qpd_ids:
            from app.db.models import QPDefinition as CudosQPDefinition
            qps = db.query(CudosQPDefinition).filter(CudosQPDefinition.qpd_id.in_(qpd_ids)).all()
            qp_rollout_map = {q.qpd_id: q.qp_rollout for q in qps}
            
        return [
            {
                "ao_id": o.ao_id,
                "description": o.ao_name,
                "qpd_id": o.qpd_id,
                "is_rollout": qp_rollout_map.get(o.qpd_id) == 2 if o.qpd_id else False
            }
            for o in occasions
        ]

    # ==================================
    # COURSE LEVELS
    # ==================================
    @staticmethod
    def get_course_levels(db: Session, course_id: int):
        levels = MTERepository.get_course_levels(db, course_id)
        return [
            {
                "level_name": l.attainment_level_name_alias or l.attainment_level_name,
                "level_value": int(l.attainment_level_value or 0),
                "direct_percentage": float(l.mte_direct_percentage or 0.0),
                "operator": l.conditional_opr or ">=",
                "target_percentage": float(l.mte_target_percentage or 0.0)
            }
            for l in levels
        ]

    # ==================================
    # CALCULATE MTE
    # ==================================
    @staticmethod
    def calculate_mte(
        db: Session,
        curriculum_id: int,
        term_id: int,
        course_id: int,
        section_id: Optional[int],
        selected_occasion_ids: List[int],
        user_id: int
    ):
        # 1. Fetch course details and CLOs
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == course_id).first()
        if not course:
            raise HTTPException(status_code=404, detail="Course not found.")
            
        mte_weightage = float(course.mte_weightage or 0.0)
        
        clos = MTERepository.get_mapped_course_clos(db, curriculum_id, term_id, course_id, selected_occasion_ids)
        if not clos:
            all_clos = MTERepository.get_course_clos(db, curriculum_id, term_id, course_id)
            if not all_clos:
                raise HTTPException(status_code=404, detail="Course Outcomes (CLOs) not configured for this course.")

        sems = db.query(IEMSemester).filter(IEMSemester.semester_id == term_id).first()
        semester_num = sems.semester if sems else term_id
        all_occasions = MTERepository.get_mte_occasions(db, curriculum_id, term_id, course_id)
        all_occasion_ids = {ao.ao_id for ao in all_occasions}
        selected_set = set(selected_occasion_ids)
        
        # 3. Perform 6-Point Readiness Checks
        all_ready = True
        readiness_status = []
        validation_failures = {
            "missing_marks": [],
            "missing_qp": [],
            "not_rolled_out": [],
            "missing_mapping": [],
            "missing_attainment": []
        }
        
        if len(all_occasions) == 0:
            all_ready = False
            readiness_status.append({
                "check_name": "MTE Occasions Check",
                "passed": False,
                "error_message": "No MTE occasion exists for the course.",
                "action_message": "Configure MTE occasion first",
                "occasion_id": None
            })
        
        calc_type = MTERepository.get_co_calculation_type_value(db)

        for ao in all_occasions:
            if ao.ao_id not in selected_set:
                continue
                
            qpd_id = ao.qpd_id
            if not qpd_id:
                all_ready = False
                validation_failures["missing_qp"].append(ao.ao_name)
                readiness_status.append({
                    "check_name": f"QP definition check for {ao.ao_name}",
                    "passed": False,
                    "error_message": "QP definition is missing.",
                    "action_message": "Create QP for this occasion",
                    "occasion_id": ao.ao_id
                })
                continue
                
            from app.db.models import QPDefinition as CudosQPDefinition
            qpd = db.query(CudosQPDefinition).filter(CudosQPDefinition.qpd_id == qpd_id).first()
            if not qpd:
                all_ready = False
                validation_failures["missing_qp"].append(ao.ao_name)
                readiness_status.append({
                    "check_name": f"QP definition check for {ao.ao_name}",
                    "passed": False,
                    "error_message": "QP definition is missing.",
                    "action_message": "Create QP for this occasion",
                    "occasion_id": ao.ao_id
                })
                continue
                
            if qpd.qp_rollout != 2:
                all_ready = False
                validation_failures["not_rolled_out"].append(ao.ao_name)
                readiness_status.append({
                    "check_name": f"QP rollout check for {ao.ao_name}",
                    "passed": False,
                    "error_message": "QP definition exists but qp_rollout is not 2.",
                    "action_message": "Rollout QP for this occasion",
                    "occasion_id": ao.ao_id
                })
                continue
                
            marks_exist = MTERepository.check_student_marks_exist(db, qpd_id)
            if not marks_exist:
                all_ready = False
                validation_failures["missing_marks"].append(ao.ao_name)
                readiness_status.append({
                    "check_name": f"Student marks check for {ao.ao_name}",
                    "passed": False,
                    "error_message": "Student marks are not imported.",
                    "action_message": "Upload course MTE data",
                    "occasion_id": ao.ao_id
                })
                continue
                
            mapping_exists = MTERepository.check_co_mapping_exists(db, qpd_id)
            if not mapping_exists:
                all_ready = False
                validation_failures["missing_mapping"].append(ao.ao_name)
                readiness_status.append({
                    "check_name": f"CO mapping check for {ao.ao_name}",
                    "passed": False,
                    "error_message": "CO mapped questions are missing.",
                    "action_message": "Map questions to COs",
                    "occasion_id": ao.ao_id
                })
                continue
                
            if calc_type != "3":
                attainment_exists = MTERepository.check_attainment_rows_exist(db, ao.ao_id, course_id)
                if not attainment_exists:
                    all_ready = False
                    validation_failures["missing_attainment"].append(ao.ao_name)
                    readiness_status.append({
                        "check_name": f"CO attainment rows check for {ao.ao_name}",
                        "passed": False,
                        "error_message": "CO attainment rows are missing in precomputed mode.",
                        "action_message": "Generate CO attainment first",
                        "occasion_id": ao.ao_id
                    })
                    continue
            
            readiness_status.append({
                "check_name": f"Readiness check for {ao.ao_name}",
                "passed": True,
                "occasion_id": ao.ao_id
            })

        # If any validation failed or no occasions are selected, we cannot proceed with calculation.
        if not selected_occasion_ids or not all_ready:
            return {
                "readiness_status": readiness_status,
                "co_rows": [],
                "course_levels": MTEService.get_course_levels(db, course_id),
                "can_finalize": False,
                "graph_data": {
                    "x": [],
                    "y": [],
                    "tooltips": [],
                    "series_label": "Threshold Direct Attainment %",
                    "y_min": 0,
                    "y_max": 100,
                    "y_tick_interval": 10,
                },
                "actual_course_attainment": 0.0,
                "course_attainment_after_weightage": 0.0,
                "validation_failures": validation_failures
            }


        # 4. Fetch Attainment levels/rules
        attainment_levels = MTERepository.get_attainment_rules(db, curriculum_id, term_id, course_id)
        if not attainment_levels:
            raise HTTPException(status_code=400, detail="Course attainment levels not configured.")

        # 5. Execute calculations based on mode
        calc_type = MTERepository.get_co_calculation_type_value(db)
        
        if calc_type == "3":
            # Raw mode: calculate from student_assessment
            raw_marks = MTERepository.get_student_marks_for_occasions(db, course_id, selected_occasion_ids)
            co_rows = MTECalculator.calculate_raw_attainment(
                raw_marks=raw_marks,
                attainment_levels=attainment_levels,
                mte_weightage=mte_weightage,
                clos=clos
            )
        else:
            # Precomputed mode: average from tier_ii_section_clo_ao_attainment
            precomputed = MTERepository.get_precomputed_attainment(db, curriculum_id, term_id, course_id, selected_occasion_ids)
            co_rows = MTECalculator.calculate_precomputed_attainment(
                precomputed_rows=precomputed,
                mte_weightage=mte_weightage,
                clos=clos
            )

        # 6. Calculate summary values
        actual_attainment = 0.0
        weighted_attainment = 0.0
        if co_rows:
            actual_attainment = sum(row["threshold_direct_attainment"] for row in co_rows) / len(co_rows)
            weighted_attainment = sum(row["weighted_threshold_attainment"] for row in co_rows) / len(co_rows)

        # 7. Construct graph data
        graph_x = [row["clo_code"] for row in co_rows]
        graph_y = [row["threshold_direct_attainment"] for row in co_rows]
        graph_tooltips = [f"{row['clo_code']}: {row['clo_statement']}" for row in co_rows]

        graph_data = {
            "x": graph_x,
            "y": graph_y,
            "tooltips": graph_tooltips,
            "series_label": "Threshold Direct Attainment %",
            "y_min": 0,
            "y_max": 100,
            "y_tick_interval": 10
        }

        # 8. Check finalize permission (all available occasions must be selected + ready)
        can_finalize = all_ready and (selected_set == all_occasion_ids)

        return {
            "readiness_status": readiness_status,
            "co_rows": co_rows,
            "course_levels": MTEService.get_course_levels(db, course_id),
            "can_finalize": can_finalize,
            "graph_data": graph_data,
            "actual_course_attainment": round(actual_attainment, 2),
            "course_attainment_after_weightage": round(weighted_attainment, 2),
            "validation_failures": validation_failures
        }

    # ==================================
    # MAPPED QUESTIONS
    # ==================================
    @staticmethod
    def get_mapped_questions(
        db: Session,
        clo_id: int,
        course_id: int,
        selected_occasion_ids: List[int],
        section_id: Optional[int] = None
    ):
        questions = MTERepository.get_mapped_questions(db, clo_id, course_id, selected_occasion_ids)
        return [
            {
                "qp_mq_code": q.qp_mq_code,
                "qp_subq_code": q.qp_subq_code or "",
                "qp_subq_marks": float(q.qp_subq_marks or 0.0),
                "mapped_marks": float(q.mapped_marks or 0.0),
                "mapped_percentage": float(q.mapped_percentage or 0.0),
                "clo_code": q.clo_code,
                "ao_name": q.ao_name,
                "qp_content": q.qp_content,
                "clo_statement": q.clo_statement
            }
            for q in questions
        ]

    # ==================================
    # CO DRILLDOWN
    # ==================================
    @staticmethod
    def get_co_drilldown(
        db: Session,
        clo_id: int,
        course_id: int,
        selected_occasion_ids: List[int],
        section_id: Optional[int] = None
    ):
        # Fetch precomputed drilldown if not raw mode
        calc_type = MTERepository.get_co_calculation_type_value(db)
        
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == course_id).first()
        mte_weightage = float(course.mte_weightage or 0.0) if course else 0.0
        
        clo = db.query(CudosClo).filter(CudosClo.clo_id == clo_id).first()
        clo_code = clo.clo_code if clo else ""
        clo_statement = clo.clo_statement if clo else ""

        if calc_type != "3":
            # Precomputed mode: fetch from ao_attainment rows
            rows = (
                db.query(
                    IEMSAssessmentOccasions.ao_name,
                    CudosTierIISectionCloAoAttainment.threshold_direct_attainment,
                    CudosTierIISectionCloAoAttainment.attainment_level
                )
                .join(
                    CudosTierIISectionCloAoAttainment,
                    IEMSAssessmentOccasions.ao_id == CudosTierIISectionCloAoAttainment.ao_id
                )
                .filter(
                    CudosTierIISectionCloAoAttainment.clo_id == clo_id,
                    CudosTierIISectionCloAoAttainment.crs_id == course_id,
                    CudosTierIISectionCloAoAttainment.ao_id.in_(selected_occasion_ids),
                    CudosTierIISectionCloAoAttainment.assess_type == 3,
                    or_(
                        CudosTierIISectionCloAoAttainment.section_id == 0,
                        CudosTierIISectionCloAoAttainment.section_id.is_(None),
                    ),
                )
                .all()
            )
            return [
                {
                    "ao_name": r.ao_name,
                    "mte_weightage": mte_weightage,
                    "clo_code": clo_code,
                    "clo_statement": clo_statement,
                    "attainment_percentage": float(r.threshold_direct_attainment or 0.0),
                    "attainment_level": float(r.attainment_level or 0.0)
                }
                for r in rows
            ]
        else:
            # Raw mode: calculate drilldown on the fly for each occasion
            attainment_levels = MTERepository.get_attainment_rules(db, clo.academic_batch_id, clo.semester_id, course_id) if clo else []
            drilldowns = []
            
            for ao_id in selected_occasion_ids:
                ao = db.query(IEMSAssessmentOccasions).filter(IEMSAssessmentOccasions.ao_id == ao_id).first()
                ao_name = ao.ao_name if ao else f"Occasion {ao_id}"
                
                # Run calc for single occasion
                raw_marks = MTERepository.get_student_marks_for_occasions(db, course_id, [ao_id])
                co_calc = MTECalculator.calculate_raw_attainment(
                    raw_marks=raw_marks,
                    attainment_levels=attainment_levels,
                    mte_weightage=mte_weightage,
                    clos=[clo] if clo else []
                )
                
                attainment_pct = 0.0
                attainment_lvl = 0.0
                if co_calc:
                    attainment_pct = co_calc[0]["threshold_direct_attainment"]
                    attainment_lvl = co_calc[0]["attainment_level"]
                    
                drilldowns.append({
                    "ao_name": ao_name,
                    "mte_weightage": mte_weightage,
                    "clo_code": clo_code,
                    "clo_statement": clo_statement,
                    "attainment_percentage": attainment_pct,
                    "attainment_level": attainment_lvl
                })
            return drilldowns

    # ==================================
    # FINALIZE MTE
    # ==================================
    @staticmethod
    def finalize_mte(
        db: Session,
        curriculum_id: int,
        term_id: int,
        course_id: int,
        section_id: Optional[int],
        selected_occasion_ids: List[int],
        user_id: int
    ):
        try:
            # 1. Run calculate to check readiness and get calculated results
            calc_results = MTEService.calculate_mte(
                db=db,
                curriculum_id=curriculum_id,
                term_id=term_id,
                course_id=course_id,
                section_id=section_id,
                selected_occasion_ids=selected_occasion_ids,
                user_id=user_id
            )
            
            # If we cannot finalize (readiness failed, or not all occasions selected), raise error
            if not calc_results.get("can_finalize"):
                raise HTTPException(
                    status_code=400,
                    detail="Cannot finalize MTE attainment. Ensure all MTE occasions are selected and all readiness checks pass."
                )

            course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == course_id).first()
            mte_weightage = float(course.mte_weightage or 0.0) if course else 0.0
            attainment_levels = MTERepository.get_attainment_rules(db, curriculum_id, term_id, course_id)

            # 2. Delete existing overall MTE rows from both tables
            db.query(CudosTierIISectionCloOverallCiaAttainment).filter(
                CudosTierIISectionCloOverallCiaAttainment.academic_batch_id == curriculum_id,
                CudosTierIISectionCloOverallCiaAttainment.semester_id == term_id,
                CudosTierIISectionCloOverallCiaAttainment.crs_id == course_id,
                CudosTierIISectionCloOverallCiaAttainment.assess_type == 3,
                or_(
                    CudosTierIISectionCloOverallCiaAttainment.section_id == 0,
                    CudosTierIISectionCloOverallCiaAttainment.section_id.is_(None)
                )
            ).delete()

            db.query(CudosTierIIStudentSectionCloOverallCiaAttainment).filter(
                CudosTierIIStudentSectionCloOverallCiaAttainment.academic_batch_id == curriculum_id,
                CudosTierIIStudentSectionCloOverallCiaAttainment.semester_id == term_id,
                CudosTierIIStudentSectionCloOverallCiaAttainment.crs_id == course_id,
                or_(
                    CudosTierIIStudentSectionCloOverallCiaAttainment.section_id == 0,
                    CudosTierIIStudentSectionCloOverallCiaAttainment.section_id.is_(None)
                )
            ).delete()

            # 3. Calculate and insert overall CO rows
            co_rows = calc_results["co_rows"]
            for row in co_rows:
                overall_row = CudosTierIISectionCloOverallCiaAttainment(
                    assess_type=3,
                    ao_id=selected_occasion_ids[0] if selected_occasion_ids else None,
                    academic_batch_id=curriculum_id,
                    semester_id=term_id,
                    crs_id=course_id,
                    section_id=None,
                    clo_id=row["clo_id"],
                    average_clo_da_attainment=row["average_direct_attainment"],
                    threshold_clo_da_attainment=row["threshold_direct_attainment"],
                    individual_weightage=int(mte_weightage),
                    individual_da_percentage=row["weighted_threshold_attainment"],
                    attainment_level=row["attainment_level"],
                    created_by=user_id,
                    created_date=datetime.now().date()
                )
                db.add(overall_row)

            # 4. Calculate and insert student overall rows
            calc_type = MTERepository.get_co_calculation_type_value(db)
            
            if calc_type == "3":
                # Raw student calculation
                raw_marks = MTERepository.get_student_marks_for_occasions(db, course_id, selected_occasion_ids)
                student_rows = MTECalculator.calculate_student_overall_attainment(
                    raw_marks=raw_marks,
                    attainment_levels=attainment_levels,
                    mte_weightage=mte_weightage
                )
            else:
                # Precomputed mode student aggregation
                # Fetch student-level ao attainment rows
                student_ao_rows = (
                    db.query(CudosTierIIStudentSectionCloAoAttainment)
                    .filter(
                        CudosTierIIStudentSectionCloAoAttainment.academic_batch_id == curriculum_id,
                        CudosTierIIStudentSectionCloAoAttainment.semester_id == term_id,
                        CudosTierIIStudentSectionCloAoAttainment.crs_id == course_id,
                        CudosTierIIStudentSectionCloAoAttainment.ao_id.in_(selected_occasion_ids),
                        CudosTierIIStudentSectionCloAoAttainment.assess_type == 3,
                        or_(
                            CudosTierIIStudentSectionCloAoAttainment.section_id == 0,
                            CudosTierIIStudentSectionCloAoAttainment.section_id.is_(None),
                        ),
                    )
                    .all()
                )
                student_rows = MTECalculator.calculate_student_overall_precomputed(
                    student_ao_rows=student_ao_rows,
                    mte_weightage=mte_weightage
                )

            for stud_row in student_rows:
                overall_student = CudosTierIIStudentSectionCloOverallCiaAttainment(
                    academic_batch_id=curriculum_id,
                    semester_id=term_id,
                    crs_id=course_id,
                    section_id=None,
                    student_name=stud_row["student_name"],
                    student_usn=stud_row["student_usn"],
                    clo_id=stud_row["clo_id"],
                    cia_weightage=int(mte_weightage),
                    average_ao_direct_attainment=stud_row["average_clo_da_attainment"],
                    threshold_ao_direct_attainment=stud_row["threshold_clo_da_attainment"],
                    attainment_level=stud_row["attainment_level"],
                    created_by=user_id,
                    created_date=datetime.now().date()
                )
                db.add(overall_student)

            # 5. Update course table to finalize MTE flag
            if course:
                course.crs_mte_finalize_flag = 1
                db.add(course)

            # Commit the transaction
            db.commit()
            return {
                "success": True,
                "message": "MTE attainment finalized successfully."
            }
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Finalization failed: {e}")

    # ==================================
    # FINALIZED DISPLAY DATA
    # ==================================
    @staticmethod
    def get_finalized_mte(
        db: Session,
        curriculum_id: int,
        term_id: int,
        course_id: int,
        section_id: Optional[int] = None
    ):
        rows = MTERepository.get_finalized_mte(db, curriculum_id, term_id, course_id)
        # Fetch CLO info to map codes/statements
        sems = db.query(IEMSemester).filter(IEMSemester.semester_id == term_id).first()
        semester_num = sems.semester if sems else term_id
        occasions = MTERepository.get_mte_occasions(db, curriculum_id, term_id, course_id)
        occasion_ids = [o.ao_id for o in occasions]
        clos = {c.clo_id: c for c in MTERepository.get_mapped_course_clos(db, curriculum_id, term_id, course_id, occasion_ids)}

        return [
            {
                "clo_id": r.clo_id,
                "clo_code": clos[r.clo_id].clo_code if r.clo_id in clos else f"CO{r.clo_id}",
                "threshold_based_attainment": float(r.threshold_clo_da_attainment or 0.0),
                "attainment_level": float(r.attainment_level or 0.0),
                "average_based_attainment": float(r.average_clo_da_attainment or 0.0),
                "weighted_threshold_attainment": float(r.individual_da_percentage or 0.0)
            }
            for r in rows
            if r.clo_id in clos
        ]

    # ==================================
    # REPORT EXPORT HELPERS
    # ==================================
    @staticmethod
    def _build_threshold_chart_drawing(graph_data: dict, course_id: Optional[int] = None):
        from reportlab.graphics.shapes import Drawing, String, Rect, Line
        from reportlab.graphics.charts.barcharts import VerticalBarChart
        from reportlab.lib import colors

        x_vals = graph_data.get("x") or []
        y_vals = graph_data.get("y") or []
        if not x_vals or not y_vals:
            return None

        # Create drawing with appropriate height to fit legends
        drawing = Drawing(480, 320)
        drawing.add(Rect(0, 0, 480, 320, fillColor=colors.white, strokeColor=colors.white))
        chart = VerticalBarChart()
        chart.x = 55
        chart.y = 90
        chart.height = 160
        chart.width = 390
        chart.data = [y_vals]
        chart.categoryAxis.categoryNames = x_vals
        chart.categoryAxis.labels.boxAnchor = "n"
        chart.categoryAxis.labels.angle = 0
        chart.categoryAxis.labels.fontName = "Times-Roman"
        chart.categoryAxis.labels.fontSize = 8
        chart.valueAxis.valueMin = graph_data.get("y_min", 0)
        chart.valueAxis.valueMax = graph_data.get("y_max", 100)
        chart.valueAxis.valueStep = graph_data.get("y_tick_interval", 10)
        chart.valueAxis.labels.fontName = "Times-Roman"
        chart.valueAxis.labels.fontSize = 8
        chart.valueAxis.labelTextFormat = '%d%%'
        chart.bars[0].fillColor = colors.HexColor("#4BB2C5")
        chart.barWidth = 0.3
        
        # Grid lines
        chart.valueAxis.gridStrokeWidth = 0.5
        chart.valueAxis.gridStrokeColor = colors.HexColor("#e5e7eb")
        chart.valueAxis.visibleGrid = 1
        
        # Borders
        chart.valueAxis.strokeColor = colors.HexColor("#cccccc")
        chart.categoryAxis.strokeColor = colors.HexColor("#cccccc")
        
        drawing.add(chart)
        
        # Palettes matching frontend
        palettes = [
            ['#800020', '#D97706', '#059669', '#1D4ED8'], # Burgundy, Amber, Emerald, Royal Blue
            ['#115E59', '#0EA5E9', '#6366F1', '#D946EF'],
            ['#064E3B', '#84CC16', '#F59E0B', '#EC4899'],
            ['#4C1D95', '#F43F5E', '#EAB308', '#10B981'],
            ['#1E293B', '#3B82F6', '#10B981', '#8B5CF6'],
            ['#831843', '#EC4899', '#F97316', '#14B8A6'],
            ['#3B0764', '#C084FC', '#06B6D4', '#F43F5E'],
            ['#7F1D1D', '#F97316', '#10B981', '#2563EB'],
        ]
        palette_index = course_id % len(palettes) if course_id else 0
        cols = palettes[palette_index]
        
        thresholds = [
            {"label": "Zero (0.00%)", "value": 0, "color": cols[0]},
            {"label": "Low (50.00%)", "value": 50, "color": cols[1]},
            {"label": "Medium (60.00%)", "value": 60, "color": cols[2]},
            {"label": "High (70.00%)", "value": 70, "color": cols[3]},
        ]
        
        # Draw threshold annotation lines
        for th in thresholds:
            v = th["value"]
            if v > 0: # Zero is at the axis line
                y_pos = chart.y + (v / 100.0) * chart.height
                line = Line(chart.x, y_pos, chart.x + chart.width, y_pos, strokeColor=colors.HexColor(th["color"]), strokeWidth=1.0)
                drawing.add(line)
                
        # Draw Legend at bottom
        legend_y = 55
        drawing.add(Rect(chart.x + 100, legend_y - 2, 12, 8, fillColor=colors.HexColor("#4BB2C5"), strokeColor=colors.HexColor("#3a9aaa"), strokeWidth=0.5))
        drawing.add(String(chart.x + 120, legend_y - 4, "Threshold Direct Attainment %", fontName="Times-Roman", fontSize=8, textAnchor="start"))
        
        start_x = chart.x + 20
        spacing = 95
        for idx, th in enumerate(thresholds):
            x_pos = start_x + (idx * spacing)
            drawing.add(Rect(x_pos, 25, 10, 10, fillColor=colors.HexColor(th["color"]), strokeColor=None))
            drawing.add(String(x_pos + 15, 27, th["label"], fontName="Times-Roman", fontSize=7.5, textAnchor="start"))
            
        return drawing

    @staticmethod
    def _render_threshold_chart_png_bytes(
        graph_data: dict,
        course_id: Optional[int] = None,
    ) -> Optional[bytes]:
        import io
        from PIL import Image, ImageDraw, ImageFont

        x_vals = graph_data.get("x") or []
        y_vals = graph_data.get("y") or []
        if not x_vals or not y_vals:
            return None

        # Pad to align bars to the left like the frontend
        min_columns = 10
        padded_x = list(x_vals)
        padded_y = list(y_vals)
        while len(padded_x) < min_columns:
            padded_x.append("")
            padded_y.append(None)

        width = 1200
        height = 740
        margin_left = 110
        margin_right = 70
        margin_top = 60
        plot_height = 360
        plot_width = width - margin_left - margin_right
        plot_top = margin_top
        plot_bottom = plot_top + plot_height
        plot_left = margin_left
        plot_right = plot_left + plot_width
        legend_top = plot_bottom + 42
        threshold_legend_top = legend_top + 70
        y_min = float(graph_data.get("y_min", 0) or 0)
        y_max = float(graph_data.get("y_max", 100) or 100)
        y_step = int(graph_data.get("y_tick_interval", 10) or 10)

        palettes = [
            ['#800020', '#D97706', '#059669', '#1D4ED8'],
            ['#115E59', '#0EA5E9', '#6366F1', '#D946EF'],
            ['#064E3B', '#84CC16', '#F59E0B', '#EC4899'],
            ['#4C1D95', '#F43F5E', '#EAB308', '#10B981'],
            ['#1E293B', '#3B82F6', '#10B981', '#8B5CF6'],
            ['#831843', '#EC4899', '#F97316', '#14B8A6'],
            ['#3B0764', '#C084FC', '#06B6D4', '#F43F5E'],
            ['#7F1D1D', '#F97316', '#10B981', '#2563EB'],
        ]
        palette_index = course_id % len(palettes) if course_id else 0
        cols = palettes[palette_index]
        thresholds = [
            {"label": "Zero (0.00%)", "value": 0, "color": cols[0]},
            {"label": "Low (50.00%)", "value": 50, "color": cols[1]},
            {"label": "Medium (60.00%)", "value": 60, "color": cols[2]},
            {"label": "High (70.00%)", "value": 70, "color": cols[3]},
        ]

        def load_font(size: int, bold: bool = False):
            candidates = [
                "timesbd.ttf" if bold else "times.ttf",
                "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf",
                "arialbd.ttf" if bold else "arial.ttf",
            ]
            for candidate in candidates:
                try:
                    return ImageFont.truetype(candidate, size)
                except Exception:
                    continue
            return ImageFont.load_default()

        font_axis = load_font(18)
        font_label = load_font(18)
        font_small = load_font(16)
        font_small_bold = load_font(16, bold=True)
        font_value = load_font(18, bold=True)

        def text_bbox(draw_ctx, xy, text, font):
            return draw_ctx.textbbox(xy, text, font=font)

        def text_width(draw_ctx, text, font):
            bbox = text_bbox(draw_ctx, (0, 0), text, font)
            return bbox[2] - bbox[0]

        def text_height(draw_ctx, text, font):
            bbox = text_bbox(draw_ctx, (0, 0), text, font)
            return bbox[3] - bbox[1]

        def map_y(value: float) -> int:
            if y_max <= y_min:
                return plot_bottom
            ratio = (float(value) - y_min) / (y_max - y_min)
            ratio = max(0.0, min(1.0, ratio))
            return int(round(plot_bottom - (ratio * plot_height)))

        image = Image.new("RGB", (width, height), "#f8f8f6")
        draw = ImageDraw.Draw(image)

        # Chart card and plot area
        draw.rounded_rectangle((24, 24, width - 24, height - 24), radius=14, fill="#f8f8f6", outline="#d1d5db", width=2)
        draw.rectangle((plot_left, plot_top, plot_right, plot_bottom), fill="#ffffff", outline="#cccccc", width=2)

        # Grid and y-axis ticks
        for tick in range(int(y_min), int(y_max) + 1, max(y_step, 1)):
            y_pos = map_y(tick)
            draw.line((plot_left, y_pos, plot_right, y_pos), fill="#e5e7eb", width=1)
            label = f"{tick:.2f}%"
            draw.text(
                (plot_left - text_width(draw, label, font_axis) - 12, y_pos - text_height(draw, label, font_axis) / 2),
                label,
                fill="#666666",
                font=font_axis,
            )

        # Threshold annotations
        for threshold in thresholds:
            value = float(threshold["value"])
            if value <= y_min:
                continue
            y_pos = map_y(value)
            draw.line((plot_left, y_pos, plot_right, y_pos), fill=threshold["color"], width=2)

        # Draw vertical grid lines
        count = len(padded_x)
        slot_width = plot_width / max(count, 1)
        bar_width = 22
        for idx in range(1, count):
            grid_x = plot_left + (slot_width * idx)
            draw.line((grid_x, plot_top, grid_x, plot_bottom), fill="#e5e7eb", width=1)

        # Axes
        draw.line((plot_left, plot_top, plot_left, plot_bottom), fill="#cccccc", width=2)
        draw.line((plot_left, plot_bottom, plot_right, plot_bottom), fill="#cccccc", width=2)

        # Bars and x-axis labels
        for idx, (label, raw_value) in enumerate(zip(padded_x, padded_y)):
            center_x = plot_left + (slot_width * idx) + (slot_width / 2)
            if raw_value is not None:
                value = float(raw_value)
                x0 = int(center_x - (bar_width / 2))
                x1 = int(center_x + (bar_width / 2))
                y0 = map_y(value)

                # Bar shadow
                draw.rectangle((x0 + 4, y0 + 4, x1 + 4, plot_bottom + 4), fill="#d6dee2")
                draw.rectangle((x0, y0, x1, plot_bottom), fill="#4BB2C5", outline="#3a9aaa", width=2)

                value_label = f"{value:.2f}"
                draw.text(
                    (center_x - (text_width(draw, value_label, font_value) / 2), y0 - text_height(draw, value_label, font_value) - 10),
                    value_label,
                    fill="#333333",
                    font=font_value,
                )
            if label:
                draw.text(
                    (center_x - (text_width(draw, label, font_label) / 2), plot_bottom + 14),
                    str(label),
                    fill="#666666",
                    font=font_label,
                )

        # Main legend box
        legend_label = graph_data.get("series_label", "Threshold Direct Attainment %")
        legend_box_width = text_width(draw, legend_label, font_small_bold) + 74
        legend_left = int((width - legend_box_width) / 2)
        legend_right = legend_left + legend_box_width
        legend_bottom = legend_top + 38
        draw.rounded_rectangle((legend_left, legend_top, legend_right, legend_bottom), radius=6, fill="#ffffff", outline="#d1d5db", width=2)
        draw.rectangle((legend_left + 18, legend_top + 11, legend_left + 38, legend_top + 25), fill="#4BB2C5", outline="#3a9aaa", width=2)
        draw.text((legend_left + 50, legend_top + 8), legend_label, fill="#4b5563", font=font_small_bold)

        # Threshold legend row
        spacing = plot_width / max(len(thresholds), 1)
        for idx, threshold in enumerate(thresholds):
            x_pos = plot_left + (spacing * idx) + 12
            y_pos = threshold_legend_top
            draw.rectangle((x_pos, y_pos, x_pos + 22, y_pos + 22), fill=threshold["color"])
            draw.text((x_pos + 32, y_pos + 1), threshold["label"], fill="#374151", font=font_small_bold)

        buffer = io.BytesIO()
        image.save(buffer, format="PNG", optimize=True)
        return buffer.getvalue()

    @staticmethod
    def _drawing_to_png_bytes(
        drawing,
        graph_data: Optional[dict] = None,
        course_id: Optional[int] = None,
    ) -> Optional[bytes]:
        if drawing is None:
            if graph_data:
                return MTEService._render_threshold_chart_png_bytes(graph_data, course_id)
            return None
        try:
            from reportlab.graphics import renderPM
            return renderPM.drawToString(drawing, fmt="PNG")
        except Exception:
            if graph_data:
                return MTEService._render_threshold_chart_png_bytes(graph_data, course_id)
            return None

    @staticmethod
    def _draw_mte_pdf_header_footer(canvas, doc, org_name, dept_name, pgm_title):
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm

        canvas.saveState()
        width, height = A4

        canvas.setStrokeColor(colors.HexColor("#4a8494"))
        canvas.setLineWidth(0.7)
        canvas.line(15 * mm, height - 15 * mm, width - 15 * mm, height - 15 * mm)

        canvas.setFont("Helvetica-Bold", 12)
        canvas.drawCentredString(width / 2, height - 22 * mm, org_name or "")

        sub_parts = []
        if dept_name:
            sub_parts.append(f"Department of {dept_name}")
        if pgm_title:
            sub_parts.append(f"Program: {pgm_title}")
        if sub_parts:
            canvas.setFont("Helvetica", 9)
            canvas.drawCentredString(width / 2, height - 28 * mm, " | ".join(sub_parts))

        canvas.line(15 * mm, height - 32 * mm, width - 15 * mm, height - 32 * mm)

        canvas.line(15 * mm, 18 * mm, width - 15 * mm, 18 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(width - 15 * mm, 10 * mm, f"Page {canvas.getPageNumber()}")
        canvas.restoreState()

    @staticmethod
    def export_report_new(db: Session, request):
        import io
        import tempfile
        import os
        from datetime import datetime
        from fastapi.responses import StreamingResponse
        from sqlalchemy import text
        
        # 1. Fetch metadata and format term name to match Semester naming convention
        curriculum = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == request.curriculum_id).first()
        curriculum_name = f"{curriculum.academic_batch_code} - {curriculum.academic_batch_desc}" if curriculum else f"ID: {request.curriculum_id}"
        
        term = db.query(IEMSemester).filter(IEMSemester.semester_id == request.term_id).first()
        if term:
            raw_name = term.term_name or f"{term.semester}"
            import re
            digits = re.findall(r'\d+', raw_name)
            if digits:
                term_name = f"Semester {digits[0]}"
            else:
                if re.search(r'term', raw_name, re.IGNORECASE):
                    term_name = re.sub(r'term', 'Semester', raw_name, flags=re.IGNORECASE)
                else:
                    term_name = raw_name
        else:
            term_name = f"ID: {request.term_id}"
        
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == request.course_id).first()
        course_name = f"{course.crs_code} - {course.crs_title}" if course else f"ID: {request.course_id}"
        course_code = course.crs_code if course else ""
        mte_weightage = float(course.mte_weightage or 0.0) if course else 0.0

        org_name = ""
        dept_name = None
        pgm_title = None
        org_logo_file = None

        if course:
            org_row = db.execute(text(
                "SELECT org_name, org_logo, profile_image "
                "FROM iems_organisation "
                "WHERE org_id = :org_id "
                "LIMIT 1"
            ), {"org_id": course.org_id}).first()
            
            if org_row:
                org_mapping = org_row._mapping
                org_name = org_mapping.get("org_name") or ""
                org_logo_file = org_mapping.get("profile_image") or org_mapping.get("org_logo")
            
            if course.department_id:
                dept_row = db.execute(text("SELECT dept_name FROM iems_department WHERE dept_id = :dept_id LIMIT 1"), {"dept_id": course.department_id}).first()
                if dept_row:
                    dept_name = dept_row[0]
            
            if course.program_id:
                pgm_row = db.execute(text("SELECT pgm_title FROM iems_program WHERE pgm_id = :pgm_id LIMIT 1"), {"pgm_id": course.program_id}).first()
                if pgm_row:
                    pgm_title = pgm_row[0]

        logo_path = None
        if org_logo_file:
            logo_path = os.path.join("uploads", "org", org_logo_file)
            if not os.path.exists(logo_path):
                logo_path = None
        if not logo_path:
            fallback = os.path.join("uploads", "org", "logo.png")
            if os.path.exists(fallback):
                logo_path = fallback

        occasions = db.query(IEMSAssessmentOccasions).filter(IEMSAssessmentOccasions.ao_id.in_(request.selected_occasion_ids)).all()
        occasion_names = ", ".join([o.ao_name for o in occasions])

        # Fetch calculated data
        calc_res = MTEService.calculate_mte(
            db=db,
            curriculum_id=request.curriculum_id,
            term_id=request.term_id,
            course_id=request.course_id,
            section_id=request.section_id,
            selected_occasion_ids=request.selected_occasion_ids,
            user_id=1
        )
        
        levels = MTEService.get_course_levels(db, request.course_id)
        
        # Fetch finalized data
        finalized_data = MTEService.get_finalized_mte(
            db=db,
            curriculum_id=request.curriculum_id,
            term_id=request.term_id,
            course_id=request.course_id,
            section_id=request.section_id
        )
        is_finalized = len(finalized_data) > 0

        # Helper to determine Attainment Level Name from value (handles dict and model attributes)
        def get_level_name(val, levels_list):
            try:
                rounded = round(float(val))
            except Exception:
                return "-"
            for lvl in levels_list:
                try:
                    lvl_val = lvl.level_value if hasattr(lvl, 'level_value') else lvl.get('level_value')
                    lvl_name = lvl.level_name if hasattr(lvl, 'level_name') else lvl.get('level_name')
                    if round(float(lvl_val)) == rounded:
                        return lvl_name
                except Exception:
                    continue
            if rounded == 0:
                return 'Zero'
            elif rounded == 1:
                return 'Low'
            elif rounded == 2:
                return 'Medium'
            elif rounded == 3:
                return 'High'
            return '-'

        # Prepare calculated section data rows
        calc_co_rows = []
        calc_actual_attainment = calc_res.get("actual_course_attainment", 0.0)
        calc_attainment_after_weightage = calc_res.get("course_attainment_after_weightage", 0.0)
        for idx, r in enumerate(calc_res.get("co_rows", [])):
            calc_co_rows.append({
                "si_no": idx + 1,
                "co_code": r["clo_code"],
                "threshold_attainment": r["threshold_direct_attainment_display"],
                "attainment_level": str(int(r["attainment_level"])),
                "average_attainment": r["average_direct_attainment_display"]
            })

        # Prepare finalized section data rows (if finalized)
        fin_co_rows = []
        fin_actual_attainment = 0.0
        fin_attainment_after_weightage = 0.0
        if is_finalized:
            fin_actual_attainment = sum(r["threshold_based_attainment"] for r in finalized_data) / len(finalized_data) if finalized_data else 0.0
            fin_attainment_after_weightage = sum(r["weighted_threshold_attainment"] for r in finalized_data) / len(finalized_data) if finalized_data else 0.0
            for idx, r in enumerate(finalized_data):
                fin_co_rows.append({
                    "si_no": idx + 1,
                    "co_code": r["clo_code"],
                    "threshold_attainment": f"{r['threshold_based_attainment']:.2f}%",
                    "attainment_level": str(int(r["attainment_level"])),
                    "average_attainment": f"{r['average_based_attainment']:.2f}%",
                    "weighted_attainment": f"{r['weighted_threshold_attainment']:.2f}%"
                })

        graph_data = calc_res.get("graph_data") or {}
        # Generate chart image bytes using the updated PIL renderer (handles values above bars & vertical grid lines)
        chart_png_bytes = MTEService._render_threshold_chart_png_bytes(
            graph_data=graph_data,
            course_id=request.course_id,
        )

        if request.format.lower() == "pdf":
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.pdfgen import canvas
            from reportlab.lib.units import mm

            # Thread-safe Canvas factory function to pass metadata to NumberedCanvas
            def make_numbered_canvas(o_name, d_name, p_title, l_path):
                class NumberedCanvas(canvas.Canvas):
                    def __init__(self, *args, **kwargs):
                        super().__init__(*args, **kwargs)
                        self._saved_page_states = []

                    def showPage(self):
                        state = dict(self.__dict__)
                        state['_codeStack'] = list(self._codeStack)
                        self._saved_page_states.append(state)
                        self._startPage()

                    def save(self):
                        num_pages = len(self._saved_page_states)
                        for state in self._saved_page_states:
                            self.__dict__.update(state)
                            self._codeStack = list(state['_codeStack'])
                            self.draw_page_decorations(num_pages)
                            super().showPage()
                        super().save()

                    def draw_page_decorations(self, page_count):
                        self.saveState()
                        width, height = self._pagesize
                        margin = 54  # 0.75 in margin

                        # Draw logo if available
                        logo_w = 40
                        logo_h = 40
                        if l_path and os.path.exists(l_path):
                            try:
                                self.drawImage(l_path, margin, height - margin - logo_h - 5, width=logo_w, height=logo_h, mask='auto')
                            except Exception:
                                pass

                        # Draw institution header text centered
                        self.setFont("Times-Bold", 12)
                        self.setFillColor(colors.black)
                        
                        line1 = o_name.split(",")[0].strip() if (o_name and "," in o_name) else (o_name or "Institution")
                        line2 = o_name or ""
                        line3 = d_name or ""
                        
                        self.drawCentredString(width / 2, height - margin - 15, line1)
                        self.setFont("Times-Roman", 9.5)
                        if line2:
                            self.drawCentredString(width / 2, height - margin - 28, line2)
                        if line3:
                            self.drawCentredString(width / 2, height - margin - 40, line3)

                        # Draw header separator line (black)
                        self.setStrokeColor(colors.black)
                        self.setLineWidth(0.75)
                        self.line(margin, height - margin - 48, width - margin, height - margin - 48)

                        # Draw bottom border line
                        self.line(margin, margin, width - margin, margin)

                        # Draw page number on the right, formatted as "Page X of Y"
                        self.setFont("Times-Roman", 9)
                        self.setFillColor(colors.black)
                        self.drawRightString(width - margin, margin - 24, f"Page {self._pageNumber} of {page_count}")
                        
                        # Draw centered footer lines
                        self.drawCentredString(width / 2, margin - 18, "Powered by")
                        self.drawCentredString(width / 2, margin - 30, "www.ioncudos.com")
                        self.restoreState()

                return NumberedCanvas

            buf = io.BytesIO()
            doc = SimpleDocTemplate(
                buf,
                pagesize=A4,
                topMargin=125,
                bottomMargin=75,
                leftMargin=54,
                rightMargin=54,
            )
            styles = getSampleStyleSheet()
            
            section_style = ParagraphStyle(
                'SectionHeader',
                parent=styles['Heading2'],
                fontName='Times-Bold',
                fontSize=12,
                textColor=colors.black,
                spaceBefore=14,
                spaceAfter=8,
                keepWithNext=True
            )
            meta_val_style = ParagraphStyle(
                'MetaVal',
                parent=styles['Normal'],
                fontName='Times-Roman',
                fontSize=9.5,
                textColor=colors.black
            )
            th_header_style = ParagraphStyle(
                'ThHeader',
                parent=styles['Normal'],
                fontName='Times-Bold',
                fontSize=9,
                textColor=colors.black,
                leading=11
            )
            th_header_center = ParagraphStyle(
                'ThHeaderCenter',
                parent=th_header_style,
                alignment=1
            )
            tb_cell_style = ParagraphStyle(
                'TbCell',
                parent=styles['Normal'],
                fontName='Times-Roman',
                fontSize=8.5,
                textColor=colors.black,
                leading=11
            )
            tb_cell_center = ParagraphStyle(
                'TbCellCenter',
                parent=tb_cell_style,
                alignment=1
            )
            note_text_style = ParagraphStyle(
                'NoteText',
                parent=styles['Normal'],
                fontName='Times-Roman',
                fontSize=8,
                textColor=colors.black,
                leading=11
            )

            # Helpers for PDF tables to keep code clean and modular
            def make_levels_table(levels_list, th_style_list, tb_style_list, show_sl_no: bool = True):
                if show_sl_no:
                    levels_data = [[
                        Paragraph("<b>Sl No.</b>", th_style_list[1]),
                        Paragraph("<b>Attainment Level Name</b>", th_style_list[0]),
                        Paragraph("<b>Attainment Level Value</b>", th_style_list[1]),
                        Paragraph("<b>Target</b>", th_style_list[0])
                    ]]
                    for idx, lvl in enumerate(levels_list):
                        direct_percentage = lvl.direct_percentage if hasattr(lvl, 'direct_percentage') else lvl.get('direct_percentage', 0)
                        operator = lvl.operator if hasattr(lvl, 'operator') else lvl.get('operator', '>=')
                        target_percentage = lvl.target_percentage if hasattr(lvl, 'target_percentage') else lvl.get('target_percentage', 0)
                        level_name = lvl.level_name if hasattr(lvl, 'level_name') else lvl.get('level_name', '')
                        level_value = lvl.level_value if hasattr(lvl, 'level_value') else lvl.get('level_value', 0)
                        
                        target_desc = f"{direct_percentage}% students scoring {operator} {target_percentage}% marks out of relevant maximum marks."
                        levels_data.append([
                            Paragraph(str(idx + 1), tb_style_list[1]),
                            Paragraph(str(level_name), tb_style_list[0]),
                            Paragraph(str(level_value), tb_style_list[1]),
                            Paragraph(target_desc, tb_style_list[0]),
                        ])
                    tbl = Table(levels_data, colWidths=[45, 120, 100, 222], repeatRows=1)
                else:
                    levels_data = [[
                        Paragraph("<b>Attainment Level Name</b>", th_style_list[0]),
                        Paragraph("<b>Attainment Level Value</b>", th_style_list[1]),
                        Paragraph("<b>Target</b>", th_style_list[0])
                    ]]
                    for idx, lvl in enumerate(levels_list):
                        direct_percentage = lvl.direct_percentage if hasattr(lvl, 'direct_percentage') else lvl.get('direct_percentage', 0)
                        operator = lvl.operator if hasattr(lvl, 'operator') else lvl.get('operator', '>=')
                        target_percentage = lvl.target_percentage if hasattr(lvl, 'target_percentage') else lvl.get('target_percentage', 0)
                        level_name = lvl.level_name if hasattr(lvl, 'level_name') else lvl.get('level_name', '')
                        level_value = lvl.level_value if hasattr(lvl, 'level_value') else lvl.get('level_value', 0)
                        
                        target_desc = f"{direct_percentage}% students scoring {operator} {target_percentage}% marks out of relevant maximum marks."
                        levels_data.append([
                            Paragraph(str(level_name), tb_style_list[0]),
                            Paragraph(str(level_value), tb_style_list[1]),
                            Paragraph(target_desc, tb_style_list[0]),
                        ])
                    tbl = Table(levels_data, colWidths=[140, 110, 237], repeatRows=1)
                tbl.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f9fafb')),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('LEFTPADDING', (0, 0), (-1, -1), 6),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                    ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
                    ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
                ]))
                return tbl

            def make_calculated_table(co_rows, levels_list, th_style_center, tb_style_center):
                calc_data = [[
                    Paragraph("<b>Sl No</b>", th_style_center),
                    Paragraph("<b>Course Outcomes (COs)</b>", th_style_center),
                    Paragraph("<b>Threshold Based Attainment</b>", th_style_center),
                    Paragraph("<b>Attainment Level</b>", th_style_center),
                    Paragraph("<b>Average Based Attainment %</b>", th_style_center)
                ]]
                for idx, row in enumerate(co_rows):
                    calc_data.append([
                        Paragraph(str(idx + 1), tb_style_center),
                        Paragraph(str(row["co_code"]), tb_style_center),
                        Paragraph(str(row["threshold_attainment"]), tb_style_center),
                        Paragraph(str(row["attainment_level"]), tb_style_center),
                        Paragraph(str(row["average_attainment"]), tb_style_center),
                    ])
                tbl = Table(calc_data, colWidths=[35, 120, 120, 92, 120], repeatRows=1)
                tbl.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f9fafb')),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('LEFTPADDING', (0, 0), (-1, -1), 6),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                    ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
                    ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
                ]))
                return tbl

            def make_finalized_table(co_rows, levels_list, th_style_center, tb_style_center):
                fin_data = [[
                    Paragraph("<b>CO Code</b>", th_style_center),
                    Paragraph("<b>Threshold based attainment %</b>", th_style_center),
                    Paragraph("<b>Attainment Level</b>", th_style_center),
                    Paragraph("<b>Average based attainment %</b>", th_style_center),
                    Paragraph("<b>Weighted threshold attainment</b>", th_style_center)
                ]]
                for idx, row in enumerate(co_rows):
                    fin_data.append([
                        Paragraph(str(row["co_code"]), tb_style_center),
                        Paragraph(str(row["threshold_attainment"]), tb_style_center),
                        Paragraph(str(row["attainment_level"]), tb_style_center),
                        Paragraph(str(row["average_attainment"]), tb_style_center),
                        Paragraph(str(row["weighted_attainment"]), tb_style_center),
                    ])
                tbl = Table(fin_data, colWidths=[105, 110, 82, 95, 95], repeatRows=1)
                tbl.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f9fafb')),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('LEFTPADDING', (0, 0), (-1, -1), 6),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                    ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
                    ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cccccc')),
                ]))
                return tbl
            
            story = []
            
            # 1. Metadata Block (Page 1) - 2x2 layout
            meta_data = [
                [Paragraph("<b>Curriculum : </b><br/>" + curriculum_name, meta_val_style),
                 Paragraph("<b>Term : </b><br/>" + term_name, meta_val_style)],
                [Paragraph("<b>Course : </b><br/>" + course_name, meta_val_style),
                 Paragraph("<b>Occasion : </b><br/>" + occasion_names, meta_val_style)]
            ]
            meta_table = Table(meta_data, colWidths=[292, 195])
            meta_table.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f9fafb')),
                ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
                ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cccccc')),
                ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                ('TOPPADDING', (0,0), (-1,-1), 6),
                ('LEFTPADDING', (0,0), (-1,-1), 8),
                ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ]))
            story.append(meta_table)
            story.append(Spacer(1, 15))
            
            # 2. Heading
            story.append(Paragraph("Course Outcomes(COs) Attainment", section_style))
            story.append(Spacer(1, 10))
            
            # 3. Graph
            if chart_png_bytes:
                from reportlab.platypus import Image as RLImage
                img = RLImage(io.BytesIO(chart_png_bytes), width=440, height=271)
                chart_table = Table([[img]], colWidths=[487])
                chart_table.setStyle(TableStyle([
                    ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 0),
                    ('TOPPADDING', (0,0), (-1,-1), 0),
                ]))
                story.append(chart_table)
            
            # Page Break to Page 2 (Removed for continuous layout)
            # story.append(PageBreak())
            
            # 4. Page 2 Content: Calculated Section
            story.append(Paragraph("Direct Attainment / Target Levels", section_style))
            story.append(Spacer(1, 8))
            story.append(make_levels_table(levels, [th_header_style, th_header_center], [tb_cell_style, tb_cell_center]))
            story.append(Spacer(1, 15))
            
            story.append(Paragraph("Course Outcomes(COs) Attainment (Calculated)", section_style))
            story.append(Spacer(1, 8))
            story.append(make_calculated_table(calc_co_rows, levels, th_header_center, tb_cell_center))
            story.append(Spacer(1, 6))
            
            # Calculated Summary Metrics
            calc_summary_data = [[
                Paragraph(f"<b>Actual Course Attainment : </b>{calc_actual_attainment:.2f}%", meta_val_style),
                Paragraph(f"<b>Course Attainment After Weightage: </b>{calc_attainment_after_weightage:.2f}%", meta_val_style)
            ]]
            calc_summary_table = Table(calc_summary_data, colWidths=[240, 247])
            calc_summary_table.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('BOTTOMPADDING', (0,0), (-1,-1), 4),
                ('TOPPADDING', (0,0), (-1,-1), 4),
                ('LEFTPADDING', (0,0), (-1,-1), 0),
                ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ]))
            story.append(calc_summary_table)
            story.append(Spacer(1, 15))
            
            # Formula Note Box
            note_content = (
                "<b>Note:</b> The above bar graph depicts the overall class performance with respect to the "
                "Threshold % for individual Course Outcomes (COs). The Threshold based Attainment % and "
                "Average based Attainment % is calculated using the below formula."
            )
            formula_left = (
                "<b>For Threshold based Attainment % = ( x / y ) * 100</b><br/>"
                "x = Count of Students >= to Threshold %<br/>"
                "y = Total number of Students Attempted ."
            )
            formula_right = (
                "<b>For Average based Attainment % = ( x / y ) * 100</b><br/>"
                "x = Average Secured marks of Attempted Students<br/>"
                "y = Maximum Marks ."
            )
            note_table_data = [
                [Paragraph(note_content, note_text_style), ""],
                [Paragraph(formula_left, note_text_style), Paragraph(formula_right, note_text_style)]
            ]
            note_table = Table(note_table_data, colWidths=[240, 247])
            note_table.setStyle(TableStyle([
                ('SPAN', (0,0), (1,0)),
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('BOX', (0,0), (-1,-1), 0.5, colors.HexColor('#999999')),
                ('LINEBELOW', (0,0), (1,0), 0.5, colors.HexColor('#cccccc')),
                ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                ('TOPPADDING', (0,0), (-1,-1), 6),
                ('LEFTPADDING', (0,0), (-1,-1), 8),
                ('RIGHTPADDING', (0,0), (-1,-1), 8),
            ]))
            story.append(note_table)

            # 5. Page 3 Content: Finalized Section (Only if finalized in database)
            if is_finalized:
                # story.append(PageBreak())
                pass
                
                status_style = ParagraphStyle(
                    'StatusStyle',
                    parent=styles['Normal'],
                    fontName='Times-Bold',
                    fontSize=9,
                    textColor=colors.HexColor('#09C506'),
                    alignment=2 # Right aligned
                )
                title_para = Paragraph("Course Outcomes(COs) Attainment", section_style)
                status_para = Paragraph("STATUS: CO ATTAINMENT IS FINALIZED", status_style)
                
                header_table = Table([[title_para, status_para]], colWidths=[280, 207])
                header_table.setStyle(TableStyle([
                    ('VALIGN', (0,0), (-1,-1), 'BOTTOM'),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 8),
                    ('TOPPADDING', (0,0), (-1,-1), 0),
                    ('LEFTPADDING', (0,0), (-1,-1), 0),
                    ('RIGHTPADDING', (0,0), (-1,-1), 0),
                ]))
                story.append(header_table)
                
                story.append(make_finalized_table(fin_co_rows, levels, th_header_center, tb_cell_center))
                story.append(Spacer(1, 6))
                
                # Finalized Summary Metrics
                fin_summary_data = [[
                    Paragraph(f"<b>Actual Course Attainment : </b>{fin_actual_attainment:.2f}%", meta_val_style),
                    Paragraph(f"<b>Course Attainment After Weightage: </b>{fin_attainment_after_weightage:.2f}%", meta_val_style)
                ]]
                fin_summary_table = Table(fin_summary_data, colWidths=[240, 247])
                fin_summary_table.setStyle(TableStyle([
                    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
                    ('TOPPADDING', (0,0), (-1,-1), 4),
                    ('LEFTPADDING', (0,0), (-1,-1), 0),
                    ('RIGHTPADDING', (0,0), (-1,-1), 0),
                ]))
                story.append(fin_summary_table)
                story.append(Spacer(1, 15))
                
                # Repeat Target Levels table in Section 2 (as seen on frontend)
                story.append(Paragraph("Direct Attainment / Target Levels", section_style))
                story.append(Spacer(1, 8))
                story.append(make_levels_table(levels, [th_header_style, th_header_center], [tb_cell_style, tb_cell_center], show_sl_no=False))

            doc.build(story, canvasmaker=make_numbered_canvas(org_name, dept_name, pgm_title, logo_path))
            buf.seek(0)
            return StreamingResponse(
                buf,
                media_type="application/pdf",
                headers={"Content-Disposition": f"attachment; filename=MTE_CO_Attainment_Report_{course_code}.pdf"}
            )
            
        else:
            from docx import Document
            from docx.shared import Inches, Pt, RGBColor
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            from docx.enum.table import WD_TABLE_ALIGNMENT
            from docx.oxml import OxmlElement
            from docx.oxml.ns import qn
 
            def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
                tc = cell._tc
                tcPr = tc.get_or_add_tcPr()
                existing_borders = tcPr.first_child_found_in("w:tcBorders")
                if existing_borders is not None:
                    tcPr.remove(existing_borders)
                tcBorders = OxmlElement('w:tcBorders')
                borders = {'top': top, 'bottom': bottom, 'left': left, 'right': right}
                for name, val in borders.items():
                    b = OxmlElement(f'w:{name}')
                    if val:
                        b.set(qn('w:val'), val.get('val', 'single'))
                        b.set(qn('w:sz'), str(val.get('sz', 4)))
                        b.set(qn('w:color'), val.get('color', 'auto'))
                    else:
                        b.set(qn('w:val'), 'nil')
                    tcBorders.append(b)
                tcPr.append(tcBorders)
 
            def style_docx_table(table, col_widths, bg_header=True):
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                for i, w in enumerate(col_widths):
                    table.rows[0].cells[i].width = w
                
                for cell in table.rows[0].cells:
                    set_cell_borders(
                        cell, 
                        top={'val': 'single', 'sz': 4, 'color': 'cccccc'}, 
                        bottom={'val': 'single', 'sz': 4, 'color': 'cccccc'},
                        left={'val': 'single', 'sz': 4, 'color': 'cccccc'},
                        right={'val': 'single', 'sz': 4, 'color': 'cccccc'}
                    )
                    if bg_header:
                        shading = OxmlElement('w:shd')
                        shd_val = cell._tc.get_or_add_tcPr().first_child_found_in("w:shd")
                        if shd_val is not None:
                            cell._tc.get_or_add_tcPr().remove(shd_val)
                        shading.set(qn('w:val'), 'clear')
                        shading.set(qn('w:color'), 'auto')
                        shading.set(qn('w:fill'), 'F9FAFB')
                        cell._tc.get_or_add_tcPr().append(shading)
                    for p in cell.paragraphs:
                        p.paragraph_format.space_before = Pt(4)
                        p.paragraph_format.space_after = Pt(4)
                        for run in p.runs:
                            run.font.name = 'Times New Roman'
                            run.font.bold = True
                            run.font.color.rgb = RGBColor(0, 0, 0)
                
                for r_idx in range(1, len(table.rows)):
                    row = table.rows[r_idx]
                    for i, w in enumerate(col_widths):
                        row.cells[i].width = w
                    for cell in row.cells:
                        set_cell_borders(
                            cell, 
                            top={'val': 'single', 'sz': 4, 'color': 'cccccc'}, 
                            bottom={'val': 'single', 'sz': 4, 'color': 'cccccc'},
                            left={'val': 'single', 'sz': 4, 'color': 'cccccc'},
                            right={'val': 'single', 'sz': 4, 'color': 'cccccc'}
                        )
                        for p in cell.paragraphs:
                            p.paragraph_format.space_before = Pt(4)
                            p.paragraph_format.space_after = Pt(4)
                            for run in p.runs:
                                run.font.name = 'Times New Roman'
                                run.font.color.rgb = RGBColor(0, 0, 0)

            def add_page_number(run):
                # 1. begin character run
                fldChar1 = OxmlElement('w:fldChar')
                fldChar1.set(qn('w:fldCharType'), 'begin')
                run._r.append(fldChar1)
                
                # 2. instruction run
                r_instr = OxmlElement('w:r')
                instrText = OxmlElement('w:instrText')
                instrText.set(qn('xml:space'), 'preserve')
                instrText.text = "PAGE"
                r_instr.append(instrText)
                run._r.getparent().append(r_instr)
                
                # 3. separate character run
                r_sep = OxmlElement('w:r')
                fldChar2 = OxmlElement('w:fldChar')
                fldChar2.set(qn('w:fldCharType'), 'separate')
                r_sep.append(fldChar2)
                run._r.getparent().append(r_sep)
                
                # 4. end character run
                r_end = OxmlElement('w:r')
                fldChar3 = OxmlElement('w:fldChar')
                fldChar3.set(qn('w:fldCharType'), 'end')
                r_end.append(fldChar3)
                run._r.getparent().append(r_end)

            doc = Document()
            
            # Force Word to update fields (like page numbers) on opening
            element = OxmlElement('w:updateFields')
            element.set(qn('w:val'), 'true')
            doc.settings.element.append(element)
            
            # Setup Page Margins (0.75 inches)
            for s in doc.sections:
                s.top_margin = Inches(0.75)
                s.bottom_margin = Inches(0.75)
                s.left_margin = Inches(0.75)
                s.right_margin = Inches(0.75)
                s.header_distance = Inches(0.35)
                s.footer_distance = Inches(0.35)

            # Setup Styles
            style = doc.styles['Normal']
            font = style.font
            font.name = 'Times New Roman'
            font.size = Pt(10.5)
            font.color.rgb = RGBColor(0, 0, 0)

            # Page Header & Footer (repeating top/bottom borders and metadata)
            section = doc.sections[0]
            header = section.header
            header_tbl = header.add_table(rows=1, cols=2, width=Inches(7.0))
            header_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            
            # Left cell (logo) and right cell (text) bottom borders
            set_cell_borders(header_tbl.cell(0, 0), bottom={'val': 'single', 'sz': 8, 'color': '000000'})
            set_cell_borders(header_tbl.cell(0, 1), bottom={'val': 'single', 'sz': 8, 'color': '000000'})
            
            header_tbl.rows[0].cells[0].width = Inches(0.8)
            header_tbl.rows[0].cells[1].width = Inches(6.2)
            
            if logo_path and os.path.exists(logo_path):
                logo_para = header_tbl.cell(0, 0).paragraphs[0]
                logo_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
                run_logo = logo_para.add_run()
                run_logo.add_picture(logo_path, width=Inches(0.6), height=Inches(0.6))
                
            txt_para = header_tbl.cell(0, 1).paragraphs[0]
            txt_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            line1 = org_name.split(",")[0].strip() if (org_name and "," in org_name) else (org_name or "Institution")
            line2 = org_name or ""
            line3 = dept_name or ""
            
            r1 = txt_para.add_run(line1)
            r1.bold = True
            r1.font.name = 'Times New Roman'
            r1.font.size = Pt(12)
            if line2:
                r2 = txt_para.add_run("\n" + line2)
                r2.font.name = 'Times New Roman'
                r2.font.size = Pt(9.5)
            if line3:
                r3 = txt_para.add_run("\n" + line3)
                r3.font.name = 'Times New Roman'
                r3.font.size = Pt(9.5)

            # Footer Setup (Centered with dynamic page numbering on the right)
            footer = section.footer
            footer_p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
            
            # Remove custom tab stops if any exist in XML
            pPr = footer_p._p.get_or_add_pPr()
            tabs = pPr.first_child_found_in("w:tabs")
            if tabs is not None:
                pPr.remove(tabs)
                
            footer_p.paragraph_format.tab_stops.add_tab_stop(Inches(3.5), 1) # Center tab stop
            footer_p.paragraph_format.tab_stops.add_tab_stop(Inches(7.0), 2) # Right tab stop
            
            r_pow1 = footer_p.add_run("\tPowered by")
            r_pow1.font.name = 'Times New Roman'
            r_pow1.font.size = Pt(8.5)
            
            r_pow2 = footer_p.add_run("\n\twww.ioncudos.com\tPage ")
            r_pow2.font.name = 'Times New Roman'
            r_pow2.font.size = Pt(8.5)
            
            r_page = footer_p.add_run()
            add_page_number(r_page)
            r_page.font.name = 'Times New Roman'
            r_page.font.size = Pt(9)
            
            # Paragraph Top Border to draw bottom page content line
            pPr = footer_p._p.get_or_add_pPr()
            pBdr = OxmlElement('w:pBdr')
            top_bdr = OxmlElement('w:top')
            top_bdr.set(qn('w:val'), 'single')
            top_bdr.set(qn('w:sz'), '8') # 1 pt
            top_bdr.set(qn('w:space'), '4')
            top_bdr.set(qn('w:color'), '000000')
            pBdr.append(top_bdr)
            pPr.append(pBdr)

            # Metadata Table (matching PDF exactly, Section removed, 2x2 layout)
            meta_table_docx = doc.add_table(rows=2, cols=2)
            meta_table_docx.style = 'Table Grid'
            meta_col_widths = [Inches(4.2), Inches(2.8)]
            
            def fill_meta_cell(row_idx, col_idx, label, val):
                cell = meta_table_docx.rows[row_idx].cells[col_idx]
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.line_spacing = 1.15
                
                r_lbl = p.add_run(label + "\n")
                r_lbl.bold = True
                r_lbl.font.name = 'Times New Roman'
                r_lbl.font.size = Pt(9.5)
                
                r_val = p.add_run(val)
                r_val.font.name = 'Times New Roman'
                r_val.font.size = Pt(9.5)
            
            fill_meta_cell(0, 0, "Curriculum :", curriculum_name)
            fill_meta_cell(0, 1, "Term :", term_name)
            fill_meta_cell(1, 0, "Course :", course_name)
            fill_meta_cell(1, 1, "Occasion :", occasion_names)
            
            for row in meta_table_docx.rows:
                for i, w in enumerate(meta_col_widths):
                    row.cells[i].width = w
                for cell in row.cells:
                    set_cell_borders(
                        cell, 
                        top={'val': 'single', 'sz': 4, 'color': 'cccccc'}, 
                        bottom={'val': 'single', 'sz': 4, 'color': 'cccccc'},
                        left={'val': 'single', 'sz': 4, 'color': 'cccccc'},
                        right={'val': 'single', 'sz': 4, 'color': 'cccccc'}
                    )
                    shading = OxmlElement('w:shd')
                    shd_val = cell._tc.get_or_add_tcPr().first_child_found_in("w:shd")
                    if shd_val is not None:
                        cell._tc.get_or_add_tcPr().remove(shd_val)
                    shading.set(qn('w:val'), 'clear')
                    shading.set(qn('w:color'), 'auto')
                    shading.set(qn('w:fill'), 'F9FAFB')
                    cell._tc.get_or_add_tcPr().append(shading)

            # Spacing
            p_space = doc.add_paragraph()
            p_space.paragraph_format.space_before = Pt(12)
            
            def add_custom_heading(text_str):
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(14)
                p.paragraph_format.space_after = Pt(8)
                p.paragraph_format.keep_with_next = True
                run = p.add_run(text_str)
                run.bold = True
                run.font.name = 'Times New Roman'
                run.font.size = Pt(12)
                run.font.color.rgb = RGBColor(0, 0, 0)
                return p
            
            # Heading: Course Outcomes(COs) Attainment
            add_custom_heading("Course Outcomes(COs) Attainment")
            
            # Graph
            if chart_png_bytes:
                p_chart = doc.add_paragraph()
                p_chart.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_chart.paragraph_format.line_spacing = 1.0
                p_chart.paragraph_format.space_before = Pt(8)
                p_chart.paragraph_format.space_after = Pt(12)
                run_chart = p_chart.add_run()
                run_chart.add_picture(io.BytesIO(chart_png_bytes), width=Inches(6.0), height=Inches(3.7))
                
            # Page Break (Removed for continuous layout)
            # doc.add_page_break()

            # Helper functions to build DOCX tables
            def add_docx_levels_table(levels_list, show_sl_no: bool = True):
                if show_sl_no:
                    t_levels = doc.add_table(rows=1, cols=4)
                    t_levels.style = 'Table Grid'
                    t_levels.rows[0].cells[0].text = "Sl No."
                    t_levels.rows[0].cells[1].text = "Attainment Level Name"
                    t_levels.rows[0].cells[2].text = "Attainment Level Value"
                    t_levels.rows[0].cells[3].text = "Target"
                    
                    for idx, lvl in enumerate(levels_list):
                        # Handle dict or model attributes
                        direct_percentage = lvl.direct_percentage if hasattr(lvl, 'direct_percentage') else lvl.get('direct_percentage', 0)
                        operator = lvl.operator if hasattr(lvl, 'operator') else lvl.get('operator', '>=')
                        target_percentage = lvl.target_percentage if hasattr(lvl, 'target_percentage') else lvl.get('target_percentage', 0)
                        level_name = lvl.level_name if hasattr(lvl, 'level_name') else lvl.get('level_name', '')
                        level_value = lvl.level_value if hasattr(lvl, 'level_value') else lvl.get('level_value', 0)
                        
                        target_desc = f"{direct_percentage}% students scoring {operator} {target_percentage}% marks out of relevant maximum marks."
                        row_cells = t_levels.add_row().cells
                        row_cells[0].text = str(idx + 1)
                        row_cells[1].text = str(level_name)
                        row_cells[2].text = str(level_value)
                        row_cells[3].text = target_desc
                        
                    style_docx_table(t_levels, [Inches(0.6), Inches(1.8), Inches(1.4), Inches(3.2)])
                else:
                    t_levels = doc.add_table(rows=1, cols=3)
                    t_levels.style = 'Table Grid'
                    t_levels.rows[0].cells[0].text = "Attainment Level Name"
                    t_levels.rows[0].cells[1].text = "Attainment Level Value"
                    t_levels.rows[0].cells[2].text = "Target"
                    
                    for idx, lvl in enumerate(levels_list):
                        # Handle dict or model attributes
                        direct_percentage = lvl.direct_percentage if hasattr(lvl, 'direct_percentage') else lvl.get('direct_percentage', 0)
                        operator = lvl.operator if hasattr(lvl, 'operator') else lvl.get('operator', '>=')
                        target_percentage = lvl.target_percentage if hasattr(lvl, 'target_percentage') else lvl.get('target_percentage', 0)
                        level_name = lvl.level_name if hasattr(lvl, 'level_name') else lvl.get('level_name', '')
                        level_value = lvl.level_value if hasattr(lvl, 'level_value') else lvl.get('level_value', 0)
                        
                        target_desc = f"{direct_percentage}% students scoring {operator} {target_percentage}% marks out of relevant maximum marks."
                        row_cells = t_levels.add_row().cells
                        row_cells[0].text = str(level_name)
                        row_cells[1].text = str(level_value)
                        row_cells[2].text = target_desc
                        
                    style_docx_table(t_levels, [Inches(2.1), Inches(1.5), Inches(3.4)])
                return t_levels

            def add_docx_calculated_table(co_rows):
                t_calc = doc.add_table(rows=1, cols=5)
                t_calc.style = 'Table Grid'
                t_calc.rows[0].cells[0].text = "Sl No."
                t_calc.rows[0].cells[1].text = "Course Outcomes (COs)"
                t_calc.rows[0].cells[2].text = "Threshold Based Attainment"
                t_calc.rows[0].cells[3].text = "Attainment Level"
                t_calc.rows[0].cells[4].text = "Average Based Attainment %"
                
                for row in co_rows:
                    row_cells = t_calc.add_row().cells
                    row_cells[0].text = str(row["si_no"])
                    row_cells[1].text = str(row["co_code"])
                    row_cells[2].text = str(row["threshold_attainment"])
                    row_cells[3].text = str(row["attainment_level"])
                    row_cells[4].text = str(row["average_attainment"])
                    
                style_docx_table(t_calc, [Inches(0.5), Inches(1.8), Inches(1.6), Inches(1.3), Inches(1.8)])
                return t_calc

            def add_docx_finalized_table(co_rows):
                t_fin = doc.add_table(rows=1, cols=5)
                t_fin.style = 'Table Grid'
                t_fin.rows[0].cells[0].text = "CO Code"
                t_fin.rows[0].cells[1].text = "Threshold based attainment %"
                t_fin.rows[0].cells[2].text = "Attainment Level"
                t_fin.rows[0].cells[3].text = "Average based attainment %"
                t_fin.rows[0].cells[4].text = "Weighted threshold attainment"
                
                for row in co_rows:
                    row_cells = t_fin.add_row().cells
                    row_cells[0].text = str(row["co_code"])
                    row_cells[1].text = str(row["threshold_attainment"])
                    row_cells[2].text = str(row["attainment_level"])
                    row_cells[3].text = str(row["average_attainment"])
                    row_cells[4].text = str(row["weighted_attainment"])
                    
                style_docx_table(t_fin, [Inches(1.4), Inches(1.6), Inches(1.1), Inches(1.4), Inches(1.5)])
                return t_fin

            # Page 2: Calculated Section
            add_custom_heading("Direct Attainment / Target Levels")
            add_docx_levels_table(levels)
            
            # Spacing
            doc.add_paragraph()
            
            add_custom_heading("Course Outcomes(COs) Attainment (Calculated)")
            add_docx_calculated_table(calc_co_rows)
            
            # Calculated Summary Metrics
            p_summary = doc.add_paragraph()
            p_summary.paragraph_format.space_before = Pt(8)
            p_summary.paragraph_format.space_after = Pt(12)
            run_act = p_summary.add_run(f"Actual Course Attainment : {calc_actual_attainment:.2f}%")
            run_act.bold = True
            run_act.font.name = 'Times New Roman'
            run_act.font.size = Pt(9.5)
            p_summary.add_run("                 ")
            run_w = p_summary.add_run(f"Course Attainment After Weightage: {calc_attainment_after_weightage:.2f}%")
            run_w.bold = True
            run_w.font.name = 'Times New Roman'
            run_w.font.size = Pt(9.5)
            
            # Note Box
            note_table_docx = doc.add_table(rows=2, cols=2)
            note_table_docx.style = 'Table Grid'
            note_col_widths = [Inches(3.4), Inches(3.6)]
            
            # Span row 0
            note_table_docx.rows[0].cells[0].merge(note_table_docx.rows[0].cells[1])
            
            note_content = (
                "Note: The above bar graph depicts the overall class performance with respect to the "
                "Threshold % for individual Course Outcomes (COs). The Threshold based Attainment % and "
                "Average based Attainment % is calculated using the below formula."
            )
            formula_left = (
                "For Threshold based Attainment % = ( x / y ) * 100\n"
                "x = Count of Students >= to Threshold %\n"
                "y = Total number of Students Attempted ."
            )
            formula_right = (
                "For Average based Attainment % = ( x / y ) * 100\n"
                "x = Average Secured marks of Attempted Students\n"
                "y = Maximum Marks ."
            )
            
            def set_note_cell(row_idx, col_idx, text_str, bold=False, italic=True):
                cell = note_table_docx.rows[row_idx].cells[col_idx]
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.line_spacing = 1.15
                
                run = p.add_run(text_str)
                run.font.name = 'Times New Roman'
                run.font.size = Pt(8)
                run.bold = bold
                run.font.italic = italic
                
            set_note_cell(0, 0, note_content, bold=False, italic=True)
            set_note_cell(1, 0, formula_left, bold=False, italic=False)
            set_note_cell(1, 1, formula_right, bold=False, italic=False)
            
            for row in note_table_docx.rows:
                for i, w in enumerate(note_col_widths):
                    row.cells[i].width = w
                for cell in row.cells:
                    set_cell_borders(
                        cell, 
                        top={'val': 'single', 'sz': 4, 'color': '999999'}, 
                        bottom={'val': 'single', 'sz': 4, 'color': '999999'},
                        left={'val': 'single', 'sz': 4, 'color': '999999'},
                        right={'val': 'single', 'sz': 4, 'color': '999999'}
                    )

            # Page 3: Finalized Section (Only if finalized in database)
            if is_finalized:
                # doc.add_page_break()
                pass
                
                title_table = doc.add_table(rows=1, cols=2)
                title_table.alignment = WD_TABLE_ALIGNMENT.CENTER
                title_table.rows[0].cells[0].width = Inches(4.2)
                title_table.rows[0].cells[1].width = Inches(2.8)
                
                set_cell_borders(title_table.rows[0].cells[0])
                set_cell_borders(title_table.rows[0].cells[1])
                
                p_left = title_table.rows[0].cells[0].paragraphs[0]
                p_left.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p_left.paragraph_format.space_before = Pt(14)
                p_left.paragraph_format.space_after = Pt(8)
                run_left = p_left.add_run("Course Outcomes(COs) Attainment")
                run_left.bold = True
                run_left.font.name = 'Times New Roman'
                run_left.font.size = Pt(12)
                
                p_right = title_table.rows[0].cells[1].paragraphs[0]
                p_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                p_right.paragraph_format.space_before = Pt(14)
                p_right.paragraph_format.space_after = Pt(8)
                run_right = p_right.add_run("STATUS: CO ATTAINMENT IS FINALIZED")
                run_right.bold = True
                run_right.font.name = 'Times New Roman'
                run_right.font.size = Pt(8.5)
                run_right.font.color.rgb = RGBColor(9, 197, 6) # Green
                
                # Finalized table
                add_docx_finalized_table(fin_co_rows)
                
                # Finalized Summary Metrics
                p_summary_fin = doc.add_paragraph()
                p_summary_fin.paragraph_format.space_before = Pt(8)
                p_summary_fin.paragraph_format.space_after = Pt(12)
                run_act_fin = p_summary_fin.add_run(f"Actual Course Attainment : {fin_actual_attainment:.2f}%")
                run_act_fin.bold = True
                run_act_fin.font.name = 'Times New Roman'
                run_act_fin.font.size = Pt(9.5)
                p_summary_fin.add_run("                 ")
                run_w_fin = p_summary_fin.add_run(f"Course Attainment After Weightage: {fin_attainment_after_weightage:.2f}%")
                run_w_fin.bold = True
                run_w_fin.font.name = 'Times New Roman'
                run_w_fin.font.size = Pt(9.5)
                
                # Repeat Target Levels table in Section 2 (as seen on frontend)
                add_custom_heading("Direct Attainment / Target Levels")
                add_docx_levels_table(levels, show_sl_no=False)

            buf_w = io.BytesIO()
            doc.save(buf_w)
            buf_w.seek(0)
            return StreamingResponse(
                buf_w,
                media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                headers={"Content-Disposition": f"attachment; filename=MTE_CO_Attainment_Report_{course_code}.docx"}
            )
