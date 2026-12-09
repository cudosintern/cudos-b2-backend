-- LOCAL DEV ONLY: Rollback for Module 3 PO Attainment review seed
-- Marker: PO_ATTAINMENT_LOCAL_REVIEW_SEED
-- Deletes only rows inserted by backend/DB/po_attainment_local_dev_seed.sql

USE ionerp_demo_02_06_2026;

DELETE FROM cudos_indirect_attainment
WHERE ia_id IN (1667101, 1667102, 1667103, 1667104, 1667106, 1667107, 1667108, 1667109)
  AND survey_id IN (1667001, 1667002)
  AND academic_batch_id = 1;

DELETE FROM cudos_su_survey
WHERE survey_id IN (1667001, 1667002)
  AND academic_batch_id = 1;

DELETE FROM cudos_tier_ii_po_direct_attainment
WHERE po_da_id IN (1667601, 1667602, 1667603, 1667604)
  AND academic_batch_id = 1
  AND semester_id = 21;

DELETE FROM cudos_performance_level_po
WHERE plp_id IN (
    1667201, 1667202, 1667203, 1667204,
    1667205, 1667206, 1667207, 1667208,
    1667209, 1667210, 1667211, 1667212,
    1667213, 1667214, 1667215, 1667216
)
  AND academic_batch_id = 1
  AND description LIKE 'PO_ATTAINMENT_LOCAL_REVIEW_SEED%';

DELETE FROM cudos_po_rubrics_direct_attainment
WHERE po_rubrics_da_id IN (1667501, 1667502, 1667503, 1667504, 1667506, 1667507, 1667508, 1667509)
  AND academic_batch_id = 1
  AND seed_marker = 'PO_ATTAINMENT_LOCAL_REVIEW_SEED';

DELETE FROM cudos_po_extra_cocurricular_activity
WHERE po_extca_id IN (1667301, 1667302)
  AND academic_batch_id = 1
  AND seed_marker = 'PO_ATTAINMENT_LOCAL_REVIEW_SEED';

DELETE FROM cudos_po_rubrics_criteria
WHERE rubrics_criteria_id = 1667401
  AND seed_marker = 'PO_ATTAINMENT_LOCAL_REVIEW_SEED';

SELECT
    (SELECT COUNT(*) FROM cudos_su_survey WHERE survey_id IN (1667001, 1667002)) AS remaining_survey_rows,
    (SELECT COUNT(*) FROM cudos_indirect_attainment WHERE survey_id IN (1667001, 1667002)) AS remaining_indirect_rows,
    (SELECT COUNT(*) FROM cudos_performance_level_po WHERE plp_id BETWEEN 1667201 AND 1667216) AS remaining_performance_level_rows,
    (SELECT COUNT(*) FROM cudos_tier_ii_po_direct_attainment WHERE po_da_id BETWEEN 1667601 AND 1667604) AS remaining_direct_rows,
    (SELECT COUNT(*) FROM cudos_po_extra_cocurricular_activity WHERE po_extca_id IN (1667301, 1667302) AND seed_marker = 'PO_ATTAINMENT_LOCAL_REVIEW_SEED') AS remaining_activity_rows,
    (SELECT COUNT(*) FROM cudos_po_rubrics_criteria WHERE rubrics_criteria_id = 1667401 AND seed_marker = 'PO_ATTAINMENT_LOCAL_REVIEW_SEED') AS remaining_activity_criteria_rows,
    (SELECT COUNT(*) FROM cudos_po_rubrics_direct_attainment WHERE po_rubrics_da_id IN (1667501, 1667502, 1667503, 1667504, 1667506, 1667507, 1667508, 1667509) AND seed_marker = 'PO_ATTAINMENT_LOCAL_REVIEW_SEED') AS remaining_activity_attainment_rows;
