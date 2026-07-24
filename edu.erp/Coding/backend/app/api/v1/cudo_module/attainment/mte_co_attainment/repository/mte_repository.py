from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, exists
from typing import List, Optional

from app.db.models import (
    IEMSCourses,
    IEMSAssessmentOccasions,
    QPDefinition as CudosQPDefinition,
    CudosAttainmentLevelCourse,
    IEMSemester,
    IEMSAcademicBatch,
    IEMSDepartment,
    IEMSUserRoles,
    IEMSUserRoleMaster,
    CudosMapCoursetoCourseInstructor,
    QPUnitDefinition as CudosQPUnitDefinition,
    QPMainQuestionDefinition as CudosQPMainQuestionDefinition,
    QPMappingDefinition as CudosQPMappingDefinition,
    CudosStudentAssessment,
    CudosCourseCloOwner,
    CudosOrgConfig,
    CudosClo,
    CudosTierIISectionCloAoAttainment,
    CudosTierIISectionCloOverallCiaAttainment,
    CudosTierIIStudentSectionCloAoAttainment,
    CudosTierIIStudentSectionCloOverallCiaAttainment,
)

class MTERepository:

    # ==========================
    # ORG CONFIG
    # ==========================
    @staticmethod
    def get_co_calculation_type(db: Session) -> Optional[CudosOrgConfig]:
        for config_key in ("C0_CALCULATION_TYPE", "CO_CALCULATION_TYPE"):
            config = (
                db.query(CudosOrgConfig)
                .filter(CudosOrgConfig.config == config_key)
                .first()
            )
            if config and config.value is not None:
                return config
        return None

    @staticmethod
    def get_co_calculation_type_value(db: Session) -> str:
        """Return org calculation mode; default to precomputed mode ('2')."""
        config = MTERepository.get_co_calculation_type(db)
        if config and config.value is not None:
            return str(config.value).strip()
        return "2"

    @staticmethod
    def resolve_mte_user_role(
        db: Session,
        user_id: int,
        super_admin: bool = False,
        curriculum_id: Optional[int] = None,
        course_id: Optional[int] = None,
    ) -> Optional[str]:
        """Resolve MTE page role. Returns None when access must be denied."""
        if super_admin:
            return "admin"

        admin_role = (
            db.query(IEMSUserRoles)
            .join(IEMSUserRoleMaster, IEMSUserRoles.role_id == IEMSUserRoleMaster.user_role_id)
            .filter(
                IEMSUserRoles.user_id == user_id,
                IEMSUserRoleMaster.user_role.in_(["Admin", "admin", "Super Admin", "COE"]),
            )
            .first()
        )
        if admin_role:
            return "admin"

        if curriculum_id:
            batch = (
                db.query(IEMSAcademicBatch)
                .filter(IEMSAcademicBatch.academic_batch_id == curriculum_id)
                .first()
            )
            if batch and batch.academic_batch_owner == user_id:
                return "program_owner"

        hod_query = db.query(IEMSDepartment).filter(IEMSDepartment.dept_hod_id == user_id)
        if course_id:
            course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == course_id).first()
            if course and course.department_id:
                hod_query = hod_query.filter(IEMSDepartment.dept_id == course.department_id)
        if hod_query.first():
            return "chairman"

        owner_query = db.query(CudosCourseCloOwner).filter(CudosCourseCloOwner.clo_owner_id == user_id)
        if course_id:
            owner_query = owner_query.filter(CudosCourseCloOwner.crs_id == course_id)
        if owner_query.first():
            return "course_owner"

        instructor_query = db.query(CudosMapCoursetoCourseInstructor).filter(
            CudosMapCoursetoCourseInstructor.course_instructor_id == user_id
        )
        if course_id:
            instructor_query = instructor_query.filter(
                CudosMapCoursetoCourseInstructor.crs_id == course_id
            )
        if instructor_query.first():
            return None

        return None

    @staticmethod
    def get_co_entity_id(db: Session) -> int:
        from sqlalchemy import text
        row = db.execute(text("SELECT entity_id FROM cudos_entity WHERE alias_entity_name = 'CO' OR entity_name = 'Course Outcomes' LIMIT 1")).first()
        if row:
            return int(row[0])
        return 5  # Fallback


    # ==========================
    # CURRICULA LIST
    # ==========================
    @staticmethod
    def get_curricula(db: Session, org_id: int) -> List[IEMSAcademicBatch]:
        return (
            db.query(IEMSAcademicBatch)
            .filter(
                IEMSAcademicBatch.org_id == org_id,
                IEMSAcademicBatch.status == 1
            )
            .all()
        )

    # ==========================
    # TERMS LIST
    # ==========================
    @staticmethod
    def get_terms(db: Session, curriculum_id: int) -> List[IEMSemester]:
        return (
            db.query(IEMSemester)
            .filter(
                IEMSemester.academic_batch_id == curriculum_id,
                IEMSemester.status == 1
            )
            .all()
        )

    # ==========================
    # COURSE LIST
    # ==========================
    @staticmethod
    def get_courses(
        db: Session,
        academic_batch_id: int,
        semester_num: int,
        user_id: int,
        user_role: str
    ) -> List[IEMSCourses]:
        privileged_roles = ["admin", "chairman", "program_owner"]
        
        query = (
            db.query(IEMSCourses)
            .filter(
                IEMSCourses.academic_batch_id == academic_batch_id,
                IEMSCourses.semester == semester_num,
                IEMSCourses.status == 1
            )
        )
        
        if user_role.lower() not in privileged_roles:
            query = query.join(
                CudosCourseCloOwner,
                IEMSCourses.crs_id == CudosCourseCloOwner.crs_id
            ).filter(
                CudosCourseCloOwner.clo_owner_id == user_id
            )

        query = query.filter(
            exists().where(
                and_(
                    CudosQPDefinition.crs_id == IEMSCourses.crs_id,
                    CudosQPDefinition.academic_batch_id == academic_batch_id,
                    CudosQPDefinition.qpd_type.in_([3, 5]),
                    CudosQPDefinition.qp_rollout == 2,
                )
            )
        )

        return query.distinct().all()

    # ==========================
    # OCCASIONS list
    # ==========================
    @staticmethod
    def get_mte_occasions(
        db: Session,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int
    ) -> List[IEMSAssessmentOccasions]:
        return (
            db.query(IEMSAssessmentOccasions)
            .filter(
                IEMSAssessmentOccasions.academic_batch_id == academic_batch_id,
                IEMSAssessmentOccasions.semester_id == semester_id,
                IEMSAssessmentOccasions.crs_id == crs_id,
                IEMSAssessmentOccasions.status == 1,
                IEMSAssessmentOccasions.mte_flag == 1,
                or_(
                    IEMSAssessmentOccasions.section_id == 0,
                    IEMSAssessmentOccasions.section_id.is_(None)
                ),
            )
            .all()
        )

    # ==========================
    # CLO LIST
    # ==========================
    @staticmethod
    def get_course_clos(
        db: Session,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int
    ) -> List[CudosClo]:
        return (
            db.query(CudosClo)
            .filter(
                CudosClo.academic_batch_id == academic_batch_id,
                CudosClo.semester_id == semester_id,
                CudosClo.crs_id == crs_id,
                CudosClo.status == 1
            )
            .all()
        )

    @staticmethod
    def get_mapped_course_clos(
        db: Session,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        selected_occasion_ids: List[int]
    ) -> List[CudosClo]:
        co_entity_id = MTERepository.get_co_entity_id(db)
        return (
            db.query(CudosClo)
            .join(
                CudosQPMappingDefinition,
                CudosClo.clo_id == CudosQPMappingDefinition.actual_mapped_id
            )
            .join(
                CudosQPMainQuestionDefinition,
                CudosQPMappingDefinition.qp_mq_id == CudosQPMainQuestionDefinition.qp_mq_id
            )
            .join(
                CudosQPUnitDefinition,
                CudosQPMainQuestionDefinition.qp_unitd_id == CudosQPUnitDefinition.qpd_unitd_id
            )
            .join(
                CudosQPDefinition,
                CudosQPUnitDefinition.qpd_id == CudosQPDefinition.qpd_id
            )
            .join(
                IEMSAssessmentOccasions,
                CudosQPDefinition.qpd_id == IEMSAssessmentOccasions.qpd_id
            )
            .filter(
                CudosClo.academic_batch_id == academic_batch_id,
                CudosClo.semester_id == semester_id,
                CudosClo.crs_id == crs_id,
                CudosClo.status == 1,
                IEMSAssessmentOccasions.ao_id.in_(selected_occasion_ids),
                IEMSAssessmentOccasions.crs_id == crs_id,
                IEMSAssessmentOccasions.mte_flag == 1,
                or_(
                    IEMSAssessmentOccasions.section_id == 0,
                    IEMSAssessmentOccasions.section_id.is_(None)
                ),
                CudosQPDefinition.qpd_type == 3,
                CudosQPDefinition.qp_rollout == 2,
                CudosQPMappingDefinition.entity_id == co_entity_id
            )
            .distinct()
            .all()
        )

    # ==========================
    # ATTAINMENT RULES
    # ==========================
    @staticmethod
    def get_attainment_rules(
        db: Session,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int
    ) -> List[CudosAttainmentLevelCourse]:
        return (
            db.query(CudosAttainmentLevelCourse)
            .filter(
                CudosAttainmentLevelCourse.academic_batch_id == academic_batch_id,
                CudosAttainmentLevelCourse.semester_id == semester_id,
                CudosAttainmentLevelCourse.crs_id == crs_id
            )
            .order_by(CudosAttainmentLevelCourse.attainment_level_value)
            .all()
        )

    # ==========================
    # COURSE LEVELS
    # ==========================
    @staticmethod
    def get_course_levels(db: Session, course_id: int) -> List[CudosAttainmentLevelCourse]:
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == course_id).first()
        if not course:
            return []

        semester = (
            db.query(IEMSemester)
            .filter(
                IEMSemester.academic_batch_id == course.academic_batch_id,
                IEMSemester.semester == course.semester,
            )
            .first()
        )

        query = db.query(CudosAttainmentLevelCourse).filter(
            CudosAttainmentLevelCourse.crs_id == course_id,
            CudosAttainmentLevelCourse.academic_batch_id == course.academic_batch_id,
        )
        if semester:
            query = query.filter(CudosAttainmentLevelCourse.semester_id == semester.semester_id)

        return query.order_by(CudosAttainmentLevelCourse.attainment_level_value).all()

    # ==========================
    # PRECOMPUTED MTE
    # ==========================
    @staticmethod
    def get_precomputed_attainment(
        db: Session,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int,
        occasion_ids: List[int]
    ) -> List[CudosTierIISectionCloAoAttainment]:
        return (
            db.query(CudosTierIISectionCloAoAttainment)
            .filter(
                CudosTierIISectionCloAoAttainment.academic_batch_id == academic_batch_id,
                CudosTierIISectionCloAoAttainment.semester_id == semester_id,
                CudosTierIISectionCloAoAttainment.crs_id == crs_id,
                CudosTierIISectionCloAoAttainment.ao_id.in_(occasion_ids),
                CudosTierIISectionCloAoAttainment.assess_type == 3,
                or_(
                    CudosTierIISectionCloAoAttainment.section_id == 0,
                    CudosTierIISectionCloAoAttainment.section_id.is_(None)
                )
            )
            .all()
        )

    # ==========================
    # FINALIZED DATA
    # ==========================
    @staticmethod
    def get_finalized_mte(
        db: Session,
        academic_batch_id: int,
        semester_id: int,
        crs_id: int
    ) -> List[CudosTierIISectionCloOverallCiaAttainment]:
        co_entity_id = MTERepository.get_co_entity_id(db)
        return (
            db.query(CudosTierIISectionCloOverallCiaAttainment)
            .join(
                CudosQPMappingDefinition,
                CudosTierIISectionCloOverallCiaAttainment.clo_id == CudosQPMappingDefinition.actual_mapped_id
            )
            .join(
                CudosQPMainQuestionDefinition,
                CudosQPMappingDefinition.qp_mq_id == CudosQPMainQuestionDefinition.qp_mq_id
            )
            .join(
                CudosQPUnitDefinition,
                CudosQPMainQuestionDefinition.qp_unitd_id == CudosQPUnitDefinition.qpd_unitd_id
            )
            .join(
                CudosQPDefinition,
                CudosQPUnitDefinition.qpd_id == CudosQPDefinition.qpd_id
            )
            .join(
                IEMSAssessmentOccasions,
                CudosQPDefinition.qpd_id == IEMSAssessmentOccasions.qpd_id
            )
            .filter(
                CudosTierIISectionCloOverallCiaAttainment.academic_batch_id == academic_batch_id,
                CudosTierIISectionCloOverallCiaAttainment.semester_id == semester_id,
                CudosTierIISectionCloOverallCiaAttainment.crs_id == crs_id,
                CudosTierIISectionCloOverallCiaAttainment.assess_type == 3,
                or_(
                    CudosTierIISectionCloOverallCiaAttainment.section_id == 0,
                    CudosTierIISectionCloOverallCiaAttainment.section_id.is_(None)
                ),
                IEMSAssessmentOccasions.crs_id == crs_id,
                IEMSAssessmentOccasions.mte_flag == 1,
                or_(
                    IEMSAssessmentOccasions.section_id == 0,
                    IEMSAssessmentOccasions.section_id.is_(None)
                ),
                CudosQPDefinition.qpd_type == 3,
                CudosQPDefinition.qp_rollout == 2,
                CudosQPMappingDefinition.entity_id == co_entity_id
            )
            .distinct()
            .all()
        )

    # ==========================
    # MAPPED QUESTIONS
    # ==========================
    @staticmethod
    def get_mapped_questions(
        db: Session,
        clo_id: int,
        course_id: int,
        selected_occasion_ids: List[int]
    ) -> List[tuple]:
        return (
            db.query(
                CudosQPMainQuestionDefinition.qp_mq_code,
                CudosQPMainQuestionDefinition.qp_subq_code,
                CudosQPMainQuestionDefinition.qp_subq_marks,
                CudosQPMappingDefinition.mapped_marks,
                CudosQPMappingDefinition.mapped_percentage,
                CudosClo.clo_code,
                IEMSAssessmentOccasions.ao_name,
                CudosQPMainQuestionDefinition.qp_content,
                CudosClo.clo_statement
            )
            .join(
                CudosQPUnitDefinition,
                CudosQPMainQuestionDefinition.qp_unitd_id == CudosQPUnitDefinition.qpd_unitd_id
            )
            .join(
                CudosQPDefinition,
                CudosQPUnitDefinition.qpd_id == CudosQPDefinition.qpd_id
            )
            .join(
                IEMSAssessmentOccasions,
                CudosQPDefinition.qpd_id == IEMSAssessmentOccasions.qpd_id
            )
            .join(
                CudosQPMappingDefinition,
                CudosQPMainQuestionDefinition.qp_mq_id == CudosQPMappingDefinition.qp_mq_id
            )
            .join(
                CudosClo,
                CudosQPMappingDefinition.actual_mapped_id == CudosClo.clo_id
            )
            .filter(
                IEMSAssessmentOccasions.ao_id.in_(selected_occasion_ids),
                IEMSAssessmentOccasions.crs_id == course_id,
                IEMSAssessmentOccasions.mte_flag == 1,
                or_(
                    IEMSAssessmentOccasions.section_id == 0,
                    IEMSAssessmentOccasions.section_id.is_(None)
                ),
                CudosQPDefinition.qpd_type == 3,
                CudosQPDefinition.qp_rollout == 2,
                CudosQPMappingDefinition.entity_id == MTERepository.get_co_entity_id(db),
                CudosQPMappingDefinition.actual_mapped_id == clo_id
            )
            .all()
        )

    # ==========================
    # RAW STUDENT MARKS
    # ==========================
    @staticmethod
    def get_student_marks_for_occasions(
        db: Session,
        course_id: int,
        selected_occasion_ids: List[int]
    ) -> List[tuple]:
        return (
            db.query(
                CudosStudentAssessment.student_usn,
                CudosStudentAssessment.student_name,
                CudosQPMappingDefinition.actual_mapped_id.label("clo_id"),
                CudosStudentAssessment.secured_marks,
                CudosQPMappingDefinition.mapped_marks,
                CudosQPMappingDefinition.mapped_percentage
            )
            .join(
                CudosQPMainQuestionDefinition,
                CudosStudentAssessment.qp_mq_id == CudosQPMainQuestionDefinition.qp_mq_id
            )
            .join(
                CudosQPUnitDefinition,
                CudosQPMainQuestionDefinition.qp_unitd_id == CudosQPUnitDefinition.qpd_unitd_id
            )
            .join(
                CudosQPDefinition,
                CudosQPUnitDefinition.qpd_id == CudosQPDefinition.qpd_id
            )
            .join(
                IEMSAssessmentOccasions,
                CudosQPDefinition.qpd_id == IEMSAssessmentOccasions.qpd_id
            )
            .join(
                CudosQPMappingDefinition,
                CudosQPMainQuestionDefinition.qp_mq_id == CudosQPMappingDefinition.qp_mq_id
            )
            .filter(
                IEMSAssessmentOccasions.ao_id.in_(selected_occasion_ids),
                IEMSAssessmentOccasions.crs_id == course_id,
                IEMSAssessmentOccasions.mte_flag == 1,
                or_(
                    IEMSAssessmentOccasions.section_id == 0,
                    IEMSAssessmentOccasions.section_id.is_(None)
                ),
                CudosQPDefinition.qpd_type == 3,
                CudosQPDefinition.qp_rollout == 2,
                CudosQPMappingDefinition.entity_id == MTERepository.get_co_entity_id(db),
                CudosStudentAssessment.secured_marks.is_not(None)
            )
            .all()
        )

    # ==========================
    # READINESS validation checks
    # ==========================
    @staticmethod
    def check_student_marks_exist(db: Session, qpd_id: int) -> bool:
        return (
            db.query(CudosStudentAssessment)
            .join(
                CudosQPMainQuestionDefinition,
                CudosStudentAssessment.qp_mq_id == CudosQPMainQuestionDefinition.qp_mq_id
            )
            .join(
                CudosQPUnitDefinition,
                CudosQPMainQuestionDefinition.qp_unitd_id == CudosQPUnitDefinition.qpd_unitd_id
            )
            .filter(
                CudosQPUnitDefinition.qpd_id == qpd_id,
                CudosStudentAssessment.secured_marks.is_not(None)
            )
            .first() is not None
        )

    @staticmethod
    def check_co_mapping_exists(db: Session, qpd_id: int) -> bool:
        return (
            db.query(CudosQPMappingDefinition)
            .join(
                CudosQPMainQuestionDefinition,
                CudosQPMappingDefinition.qp_mq_id == CudosQPMainQuestionDefinition.qp_mq_id
            )
            .join(
                CudosQPUnitDefinition,
                CudosQPMainQuestionDefinition.qp_unitd_id == CudosQPUnitDefinition.qpd_unitd_id
            )
            .filter(
                CudosQPUnitDefinition.qpd_id == qpd_id,
                CudosQPMappingDefinition.entity_id == MTERepository.get_co_entity_id(db)
            )
            .first() is not None
        )

    @staticmethod
    def check_attainment_rows_exist(db: Session, ao_id: int, crs_id: int) -> bool:
        return (
            db.query(CudosTierIISectionCloAoAttainment)
            .filter(
                CudosTierIISectionCloAoAttainment.ao_id == ao_id,
                CudosTierIISectionCloAoAttainment.crs_id == crs_id,
                CudosTierIISectionCloAoAttainment.assess_type == 3,
                or_(
                    CudosTierIISectionCloAoAttainment.section_id == 0,
                    CudosTierIISectionCloAoAttainment.section_id.is_(None),
                ),
            )
            .first() is not None
        )
