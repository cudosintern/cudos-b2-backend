-- LOCAL DEV ONLY: Module 3 PO Attainment review seed
-- Marker: PO_ATTAINMENT_LOCAL_REVIEW_SEED
-- Success curriculum: academic_batch_id = 1, label = 2023AIML - ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING
-- Success term: semester_id = 21
-- Empty/validation curriculum: academic_batch_id = 4, label = B. E in CS 2017-2021 - Easy to understand
-- Empty/validation term: semester_id = 26
--
-- Notes:
-- 1. This seed inserts only review-supporting PO data missing for the success curriculum.
-- 2. This file uses INSERT statements only and does not create, alter, or drop any schema objects.
-- 3. This local database already contains the PO activity tables referenced below.

USE ionerp_demo_02_06_2026;

-- Section 0: Local review-only direct-attainment source rows
-- Local success curriculum currently resolves stable PO demo rows for PO1-PO4.
INSERT INTO cudos_tier_ii_po_direct_attainment (
    po_da_id,
    academic_batch_id,
    semester_id,
    crs_id,
    po_id,
    direct_attainment,
    attainment_level,
    average_po_direct_attainment,
    average_po_attainment_level,
    threshold_po_direct_attainment,
    threshold_po_attainment_level,
    hml_weighted_average_da,
    hml_wtd_avg_attainment_level,
    hml_weighted_multiply_maplevel_da,
    hml_wtd_avg_mul_attainment_level,
    created_by,
    created_date,
    modified_by,
    modified_date
)
SELECT
    seed.po_da_id,
    seed.academic_batch_id,
    seed.semester_id,
    seed.crs_id,
    seed.po_id,
    seed.direct_attainment,
    seed.attainment_level,
    seed.average_po_direct_attainment,
    seed.average_po_attainment_level,
    seed.threshold_po_direct_attainment,
    seed.threshold_po_attainment_level,
    seed.hml_weighted_average_da,
    seed.hml_wtd_avg_attainment_level,
    seed.hml_weighted_multiply_maplevel_da,
    seed.hml_wtd_avg_mul_attainment_level,
    seed.created_by,
    seed.created_date,
    seed.modified_by,
    seed.modified_date
FROM (
    SELECT 1667601 AS po_da_id, 1 AS academic_batch_id, 21 AS semester_id, 6 AS crs_id, 9951 AS po_id, 78.32 AS direct_attainment, 2.67 AS attainment_level, 78.32 AS average_po_direct_attainment, 2.67 AS average_po_attainment_level, 78.32 AS threshold_po_direct_attainment, 2.67 AS threshold_po_attainment_level, 78.32 AS hml_weighted_average_da, 2.67 AS hml_wtd_avg_attainment_level, 78.32 AS hml_weighted_multiply_maplevel_da, 2.67 AS hml_wtd_avg_mul_attainment_level, 1 AS created_by, CURRENT_DATE AS created_date, 1 AS modified_by, CURRENT_DATE AS modified_date
    UNION ALL SELECT 1667602, 1, 21, 6, 9952, 54.99, 2.00, 54.99, 2.00, 54.99, 2.00, 54.99, 2.00, 54.99, 2.00, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667603, 1, 21, 6, 9953, 83.32, 2.94, 83.32, 2.94, 83.32, 2.94, 83.32, 2.94, 83.32, 2.94, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667604, 1, 21, 6, 9954, 82.49, 2.92, 82.49, 2.92, 82.49, 2.92, 82.49, 2.92, 82.49, 2.92, 1, CURRENT_DATE, 1, CURRENT_DATE
) seed
JOIN cudos_po po
    ON po.po_id = seed.po_id
   AND po.academic_batch_id = seed.academic_batch_id
WHERE NOT EXISTS (
    SELECT 1
    FROM cudos_tier_ii_po_direct_attainment existing
    WHERE existing.po_da_id = seed.po_da_id
);

-- Section 1: View Level
-- Insert PO performance levels for the live PO ids already used by direct attainment in batch 1 / term 21.
INSERT INTO cudos_performance_level_po (
    plp_id,
    academic_batch_id,
    po_id,
    performance_level_name,
    performance_level_name_alias,
    performance_level_value,
    description,
    start_range,
    conditional_opr,
    end_range,
    created_by,
    created_date,
    modified_by,
    modified_date
)
SELECT
    seed.plp_id,
    seed.academic_batch_id,
    seed.po_id,
    seed.performance_level_name,
    seed.performance_level_name_alias,
    seed.performance_level_value,
    seed.description,
    seed.start_range,
    seed.conditional_opr,
    seed.end_range,
    seed.created_by,
    seed.created_date,
    seed.modified_by,
    seed.modified_date
FROM (
    SELECT 1667201 AS plp_id, 1 AS academic_batch_id, 9951 AS po_id, 'Below Criterion' AS performance_level_name, 'Below Criterion' AS performance_level_name_alias, 1 AS performance_level_value, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO1 level 1' AS description, 0.00 AS start_range, '<=' AS conditional_opr, 39.99 AS end_range, 1 AS created_by, CURRENT_DATE AS created_date, 1 AS modified_by, CURRENT_DATE AS modified_date
    UNION ALL SELECT 1667202, 1, 9951, 'Progressing', 'Progressing', 2, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO1 level 2', 40.00, '<=', 59.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667203, 1, 9951, 'Meets Criterion', 'Meets Criterion', 3, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO1 level 3', 60.00, '<=', 74.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667204, 1, 9951, 'Exceeds Criterion', 'Exceeds Criterion', 4, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO1 level 4', 75.00, '<=', 100.00, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667205, 1, 9952, 'Below Criterion', 'Below Criterion', 1, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO2 level 1', 0.00, '<=', 39.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667206, 1, 9952, 'Progressing', 'Progressing', 2, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO2 level 2', 40.00, '<=', 59.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667207, 1, 9952, 'Meets Criterion', 'Meets Criterion', 3, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO2 level 3', 60.00, '<=', 74.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667208, 1, 9952, 'Exceeds Criterion', 'Exceeds Criterion', 4, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO2 level 4', 75.00, '<=', 100.00, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667209, 1, 9953, 'Below Criterion', 'Below Criterion', 1, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO3 level 1', 0.00, '<=', 39.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667210, 1, 9953, 'Progressing', 'Progressing', 2, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO3 level 2', 40.00, '<=', 59.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667211, 1, 9953, 'Meets Criterion', 'Meets Criterion', 3, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO3 level 3', 60.00, '<=', 74.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667212, 1, 9953, 'Exceeds Criterion', 'Exceeds Criterion', 4, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO3 level 4', 75.00, '<=', 100.00, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667213, 1, 9954, 'Below Criterion', 'Below Criterion', 1, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO4 level 1', 0.00, '<=', 39.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667214, 1, 9954, 'Progressing', 'Progressing', 2, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO4 level 2', 40.00, '<=', 59.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667215, 1, 9954, 'Meets Criterion', 'Meets Criterion', 3, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO4 level 3', 60.00, '<=', 74.99, 1, CURRENT_DATE, 1, CURRENT_DATE
    UNION ALL SELECT 1667216, 1, 9954, 'Exceeds Criterion', 'Exceeds Criterion', 4, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED PO4 level 4', 75.00, '<=', 100.00, 1, CURRENT_DATE, 1, CURRENT_DATE
) seed
JOIN cudos_po po
    ON po.po_id = seed.po_id
   AND po.academic_batch_id = seed.academic_batch_id
WHERE NOT EXISTS (
    SELECT 1
    FROM cudos_performance_level_po existing
    WHERE existing.plp_id = seed.plp_id
);

-- Section 2: Indirect Attainment
-- Insert one closed PO survey for batch 1 / term 21 using the existing local survey defaults.
INSERT INTO cudos_su_survey (
    survey_id,
    name,
    sub_title,
    template_id,
    dept_id,
    pgm_id,
    semester_id,
    crs_id,
    section_id,
    su_type_id,
    su_for,
    bulk_name,
    intro_text,
    end_text,
    start_date,
    end_date,
    status,
    threshold_value,
    su_ans_tmplts,
    su_stakeholder_group,
    created_on,
    created_by,
    modified_on,
    modified_by,
    academic_batch_id,
    host_option
)
SELECT
    1667001,
    'PO Survey 01',
    'Closed PO survey 01 for local Module 3 PO Attainment review testing',
    8,
    71,
    2,
    21,
    6,
    '143',
    582,
    7,
    'PO Survey 01',
    'Local review-only PO Survey 01',
    'Local review-only PO Survey 01 closed state',
    CURRENT_DATE,
    CURRENT_DATE,
    2,
    50,
    8,
    14,
    NOW(),
    1,
    NOW(),
    1,
    1,
    0
FROM iems_academic_batch batch
WHERE batch.academic_batch_id = 1
  AND NOT EXISTS (
      SELECT 1
      FROM cudos_su_survey existing
      WHERE existing.survey_id = 1667001
  );

INSERT INTO cudos_su_survey (
    survey_id,
    name,
    sub_title,
    template_id,
    dept_id,
    pgm_id,
    semester_id,
    crs_id,
    section_id,
    su_type_id,
    su_for,
    bulk_name,
    intro_text,
    end_text,
    start_date,
    end_date,
    status,
    threshold_value,
    su_ans_tmplts,
    su_stakeholder_group,
    created_on,
    created_by,
    modified_on,
    modified_by,
    academic_batch_id,
    host_option
)
SELECT
    1667002,
    'PO Survey 02',
    'Closed PO survey 02 for local Module 3 PO Attainment review testing',
    8,
    71,
    2,
    21,
    6,
    '143',
    582,
    7,
    'PO Survey 02',
    'Local review-only PO Survey 02',
    'Local review-only PO Survey 02 closed state',
    CURRENT_DATE,
    CURRENT_DATE,
    2,
    50,
    8,
    14,
    NOW(),
    1,
    NOW(),
    1,
    1,
    0
FROM iems_academic_batch batch
WHERE batch.academic_batch_id = 1
  AND NOT EXISTS (
      SELECT 1
      FROM cudos_su_survey existing
      WHERE existing.survey_id = 1667002
  );

-- Insert indirect attainment rows mapped to the same PO ids used by direct attainment for batch 1 / term 21.
INSERT INTO cudos_indirect_attainment (
    ia_id,
    survey_id,
    academic_batch_id,
    crs_id,
    entity_id,
    actual_id,
    ia_percentage,
    attainment_level,
    average_score,
    co_indirect_weightage
)
SELECT
    seed.ia_id,
    seed.survey_id,
    seed.academic_batch_id,
    seed.crs_id,
    seed.entity_id,
    seed.actual_id,
    seed.ia_percentage,
    seed.attainment_level,
    seed.average_score,
    seed.co_indirect_weightage
FROM (
    SELECT 1667101 AS ia_id, 1667001 AS survey_id, 1 AS academic_batch_id, 6 AS crs_id, 2 AS entity_id, 9951 AS actual_id, 88.00 AS ia_percentage, 3.00 AS attainment_level, 4.40 AS average_score, 100 AS co_indirect_weightage
    UNION ALL SELECT 1667102, 1667001, 1, 6, 2, 9952, 75.00, 3.00, 3.75, 100
    UNION ALL SELECT 1667103, 1667001, 1, 6, 2, 9953, 82.00, 3.00, 4.10, 100
    UNION ALL SELECT 1667104, 1667001, 1, 6, 2, 9954, 77.00, 3.00, 3.85, 100
    UNION ALL SELECT 1667106, 1667002, 1, 6, 2, 9951, 90.00, 3.00, 4.50, 100
    UNION ALL SELECT 1667107, 1667002, 1, 6, 2, 9952, 80.00, 3.00, 4.00, 100
    UNION ALL SELECT 1667108, 1667002, 1, 6, 2, 9953, 90.00, 3.00, 4.50, 100
    UNION ALL SELECT 1667109, 1667002, 1, 6, 2, 9954, 90.00, 3.00, 4.50, 100
) seed
JOIN cudos_po po
    ON po.po_id = seed.actual_id
   AND po.academic_batch_id = seed.academic_batch_id
WHERE NOT EXISTS (
    SELECT 1
    FROM cudos_indirect_attainment existing
    WHERE existing.ia_id = seed.ia_id
);

-- Section 3: Extracurricular / Co-curricular Activity
INSERT INTO cudos_po_rubrics_criteria (
    rubrics_criteria_id,
    criteria,
    created_by,
    created_date,
    modified_by,
    modified_date,
    seed_marker
)
SELECT
    1667401,
    'Leadership and teamwork',
    1,
    CURRENT_DATE,
    1,
    CURRENT_DATE,
    'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
WHERE NOT EXISTS (
    SELECT 1
    FROM cudos_po_rubrics_criteria existing
    WHERE existing.rubrics_criteria_id = 1667401
);

INSERT INTO cudos_po_extra_cocurricular_activity (
    po_extca_id,
    activity_name,
    academic_batch_id,
    semester_id,
    created_by,
    created_date,
    modified_by,
    modified_date,
    seed_marker
)
SELECT
    seed.po_extca_id,
    seed.activity_name,
    seed.academic_batch_id,
    seed.semester_id,
    seed.created_by,
    seed.created_date,
    seed.modified_by,
    seed.modified_date,
    seed.seed_marker
FROM (
    SELECT 1667301 AS po_extca_id, 'Activity 1' AS activity_name, 1 AS academic_batch_id, 21 AS semester_id, 1 AS created_by, CURRENT_DATE AS created_date, 1 AS modified_by, CURRENT_DATE AS modified_date, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED' AS seed_marker
    UNION ALL
    SELECT 1667302, 'Activity 2', 1, 21, 1, CURRENT_DATE, 1, CURRENT_DATE, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
) seed
WHERE NOT EXISTS (
    SELECT 1
    FROM cudos_po_extra_cocurricular_activity existing
    WHERE existing.po_extca_id = seed.po_extca_id
);

INSERT INTO cudos_po_rubrics_direct_attainment (
    po_rubrics_da_id,
    po_extca_id,
    rubrics_criteria_id,
    po_id,
    academic_batch_id,
    attainment_percentage,
    attainment_level,
    created_by,
    created_date,
    modified_by,
    modified_date,
    seed_marker
)
SELECT
    seed.po_rubrics_da_id,
    seed.po_extca_id,
    seed.rubrics_criteria_id,
    seed.po_id,
    seed.academic_batch_id,
    seed.attainment_percentage,
    seed.attainment_level,
    seed.created_by,
    seed.created_date,
    seed.modified_by,
    seed.modified_date,
    seed.seed_marker
FROM (
    SELECT 1667501 AS po_rubrics_da_id, 1667301 AS po_extca_id, 1667401 AS rubrics_criteria_id, 9951 AS po_id, 1 AS academic_batch_id, 74.00 AS attainment_percentage, 3.00 AS attainment_level, 1 AS created_by, CURRENT_DATE AS created_date, 1 AS modified_by, CURRENT_DATE AS modified_date, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED' AS seed_marker
    UNION ALL SELECT 1667502, 1667301, 1667401, 9952, 1, 74.00, 3.00, 1, CURRENT_DATE, 1, CURRENT_DATE, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
    UNION ALL SELECT 1667503, 1667301, 1667401, 9953, 1, 74.00, 3.00, 1, CURRENT_DATE, 1, CURRENT_DATE, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
    UNION ALL SELECT 1667504, 1667301, 1667401, 9954, 1, 74.00, 3.00, 1, CURRENT_DATE, 1, CURRENT_DATE, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
    UNION ALL SELECT 1667506, 1667302, 1667401, 9951, 1, 54.00, 2.00, 1, CURRENT_DATE, 1, CURRENT_DATE, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
    UNION ALL SELECT 1667507, 1667302, 1667401, 9952, 1, 54.00, 2.00, 1, CURRENT_DATE, 1, CURRENT_DATE, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
    UNION ALL SELECT 1667508, 1667302, 1667401, 9953, 1, 54.00, 2.00, 1, CURRENT_DATE, 1, CURRENT_DATE, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
    UNION ALL SELECT 1667509, 1667302, 1667401, 9954, 1, 54.00, 2.00, 1, CURRENT_DATE, 1, CURRENT_DATE, 'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
) seed
JOIN cudos_po po
    ON po.po_id = seed.po_id
   AND po.academic_batch_id = seed.academic_batch_id
WHERE NOT EXISTS (
    SELECT 1
    FROM cudos_po_rubrics_direct_attainment existing
    WHERE existing.po_rubrics_da_id = seed.po_rubrics_da_id
);

-- Section 4: Direct and Indirect Attainment
-- The closed PO survey plus indirect attainment rows seeded above are sufficient for:
--   - indirect summary chart/table
--   - direct + indirect combined tab dropdown population
--   - validation checks for missing survey selection, duplicate survey selection, and weightage totals
-- The activity rows above also make the combined tab dropdown useful for activity selection testing.

-- Verification queries
SELECT
    'success_curriculum' AS check_name,
    1 AS academic_batch_id,
    '2023AIML - ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING' AS label,
    21 AS semester_id;

SELECT
    'empty_curriculum' AS check_name,
    4 AS academic_batch_id,
    'B. E in CS 2017-2021 - Easy to understand' AS label,
    26 AS semester_id;

SELECT
    survey_id,
    name,
    su_for,
    status,
    academic_batch_id,
    semester_id
FROM cudos_su_survey
WHERE survey_id = 1667001;

SELECT
    survey_id,
    academic_batch_id,
    COUNT(*) AS indirect_rows
FROM cudos_indirect_attainment
WHERE survey_id = 1667001
GROUP BY survey_id, academic_batch_id;

SELECT
    survey_id,
    academic_batch_id,
    COUNT(*) AS indirect_rows
FROM cudos_indirect_attainment
WHERE survey_id = 1667002
GROUP BY survey_id, academic_batch_id;

SELECT
    academic_batch_id,
    po_id,
    COUNT(*) AS performance_level_rows
FROM cudos_performance_level_po
WHERE plp_id BETWEEN 1667201 AND 1667216
GROUP BY academic_batch_id, po_id
ORDER BY po_id;

SELECT
    po.po_id,
    po.po_reference,
    pda.average_po_direct_attainment,
    pda.average_po_attainment_level,
    ia.ia_percentage,
    ia.attainment_level AS indirect_attainment_level
FROM cudos_tier_ii_po_direct_attainment pda
JOIN cudos_po po
    ON po.po_id = pda.po_id
LEFT JOIN cudos_indirect_attainment ia
    ON ia.actual_id = pda.po_id
   AND ia.survey_id = 1667001
WHERE pda.academic_batch_id = 1
  AND pda.semester_id = 21
ORDER BY po.po_reference, pda.po_da_id;

SELECT
    po_extca_id,
    activity_name,
    academic_batch_id,
    semester_id
FROM cudos_po_extra_cocurricular_activity
WHERE seed_marker = 'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
ORDER BY po_extca_id;

SELECT
    att.po_extca_id,
    act.activity_name,
    crit.criteria,
    po.po_reference,
    att.attainment_percentage,
    att.attainment_level
FROM cudos_po_rubrics_direct_attainment att
JOIN cudos_po_extra_cocurricular_activity act
    ON act.po_extca_id = att.po_extca_id
JOIN cudos_po_rubrics_criteria crit
    ON crit.rubrics_criteria_id = att.rubrics_criteria_id
JOIN cudos_po po
    ON po.po_id = att.po_id
WHERE att.seed_marker = 'PO_ATTAINMENT_LOCAL_REVIEW_SEED'
ORDER BY att.po_extca_id, po.po_reference;
