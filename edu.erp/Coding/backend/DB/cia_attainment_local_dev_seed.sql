-- LOCAL DEV ONLY: CO Attainment (CIA) seed for ionerp_demo_02_06_2026.
-- Test combination: curriculum 1, term 21, course 6, section 143.

USE ionerp_demo_02_06_2026;

START TRANSACTION;

INSERT INTO cudos_entity (
    entity_id, entity_name, alias_entity_name, order_by, display,
    help_display, history_display, import_display, import_dipendency,
    qpf_config, qpf_config_orderby, skip_approval, skip_review,
    created_by, modified_by, created_date, modified_date,
    synch_entity, synch_entity_order
)
VALUES (
    11, 'Course Outcomes CIA', 'CO', 11, 1,
    1, 1, 0, 0,
    1, 11, 0, 0,
    1, 1, CURRENT_DATE, CURRENT_DATE,
    0, 11
)
ON DUPLICATE KEY UPDATE entity_name = VALUES(entity_name);

INSERT INTO cudos_map_courseto_course_instructor (
    mcci_id, academic_batch_id, semester_id, crs_id,
    course_instructor_id, section_id, student_finalize_flag,
    cia_finalise_flag, cia_marks_finalise_flag,
    tee_section_wise_marks_uploaded_flag, created_date, modified_date
)
VALUES (
    9001, 1, 21, 6,
    NULL, 143, 0,
    0, 0,
    0, CURRENT_DATE, CURRENT_DATE
)
ON DUPLICATE KEY UPDATE
    academic_batch_id = VALUES(academic_batch_id),
    semester_id = VALUES(semester_id),
    crs_id = VALUES(crs_id),
    section_id = VALUES(section_id);

UPDATE iems_courses
SET cia_weightage = 50,
    cia_course_minthreshhold = 50
WHERE crs_id = 6;

INSERT INTO cudos_clo (
    clo_id, clo_statement, clo_code, academic_batch_id,
    semester_id, crs_id, created_by, modified_by,
    create_date, modify_date, cia_clo_minthreshhold,
    clo_studentthreshhold, status
)
VALUES
    (9001, 'Explain fundamental programming concepts and problem-solving techniques.', 'CO1', 1, 21, 6, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9002, 'Apply control structures and modular programming techniques.', 'CO2', 1, 21, 6, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9003, 'Use arrays, strings, and functions to solve programming problems.', 'CO3', 1, 21, 6, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9004, 'Analyze programs using structured data and algorithmic reasoning.', 'CO4', 1, 21, 6, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9005, 'Develop and test programs using pointers and file operations.', 'CO5', 1, 21, 6, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1),
    (9006, 'Construct complete programs following good coding practices.', 'CO6', 1, 21, 6, 1, 1, CURRENT_DATE, CURRENT_DATE, 50, 50, 1)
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
    (9001, 3, 0, 1, 1, 21, 6, 'CIA Minor I', '01:00', 60, 60, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9002, 3, 0, 1, 1, 21, 6, 'CIA Minor II', '01:00', 60, 60, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9003, 3, 0, 1, 1, 21, 6, 'CIA Assignment', '01:00', 60, 60, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9004, 3, 0, 1, 1, 21, 6, 'CIA Seminar', '01:00', 60, 60, 1, 0, 3, 1, CURRENT_DATE, 1, CURRENT_DATE)
ON DUPLICATE KEY UPDATE
    qpd_type = 3,
    academic_batch_id = 1,
    semester_id = 21,
    crs_id = 6,
    qp_rollout = 1;

INSERT INTO cudos_qp_unit_definition (
    qpd_unitd_id, qpd_id, qp_unit_code,
    qp_total_unitquestion, qp_attempt_unitquestion,
    qp_utotal_marks, created_by, created_date,
    modified_by, modified_date, FM
)
VALUES
    (9001, 9001, 'CIA-M1', 6, 6, 60, 1, CURRENT_DATE, 1, CURRENT_DATE, 60),
    (9002, 9002, 'CIA-M2', 6, 6, 60, 1, CURRENT_DATE, 1, CURRENT_DATE, 60),
    (9003, 9003, 'CIA-ASG', 6, 6, 60, 1, CURRENT_DATE, 1, CURRENT_DATE, 60),
    (9004, 9004, 'CIA-SEM', 6, 6, 60, 1, CURRENT_DATE, 1, CURRENT_DATE, 60)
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
    9000 + sequence_number,
    9001 + FLOOR((sequence_number - 1) / 6),
    1,
    CONCAT('Q', MOD(sequence_number - 1, 6) + 1),
    '',
    CONCAT(
        'CIA test question for ',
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
    9000 + sequence_number,
    9000 + sequence_number,
    11,
    9001 + MOD(sequence_number - 1, 6),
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
    (9001, 0, 9001, NULL, 1, 'Minor_I', '1', 'Minor_I', 3, 1, 60, 0, 'CS101', '25', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 1, 21, 6, 143, 1),
    (9002, 0, 9002, NULL, 1, 'Minor_II', '2', 'Minor_II', 3, 1, 60, 0, 'CS101', '25', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 1, 21, 6, 143, 1),
    (9003, 0, 9003, NULL, 1, 'Assignment', '3', 'Assignment', 3, 1, 60, 0, 'CS101', '25', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 1, 21, 6, 143, 1),
    (9004, 0, 9004, NULL, 1, 'seminar', '4', 'seminar', 3, 1, 60, 0, 'CS101', '25', 0, '2026-06-15', 1, 1, 1, 1, NOW(), NOW(), 1, 21, 6, 143, 1)
ON DUPLICATE KEY UPDATE
    qpd_id = VALUES(qpd_id),
    ao_name = VALUES(ao_name),
    status = 1,
    academic_batch_id = 1,
    semester_id = 21,
    crs_id = 6,
    section_id = 143;

-- Exclude the stale course-6 MTE row from the backend's course-wide CIA "select all" check.
UPDATE iems_assessment_occasions
SET status = 0
WHERE ao_id = 4
  AND crs_id = 6
  AND cia_occasion = 'MTE';

CREATE TABLE IF NOT EXISTS cudos_student_assessment (
    sa_id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_usn VARCHAR(50) NOT NULL,
    qp_mq_id MEDIUMINT UNSIGNED NOT NULL,
    secured_marks DECIMAL(10,2) DEFAULT NULL,
    section_id MEDIUMINT UNSIGNED DEFAULT NULL,
    status_flag TINYINT UNSIGNED NOT NULL DEFAULT 1,
    created_by INT UNSIGNED DEFAULT NULL,
    created_date DATE DEFAULT NULL,
    modified_by INT UNSIGNED DEFAULT NULL,
    modified_date DATE DEFAULT NULL,
    PRIMARY KEY (sa_id),
    UNIQUE KEY uq_cia_seed_student_question (student_usn, qp_mq_id),
    KEY idx_cia_seed_question (qp_mq_id),
    KEY idx_cia_seed_section (section_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3;

INSERT INTO cudos_student_assessment (
    student_usn, qp_mq_id, secured_marks,
    section_id, status_flag, created_by,
    created_date, modified_by, modified_date
)
SELECT
    CONCAT('CIADEV', LPAD(student_number, 3, '0')),
    9000 + question_number,
    CASE
        WHEN student_number <= ELT(
            MOD(question_number - 1, 6) + 1,
            72, 74, 74, 77, 76, 76
        ) THEN 10
        ELSE 0
    END,
    143, 1, 1, CURRENT_DATE, 1, CURRENT_DATE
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
    secured_marks = VALUES(secured_marks),
    section_id = 143,
    status_flag = 1;

UPDATE cudos_attainment_level_course
SET academic_batch_id = 1,
    semester_id = 21,
    crs_id = 6,
    attainment_level_name = 'Low',
    attainment_level_name_alias = 'Low',
    attainment_level_value = 1,
    cia_direct_percentage = 40,
    cia_target_percentage = 50,
    mte_direct_percentage = 40,
    mte_target_percentage = 50,
    conditional_opr = '>='
WHERE alp_id = 1;

INSERT INTO cudos_attainment_level_course (
    alp_id, academic_batch_id, semester_id, crs_id,
    attainment_level_name, attainment_level_name_alias,
    attainment_level_value, cia_direct_percentage,
    mte_direct_percentage, conditional_opr,
    cia_target_percentage, mte_target_percentage,
    created_by, created_date, modified_by, modified_date
)
VALUES
    (9002, 1, 21, 6, 'Medium', 'Medium', 2, 50, 50, '>=', 60, 60, 1, CURRENT_DATE, 1, CURRENT_DATE),
    (9003, 1, 21, 6, 'High', 'High', 3, 60, 60, '>=', 70, 70, 1, CURRENT_DATE, 1, CURRENT_DATE)
ON DUPLICATE KEY UPDATE
    attainment_level_name = VALUES(attainment_level_name),
    attainment_level_value = VALUES(attainment_level_value),
    cia_target_percentage = VALUES(cia_target_percentage);

COMMIT;

SELECT 'CIA local seed complete' AS result;
SELECT ao_id, ao_name, qpd_id
FROM iems_assessment_occasions
WHERE ao_id BETWEEN 9001 AND 9004
ORDER BY ao_id;
SELECT c.clo_code, COUNT(DISTINCT m.qp_mq_id) AS mapped_questions
FROM cudos_clo c
JOIN cudos_qp_mapping_definition m ON m.actual_mapped_id = c.clo_id
WHERE c.clo_id BETWEEN 9001 AND 9006
  AND m.entity_id = 11
GROUP BY c.clo_id, c.clo_code
ORDER BY c.clo_code;
SELECT COUNT(*) AS student_question_rows
FROM cudos_student_assessment
WHERE student_usn LIKE 'CIADEV%'
  AND qp_mq_id BETWEEN 9001 AND 9024;
