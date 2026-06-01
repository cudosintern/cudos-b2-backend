-- =========================================================
-- Migration File: cudos_module_updates.sql
-- Changed By: Interns Batch 1 (compiled by Nitish)
-- Purpose: CUDOS / Attainment / TLO related schema updates
-- Notes:
--   - This script contains schema changes documented in the update sheet.
--   - Run on the correct database after taking backup if possible.
--   - Some statements (especially DROP TABLE / CREATE TABLE) are destructive.
-- =========================================================

USE ionerp_demo_19_01_2026;

-- =========================================================
-- Change Name: Add status column to cudos_delivery_method
-- Changed By: Nitish
-- Why:
--   Adds a status field to track whether a delivery method is active/inactive
--   without deleting master data. Existing/new rows default to 1.
-- =========================================================
ALTER TABLE `cudos_delivery_method`
ADD COLUMN `status` INT(11) NOT NULL DEFAULT 1 AFTER `delivery_mtd_desc`;


-- =========================================================
-- Change Name: Add status column to cudos_clo
-- Changed By: Rohit K
-- Why:
--   Adds a status field to track whether a Course Learning Outcome (CLO)
--   is active/inactive without deleting data. Existing/new rows default to 1.
-- =========================================================
ALTER TABLE `cudos_clo`
ADD COLUMN `status` TINYINT(1) DEFAULT 1;


-- =========================================================
-- Change Name: Add status column to cudos_po_type
-- Changed By: Abhishek
-- Why:
--   Adds a status field to track whether a Program Outcome Type is active/inactive
--   without deleting master data. Existing/new rows default to 1.
-- =========================================================
ALTER TABLE `cudos_po_type`
ADD COLUMN `status` TINYINT(1) NOT NULL DEFAULT 1;


-- =========================================================
-- Change Name: Add status column to cudos_org_knowledge_profiles
-- Changed By: Abhishek
-- Why:
--   Adds a status field to track whether a Generic Knowledge Profile record
--   is active/inactive without deleting master data. Existing/new rows default to 1.
-- =========================================================
ALTER TABLE `cudos_org_knowledge_profiles`
ADD COLUMN `status` TINYINT(1) NOT NULL DEFAULT 1;


-- =========================================================
-- Change Name: Update cudos_po_peo_map to use academic_batch_id instead of crclm_id
-- Changed By: Nitish
-- Why:
--   Replaces legacy curriculum-based mapping with academic-batch-based mapping.
--   This aligns the schema with the updated academic hierarchy used by the backend.
-- =========================================================

-- Step 1: Drop old foreign key on crclm_id
ALTER TABLE `cudos_po_peo_map`
DROP FOREIGN KEY `cudos_po_peo_map_ibfk_3`;

-- Step 2: Drop old index on crclm_id
ALTER TABLE `cudos_po_peo_map`
DROP INDEX `crclm_id`;

-- Step 3: Rename crclm_id to academic_batch_id and update datatype
ALTER TABLE `cudos_po_peo_map`
CHANGE `crclm_id` `academic_batch_id` INT(10) UNSIGNED NOT NULL;

-- Step 4: Add new index on academic_batch_id
ALTER TABLE `cudos_po_peo_map`
ADD KEY `academic_batch_id` (`academic_batch_id`);

-- Step 5: Add new foreign key referencing iems_academic_batch
ALTER TABLE `cudos_po_peo_map`
ADD CONSTRAINT `cudos_po_peo_map_ibfk_3`
FOREIGN KEY (`academic_batch_id`)
REFERENCES `iems_academic_batch` (`academic_batch_id`)
ON DELETE CASCADE
ON UPDATE CASCADE;


-- =========================================================
-- Change Name: Recreate cudos_tlo table
-- Changed By: Nitish
-- Why:
--   Creates the master table for Topic Learning Outcomes (TLO) and supports
--   topic/module-related mappings. This is the base table before later migration
--   to the updated academic batch / semester schema.
-- WARNING:
--   This is destructive because it drops the existing table if present.
-- =========================================================
DROP TABLE IF EXISTS `cudos_tlo`;

CREATE TABLE `cudos_tlo` (
  `tlo_id` MEDIUMINT(8) UNSIGNED NOT NULL AUTO_INCREMENT,
  `tlo_statement` MEDIUMTEXT CHARACTER SET utf8 NOT NULL,
  `tlo_code` VARCHAR(10) DEFAULT NULL,
  `delivery_approach` VARCHAR(2000) DEFAULT NULL,
  `curriculum_id` MEDIUMINT(8) UNSIGNED NOT NULL,
  `term_id` INT(11) NOT NULL,
  `course_id` INT(11) UNSIGNED NOT NULL,
  `topic_id` MEDIUMINT(8) UNSIGNED NOT NULL,
  `bloom_id` MEDIUMINT(8) UNSIGNED DEFAULT NULL,
  `created_by` INT(10) UNSIGNED DEFAULT NULL,
  `modified_by` INT(10) UNSIGNED DEFAULT NULL,
  `created_date` DATE DEFAULT NULL,
  `modified_date` DATE DEFAULT NULL,
  `import_ref_tlo_id` MEDIUMINT(8) UNSIGNED DEFAULT NULL,
  PRIMARY KEY (`tlo_id`),
  KEY `idx_curriculum_id` (`curriculum_id`),
  KEY `idx_term_id` (`term_id`),
  KEY `idx_course_id` (`course_id`),
  KEY `idx_topic_id` (`topic_id`),
  KEY `idx_created_by` (`created_by`),
  KEY `idx_modified_by` (`modified_by`),
  KEY `idx_bloom_id` (`bloom_id`),
  CONSTRAINT `tlo_ibfk_2`
    FOREIGN KEY (`term_id`) REFERENCES `erp_crclm_terms` (`erp_crclm_term_id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tlo_ibfk_3`
    FOREIGN KEY (`course_id`) REFERENCES `iems_courses` (`crs_id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tlo_ibfk_4`
    FOREIGN KEY (`topic_id`) REFERENCES `cudos_topic` (`topic_id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tlo_ibfk_5`
    FOREIGN KEY (`curriculum_id`) REFERENCES `curriculum` (`crclm_id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tlo_ibfk_6`
    FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tlo_ibfk_7`
    FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tlo_ibfk_8`
    FOREIGN KEY (`bloom_id`) REFERENCES `cudos_bloom_level` (`bloom_id`)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;


-- =========================================================
-- Change Name: Update cudos_topic_delivery_method foreign key mapping
-- Changed By: Nitish
-- Why:
--   Updates delivery_mtd_id mapping from the older master reference to the
--   new cudos_map_crclm_deliverymethod table to align with updated mapping logic
--   and maintain foreign key consistency.
-- =========================================================

-- Drop old FK
ALTER TABLE `cudos_topic_delivery_method`
DROP FOREIGN KEY `topic_delivery_method_ibfk_2`;

-- Modify datatype for compatibility
ALTER TABLE `cudos_topic_delivery_method`
MODIFY COLUMN `delivery_mtd_id` INT(10) UNSIGNED DEFAULT NULL;

-- Add new FK to updated mapping table
ALTER TABLE `cudos_topic_delivery_method`
ADD CONSTRAINT `topic_delivery_method_ibfk_2`
FOREIGN KEY (`delivery_mtd_id`)
REFERENCES `cudos_map_crclm_deliverymethod` (`crclm_dm_id`)
ON DELETE CASCADE
ON UPDATE CASCADE;


-- =========================================================
-- Change Name: Add state_id to cudos_tlo_clo_map
-- Changed By: Nitish
-- Why:
--   Supports state-based control for TLO–CLO mappings and avoids hard deletion
--   of mapping records.
-- =========================================================
ALTER TABLE `cudos_tlo_clo_map`
ADD COLUMN `state_id` INT(11) DEFAULT 1;


-- =========================================================
-- Change Name: Add status column to cudos_bloom_level
-- Changed By: kasturi
-- Why:
--   Adds a status field to track whether a bloom level is active/inactive
--   without deleting master data. Existing/new rows default to 1.
-- =========================================================
ALTER TABLE cudos_bloom_level
ADD COLUMN status TINYINT DEFAULT 1;


-- =========================================================
-- Change Name: Migrate cudos_tlo from legacy curriculum/term schema to
--              academic batch / semester schema
-- Changed By: Nitish
-- Why:
--   The cudos_tlo table was updated from the older curriculum/term-based schema
--   to the current academic batch / semester-based schema used by the backend.
--   Legacy columns and foreign key dependencies were replaced with the new
--   academic hierarchy fields, workflow state, bloom level, and delivery method
--   fields. Existing column definitions were also adjusted for better compatibility
--   with the current UI/API flow.
--   This resolves schema mismatch issues and enables proper Add/Edit TLO functionality.
-- =========================================================

-- Step 1: Drop old foreign keys that depend on legacy columns
ALTER TABLE `cudos_tlo`
DROP FOREIGN KEY `tlo_ibfk_2`,
DROP FOREIGN KEY `tlo_ibfk_3`,
DROP FOREIGN KEY `tlo_ibfk_5`,
DROP FOREIGN KEY `tlo_ibfk_8`;

-- Step 2: Drop indexes on legacy columns
ALTER TABLE `cudos_tlo`
DROP INDEX `idx_curriculum_id`,
DROP INDEX `idx_term_id`,
DROP INDEX `idx_course_id`,
DROP INDEX `idx_bloom_id`;

-- Step 3: Add new columns for updated schema
ALTER TABLE `cudos_tlo`
ADD COLUMN `academic_batch_id` MEDIUMINT(8) UNSIGNED DEFAULT NULL AFTER `delivery_approach`,
ADD COLUMN `semester_id` INT(11) DEFAULT NULL AFTER `academic_batch_id`,
ADD COLUMN `crs_id` INT(11) UNSIGNED DEFAULT NULL AFTER `semester_id`,
ADD COLUMN `state_id` MEDIUMINT(8) UNSIGNED DEFAULT NULL AFTER `topic_id`,
ADD COLUMN `bloom_level` VARCHAR(100) DEFAULT NULL AFTER `state_id`,
ADD COLUMN `delivery_method` VARCHAR(255) DEFAULT NULL AFTER `bloom_level`;

-- Step 4: Migrate existing data from old columns to new columns
UPDATE `cudos_tlo`
SET
  `academic_batch_id` = `curriculum_id`,
  `semester_id` = `term_id`,
  `crs_id` = `course_id`;

-- Step 5: Default workflow state for existing rows
UPDATE `cudos_tlo`
SET `state_id` = 1
WHERE `state_id` IS NULL;

-- Step 6: Adjust column definitions for better UI/API compatibility
ALTER TABLE `cudos_tlo`
MODIFY COLUMN `tlo_statement` TEXT NULL,
MODIFY COLUMN `tlo_code` VARCHAR(20) DEFAULT NULL,
MODIFY COLUMN `delivery_approach` TEXT DEFAULT NULL;

-- Step 7: Remove legacy columns no longer used
ALTER TABLE `cudos_tlo`
DROP COLUMN `curriculum_id`,
DROP COLUMN `term_id`,
DROP COLUMN `course_id`,
DROP COLUMN `bloom_id`;

-- Step 8: Make new columns mandatory after data migration
ALTER TABLE `cudos_tlo`
MODIFY COLUMN `academic_batch_id` MEDIUMINT(8) UNSIGNED NOT NULL,
MODIFY COLUMN `semester_id` INT(11) NOT NULL,
MODIFY COLUMN `crs_id` INT(11) UNSIGNED NOT NULL,
MODIFY COLUMN `state_id` MEDIUMINT(8) UNSIGNED NOT NULL;

-- Step 9: Add indexes for new columns
ALTER TABLE `cudos_tlo`
ADD KEY `idx_academic_batch_id` (`academic_batch_id`),
ADD KEY `idx_semester_id` (`semester_id`),
ADD KEY `idx_crs_id` (`crs_id`),
ADD KEY `idx_state_id` (`state_id`);

-- Step 10: Add new foreign keys for updated schema
ALTER TABLE `cudos_tlo`
ADD CONSTRAINT `tlo_ibfk_academic_batch`
  FOREIGN KEY (`academic_batch_id`)
  REFERENCES `iems_academic_batch` (`academic_batch_id`)
  ON DELETE CASCADE
  ON UPDATE CASCADE,
ADD CONSTRAINT `tlo_ibfk_semester`
  FOREIGN KEY (`semester_id`)
  REFERENCES `iems_semester` (`semester_id`)
  ON DELETE CASCADE
  ON UPDATE CASCADE,
ADD CONSTRAINT `tlo_ibfk_crs`
  FOREIGN KEY (`crs_id`)
  REFERENCES `iems_courses` (`crs_id`)
  ON DELETE CASCADE
  ON UPDATE CASCADE,
ADD CONSTRAINT `tlo_ibfk_state`
  FOREIGN KEY (`state_id`)
  REFERENCES `cudos_workflow_state` (`state_id`)
  ON DELETE CASCADE
  ON UPDATE CASCADE;

-- =========================================================
-- End of Migration Script
-- =========================================================