-- LOCAL DEV ONLY: CIA_LOCAL_ME_TEST seed for ionerp_demo_02_06_2026
-- Test combination:
--   Curriculum: B. E in ME 2020-2024 (academic_batch_id = 12)
--   Term: 1 - Semester (semester_id = 43)
--   Course: Course101 (crs_id = 8)
--   Section: A (section_id = 143)

USE ionerp_demo_02_06_2026;

START TRANSACTION;

-- Re-runnable cleanup for LOCAL DEV ONLY CIA validation combos.
DELETE FROM cudos_student_assessment
WHERE student_usn LIKE 'CIA_VALID_QP_MISSING%'
   OR student_usn LIKE 'CIA_VALID_MARKS_MISSING%'
   OR student_usn LIKE 'CIA_VALID_MAPPING_MISSING%';

DELETE FROM iems_assessment_occasions
WHERE ao_id IN (98111, 98121, 98131);

DELETE FROM cudos_qp_mapping_definition
WHERE qp_map_id IN (9812101, 9812102);

DELETE FROM cudos_qp_mainquestion_definition
WHERE qp_mq_id IN (9812101, 9812102, 9813101, 9813102);

DELETE FROM cudos_qp_unit_definition
WHERE qpd_unitd_id IN (98121, 98131);

DELETE FROM cudos_qp_definition
WHERE qpd_id IN (98121, 98131);

DELETE FROM cudos_attainment_level_course
WHERE alp_id IN (98111, 98112, 98113, 98121, 98122, 98123, 98131, 98132, 98133);

DELETE FROM cudos_clo
WHERE clo_id IN (9811101, 9811102, 9812101, 9812102, 9813101, 9813102);

DELETE FROM cudos_map_courseto_course_instructor
WHERE mcci_id IN (9811, 9812, 9813);

DELETE FROM iems_courses
WHERE crs_id IN (9811, 9812, 9813);

INSERT INTO cudos_map_courseto_course_instructor (
    mcci_id, academic_batch_id, semester_id, crs_id,
    course_instructor_id, section_id, student_finalize_flag,
    cia_finalise_flag, cia_marks_finalise_flag,
    tee_section_wise_marks_uploaded_flag, created_by, modified_by,
    created_date, modified_date
)
VALUES (
    9801, 12, 43, 8,
    NULL, 143, 0,
    1, 0,
    0, 1, 1, CURRENT_DATE, CURRENT_DATE
)
ON DUPLICATE KEY UPDATE
    academic_batch_id = VALUES(academic_batch_id),
    semester_id = VALUES(semester_id),
    crs_id = VALUES(crs_id),
    section_id = VALUES(section_id),
    cia_finalise_flag = VALUES(cia_finalise_flag),
    cia_marks_finalise_flag = VALUES(cia_marks_finalise_flag),
    created_by = VALUES(created_by),
    modified_by = VALUES(modified_by);

INSERT INTO iems_courses (
    crs_id, crs_code, crs_event_type, base_crs_code, see_weightage, cia_weightage,
    academic_year, crs_title, department_id, program_id, academic_batch_id, course_type_id,
    batch_cycle_id, result_year, credit_based, credit_hours, semester, lab_course, crs_type,
    crs_order, no_of_cia, cia_max_marks, cia_min_marks, see_max_marks, see_min_marks,
    total_classes, min_passing_marks, org_id, status, created_by, modified_by, create_date,
    modify_date, crs_mode, crs_acronym, lect_credits, tutorial_credits,
    practical_credits, self_study_credits, total_credits, cia_flag, mte_flag, tee_flag,
    mte_weightage, cia_course_minthreshhold, mte_course_minthreshhold, tee_course_minthreshhold,
    course_studentthreshhold, state_id, topic_publish_flag, target_status
)
SELECT
    9811, 'CIAVQPMISS', src.crs_event_type, 'CIAVQPMISS', src.see_weightage, src.cia_weightage,
    src.academic_year, 'CIA_VALID_QP_MISSING', src.department_id, src.program_id, 12, src.course_type_id,
    src.batch_cycle_id, src.result_year, src.credit_based, src.credit_hours, 1, src.lab_course, src.crs_type,
    9811, 1, src.cia_max_marks, src.cia_min_marks, src.see_max_marks, src.see_min_marks,
    src.total_classes, src.min_passing_marks, src.org_id, 1, 1, 1, NOW(),
    NOW(), COALESCE(src.crs_mode, 0), 'CQPM', COALESCE(src.lect_credits, 0), COALESCE(src.tutorial_credits, 0),
    COALESCE(src.practical_credits, 0), COALESCE(src.self_study_credits, 0), COALESCE(src.total_credits, 0), 1, 0, 0,
    0, 50, 50, 50, 50, COALESCE(src.state_id, 1), COALESCE(src.topic_publish_flag, 0), COALESCE(src.target_status, 1)
FROM iems_courses src
WHERE src.crs_id = 8;

INSERT INTO iems_courses (
    crs_id, crs_code, crs_event_type, base_crs_code, see_weightage, cia_weightage,
    academic_year, crs_title, department_id, program_id, academic_batch_id, course_type_id,
    batch_cycle_id, result_year, credit_based, credit_hours, semester, lab_course, crs_type,
    crs_order, no_of_cia, cia_max_marks, cia_min_marks, see_max_marks, see_min_marks,
    total_classes, min_passing_marks, org_id, status, created_by, modified_by, create_date,
    modify_date, crs_mode, crs_acronym, lect_credits, tutorial_credits,
    practical_credits, self_study_credits, total_credits, cia_flag, mte_flag, tee_flag,
    mte_weightage, cia_course_minthreshhold, mte_course_minthreshhold, tee_course_minthreshhold,
    course_studentthreshhold, state_id, topic_publish_flag, target_status
)
SELECT
    9812, 'CIAVMARKMIS', src.crs_event_type, 'CIAVMARKMIS', src.see_weightage, src.cia_weightage,
    src.academic_year, 'CIA_VALID_MARKS_MISSING', src.department_id, src.program_id, 12, src.course_type_id,
    src.batch_cycle_id, src.result_year, src.credit_based, src.credit_hours, 1, src.lab_course, src.crs_type,
    9812, 1, src.cia_max_marks, src.cia_min_marks, src.see_max_marks, src.see_min_marks,
    src.total_classes, src.min_passing_marks, src.org_id, 1, 1, 1, NOW(),
    NOW(), COALESCE(src.crs_mode, 0), 'CMKM', COALESCE(src.lect_credits, 0), COALESCE(src.tutorial_credits, 0),
    COALESCE(src.practical_credits, 0), COALESCE(src.self_study_credits, 0), COALESCE(src.total_credits, 0), 1, 0, 0,
    0, 50, 50, 50, 50, COALESCE(src.state_id, 1), COALESCE(src.topic_publish_flag, 0), COALESCE(src.target_status, 1)
FROM iems_courses src
WHERE src.crs_id = 8;

INSERT INTO iems_courses (
    crs_id, crs_code, crs_event_type, base_crs_code, see_weightage, cia_weightage,
    academic_year, crs_title, department_id, program_id, academic_batch_id, course_type_id,
    batch_cycle_id, result_year, credit_based, credit_hours, semester, lab_course, crs_type,
    crs_order, no_of_cia, cia_max_marks, cia_min_marks, see_max_marks, see_min_marks,
    total_classes, min_passing_marks, org_id, status, created_by, modified_by, create_date,
    modify_date, crs_mode, crs_acronym, lect_credits, tutorial_credits,
    practical_credits, self_study_credits, total_credits, cia_flag, mte_flag, tee_flag,
    mte_weightage, cia_course_minthreshhold, mte_course_minthreshhold, tee_course_minthreshhold,
    course_studentthreshhold, state_id, topic_publish_flag, target_status
)
SELECT
    9813, 'CIAVMAPMIS', src.crs_event_type, 'CIAVMAPMIS', src.see_weightage, src.cia_weightage,
    src.academic_year, 'CIA_VALID_MAPPING_MISSING', src.department_id, src.program_id, 12, src.course_type_id,
    src.batch_cycle_id, src.result_year, src.credit_based, src.credit_hours, 1, src.lab_course, src.crs_type,
    9813, 1, src.cia_max_marks, src.cia_min_marks, src.see_max_marks, src.see_min_marks,
    src.total_classes, src.min_passing_marks, src.org_id, 1, 1, 1, NOW(),
    NOW(), COALESCE(src.crs_mode, 0), 'CMPM', COALESCE(src.lect_credits, 0), COALESCE(src.tutorial_credits, 0),
    COALESCE(src.practical_credits, 0), COALESCE(src.self_study_credits, 0), COALESCE(src.total_credits, 0), 1, 0, 0,
    0, 50, 50, 50, 50, COALESCE(src.state_id, 1), COALESCE(src.topic_publish_flag, 0), COALESCE(src.target_status, 1)
FROM iems_courses src
WHERE src.crs_id = 8;

INSERT INTO cudos_map_courseto_course_instructor (
    mcci_id, academic_batch_id, semester_id, crs_id,
    course_instructor_id, section_id, student_finalize_flag,
    cia_finalise_flag, cia_marks_finalise_flag,
    tee_section_wise_marks_uploaded_flag, created_by, modified_by,
    created_date, modified_date
)
VALUES
    (9811, 12, 43, 9811, NULL, 143, 0, 0, 0, 0, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9812, 12, 43, 9812, NULL, 143, 0, 0, 0, 0, 1, 1, CURRENT_DATE, CURRENT_DATE),
    (9813, 12, 43, 9813, NULL, 143, 0, 0, 0, 0, 1, 1, CURRENT_DATE, CURRENT_DATE);

UPDATE iems_courses
SET cia_weightage = 50,
    cia_course_minthreshhold = 50
WHERE crs_id = 8;

INSERT INTO cudos_clo (
    clo_id, clo_statement, clo_code, academic_batch_id,
    semester_id, crs_id, created_by, modified_by,
    create_date, modify_date, cia_clo_minthreshhold,
    clo_studentthreshhold, status
)
VALUES
    (9801, 'CIA_LOCAL_ME_TEST CO1 statement for Course101.', 'CO1', 12, 43, 8, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9802, 'CIA_LOCAL_ME_TEST CO2 statement for Course101.', 'CO2', 12, 43, 8, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9803, 'CIA_LOCAL_ME_TEST CO3 statement for Course101.', 'CO3', 12, 43, 8, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9804, 'CIA_LOCAL_ME_TEST CO4 statement for Course101.', 'CO4', 12, 43, 8, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9805, 'CIA_LOCAL_ME_TEST CO5 statement for Course101.', 'CO5', 12, 43, 8, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9806, 'CIA_LOCAL_ME_TEST CO6 statement for Course101.', 'CO6', 12, 43, 8, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1)
ON DUPLICATE KEY UPDATE
    clo_statement = VALUES(clo_statement),
    clo_code = VALUES(clo_code),
    academic_batch_id = VALUES(academic_batch_id),
    semester_id = VALUES(semester_id),
    crs_id = VALUES(crs_id),
    status = 1;

INSERT INTO cudos_qp_definition (
    qpd_id, qpd_type, cia_model_qp, qp_rollout,
    academic_batch_id, semester_id, crs_id, qpd_title,
    qpd_timing, qpd_gt_marks, qpd_max_marks, qpd_num_units,
    rubrics_flag, ao_method_id, created_by, created_date,
    modified_by, modified_date
)
VALUES
    (9801, 3, 0, 1, 12, 43, 8, 'CIA_LOCAL_ME_TEST Minor I', '01:00', 60, 60, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9802, 3, 0, 1, 12, 43, 8, 'CIA_LOCAL_ME_TEST Minor II', '01:00', 60, 60, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9803, 3, 0, 1, 12, 43, 8, 'CIA_LOCAL_ME_TEST Assignment', '01:00', 60, 60, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9804, 3, 0, 1, 12, 43, 8, 'CIA_LOCAL_ME_TEST Seminar', '01:00', 60, 60, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE)
ON DUPLICATE KEY UPDATE
    qpd_type = 3,
    academic_batch_id = 12,
    semester_id = 43,
    crs_id = 8,
    qp_rollout = 1;

INSERT INTO cudos_qp_unit_definition (
    qpd_unitd_id, qpd_id, qp_unit_code,
    qp_total_unitquestion, qp_attempt_unitquestion,
    qp_utotal_marks, created_by, created_date,
    modified_by, modified_date, FM
)
VALUES
    (9801, 9801, 'CIA_LOCAL_ME_TEST_M1', 6, 6, 60, 1, CURRENT_DATE, 1, CURRENT_DATE, 60),
    (9802, 9802, 'CIA_LOCAL_ME_TEST_M2', 6, 6, 60, 1, CURRENT_DATE, 1, CURRENT_DATE, 60),
    (9803, 9803, 'CIA_LOCAL_ME_TEST_ASG', 6, 6, 60, 1, CURRENT_DATE, 1, CURRENT_DATE, 60),
    (9804, 9804, 'CIA_LOCAL_ME_TEST_SEM', 6, 6, 60, 1, CURRENT_DATE, 1, CURRENT_DATE, 60)
ON DUPLICATE KEY UPDATE
    qpd_id = VALUES(qpd_id),
    qp_total_unitquestion = 6,
    qp_attempt_unitquestion = 6,
    qp_utotal_marks = 60,
    FM = 60;

INSERT INTO cudos_qp_mainquestion_definition (
    qp_mq_id, qp_unitd_id, qp_mq_flag, qp_mq_code,
    qp_subq_code, qp_content, qp_subq_marks,
    created_by, created_date, modified_by, modified_date
)
SELECT
    9800 + sequence_number,
    9801 + FLOOR((sequence_number - 1) / 6),
    1,
    CONCAT('Q', MOD(sequence_number - 1, 6) + 1),
    '',
    CONCAT(
        'CIA_LOCAL_ME_TEST question for ',
        ELT(FLOOR((sequence_number - 1) / 6) + 1, 'Minor_I', 'Minor_II', 'Assignment', 'seminar'),
        ' mapped to CO',
        MOD(sequence_number - 1, 6) + 1
    ),
    10,
    1, CURRENT_DATE, 1, CURRENT_DATE
FROM (
    SELECT ones.n + tens.n * 10 + 1 AS sequence_number
    FROM
        (SELECT 0 n UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4
         UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) ones
    CROSS JOIN
        (SELECT 0 n UNION ALL SELECT 1 UNION ALL SELECT 2) tens
) numbers
WHERE sequence_number BETWEEN 1 AND 24
ON DUPLICATE KEY UPDATE
    qp_unitd_id = VALUES(qp_unitd_id),
    qp_mq_code = VALUES(qp_mq_code),
    qp_content = VALUES(qp_content),
    qp_subq_marks = 10;

INSERT INTO cudos_qp_mapping_definition (
    qp_map_id, qp_mq_id, entity_id, actual_mapped_id,
    created_by, created_date, modified_by, modified_date,
    mapped_marks, mapped_percentage
)
SELECT
    9800 + sequence_number,
    9800 + sequence_number,
    11,
    9801 + MOD(sequence_number - 1, 6),
    1, CURRENT_DATE, 1, CURRENT_DATE,
    10, 100
FROM (
    SELECT ones.n + tens.n * 10 + 1 AS sequence_number
    FROM
        (SELECT 0 n UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4
         UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) ones
    CROSS JOIN
        (SELECT 0 n UNION ALL SELECT 1 UNION ALL SELECT 2) tens
) numbers
WHERE sequence_number BETWEEN 1 AND 24
ON DUPLICATE KEY UPDATE
    qp_mq_id = VALUES(qp_mq_id),
    entity_id = 11,
    actual_mapped_id = VALUES(actual_mapped_id),
    mapped_marks = 10,
    mapped_percentage = 100;

INSERT INTO cudos_clo (
    clo_id, clo_statement, clo_code, academic_batch_id,
    semester_id, crs_id, created_by, modified_by,
    create_date, modify_date, cia_clo_minthreshhold,
    clo_studentthreshhold, status
)
VALUES
    (9811101, 'CIA_VALID_QP_MISSING CO1 statement.', 'CO1', 12, 43, 9811, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9811102, 'CIA_VALID_QP_MISSING CO2 statement.', 'CO2', 12, 43, 9811, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9812101, 'CIA_VALID_MARKS_MISSING CO1 statement.', 'CO1', 12, 43, 9812, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9812102, 'CIA_VALID_MARKS_MISSING CO2 statement.', 'CO2', 12, 43, 9812, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9813101, 'CIA_VALID_MAPPING_MISSING CO1 statement.', 'CO1', 12, 43, 9813, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9813102, 'CIA_VALID_MAPPING_MISSING CO2 statement.', 'CO2', 12, 43, 9813, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1);

INSERT INTO cudos_qp_definition (
    qpd_id, qpd_type, cia_model_qp, qp_rollout,
    academic_batch_id, semester_id, crs_id, qpd_title,
    qpd_timing, qpd_gt_marks, qpd_max_marks, qpd_num_units,
    rubrics_flag, ao_method_id, created_by, created_date,
    modified_by, modified_date
)
VALUES
    (98121, 3, 0, 1, 12, 43, 9812, 'CIA_VALID_MARKS_MISSING Minor I', '01:00', 20, 20, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (98131, 3, 0, 1, 12, 43, 9813, 'CIA_VALID_MAPPING_MISSING Minor I', '01:00', 20, 20, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT INTO cudos_qp_unit_definition (
    qpd_unitd_id, qpd_id, qp_unit_code,
    qp_total_unitquestion, qp_attempt_unitquestion,
    qp_utotal_marks, created_by, created_date,
    modified_by, modified_date, FM
)
VALUES
    (98121, 98121, 'CIA_VALID_MARKS_MISSING_U1', 2, 2, 20, 1, CURRENT_DATE, 1, CURRENT_DATE, 20),
    (98131, 98131, 'CIA_VALID_MAPPING_MISSING_U1', 2, 2, 20, 1, CURRENT_DATE, 1, CURRENT_DATE, 20);

INSERT INTO cudos_qp_mainquestion_definition (
    qp_mq_id, qp_unitd_id, qp_mq_flag, qp_mq_code,
    qp_subq_code, qp_content, qp_subq_marks,
    created_by, created_date, modified_by, modified_date
)
VALUES
    (9812101, 98121, 1, 'Q1', '', 'CIA_VALID_MARKS_MISSING question mapped mostly to CO1.', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9812102, 98121, 1, 'Q2', '', 'CIA_VALID_MARKS_MISSING question mapped partly to CO2.', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9813101, 98131, 1, 'Q1', '', 'CIA_VALID_MAPPING_MISSING question 1 with no CO map.', 10, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9813102, 98131, 1, 'Q2', '', 'CIA_VALID_MAPPING_MISSING question 2 with no CO map.', 10, 1, CURRENT_DATE, 1, CURRENT_DATE);

INSERT INTO cudos_qp_mapping_definition (
    qp_map_id, qp_mq_id, entity_id, actual_mapped_id,
    created_by, created_date, modified_by, modified_date,
    mapped_marks, mapped_percentage
)
VALUES
    (9812101, 9812101, 11, 9812101, 1, CURRENT_DATE, 1, CURRENT_DATE, 12, 60),
    (9812102, 9812102, 11, 9812102, 1, CURRENT_DATE, 1, CURRENT_DATE, 8, 40);

INSERT INTO iems_assessment_occasions (
    ao_id, mte_flag, qpd_id, cia_occasion_type_id,
    ise_mse_type_id, cia_occasion, ao_sl_no, ao_name,
    ao_method_id, ao_type_id, max_marks, min_marks,
    crs_code, weightage, bestof, result_year,
    org_id, status, created_by, modified_by,
    create_date, modify_date, academic_batch_id,
    semester_id, crs_id, section_id, direct_method
)
VALUES
    (9801, 0, 9801, NULL, 1, 'Minor_I', '1', 'Minor_I', 3, 1, 60, 0, 'Course101', '25', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 12, 43, 8, 143, 1),
    (9802, 0, 9802, NULL, 1, 'Minor_II', '2', 'Minor_II', 3, 1, 60, 0, 'Course101', '25', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 12, 43, 8, 143, 1),
    (9803, 0, 9803, NULL, 1, 'Assignment', '3', 'Assignment', 3, 1, 60, 0, 'Course101', '25', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 12, 43, 8, 143, 1),
    (9804, 0, 9804, NULL, 1, 'seminar', '4', 'seminar', 3, 1, 60, 0, 'Course101', '25', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 12, 43, 8, 143, 1)
ON DUPLICATE KEY UPDATE
    qpd_id = VALUES(qpd_id),
    ao_name = VALUES(ao_name),
    status = 1,
    academic_batch_id = 12,
    semester_id = 43,
    crs_id = 8,
    section_id = 143;

INSERT INTO iems_assessment_occasions (
    ao_id, mte_flag, qpd_id, cia_occasion_type_id,
    ise_mse_type_id, cia_occasion, ao_sl_no, ao_name,
    ao_method_id, ao_type_id, max_marks, min_marks,
    crs_code, weightage, bestof, result_year,
    org_id, status, created_by, modified_by,
    create_date, modify_date, academic_batch_id,
    semester_id, crs_id, section_id, direct_method
)
VALUES
    (98111, 0, NULL, NULL, 1, 'Minor_I', '1', 'CIA_VALID_QP_MISSING_MINOR_I', 3, 1, 20, 0, 'CIAVQPMISS', '100', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 12, 43, 9811, 143, 1),
    (98121, 0, 98121, NULL, 1, 'Minor_I', '1', 'CIA_VALID_MARKS_MISSING_MINOR_I', 3, 1, 20, 0, 'CIAVMARKMIS', '100', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 12, 43, 9812, 143, 1),
    (98131, 0, 98131, NULL, 1, 'Minor_I', '1', 'CIA_VALID_MAPPING_MISSING_MINOR_I', 3, 1, 20, 0, 'CIAVMAPMIS', '100', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 12, 43, 9813, 143, 1);

DELETE FROM cudos_student_assessment
WHERE student_usn LIKE 'CIA_LOCAL_ME_TEST%';

INSERT INTO cudos_student_assessment (
    qp_mq_id, roll_number, student_name, student_usn,
    total_marks, qp_mq_code, qp_subq_code, secured_marks,
    section_id, status_flag, academic_batch_name,
    modified_by, modify_date
)
SELECT
    9800 + question_number,
    NULL,
    CONCAT('CIA_LOCAL_ME_TEST Student ', LPAD(student_number, 3, '0')),
    CONCAT('CIA_LOCAL_ME_TEST_', LPAD(student_number, 3, '0')),
    10,
    CONCAT('Q', MOD(question_number - 1, 6) + 1),
    '',
    CASE
        -- Occasion-specific thresholds keep each CIA occasion valid while producing different CO attainment patterns.
        WHEN student_number <= CASE question_number
            WHEN 1 THEN 72   -- Minor_I CO1
            WHEN 2 THEN 68   -- Minor_I CO2
            WHEN 3 THEN 64   -- Minor_I CO3
            WHEN 4 THEN 70   -- Minor_I CO4
            WHEN 5 THEN 66   -- Minor_I CO5
            WHEN 6 THEN 62   -- Minor_I CO6
            WHEN 7 THEN 78   -- Minor_II CO1
            WHEN 8 THEN 74   -- Minor_II CO2
            WHEN 9 THEN 70   -- Minor_II CO3
            WHEN 10 THEN 76  -- Minor_II CO4
            WHEN 11 THEN 72  -- Minor_II CO5
            WHEN 12 THEN 68  -- Minor_II CO6
            WHEN 13 THEN 69  -- Assignment CO1
            WHEN 14 THEN 73  -- Assignment CO2
            WHEN 15 THEN 77  -- Assignment CO3
            WHEN 16 THEN 71  -- Assignment CO4
            WHEN 17 THEN 75  -- Assignment CO5
            WHEN 18 THEN 79  -- Assignment CO6
            WHEN 19 THEN 84  -- seminar CO1
            WHEN 20 THEN 80  -- seminar CO2
            WHEN 21 THEN 76  -- seminar CO3
            WHEN 22 THEN 72  -- seminar CO4
            WHEN 23 THEN 68  -- seminar CO5
            WHEN 24 THEN 64  -- seminar CO6
            ELSE 0
        END THEN 10
        ELSE 0
    END,
    143,
    1,
    'B. E in ME 2020-2024',
    1,
    NOW()
FROM (
    SELECT ones.n + tens.n * 10 + hundreds.n * 100 + 1 AS student_number
    FROM
        (SELECT 0 n UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4
         UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) ones
    CROSS JOIN
        (SELECT 0 n UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4
         UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) tens
    CROSS JOIN
        (SELECT 0 n UNION ALL SELECT 1) hundreds
) students
CROSS JOIN (
    SELECT ones.n + tens.n * 10 + 1 AS question_number
    FROM
        (SELECT 0 n UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4
         UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9) ones
    CROSS JOIN
        (SELECT 0 n UNION ALL SELECT 1 UNION ALL SELECT 2) tens
) questions
WHERE student_number BETWEEN 1 AND 120
  AND question_number BETWEEN 1 AND 24
ON DUPLICATE KEY UPDATE
    roll_number = VALUES(roll_number),
    student_name = VALUES(student_name),
    total_marks = VALUES(total_marks),
    qp_mq_code = VALUES(qp_mq_code),
    qp_subq_code = VALUES(qp_subq_code),
    secured_marks = VALUES(secured_marks),
    section_id = VALUES(section_id),
    academic_batch_name = VALUES(academic_batch_name),
    status_flag = 1,
    modified_by = VALUES(modified_by),
    modify_date = VALUES(modify_date);

INSERT INTO cudos_attainment_level_course (
    alp_id, academic_batch_id, semester_id, crs_id,
    attainment_level_name, attainment_level_name_alias,
    attainment_level_value, cia_direct_percentage,
    mte_direct_percentage, conditional_opr,
    cia_target_percentage, mte_target_percentage,
    created_by, created_date, modified_by, modified_date
)
VALUES
    (9801, 12, 43, 8, 'Low', 'Low', 1, 40, 40, '>=', 50, 50, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9802, 12, 43, 8, 'Medium', 'Medium', 2, 50, 50, '>=', 60, 60, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9803, 12, 43, 8, 'High', 'High', 3, 60, 60, '>=', 70, 70, 1, CURRENT_DATE, 1, CURRENT_DATE)
ON DUPLICATE KEY UPDATE
    academic_batch_id = VALUES(academic_batch_id),
    semester_id = VALUES(semester_id),
    crs_id = VALUES(crs_id),
    attainment_level_name = VALUES(attainment_level_name),
    attainment_level_name_alias = VALUES(attainment_level_name_alias),
    attainment_level_value = VALUES(attainment_level_value),
    cia_direct_percentage = VALUES(cia_direct_percentage),
    mte_direct_percentage = VALUES(mte_direct_percentage),
    conditional_opr = VALUES(conditional_opr),
    cia_target_percentage = VALUES(cia_target_percentage),
    mte_target_percentage = VALUES(mte_target_percentage);

INSERT INTO cudos_attainment_level_course (
    alp_id, academic_batch_id, semester_id, crs_id,
    attainment_level_name, attainment_level_name_alias,
    attainment_level_value, cia_direct_percentage,
    mte_direct_percentage, conditional_opr,
    cia_target_percentage, mte_target_percentage,
    created_by, created_date, modified_by, modified_date
)
VALUES
    (98111, 12, 43, 9811, 'Low', 'Low', 1, 40, 40, '>=', 50, 50, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (98112, 12, 43, 9811, 'Medium', 'Medium', 2, 50, 50, '>=', 60, 60, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (98113, 12, 43, 9811, 'High', 'High', 3, 60, 60, '>=', 70, 70, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (98121, 12, 43, 9812, 'Low', 'Low', 1, 40, 40, '>=', 50, 50, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (98122, 12, 43, 9812, 'Medium', 'Medium', 2, 50, 50, '>=', 60, 60, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (98123, 12, 43, 9812, 'High', 'High', 3, 60, 60, '>=', 70, 70, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (98131, 12, 43, 9813, 'Low', 'Low', 1, 40, 40, '>=', 50, 50, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (98132, 12, 43, 9813, 'Medium', 'Medium', 2, 50, 50, '>=', 60, 60, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (98133, 12, 43, 9813, 'High', 'High', 3, 60, 60, '>=', 70, 70, 1, CURRENT_DATE, 1, CURRENT_DATE);

COMMIT;

SELECT 'CIA_LOCAL_ME_TEST seed complete' AS result;
