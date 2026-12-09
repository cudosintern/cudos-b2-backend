-- LOCAL DEV ONLY: Course CO Attainment seed for ionerp_demo_02_06_2026
-- Safe to rerun: insert-only, explicit ids, no updates/deletes.
--
-- Case A demo combo:
--   Curriculum: 2023AIML (academic_batch_id = 1)
--   Term: Semester 1 (semester_id = 21)
--   Course: CS101 - Programming Fundamentals (crs_id = 6)
--   Section: A (section_id = 143)
--
-- Case B warning-flow combo:
--   Curriculum: B. E in CS 2017-2021 (academic_batch_id = 4)
--   Term: Semester 1 (semester_id = 26)
--   Course: CSWARN1 - Warning Flow Course (crs_id = 14)
--
-- Case C warning-flow combo for current UI mapping:
--   Curriculum: B. E in CS 2017-2021 (academic_batch_id = 5)
--   Term: Semester 1 (semester_id = 31)
--   Course: CSWARN1 - Warning Flow Course (crs_id = 15)

USE ionerp_demo_02_06_2026;

START TRANSACTION;

INSERT IGNORE INTO cudos_entity (
    entity_id, entity_name, alias_entity_name, order_by, display,
    help_display, history_display, import_display, import_dipendency,
    qpf_config, qpf_config_orderby, skip_approval, skip_review,
    created_by, modified_by, created_date, modified_date,
    synch_entity, synch_entity_order
)
VALUES
    (
        23, 'Bloom Level Mapping', 'BL', 23, 1,
        1, 1, 0, 0,
        1, 23, 0, 0,
        1, 1, CURRENT_DATE, CURRENT_DATE,
        0, 23
    );

INSERT INTO cudos_course (
    crs_id, academic_batch_id, semester_id, crs_type_id, crs_mode,
    crs_code, crs_title, crs_acronym, co_crs_owner, crs_domain_id,
    lect_credits, tutorial_credits, practical_credits, self_study_credits, total_credits,
    cia_flag, mte_flag, tee_flag, total_cia_weightage, total_mte_weightage, total_tee_weightage,
    cia_passing_marks, tee_passing_marks, contact_hours, cie_marks, mid_term_marks, see_marks,
    attendance_marks, ss_marks, total_marks, see_duration,
    cognitive_domain_flag, affective_domain_flag, psychomotor_domain_flag,
    created_by, modified_by, create_date, modify_date, state_id, topic_publish_flag, status,
    target_status, target_comment, cia_course_minthreshhold, mte_course_minthreshhold, tee_course_minthreshhold,
    course_studentthreshhold, justify, clo_bl_flag, edu_sys_flag, total_stud_enroll,
    reg_start_date, reg_end_date, crs_attainment_finalize_flag, crs_stud_reg_flag, sec_stud_reg_flag,
    crs_mte_finalize_flag, import_ref_crs_id, elective_crs_flag, co_attainment_observation,
    co_attainment_action_plan, co_attainment_hod_remarks, crs_bl_sugg_flag, cia_course_target,
    mte_course_target, tee_course_target, tutorial, indirect_flag, direct_percentage,
    indirect_percentage, avg_flag, lms_topic_import_type_flag, finalize_and_ready_for_ems_flag,
    batch_cycle_id, crs_order, no_of_cia, cia_max_marks, cia_min_marks, tee_max_marks,
    ttl_passing_marks, total_classes, ems_tee_weightage, ems_cia_weightage, ems_crclm_id,
    ems_semester, ems_crs_id, ems_crs_code, crs_assessment_flag, lms_crs_attendance_finalize,
    crs_ovrl_cia_finalise_flag, ems_crs_pull_status, ems_cia_pull_status, offered_dept_id
)
SELECT
    ic.crs_id, ic.academic_batch_id, 21, COALESCE(ic.crs_type_id, 1), COALESCE(ic.crs_mode, 0),
    ic.crs_code, LEFT(COALESCE(ic.crs_title, ic.crs_code), 100), COALESCE(ic.crs_acronym, ic.crs_code), NULL, ic.crs_domain_id,
    COALESCE(ic.lect_credits, 0), COALESCE(ic.tutorial_credits, 0), COALESCE(ic.practical_credits, 0), COALESCE(ic.self_study_credits, 0), COALESCE(ic.total_credits, 0),
    COALESCE(ic.cia_flag, 0), COALESCE(ic.mte_flag, 0), COALESCE(ic.tee_flag, 0), COALESCE(ic.cia_weightage, 0), COALESCE(ic.mte_weightage, 0), COALESCE(ic.see_weightage, 0),
    COALESCE(ic.cia_min_marks, 0), COALESCE(ic.see_min_marks, 0), ic.contact_hours, ic.cia_max_marks, ic.mid_term_marks, ic.see_max_marks,
    COALESCE(ic.attendance_marks, 0), COALESCE(ic.ss_marks, 0), ic.total_marks, ic.see_duration,
    ic.cognitive_domain_flag, ic.affective_domain_flag, ic.psychomotor_domain_flag,
    COALESCE(ic.created_by, 1), COALESCE(ic.modified_by, 1), NOW(), NOW(), COALESCE(ic.state_id, 1), COALESCE(ic.topic_publish_flag, 0), COALESCE(ic.status, 1),
    COALESCE(ic.target_status, 1), ic.target_comment, ic.cia_course_minthreshhold, ic.mte_course_minthreshhold, ic.tee_course_minthreshhold,
    ic.course_studentthreshhold, ic.justify, COALESCE(ic.clo_bl_flag, 0), COALESCE(ic.edu_sys_flag, 0), ic.total_stud_enroll,
    ic.reg_start_date, ic.reg_end_date, COALESCE(ic.crs_attainment_finalize_flag, 0), COALESCE(ic.crs_stud_reg_flag, 0), COALESCE(ic.sec_stud_reg_flag, 0),
    COALESCE(ic.crs_mte_finalize_flag, 0), ic.import_ref_crs_id, COALESCE(ic.elective_crs_flag, 0), ic.co_attainment_observation,
    ic.co_attainment_action_plan, ic.co_attainment_hod_remarks, COALESCE(ic.crs_bl_sugg_flag, 1), ic.cia_course_target,
    ic.mte_course_target, ic.tee_course_target, COALESCE(ic.tutorial, 0), COALESCE(ic.indirect_flag, 0), ic.direct_percentage,
    ic.indirect_percentage, COALESCE(ic.avg_flag, 0), COALESCE(ic.lms_topic_import_type_flag, 1), COALESCE(ic.finalize_and_ready_for_ems_flag, 0),
    COALESCE(ic.batch_cycle_id, 3), ic.crs_order, ic.no_of_cia, ic.cia_max_marks, ic.cia_min_marks, ic.see_max_marks,
    ic.min_passing_marks, ic.total_classes, COALESCE(ic.see_weightage, 0), COALESCE(ic.cia_weightage, 0), ic.academic_batch_id,
    ic.semester, ic.crs_id, ic.crs_code, COALESCE(ic.crs_assessment_flag, 0), COALESCE(ic.lms_crs_attendance_finalize, 0),
    COALESCE(ic.crs_ovrl_cia_finalise_flag, 0), 0, 0, ic.department_id
FROM iems_courses ic
WHERE ic.crs_id = 6
  AND NOT EXISTS (
      SELECT 1
      FROM cudos_course cc
      WHERE cc.crs_id = ic.crs_id
  );

INSERT IGNORE INTO cudos_tier_ii_section_clo_overall_cia_attainment (
    clo_oa_id, assess_type, ao_id, academic_batch_id, semester_id,
    crs_id, section_id, clo_id, individual_weightage, individual_da_percentage,
    average_clo_da_attainment, threshold_clo_da_attainment, attainment_level,
    created_by, created_date, modified_by, modified_date
)
VALUES
    (9101, 3, 9001, 1, 21, 6, 143, 9001, 50, 31.25, 60.50, 62.50, 2, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9102, 3, 9002, 1, 21, 6, 143, 9002, 50, 37.50, 66.00, 75.00, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9103, 3, 9003, 1, 21, 6, 143, 9003, 50, 43.75, 74.00, 87.50, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9104, 3, 9004, 1, 21, 6, 143, 9004, 50, 35.00, 68.50, 70.00, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9105, 3, 9001, 1, 21, 6, 143, 9005, 50, 32.50, 63.25, 65.00, 2, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9106, 3, 9002, 1, 21, 6, 143, 9006, 50, 40.00, 71.20, 80.00, 3, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO cudos_qp_definition (
    qpd_id, qpd_type, cia_model_qp, qp_rollout, academic_batch_id,
    semester_id, crs_id, qpd_title, qpd_timing, qpd_gt_marks, qpd_max_marks,
    qpd_num_units, rubrics_flag, ao_method_id, created_by, created_date, modified_by, modified_date
)
VALUES
    (9905, 5, 0, 1, 1, 21, 6, 'MTE Demonstration', '01:30', 100, 100, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO iems_assessment_occasions (
    ao_id, mte_flag, qpd_id, cia_occasion_type_id, ise_mse_type_id, cia_occasion,
    ao_sl_no, ao_name, ao_method_id, ao_type_id, max_marks, min_marks,
    crs_code, weightage, bestof, result_year, org_id, status, created_by, modified_by,
    create_date, modify_date, academic_batch_id, semester_id, crs_id, section_id, direct_method
)
VALUES
    (9905, 1, 9905, NULL, 1, 'MTE', '5', 'MTE Demonstration', 3, 1, 100, 0,
     'CS101', '20', 0, CURRENT_DATE, 1, 1, 1, 1, NOW(), NOW(), 1, 21, 6, 143, 1);

INSERT IGNORE INTO cudos_tier_ii_section_clo_ao_attainment (
    sclo_ao_id, assess_type, ao_id, academic_batch_id, semester_id,
    crs_id, section_id, clo_id, average_direct_attainment, threshold_direct_attainment,
    attainment_level, created_by, created_date, modified_by, modified_date
)
VALUES
    (9201, 5, 9905, 1, 21, 6, 143, 9001, 58.00, 60.00, 2, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9202, 5, 9905, 1, 21, 6, 143, 9002, 62.00, 65.00, 2, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9203, 5, 9905, 1, 21, 6, 143, 9003, 74.00, 80.00, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9204, 5, 9905, 1, 21, 6, 143, 9004, 66.00, 70.00, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9205, 5, 9905, 1, 21, 6, 143, 9005, 60.00, 62.50, 2, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9206, 5, 9905, 1, 21, 6, 143, 9006, 69.50, 75.00, 3, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO cudos_tier_ii_crs_clo_overall_attainment (
    clo_oall_id, academic_batch_id, semester_id, crs_id, clo_id,
    da_weightage, ia_weightage, da_percentage, average_clo_da_attainment,
    threshold_clo_da_attainment, ia_percentage, overall_attainment, attainment_level,
    created_by, created_date, modified_by, modified_date
)
VALUES
    (9301, 1, 21, 6, 9001, 50, 50, 31.25, 60.50, 62.50, 12.00, 43.25, 2, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9302, 1, 21, 6, 9002, 50, 50, 37.50, 66.00, 75.00, 13.00, 50.50, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9303, 1, 21, 6, 9003, 50, 50, 43.75, 74.00, 87.50, 15.00, 58.75, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9304, 1, 21, 6, 9004, 50, 50, 35.00, 68.50, 70.00, 12.50, 47.50, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9305, 1, 21, 6, 9005, 50, 50, 32.50, 63.25, 65.00, 12.00, 44.50, 2, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9306, 1, 21, 6, 9006, 50, 50, 40.00, 71.20, 80.00, 14.00, 54.00, 3, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO cudos_po (
    po_id, po_code, po_reference, pso_flag, po_statement, po_type_id, state_id,
    create_date, created_by, modify_date, modified_by, po_minthreshhold,
    po_studentthreshhold, justify, import_ref_po_id, direct_attainment,
    indirect_attainment, extra_curricular, academic_batch_id
)
VALUES
    (9931, 'PO1', 'PO1', 0, 'Apply programming fundamentals to design correct software solutions.', 15, 1,
     CURRENT_DATE, 1, CURRENT_DATE, 1, NULL, NULL, 'Local demo PO1 for course CO attainment finalized case', NULL, NULL, NULL, NULL, 1),
    (9932, 'PO2', 'PO2', 0, 'Analyze and organize programs using data structures and modular design.', 15, 1,
     CURRENT_DATE, 1, CURRENT_DATE, 1, NULL, NULL, 'Local demo PO2 for course CO attainment finalized case', NULL, NULL, NULL, NULL, 1),
    (9933, 'PO3', 'PO3', 0, 'Develop maintainable programs using files, testing, and coding best practices.', 15, 1,
     CURRENT_DATE, 1, CURRENT_DATE, 1, NULL, NULL, 'Local demo PO3 for course CO attainment finalized case', NULL, NULL, NULL, NULL, 1);

INSERT IGNORE INTO cudos_clo_po_map (
    clo_po_id, clo_id, po_id, academic_batch_id, crs_id, pi_id, msr_id, map_level,
    justification, created_by, modified_by, create_date, modify_date
)
VALUES
    (993101, 9001, 9931, 1, 6, NULL, NULL, '3', 'CS101 finalized case CO1 to PO1 mapping', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (993102, 9002, 9931, 1, 6, NULL, NULL, '2', 'CS101 finalized case CO2 to PO1 mapping', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (993103, 9003, 9932, 1, 6, NULL, NULL, '3', 'CS101 finalized case CO3 to PO2 mapping', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (993104, 9004, 9932, 1, 6, NULL, NULL, '2', 'CS101 finalized case CO4 to PO2 mapping', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (993105, 9005, 9933, 1, 6, NULL, NULL, '2', 'CS101 finalized case CO5 to PO3 mapping', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (993106, 9006, 9933, 1, 6, NULL, NULL, '3', 'CS101 finalized case CO6 to PO3 mapping', 1, 1, CURRENT_DATE, CURRENT_DATE);

INSERT IGNORE INTO cudos_clo (
    clo_id, clo_statement, clo_code, academic_batch_id, semester_id, crs_id,
    created_by, modified_by, create_date, modify_date,
    cia_clo_minthreshhold, mte_clo_minthreshhold, tee_clo_minthreshhold,
    clo_studentthreshhold, justify, import_ref_clo_id, status
)
VALUES
    (9941, 'Demonstrate the knowledge of fundamental concepts in relational database systems.', 'CO1', 1, 21, 6, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 50, 50, 'CS101 finalized demo CO1', NULL, 1),
    (9942, 'Build relational algebra, SQL, and PL/SQL queries to create, construct, and maintain the database.', 'CO2', 1, 21, 6, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 50, 50, 'CS101 finalized demo CO2', NULL, 1),
    (9943, 'Design normalized database schemas and apply integrity constraints for reliable data management.', 'CO3', 1, 21, 6, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 50, 50, 'CS101 finalized demo CO3', NULL, 1),
    (9944, 'Analyze transactions, concurrency, and recovery concepts to preserve consistency and availability.', 'CO4', 1, 21, 6, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 50, 50, 'CS101 finalized demo CO4', NULL, 1);

INSERT IGNORE INTO cudos_tier_ii_crs_clo_overall_attainment (
    clo_oall_id, academic_batch_id, semester_id, crs_id, clo_id,
    da_weightage, ia_weightage, da_percentage, average_clo_da_attainment,
    threshold_clo_da_attainment, ia_percentage, overall_attainment, attainment_level,
    created_by, created_date, modified_by, modified_date
)
VALUES
    (994101, 1, 21, 6, 9941, 50, 50, 40.76, 71.92, 81.52, 0.00, 81.52, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994102, 1, 21, 6, 9942, 50, 50, 46.25, 78.44, 92.49, 0.00, 92.49, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994103, 1, 21, 6, 9943, 50, 50, 42.29, 74.99, 84.58, 0.00, 84.58, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994104, 1, 21, 6, 9944, 50, 50, 26.67, 49.72, 53.33, 0.00, 53.33, 1, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO cudos_tier_ii_section_clo_overall_cia_attainment (
    clo_oa_id, assess_type, ao_id, academic_batch_id, semester_id,
    crs_id, section_id, clo_id, individual_weightage, individual_da_percentage,
    average_clo_da_attainment, threshold_clo_da_attainment, attainment_level,
    created_by, created_date, modified_by, modified_date
)
VALUES
    (994111, 3, 9001, 1, 21, 6, 143, 9941, 50, 40.76, 71.97, 81.25, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994112, 3, 9002, 1, 21, 6, 143, 9942, 50, 43.75, 74.65, 87.50, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994113, 3, 9003, 1, 21, 6, 143, 9943, 50, 46.88, 78.81, 93.75, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994114, 3, 9004, 1, 21, 6, 143, 9944, 50, 50.00, 83.00, 100.00, 3, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO cudos_tier_ii_section_clo_ao_attainment (
    sclo_ao_id, assess_type, ao_id, academic_batch_id, semester_id,
    crs_id, section_id, clo_id, average_direct_attainment, threshold_direct_attainment,
    attainment_level, created_by, created_date, modified_by, modified_date
)
VALUES
    (994121, 5, 9905, 1, 21, 6, 143, 9941, 47.39, 54.86, 1, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994122, 5, 9905, 1, 21, 6, 143, 9942, 51.54, 62.49, 2, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994123, 5, 9905, 1, 21, 6, 143, 9943, 52.93, 64.58, 2, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994124, 5, 9905, 1, 21, 6, 143, 9944, 27.66, 33.33, 0, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO cudos_po (
    po_id, po_code, po_reference, pso_flag, po_statement, po_type_id, state_id,
    create_date, created_by, modify_date, modified_by, po_minthreshhold,
    po_studentthreshhold, justify, import_ref_po_id, direct_attainment,
    indirect_attainment, extra_curricular, academic_batch_id
)
VALUES
    (9951, 'PO1', 'PO1', 0, 'Program outcome 1', 15, 1, CURRENT_DATE, 1, CURRENT_DATE, 1, NULL, NULL, 'CS101 finalized demo PO1', NULL, NULL, NULL, NULL, 1),
    (9952, 'PO2', 'PO2', 0, 'Program outcome 2', 15, 1, CURRENT_DATE, 1, CURRENT_DATE, 1, NULL, NULL, 'CS101 finalized demo PO2', NULL, NULL, NULL, NULL, 1),
    (9953, 'PO3', 'PO3', 0, 'Program outcome 3', 15, 1, CURRENT_DATE, 1, CURRENT_DATE, 1, NULL, NULL, 'CS101 finalized demo PO3', NULL, NULL, NULL, NULL, 1),
    (9954, 'PO4', 'PO4', 0, 'Program outcome 4', 15, 1, CURRENT_DATE, 1, CURRENT_DATE, 1, NULL, NULL, 'CS101 finalized demo PO4', NULL, NULL, NULL, NULL, 1);

INSERT IGNORE INTO cudos_clo_po_map (
    clo_po_id, clo_id, po_id, academic_batch_id, crs_id, pi_id, msr_id, map_level,
    justification, created_by, modified_by, create_date, modify_date
)
VALUES
    (994201, 9941, 9951, 1, 6, NULL, NULL, '3', 'CS101 demo matrix CO1 to PO1', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (994202, 9942, 9952, 1, 6, NULL, NULL, '3', 'CS101 demo matrix CO2 to PO2', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (994203, 9943, 9953, 1, 6, NULL, NULL, '2', 'CS101 demo matrix CO3 to PO3', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (994204, 9944, 9954, 1, 6, NULL, NULL, '1', 'CS101 demo matrix CO4 to PO4', 1, 1, CURRENT_DATE, CURRENT_DATE);

INSERT IGNORE INTO cudos_tier_ii_po_direct_attainment (
    po_da_id, academic_batch_id, semester_id, crs_id, po_id,
    direct_attainment, attainment_level, average_po_direct_attainment, average_po_attainment_level,
    threshold_po_direct_attainment, threshold_po_attainment_level, hml_weighted_average_da,
    hml_wtd_avg_attainment_level, hml_weighted_multiply_maplevel_da, hml_wtd_avg_mul_attainment_level,
    created_by, created_date, modified_by, modified_date
)
VALUES
    (994301, 1, 21, 6, 9951, 81.52, 3.00, 81.52, 3.00, 81.52, 3.00, 81.52, 3.00, 81.52, 2.83, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994302, 1, 21, 6, 9952, 92.49, 3.00, 92.49, 3.00, 92.49, 3.00, 92.49, 3.00, 92.49, 2.83, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994303, 1, 21, 6, 9953, 84.58, 3.00, 50.75, 1.00, 84.58, 3.00, 50.75, 1.00, 50.75, 1.60, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (994304, 1, 21, 6, 9954, 53.33, 1.00, 21.33, 0.00, 53.33, 1.00, 21.33, 0.00, 21.33, 0.67, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO cudos_attainment_level_course (
    alp_id, academic_batch_id, semester_id, crs_id,
    attainment_level_name, attainment_level_name_alias, attainment_level_value,
    cia_direct_percentage, mte_direct_percentage, tee_direct_percentage,
    indirect_percentage, conditional_opr,
    cia_target_percentage, mte_target_percentage, tee_target_percentage,
    created_by, modified_by, created_date, modified_date
)
VALUES
    (9401, 1, 21, 6, 'Zero', 'zero', 0, 50, 50, 50, 0, '>=', 0, 0, 0, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9402, 1, 21, 6, 'Low', 'low', 1, 50, 50, 50, 0, '>=', 50, 50, 50, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9403, 1, 21, 6, 'Medium', 'medium', 2, 50, 50, 50, 0, '>=', 60, 60, 60, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9404, 1, 21, 6, 'High', 'high', 3, 50, 50, 50, 0, '>=', 70, 70, 70, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9411, 4, 26, 14, 'Zero', 'zero', 0, 50, 50, 50, 0, '>=', 0, 0, 0, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9412, 4, 26, 14, 'Low', 'low', 1, 50, 50, 50, 0, '>=', 50, 50, 50, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9413, 4, 26, 14, 'Medium', 'medium', 2, 50, 50, 50, 0, '>=', 60, 60, 60, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9414, 4, 26, 14, 'High', 'high', 3, 50, 50, 50, 0, '>=', 70, 70, 70, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9421, 5, 31, 15, 'Zero', 'zero', 0, 50, 50, 50, 0, '>=', 0, 0, 0, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9422, 5, 31, 15, 'Low', 'low', 1, 50, 50, 50, 0, '>=', 50, 50, 50, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9423, 5, 31, 15, 'Medium', 'medium', 2, 50, 50, 50, 0, '>=', 60, 60, 60, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9424, 5, 31, 15, 'High', 'high', 3, 50, 50, 50, 0, '>=', 70, 70, 70, 1, 1, CURRENT_DATE, CURRENT_DATE);

INSERT IGNORE INTO cudos_bloom_level (
    bloom_id, bld_id, level, learning, description,
    bloom_actionverbs, created_by, modified_by, created_date, modified_date
)
VALUES
    (9011, NULL, 'L1', 'Remember', 'Remember and recall foundational programming constructs.', 'remember, list, identify', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9012, NULL, 'L2', 'Understand', 'Explain and interpret basic program flow and structures.', 'explain, summarize, classify', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9013, NULL, 'L3', 'Apply', 'Apply programming logic to solve structured problems.', 'apply, implement, demonstrate', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9014, NULL, 'L4', 'Analyze', 'Analyze code behavior and break problems into logical steps.', 'analyze, compare, distinguish', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9015, NULL, 'L5', 'Evaluate', 'Evaluate alternate coding approaches and justify the better choice.', 'evaluate, justify, critique', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9016, NULL, 'L6', 'Create', 'Create complete solutions by combining programming constructs effectively.', 'create, design, develop', 1, 1, CURRENT_DATE, CURRENT_DATE);

INSERT IGNORE INTO cudos_map_course_bloomlevel (
    map_course_blm_id, academic_batch_id, term_id, crs_id, bld_id, bloom_id,
    cia_bloomlevel_minthreshhold, mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold,
    bloomlevel_studentthreshhold, justify, created_by, modified_by, created_date, modified_date
)
VALUES
    (9011, 1, 21, 6, NULL, 9011, 50, 50, 50, 50, 'Case A bloom threshold', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9012, 1, 21, 6, NULL, 9012, 60, 60, 60, 50, 'Case A bloom threshold', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9013, 1, 21, 6, NULL, 9013, 70, 70, 70, 50, 'Case A bloom threshold', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9014, 1, 21, 6, NULL, 9014, 70, 70, 70, 50, 'Case A bloom threshold', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9015, 1, 21, 6, NULL, 9015, 70, 70, 70, 50, 'Case A bloom threshold', 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9016, 1, 21, 6, NULL, 9016, 70, 70, 70, 50, 'Case A bloom threshold', 1, 1, CURRENT_DATE, CURRENT_DATE);

INSERT IGNORE INTO cudos_assessment_occasions (
    ao_id, mte_flag, qpd_id, ao_name, ao_description, ao_method_id, ao_type_id,
    co_id, pi_code, bloom_level_id, weightage, min_marks, max_marks, avg_cia_marks,
    academic_batch_id, term_id, crs_id, section_id, created_by, modified_by,
    created_date, modified_date, status, rubrics_qp_status, import_ref_ao_id,
    direct_method, co_indirect_weightage, cmot_id, sot_id
)
VALUES
    (9001, 0, 9001, 'Minor_I', 'Case A CIA occasion', 3, 3, NULL, NULL, NULL, 25, 0, 60, NULL, 1, 21, 6, 143, 1, 1, CURRENT_DATE, CURRENT_DATE, 1, NULL, NULL, 1, NULL, NULL, NULL),
    (9002, 0, 9002, 'Minor_II', 'Case A CIA occasion', 3, 3, NULL, NULL, NULL, 25, 0, 60, NULL, 1, 21, 6, 143, 1, 1, CURRENT_DATE, CURRENT_DATE, 1, NULL, NULL, 1, NULL, NULL, NULL),
    (9003, 0, 9003, 'Assignment', 'Case A CIA occasion', 3, 3, NULL, NULL, NULL, 25, 0, 60, NULL, 1, 21, 6, 143, 1, 1, CURRENT_DATE, CURRENT_DATE, 1, NULL, NULL, 1, NULL, NULL, NULL),
    (9004, 0, 9004, 'Seminar', 'Case A CIA occasion', 3, 3, NULL, NULL, NULL, 25, 0, 60, NULL, 1, 21, 6, 143, 1, 1, CURRENT_DATE, CURRENT_DATE, 1, NULL, NULL, 1, NULL, NULL, NULL),
    (9905, 1, 9905, 'MTE Demonstration', 'Case A MTE occasion', 3, 3, NULL, NULL, NULL, 20, 0, 100, NULL, 1, 21, 6, 0, 1, 1, CURRENT_DATE, CURRENT_DATE, 1, NULL, NULL, 1, NULL, NULL, NULL);

INSERT IGNORE INTO cudos_qp_mapping_definition (
    qp_map_id, qp_mq_id, entity_id, actual_mapped_id, created_by, created_date,
    modified_by, modified_date, mapped_marks, mapped_percentage
)
VALUES
    (9901, 9001, 23, 9011, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9902, 9002, 23, 9012, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9903, 9003, 23, 9013, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9904, 9004, 23, 9011, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9905, 9005, 23, 9012, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9906, 9006, 23, 9013, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9907, 9007, 23, 9011, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9908, 9008, 23, 9012, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9909, 9009, 23, 9013, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9910, 9010, 23, 9011, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9911, 9011, 23, 9012, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9912, 9012, 23, 9013, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9913, 9013, 23, 9011, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9914, 9014, 23, 9012, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9915, 9015, 23, 9013, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9916, 9016, 23, 9011, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9917, 9017, 23, 9012, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9918, 9018, 23, 9013, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9919, 9019, 23, 9011, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9920, 9020, 23, 9012, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9921, 9021, 23, 9013, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9922, 9022, 23, 9011, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9923, 9023, 23, 9012, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9924, 9024, 23, 9013, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9925, 9025, 23, 9014, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9926, 9026, 23, 9015, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9927, 9027, 23, 9016, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9928, 9028, 23, 9014, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9929, 9029, 23, 9015, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100),
    (9930, 9030, 23, 9016, 1, CURRENT_DATE, 1, CURRENT_DATE, 10, 100);

INSERT IGNORE INTO cudos_qp_unit_definition (
    qpd_unitd_id, qpd_id, qp_unit_code, qp_total_unitquestion, qp_attempt_unitquestion,
    created_by, created_date, modified_by, modified_date, FM
)
VALUES
    (90401, 9001, 'U1', 9, 9, 1, CURRENT_DATE, 1, CURRENT_DATE, 90),
    (90402, 9002, 'U1', 6, 6, 1, CURRENT_DATE, 1, CURRENT_DATE, 60),
    (90403, 9003, 'U1', 9, 9, 1, CURRENT_DATE, 1, CURRENT_DATE, 90),
    (90404, 9004, 'U1', 6, 6, 1, CURRENT_DATE, 1, CURRENT_DATE, 60);

INSERT IGNORE INTO cudos_qp_mainquestion_definition (
    qp_mq_id, qp_unitd_id, qp_mq_flag, qp_mq_code, qp_subq_code, qp_content,
    qp_subq_marks, created_by, created_date, modified_by, modified_date
)
VALUES
    (9001, 90401, 1, 'Q1', NULL, 'Minor I L1 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9002, 90401, 1, 'Q2', NULL, 'Minor I L2 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9003, 90401, 1, 'Q3', NULL, 'Minor I L3 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9004, 90401, 1, 'Q4', NULL, 'Minor I L1 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9005, 90401, 1, 'Q5', NULL, 'Minor I L2 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9006, 90401, 1, 'Q6', NULL, 'Minor I L3 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9007, 90402, 1, 'Q1', NULL, 'Minor II L1 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9008, 90402, 1, 'Q2', NULL, 'Minor II L2 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9009, 90402, 1, 'Q3', NULL, 'Minor II L3 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9010, 90402, 1, 'Q4', NULL, 'Minor II L1 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9011, 90402, 1, 'Q5', NULL, 'Minor II L2 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9012, 90402, 1, 'Q6', NULL, 'Minor II L3 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9013, 90403, 1, 'Q1', NULL, 'Assignment L1 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9014, 90403, 1, 'Q2', NULL, 'Assignment L2 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9015, 90403, 1, 'Q3', NULL, 'Assignment L3 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9016, 90403, 1, 'Q4', NULL, 'Assignment L1 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9017, 90403, 1, 'Q5', NULL, 'Assignment L2 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9018, 90403, 1, 'Q6', NULL, 'Assignment L3 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9019, 90404, 1, 'Q1', NULL, 'Seminar L1 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9020, 90404, 1, 'Q2', NULL, 'Seminar L2 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9021, 90404, 1, 'Q3', NULL, 'Seminar L3 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9022, 90404, 1, 'Q4', NULL, 'Seminar L1 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9023, 90404, 1, 'Q5', NULL, 'Seminar L2 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9024, 90404, 1, 'Q6', NULL, 'Seminar L3 question 2', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9025, 90401, 1, 'Q7', NULL, 'Minor I L4 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9026, 90401, 1, 'Q8', NULL, 'Minor I L5 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9027, 90401, 1, 'Q9', NULL, 'Minor I L6 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9028, 90403, 1, 'Q7', NULL, 'Assignment L4 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9029, 90403, 1, 'Q8', NULL, 'Assignment L5 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9030, 90403, 1, 'Q9', NULL, 'Assignment L6 question 1', 10, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO cudos_su_student_stakeholder_details (
    ssd_id, academic_batch_id, section_id, roll_number, student_usn,
    first_name, last_name, created_by, modified_by, created_on, modified_on, status_active
)
VALUES
    (9901, 1, 143, 'A001', 'CIADEMO001', 'Anaya', 'Sharma', 1, 1, NOW(), NOW(), 1),
    (9902, 1, 143, 'A002', 'CIADEMO002', 'Bhavin', 'Rao', 1, 1, NOW(), NOW(), 1),
    (9903, 1, 143, 'A003', 'CIADEMO003', 'Charvi', 'Nair', 1, 1, NOW(), NOW(), 1);

INSERT IGNORE INTO cudos_student_assessment (
  student_usn, qp_mq_id, secured_marks, section_id, status_flag
)
VALUES
    ('CIADEMO001', 9001, 10, 143, 1),
    ('CIADEMO001', 9002, 9, 143, 1),
    ('CIADEMO001', 9003, 8, 143, 1),
    ('CIADEMO001', 9004, 10, 143, 1),
    ('CIADEMO001', 9005, 9, 143, 1),
    ('CIADEMO001', 9006, 7, 143, 1),
    ('CIADEMO001', 9007, 8, 143, 1),
    ('CIADEMO001', 9008, 9, 143, 1),
    ('CIADEMO001', 9009, 10, 143, 1),
    ('CIADEMO001', 9010, 8, 143, 1),
    ('CIADEMO001', 9011, 9, 143, 1),
    ('CIADEMO001', 9012, 8, 143, 1),
    ('CIADEMO001', 9013, 10, 143, 1),
    ('CIADEMO001', 9014, 9, 143, 1),
    ('CIADEMO001', 9015, 7, 143, 1),
    ('CIADEMO001', 9016, 10, 143, 1),
    ('CIADEMO001', 9017, 9, 143, 1),
    ('CIADEMO001', 9018, 8, 143, 1),
    ('CIADEMO001', 9019, 9, 143, 1),
    ('CIADEMO001', 9020, 8, 143, 1),
    ('CIADEMO001', 9021, 10, 143, 1),
    ('CIADEMO001', 9022, 9, 143, 1),
    ('CIADEMO001', 9023, 8, 143, 1),
    ('CIADEMO001', 9024, 10, 143, 1),
    ('CIADEMO001', 9025, 8, 143, 1),
    ('CIADEMO001', 9026, 9, 143, 1),
    ('CIADEMO001', 9027, 10, 143, 1),
    ('CIADEMO001', 9028, 7, 143, 1),
    ('CIADEMO001', 9029, 8, 143, 1),
    ('CIADEMO001', 9030, 9, 143, 1),
    ('CIADEMO002', 9001, 7, 143, 1),
    ('CIADEMO002', 9002, 8, 143, 1),
    ('CIADEMO002', 9003, 6, 143, 1),
    ('CIADEMO002', 9004, 7, 143, 1),
    ('CIADEMO002', 9005, 8, 143, 1),
    ('CIADEMO002', 9006, 6, 143, 1),
    ('CIADEMO002', 9007, 7, 143, 1),
    ('CIADEMO002', 9008, 8, 143, 1),
    ('CIADEMO002', 9009, 6, 143, 1),
    ('CIADEMO002', 9010, 7, 143, 1),
    ('CIADEMO002', 9011, 8, 143, 1),
    ('CIADEMO002', 9012, 6, 143, 1),
    ('CIADEMO002', 9013, 7, 143, 1),
    ('CIADEMO002', 9014, 8, 143, 1),
    ('CIADEMO002', 9015, 6, 143, 1),
    ('CIADEMO002', 9016, 7, 143, 1),
    ('CIADEMO002', 9017, 8, 143, 1),
    ('CIADEMO002', 9018, 6, 143, 1),
    ('CIADEMO002', 9019, 7, 143, 1),
    ('CIADEMO002', 9020, 8, 143, 1),
    ('CIADEMO002', 9021, 6, 143, 1),
    ('CIADEMO002', 9022, 7, 143, 1),
    ('CIADEMO002', 9023, 8, 143, 1),
    ('CIADEMO002', 9024, 6, 143, 1),
    ('CIADEMO002', 9025, 6, 143, 1),
    ('CIADEMO002', 9026, 7, 143, 1),
    ('CIADEMO002', 9027, 8, 143, 1),
    ('CIADEMO002', 9028, 5, 143, 1),
    ('CIADEMO002', 9029, 6, 143, 1),
    ('CIADEMO002', 9030, 7, 143, 1),
    ('CIADEMO003', 9001, 5, 143, 1),
    ('CIADEMO003', 9002, 6, 143, 1),
    ('CIADEMO003', 9003, 5, 143, 1),
    ('CIADEMO003', 9004, 6, 143, 1),
    ('CIADEMO003', 9005, 5, 143, 1),
    ('CIADEMO003', 9006, 6, 143, 1),
    ('CIADEMO003', 9007, 5, 143, 1),
    ('CIADEMO003', 9008, 6, 143, 1),
    ('CIADEMO003', 9009, 5, 143, 1),
    ('CIADEMO003', 9010, 6, 143, 1),
    ('CIADEMO003', 9011, 5, 143, 1),
    ('CIADEMO003', 9012, 6, 143, 1),
    ('CIADEMO003', 9013, 5, 143, 1),
    ('CIADEMO003', 9014, 6, 143, 1),
    ('CIADEMO003', 9015, 5, 143, 1),
    ('CIADEMO003', 9016, 6, 143, 1),
    ('CIADEMO003', 9017, 5, 143, 1),
    ('CIADEMO003', 9018, 6, 143, 1),
    ('CIADEMO003', 9019, 5, 143, 1),
    ('CIADEMO003', 9020, 6, 143, 1),
    ('CIADEMO003', 9021, 5, 143, 1),
    ('CIADEMO003', 9022, 6, 143, 1),
    ('CIADEMO003', 9023, 5, 143, 1),
    ('CIADEMO003', 9024, 6, 143, 1),
    ('CIADEMO003', 9025, 5, 143, 1),
    ('CIADEMO003', 9026, 5, 143, 1),
    ('CIADEMO003', 9027, 6, 143, 1),
    ('CIADEMO003', 9028, 4, 143, 1),
    ('CIADEMO003', 9029, 5, 143, 1),
    ('CIADEMO003', 9030, 5, 143, 1);

INSERT INTO iems_courses (
    crs_id, crs_code, crs_event_type, base_crs_code, see_weightage, cia_weightage,
    academic_year, crs_title, department_id, program_id, academic_batch_id, course_type_id,
    batch_cycle_id, result_year, credit_based, credit_hours, semester, lab_course, crs_type,
    crs_order, no_of_cia, cia_max_marks, cia_min_marks, see_max_marks, see_min_marks,
    total_classes, min_passing_marks, org_id, status, created_by, modified_by, create_date,
    modify_date, crs_type_id, crs_mode, crs_acronym, lect_credits, tutorial_credits,
    practical_credits, self_study_credits, total_credits, cia_flag, mte_flag, tee_flag,
    mte_weightage, clo_bl_flag, crs_attainment_finalize_flag, crs_stud_reg_flag, sec_stud_reg_flag,
    crs_mte_finalize_flag, crs_bl_sugg_flag, indirect_flag, lms_topic_import_type_flag,
    finalize_and_ready_for_ems_flag, crs_assessment_flag, lms_crs_attendance_finalize,
    crs_ovrl_cia_finalise_flag
)
SELECT
    14, 'CSWARN1', 1, 'CSWARN1', 40, 40,
    '2026', 'Warning Flow Course', 93, 4, 4, 1,
    3, CURRENT_DATE, 1, 3, 1, '0', NULL,
    14, 1, 40, 16, 100, 35,
    60, 40, 1, 1, 1, 1, NOW(),
    NOW(), 1, 0, 'WFC', 3, 0,
    0, 0, 3, 1, 1, 1,
    20, 0, 0, 0, 0,
    0, 1, 0, 1,
    0, 0, 0,
    0
FROM dual
WHERE NOT EXISTS (
    SELECT 1
    FROM iems_courses
    WHERE crs_id = 14
);

INSERT INTO cudos_course (
    crs_id, academic_batch_id, semester_id, crs_type_id, crs_mode,
    crs_code, crs_title, crs_acronym, co_crs_owner, crs_domain_id,
    lect_credits, tutorial_credits, practical_credits, self_study_credits, total_credits,
    cia_flag, mte_flag, tee_flag, total_cia_weightage, total_mte_weightage, total_tee_weightage,
    cia_passing_marks, tee_passing_marks, contact_hours, cie_marks, mid_term_marks, see_marks,
    attendance_marks, ss_marks, total_marks, see_duration,
    cognitive_domain_flag, affective_domain_flag, psychomotor_domain_flag,
    created_by, modified_by, create_date, modify_date, state_id, topic_publish_flag, status,
    target_status, target_comment, cia_course_minthreshhold, mte_course_minthreshhold, tee_course_minthreshhold,
    course_studentthreshhold, justify, clo_bl_flag, edu_sys_flag, total_stud_enroll,
    reg_start_date, reg_end_date, crs_attainment_finalize_flag, crs_stud_reg_flag, sec_stud_reg_flag,
    crs_mte_finalize_flag, import_ref_crs_id, elective_crs_flag, co_attainment_observation,
    co_attainment_action_plan, co_attainment_hod_remarks, crs_bl_sugg_flag, cia_course_target,
    mte_course_target, tee_course_target, tutorial, indirect_flag, direct_percentage,
    indirect_percentage, avg_flag, lms_topic_import_type_flag, finalize_and_ready_for_ems_flag,
    batch_cycle_id, crs_order, no_of_cia, cia_max_marks, cia_min_marks, tee_max_marks,
    ttl_passing_marks, total_classes, ems_tee_weightage, ems_cia_weightage, ems_crclm_id,
    ems_semester, ems_crs_id, ems_crs_code, crs_assessment_flag, lms_crs_attendance_finalize,
    crs_ovrl_cia_finalise_flag, ems_crs_pull_status, ems_cia_pull_status, offered_dept_id
)
SELECT
    ic.crs_id, ic.academic_batch_id, 26, COALESCE(ic.crs_type_id, 1), COALESCE(ic.crs_mode, 0),
    ic.crs_code, LEFT(COALESCE(ic.crs_title, ic.crs_code), 100), COALESCE(ic.crs_acronym, ic.crs_code), NULL, ic.crs_domain_id,
    COALESCE(ic.lect_credits, 0), COALESCE(ic.tutorial_credits, 0), COALESCE(ic.practical_credits, 0), COALESCE(ic.self_study_credits, 0), COALESCE(ic.total_credits, 0),
    COALESCE(ic.cia_flag, 0), COALESCE(ic.mte_flag, 0), COALESCE(ic.tee_flag, 0), COALESCE(ic.cia_weightage, 0), COALESCE(ic.mte_weightage, 0), COALESCE(ic.see_weightage, 0),
    COALESCE(ic.cia_min_marks, 0), COALESCE(ic.see_min_marks, 0), ic.contact_hours, ic.cia_max_marks, ic.mid_term_marks, ic.see_max_marks,
    COALESCE(ic.attendance_marks, 0), COALESCE(ic.ss_marks, 0), ic.total_marks, ic.see_duration,
    ic.cognitive_domain_flag, ic.affective_domain_flag, ic.psychomotor_domain_flag,
    COALESCE(ic.created_by, 1), COALESCE(ic.modified_by, 1), NOW(), NOW(), COALESCE(ic.state_id, 1), COALESCE(ic.topic_publish_flag, 0), COALESCE(ic.status, 1),
    COALESCE(ic.target_status, 1), ic.target_comment, ic.cia_course_minthreshhold, ic.mte_course_minthreshhold, ic.tee_course_minthreshhold,
    ic.course_studentthreshhold, ic.justify, COALESCE(ic.clo_bl_flag, 0), COALESCE(ic.edu_sys_flag, 0), ic.total_stud_enroll,
    ic.reg_start_date, ic.reg_end_date, COALESCE(ic.crs_attainment_finalize_flag, 0), COALESCE(ic.crs_stud_reg_flag, 0), COALESCE(ic.sec_stud_reg_flag, 0),
    COALESCE(ic.crs_mte_finalize_flag, 0), ic.import_ref_crs_id, COALESCE(ic.elective_crs_flag, 0), ic.co_attainment_observation,
    ic.co_attainment_action_plan, ic.co_attainment_hod_remarks, COALESCE(ic.crs_bl_sugg_flag, 1), ic.cia_course_target,
    ic.mte_course_target, ic.tee_course_target, COALESCE(ic.tutorial, 0), COALESCE(ic.indirect_flag, 0), ic.direct_percentage,
    ic.indirect_percentage, COALESCE(ic.avg_flag, 0), COALESCE(ic.lms_topic_import_type_flag, 1), COALESCE(ic.finalize_and_ready_for_ems_flag, 0),
    COALESCE(ic.batch_cycle_id, 3), ic.crs_order, ic.no_of_cia, ic.cia_max_marks, ic.cia_min_marks, ic.see_max_marks,
    ic.min_passing_marks, ic.total_classes, COALESCE(ic.see_weightage, 0), COALESCE(ic.cia_weightage, 0), ic.academic_batch_id,
    ic.semester, ic.crs_id, ic.crs_code, COALESCE(ic.crs_assessment_flag, 0), COALESCE(ic.lms_crs_attendance_finalize, 0),
    COALESCE(ic.crs_ovrl_cia_finalise_flag, 0), 0, 0, ic.department_id
FROM iems_courses ic
WHERE ic.crs_id = 14
  AND NOT EXISTS (
      SELECT 1
      FROM cudos_course cc
      WHERE cc.crs_id = ic.crs_id
  );

INSERT IGNORE INTO cudos_qp_definition (
    qpd_id, qpd_type, cia_model_qp, qp_rollout, academic_batch_id,
    semester_id, crs_id, qpd_title, qpd_timing, qpd_gt_marks, qpd_max_marks,
    qpd_num_units, rubrics_flag, ao_method_id, created_by, created_date, modified_by, modified_date
)
VALUES
    (9911, 3, 0, 1, 4, 26, 14, 'Warning Flow CIA', '01:00', 40, 40, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO cudos_map_courseto_course_instructor (
    mcci_id, academic_batch_id, semester_id, crs_id, course_instructor_id,
    section_id, student_finalize_flag, cia_finalise_flag, cia_marks_finalise_flag,
    tee_section_wise_marks_uploaded_flag, created_by, modified_by, created_date, modified_date
)
VALUES
    (9911, 4, 26, 14, NULL, 143, 0, 0, 0, 0, 1, 1, CURRENT_DATE, CURRENT_DATE);

INSERT IGNORE INTO iems_assessment_occasions (
    ao_id, mte_flag, qpd_id, cia_occasion_type_id, ise_mse_type_id, cia_occasion,
    ao_sl_no, ao_name, ao_method_id, ao_type_id, max_marks, min_marks,
    crs_code, weightage, bestof, result_year, org_id, status, created_by, modified_by,
    create_date, modify_date, academic_batch_id, semester_id, crs_id, section_id, direct_method
)
VALUES
    (9911, 0, 9911, NULL, 1, 'Minor_I', '1', 'Minor_I', 3, 1, 40, 0,
     'CSWARN1', '40', 0, CURRENT_DATE, 1, 1, 1, 1, NOW(), NOW(), 4, 26, 14, 143, 1);

INSERT INTO iems_courses (
    crs_id, crs_code, crs_event_type, base_crs_code, see_weightage, cia_weightage,
    academic_year, crs_title, department_id, program_id, academic_batch_id, course_type_id,
    batch_cycle_id, result_year, credit_based, credit_hours, semester, lab_course, crs_type,
    crs_order, no_of_cia, cia_max_marks, cia_min_marks, see_max_marks, see_min_marks,
    total_classes, min_passing_marks, org_id, status, created_by, modified_by, create_date,
    modify_date, crs_type_id, crs_mode, crs_acronym, lect_credits, tutorial_credits,
    practical_credits, self_study_credits, total_credits, cia_flag, mte_flag, tee_flag,
    mte_weightage, clo_bl_flag, crs_attainment_finalize_flag, crs_stud_reg_flag, sec_stud_reg_flag,
    crs_mte_finalize_flag, crs_bl_sugg_flag, indirect_flag, lms_topic_import_type_flag,
    finalize_and_ready_for_ems_flag, crs_assessment_flag, lms_crs_attendance_finalize,
    crs_ovrl_cia_finalise_flag
)
SELECT
    15, 'CSWARN1', 1, 'CSWARN1', 40, 40,
    '2026', 'Warning Flow Course', 93, 4, 5, 1,
    3, CURRENT_DATE, 1, 3, 1, '0', NULL,
    15, 1, 40, 16, 100, 35,
    60, 40, 1, 1, 1, 1, NOW(),
    NOW(), 1, 0, 'WFC', 3, 0,
    0, 0, 3, 1, 1, 1,
    20, 0, 0, 0, 0,
    0, 1, 0, 1,
    0, 0, 0,
    0
FROM dual
WHERE NOT EXISTS (
    SELECT 1
    FROM iems_courses
    WHERE crs_id = 15
);

INSERT INTO cudos_course (
    crs_id, academic_batch_id, semester_id, crs_type_id, crs_mode,
    crs_code, crs_title, crs_acronym, co_crs_owner, crs_domain_id,
    lect_credits, tutorial_credits, practical_credits, self_study_credits, total_credits,
    cia_flag, mte_flag, tee_flag, total_cia_weightage, total_mte_weightage, total_tee_weightage,
    cia_passing_marks, tee_passing_marks, contact_hours, cie_marks, mid_term_marks, see_marks,
    attendance_marks, ss_marks, total_marks, see_duration,
    cognitive_domain_flag, affective_domain_flag, psychomotor_domain_flag,
    created_by, modified_by, create_date, modify_date, state_id, topic_publish_flag, status,
    target_status, target_comment, cia_course_minthreshhold, mte_course_minthreshhold, tee_course_minthreshhold,
    course_studentthreshhold, justify, clo_bl_flag, edu_sys_flag, total_stud_enroll,
    reg_start_date, reg_end_date, crs_attainment_finalize_flag, crs_stud_reg_flag, sec_stud_reg_flag,
    crs_mte_finalize_flag, import_ref_crs_id, elective_crs_flag, co_attainment_observation,
    co_attainment_action_plan, co_attainment_hod_remarks, crs_bl_sugg_flag, cia_course_target,
    mte_course_target, tee_course_target, tutorial, indirect_flag, direct_percentage,
    indirect_percentage, avg_flag, lms_topic_import_type_flag, finalize_and_ready_for_ems_flag,
    batch_cycle_id, crs_order, no_of_cia, cia_max_marks, cia_min_marks, tee_max_marks,
    ttl_passing_marks, total_classes, ems_tee_weightage, ems_cia_weightage, ems_crclm_id,
    ems_semester, ems_crs_id, ems_crs_code, crs_assessment_flag, lms_crs_attendance_finalize,
    crs_ovrl_cia_finalise_flag, ems_crs_pull_status, ems_cia_pull_status, offered_dept_id
)
SELECT
    ic.crs_id, 5, 31, COALESCE(ic.crs_type_id, 1), COALESCE(ic.crs_mode, 0),
    ic.crs_code, LEFT(COALESCE(ic.crs_title, ic.crs_code), 100), COALESCE(ic.crs_acronym, ic.crs_code), NULL, ic.crs_domain_id,
    COALESCE(ic.lect_credits, 0), COALESCE(ic.tutorial_credits, 0), COALESCE(ic.practical_credits, 0), COALESCE(ic.self_study_credits, 0), COALESCE(ic.total_credits, 0),
    COALESCE(ic.cia_flag, 0), COALESCE(ic.mte_flag, 0), COALESCE(ic.tee_flag, 0), COALESCE(ic.cia_weightage, 0), COALESCE(ic.mte_weightage, 0), COALESCE(ic.see_weightage, 0),
    COALESCE(ic.cia_min_marks, 0), COALESCE(ic.see_min_marks, 0), ic.contact_hours, ic.cia_max_marks, ic.mid_term_marks, ic.see_max_marks,
    COALESCE(ic.attendance_marks, 0), COALESCE(ic.ss_marks, 0), ic.total_marks, ic.see_duration,
    ic.cognitive_domain_flag, ic.affective_domain_flag, ic.psychomotor_domain_flag,
    COALESCE(ic.created_by, 1), COALESCE(ic.modified_by, 1), NOW(), NOW(), COALESCE(ic.state_id, 1), COALESCE(ic.topic_publish_flag, 0), COALESCE(ic.status, 1),
    COALESCE(ic.target_status, 1), ic.target_comment, ic.cia_course_minthreshhold, ic.mte_course_minthreshhold, ic.tee_course_minthreshhold,
    ic.course_studentthreshhold, ic.justify, COALESCE(ic.clo_bl_flag, 0), COALESCE(ic.edu_sys_flag, 0), ic.total_stud_enroll,
    ic.reg_start_date, ic.reg_end_date, COALESCE(ic.crs_attainment_finalize_flag, 0), COALESCE(ic.crs_stud_reg_flag, 0), COALESCE(ic.sec_stud_reg_flag, 0),
    COALESCE(ic.crs_mte_finalize_flag, 0), ic.import_ref_crs_id, COALESCE(ic.elective_crs_flag, 0), ic.co_attainment_observation,
    ic.co_attainment_action_plan, ic.co_attainment_hod_remarks, COALESCE(ic.crs_bl_sugg_flag, 1), ic.cia_course_target,
    ic.mte_course_target, ic.tee_course_target, COALESCE(ic.tutorial, 0), COALESCE(ic.indirect_flag, 0), ic.direct_percentage,
    ic.indirect_percentage, COALESCE(ic.avg_flag, 0), COALESCE(ic.lms_topic_import_type_flag, 1), COALESCE(ic.finalize_and_ready_for_ems_flag, 0),
    COALESCE(ic.batch_cycle_id, 3), ic.crs_order, ic.no_of_cia, ic.cia_max_marks, ic.cia_min_marks, ic.see_max_marks,
    ic.min_passing_marks, ic.total_classes, COALESCE(ic.see_weightage, 0), COALESCE(ic.cia_weightage, 0), 5,
    31, 15, ic.crs_code, COALESCE(ic.crs_assessment_flag, 0), COALESCE(ic.lms_crs_attendance_finalize, 0),
    COALESCE(ic.crs_ovrl_cia_finalise_flag, 0), 0, 0, ic.department_id
FROM iems_courses ic
WHERE ic.crs_id = 15
  AND NOT EXISTS (
      SELECT 1
      FROM cudos_course cc
      WHERE cc.crs_id = 15
  );

INSERT IGNORE INTO cudos_qp_definition (
    qpd_id, qpd_type, cia_model_qp, qp_rollout, academic_batch_id,
    semester_id, crs_id, qpd_title, qpd_timing, qpd_gt_marks, qpd_max_marks,
    qpd_num_units, rubrics_flag, ao_method_id, created_by, created_date, modified_by, modified_date
)
VALUES
    (9915, 3, 0, 1, 5, 31, 15, 'Warning Flow CIA', '01:00', 40, 40, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT IGNORE INTO cudos_map_courseto_course_instructor (
    mcci_id, academic_batch_id, semester_id, crs_id, course_instructor_id,
    section_id, student_finalize_flag, cia_finalise_flag, cia_marks_finalise_flag,
    tee_section_wise_marks_uploaded_flag, created_by, modified_by, created_date, modified_date
)
VALUES
    (9915, 5, 31, 15, NULL, 143, 0, 0, 0, 0, 1, 1, CURRENT_DATE, CURRENT_DATE);

INSERT IGNORE INTO iems_assessment_occasions (
    ao_id, mte_flag, qpd_id, cia_occasion_type_id, ise_mse_type_id, cia_occasion,
    ao_sl_no, ao_name, ao_method_id, ao_type_id, max_marks, min_marks,
    crs_code, weightage, bestof, result_year, org_id, status, created_by, modified_by,
    create_date, modify_date, academic_batch_id, semester_id, crs_id, section_id, direct_method
)
VALUES
    (9915, 0, 9915, NULL, 1, 'Minor_I', '1', 'Minor_I', 3, 1, 40, 0,
     'CSWARN1', '40', 0, CURRENT_DATE, 1, 1, 1, 1, NOW(), NOW(), 5, 31, 15, 143, 1);

INSERT IGNORE INTO cudos_department (
    dept_id, dept_name, dept_establishment_date, dept_description, dept_acronym,
    professional_bodies, no_of_journals, no_of_magazines, first_year_flag,
    pgm_exist_flag, po_peo_flag, created_by, modified_by, create_date, modify_date,
    dept_hod_id, status, ems_dept_id
)
VALUES
    (
        71, 'Artificial Intelligence and Machine Learning', NULL,
        'Local demo department for Course CO direct and indirect attainment seed.',
        'AIML', '', 0, 0, 0, 1, 1, NULL, NULL, CURRENT_DATE, CURRENT_DATE, NULL, 1, 71
    );

INSERT IGNORE INTO cudos_program (
    pgm_id, pgm_specialization, pgm_title, pgm_spec_acronym, pgm_acronym,
    pgm_min_duration, pgm_max_duration, total_terms, total_topic_units, total_credits,
    term_min_credits, term_max_credits, term_min_duration, term_max_duration,
    created_by, modified_by, create_date, modify_date, dept_id, pgmtype_id,
    mode_id, max_unit_id, min_unit_id, term_min_unit_id, term_max_unit_id,
    first_year_flag, status, nba_sar_type_id, ems_dept_id, ems_pgm_id
)
VALUES
    (
        2, 'Artificial Intelligence and Machine Learning', 'B.Tech Artificial Intelligence and Machine Learning',
        'AIML', 'BTECH-AIML', 4, 4, 8, 1, 160, 16, 24, 1, 1,
        NULL, NULL, CURRENT_DATE, CURRENT_DATE, 71, 1, NULL, NULL, NULL, NULL, NULL,
        0, 1, NULL, 71, 2
    );

INSERT IGNORE INTO cudos_su_survey (
    survey_id, name, sub_title, template_id, dept_id, pgm_id, semester_id, crs_id,
    section_id, su_type_id, su_for, bulk_name, intro_text, end_text, start_date, end_date,
    status, threshold_value, su_ans_tmplts, su_stakeholder_group, created_on, created_by,
    modified_on, modified_by, academic_batch_id, host_option
)
VALUES
    (
        99601, 'CS101 Course Exit Survey', 'Closed survey for Course CO direct and indirect attainment local demo',
        8, 71, 2, 21, 6, '143', 582, 8, 'CS101 Course Exit Survey',
        'Local demo survey for direct and indirect attainment preview.',
        'Thank you for sharing your course attainment feedback.',
        CURRENT_DATE, CURRENT_DATE, 2, 50, 8, 14, NOW(), 1, NOW(), 1, 1, 0
    );

INSERT IGNORE INTO cudos_su_survey_questions (
    survey_question_id, survey_id, question_type_id, question, is_multiple_choice,
    is_option_type, peo, cudos_po, co, total_count, attainment
)
VALUES
    (99611, 99601, 6, 'CO1: Rate your confidence in explaining fundamental programming concepts and problem-solving techniques.', 0, 1, NULL, NULL, 'CO1', 10, 84.00),
    (99612, 99601, 6, 'CO2: Rate your confidence in applying control structures and modular programming techniques.', 0, 1, NULL, NULL, 'CO2', 10, 76.00),
    (99613, 99601, 6, 'CO3: Rate your confidence in using arrays, strings, and functions to solve programming problems.', 0, 1, NULL, NULL, 'CO3', 10, 88.00),
    (99614, 99601, 6, 'CO4: Rate your confidence in analyzing programs using structured data and algorithmic reasoning.', 0, 1, NULL, NULL, 'CO4', 10, 68.00);

INSERT IGNORE INTO cudos_su_survey_qstn_options (
    survey_qstn_option_id, survey_question_id, survey_id, `option`, option_val, response_count
)
VALUES
    (996111, 99611, 99601, 'Poor', 1, 0),
    (996112, 99611, 99601, 'Fair', 2, 0),
    (996113, 99611, 99601, 'Good', 3, 2),
    (996114, 99611, 99601, 'Very Good', 4, 4),
    (996115, 99611, 99601, 'Excellent', 5, 4),
    (996121, 99612, 99601, 'Poor', 1, 0),
    (996122, 99612, 99601, 'Fair', 2, 1),
    (996123, 99612, 99601, 'Good', 3, 3),
    (996124, 99612, 99601, 'Very Good', 4, 3),
    (996125, 99612, 99601, 'Excellent', 5, 3),
    (996131, 99613, 99601, 'Poor', 1, 0),
    (996132, 99613, 99601, 'Fair', 2, 0),
    (996133, 99613, 99601, 'Good', 3, 1),
    (996134, 99613, 99601, 'Very Good', 4, 4),
    (996135, 99613, 99601, 'Excellent', 5, 5),
    (996141, 99614, 99601, 'Poor', 1, 0),
    (996142, 99614, 99601, 'Fair', 2, 3),
    (996143, 99614, 99601, 'Good', 3, 2),
    (996144, 99614, 99601, 'Very Good', 4, 3),
    (996145, 99614, 99601, 'Excellent', 5, 2);

COMMIT;

SELECT 'course_co_attainment_local_dev_seed complete' AS result;
