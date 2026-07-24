-- CUDOS attainment table scripts
-- Source: d:\Ind_v11_2\cudos_db_22_06_2026 20260622 1902.sql
-- Normalized: curriculum -> iems_academic_batch, crclm_id -> academic_batch_id; crclm_terms -> iems_semester, crclm_term_id -> semester_id

SET FOREIGN_KEY_CHECKS=0;

--
-- Definition of table `cudos_department`
--
DROP TABLE IF EXISTS `cudos_department`;
CREATE TABLE `cudos_department` (
  `dept_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `dept_name` varchar(100) CHARACTER SET utf8 NOT NULL,
  `dept_establishment_date` int(4) DEFAULT NULL,
  `dept_description` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `dept_acronym` varchar(20) DEFAULT NULL,
  `professional_bodies` varchar(5000) NOT NULL,
  `no_of_journals` mediumint(8) unsigned NOT NULL DEFAULT '0',
  `no_of_magazines` mediumint(8) unsigned NOT NULL DEFAULT '0',
  `first_year_flag` tinyint(1) NOT NULL DEFAULT '0',
  `pgm_exist_flag` tinyint(1) NOT NULL DEFAULT '0',
  `po_peo_flag` tinyint(1) NOT NULL DEFAULT '0',
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `dept_hod_id` int(10) unsigned DEFAULT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '0',
  `ems_dept_id` int(11) unsigned DEFAULT NULL,
  PRIMARY KEY (`dept_id`),
  KEY `dept_hod_id` (`dept_hod_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  CONSTRAINT `department_ibfk_4` FOREIGN KEY (`dept_hod_id`) REFERENCES `iems_users` (`id`) ON DELETE SET NULL ON UPDATE SET NULL,
  CONSTRAINT `department_ibfk_5` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `department_ibfk_6` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=124 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_program`
--
DROP TABLE IF EXISTS `cudos_program`;
CREATE TABLE `cudos_program` (
  `pgm_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `pgm_specialization` varchar(50) CHARACTER SET utf8 NOT NULL,
  `pgm_title` varchar(100) CHARACTER SET utf8 NOT NULL,
  `pgm_spec_acronym` varchar(20) CHARACTER SET utf8 DEFAULT NULL,
  `pgm_acronym` varchar(250) CHARACTER SET utf8 NOT NULL,
  `pgm_min_duration` int(5) DEFAULT NULL,
  `pgm_max_duration` int(5) DEFAULT NULL,
  `total_terms` mediumint(8) NOT NULL,
  `total_topic_units` mediumint(8) unsigned NOT NULL,
  `total_credits` float NOT NULL,
  `term_min_credits` float NOT NULL,
  `term_max_credits` int(2) NOT NULL,
  `term_min_duration` mediumint(8) NOT NULL,
  `term_max_duration` mediumint(8) NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `dept_id` int(10) unsigned NOT NULL,
  `pgmtype_id` mediumint(8) unsigned NOT NULL,
  `mode_id` mediumint(8) unsigned DEFAULT NULL,
  `max_unit_id` mediumint(8) unsigned DEFAULT NULL,
  `min_unit_id` mediumint(8) unsigned DEFAULT NULL,
  `term_min_unit_id` mediumint(8) unsigned DEFAULT NULL,
  `term_max_unit_id` mediumint(8) unsigned DEFAULT NULL,
  `first_year_flag` tinyint(1) NOT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '1',
  `nba_sar_type_id` mediumint(8) DEFAULT NULL,
  `ems_dept_id` int(11) unsigned DEFAULT NULL,
  `ems_pgm_id` int(11) unsigned DEFAULT NULL,
  PRIMARY KEY (`pgm_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgmtype_id` (`pgmtype_id`),
  KEY `min_unit_id` (`min_unit_id`),
  KEY `mode_id` (`mode_id`),
  KEY `max_unit_id` (`max_unit_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `term_max_unit_id` (`term_max_unit_id`),
  KEY `term_min_unit_id` (`term_min_unit_id`),
  KEY `total_topic_units` (`total_topic_units`),
  KEY `nba_sar_type_id` (`nba_sar_type_id`),
  CONSTRAINT `program_ibfk_26` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `program_ibfk_27` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `program_ibfk_9` FOREIGN KEY (`dept_id`) REFERENCES `cudos_department` (`dept_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=82 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_course`
--
DROP TABLE IF EXISTS `cudos_course`;
CREATE TABLE `cudos_course` (
  `crs_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) NOT NULL,
  `crs_type_id` mediumint(8) unsigned NOT NULL,
  `crs_mode` tinyint(1) NOT NULL DEFAULT '0',
  `crs_code` varchar(30) NOT NULL,
  `crs_title` varchar(100) CHARACTER SET utf8 NOT NULL,
  `crs_acronym` varchar(30) NOT NULL,
  `co_crs_owner` varchar(1000) DEFAULT NULL,
  `crs_domain_id` mediumint(8) unsigned DEFAULT NULL,
  `lect_credits` float NOT NULL,
  `tutorial_credits` float NOT NULL,
  `practical_credits` float NOT NULL,
  `self_study_credits` float NOT NULL,
  `total_credits` float NOT NULL,
  `cia_flag` tinyint(1) unsigned DEFAULT '0',
  `mte_flag` tinyint(1) unsigned DEFAULT '0',
  `tee_flag` tinyint(1) unsigned DEFAULT '0',
  `total_cia_weightage` float(8,2) unsigned DEFAULT '0.00',
  `total_mte_weightage` float(8,2) unsigned DEFAULT '0.00',
  `total_tee_weightage` float(8,2) unsigned DEFAULT '0.00',
  `cia_passing_marks` float(8,2) unsigned DEFAULT '0.00',
  `tee_passing_marks` float(8,2) unsigned DEFAULT '0.00',
  `contact_hours` float DEFAULT NULL,
  `cie_marks` float DEFAULT NULL,
  `mid_term_marks` float DEFAULT NULL,
  `see_marks` float DEFAULT NULL,
  `attendance_marks` float DEFAULT '0',
  `ss_marks` float DEFAULT '0',
  `total_marks` float DEFAULT NULL,
  `see_duration` varchar(4) DEFAULT NULL,
  `cognitive_domain_flag` tinyint(1) DEFAULT NULL,
  `affective_domain_flag` tinyint(1) DEFAULT NULL,
  `psychomotor_domain_flag` tinyint(1) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` datetime DEFAULT NULL,
  `modify_date` datetime DEFAULT NULL,
  `state_id` int(8) DEFAULT '1',
  `topic_publish_flag` tinyint(4) DEFAULT '0',
  `status` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `target_status` mediumint(8) unsigned DEFAULT '1',
  `target_comment` text,
  `cia_course_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `mte_course_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `tee_course_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `course_studentthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `justify` varchar(1000) DEFAULT NULL,
  `clo_bl_flag` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `edu_sys_flag` tinyint(1) unsigned DEFAULT '0',
  `total_stud_enroll` mediumint(8) unsigned DEFAULT NULL,
  `reg_start_date` datetime DEFAULT NULL,
  `reg_end_date` datetime DEFAULT NULL,
  `crs_attainment_finalize_flag` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `crs_stud_reg_flag` tinyint(1) NOT NULL DEFAULT '0',
  `sec_stud_reg_flag` tinyint(1) NOT NULL DEFAULT '0',
  `crs_mte_finalize_flag` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `import_ref_crs_id` mediumint(8) unsigned DEFAULT NULL,
  `elective_crs_flag` tinyint(1) unsigned DEFAULT '0',
  `co_attainment_observation` text,
  `co_attainment_action_plan` text,
  `co_attainment_hod_remarks` text,
  `crs_bl_sugg_flag` tinyint(3) unsigned NOT NULL DEFAULT '1',
  `cia_course_target` mediumint(8) unsigned DEFAULT NULL,
  `mte_course_target` mediumint(8) unsigned DEFAULT NULL,
  `tee_course_target` mediumint(8) unsigned DEFAULT NULL,
  `tutorial` tinyint(1) DEFAULT '0',
  `indirect_flag` tinyint(1) NOT NULL DEFAULT '0',
  `direct_percentage` tinyint(3) DEFAULT NULL,
  `indirect_percentage` tinyint(3) DEFAULT NULL,
  `avg_flag` tinyint(1) DEFAULT '0',
  `lms_topic_import_type_flag` tinyint(1) DEFAULT '1',
  `finalize_and_ready_for_ems_flag` tinyint(1) DEFAULT '0',
  `batch_cycle_id` tinyint(3) unsigned DEFAULT '3',
  `crs_order` int(10) unsigned DEFAULT NULL,
  `no_of_cia` int(10) unsigned DEFAULT NULL,
  `cia_max_marks` double NOT NULL DEFAULT '0',
  `cia_min_marks` double NOT NULL DEFAULT '0',
  `tee_max_marks` double NOT NULL DEFAULT '0',
  `ttl_passing_marks` double NOT NULL DEFAULT '0',
  `total_classes` double NOT NULL DEFAULT '0',
  `ems_tee_weightage` tinyint(3) unsigned DEFAULT '0',
  `ems_cia_weightage` tinyint(3) unsigned DEFAULT '0',
  `ems_crclm_id` int(11) unsigned DEFAULT NULL,
  `ems_semester` int(11) unsigned DEFAULT NULL,
  `ems_crs_id` int(11) unsigned DEFAULT NULL,
  `ems_crs_code` varchar(100) DEFAULT NULL,
  `crs_assessment_flag` tinyint(1) unsigned DEFAULT '0',
  `lms_crs_attendance_finalize` tinyint(1) DEFAULT '0',
  `crs_ovrl_cia_finalise_flag` tinyint(1) DEFAULT '0',
  `ems_crs_pull_status` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `ems_cia_pull_status` tinyint(1) NOT NULL DEFAULT '0',
  `offered_dept_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`crs_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `pgm_term_id` (`semester_id`),
  KEY `crs_type` (`crs_type_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `state_id` (`state_id`),
  KEY `crs_domain_id` (`crs_domain_id`),
  CONSTRAINT `course_ibfk_2` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `course_ibfk_4` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `course_ibfk_5` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `course_ibfk_6` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2736 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_assessment_occasions`
--
DROP TABLE IF EXISTS `cudos_assessment_occasions`;
CREATE TABLE `cudos_assessment_occasions` (
  `ao_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `mte_flag` tinyint(1) unsigned DEFAULT '0',
  `qpd_id` mediumint(8) unsigned DEFAULT NULL,
  `ao_name` varchar(100) NOT NULL,
  `ao_description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `ao_method_id` mediumint(8) unsigned NOT NULL,
  `ao_type_id` mediumint(8) unsigned NOT NULL,
  `co_id` mediumint(8) unsigned DEFAULT NULL,
  `pi_code` mediumint(8) unsigned DEFAULT NULL,
  `bloom_level_id` mediumint(8) unsigned DEFAULT NULL,
  `weightage` float(8,2) unsigned DEFAULT '0.00',
  `min_marks` float(10,2) NOT NULL DEFAULT '0.00',
  `max_marks` float(10,2) NOT NULL,
  `avg_cia_marks` decimal(8,2) DEFAULT NULL,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `term_id` int(11) NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `status` int(8) NOT NULL,
  `rubrics_qp_status` tinyint(1) DEFAULT NULL,
  `import_ref_ao_id` mediumint(8) unsigned DEFAULT NULL,
  `direct_method` int(8) NOT NULL DEFAULT '1',
  `co_indirect_weightage` tinyint(3) DEFAULT NULL,
  `cmot_id` mediumint(8) unsigned DEFAULT NULL,
  `sot_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`ao_id`),
  KEY `ao_type_id` (`ao_type_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `term_id` (`term_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `ao_method_id` (`ao_method_id`),
  KEY `section_id` (`section_id`),
  KEY `IDX_qpd_id` (`qpd_id`),
  KEY `fk_ass_occ_cmot` (`cmot_id`),
  KEY `fk_ass_occ_sot` (`sot_id`),
  CONSTRAINT `assessment_occasions_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `assessment_occasions_ibfk_2` FOREIGN KEY (`term_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `assessment_occasions_ibfk_3` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `assessment_occasions_ibfk_4` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `assessment_occasions_ibfk_5` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `assessment_occasions_ibfk_9` FOREIGN KEY (`ao_type_id`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=3528 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_distribute_crs_data`
--
DROP TABLE IF EXISTS `cudos_distribute_crs_data`;
CREATE TABLE `cudos_distribute_crs_data` (
  `distribute_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` int(10) unsigned NOT NULL,
  `pgm_id` int(10) unsigned NOT NULL,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `academic_batch_name` varchar(100) DEFAULT NULL,
  `semester_id` int(11) NOT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `new_crs_id` int(10) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  PRIMARY KEY (`distribute_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `new_crs_id` (`new_crs_id`),
  KEY `created_by` (`created_by`),
  KEY `distribute_crs_data_ibfk_3` (`academic_batch_id`),
  CONSTRAINT `distribute_crs_data_ibfk_1` FOREIGN KEY (`dept_id`) REFERENCES `cudos_department` (`dept_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `distribute_crs_data_ibfk_2` FOREIGN KEY (`pgm_id`) REFERENCES `cudos_program` (`pgm_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `distribute_crs_data_ibfk_3` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `distribute_crs_data_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `distribute_crs_data_ibfk_5` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `distribute_crs_data_ibfk_6` FOREIGN KEY (`new_crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `distribute_crs_data_ibfk_7` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_bloom_level`
--
DROP TABLE IF EXISTS `cudos_bloom_level`;
CREATE TABLE `cudos_bloom_level` (
  `bloom_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `bld_id` mediumint(8) unsigned DEFAULT NULL,
  `level` varchar(8) NOT NULL,
  `learning` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `bloom_actionverbs` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`bloom_id`),
  KEY `bld_id` (`bld_id`)
) ENGINE=InnoDB AUTO_INCREMENT=31 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_map_course_bloomlevel`
--
DROP TABLE IF EXISTS `cudos_map_course_bloomlevel`;
CREATE TABLE `cudos_map_course_bloomlevel` (
  `map_course_blm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `term_id` int(11) NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `bld_id` mediumint(8) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned NOT NULL,
  `cia_bloomlevel_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `mte_bloomlevel_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `tee_bloomlevel_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `bloomlevel_studentthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `justify` varchar(1000) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`map_course_blm_id`),
  KEY `academic_batch_id` (`academic_batch_id`,`bloom_id`,`created_by`,`modified_by`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `bloom_id` (`bloom_id`),
  KEY `crs_id` (`crs_id`),
  KEY `term_id` (`term_id`),
  KEY `bld_id` (`bld_id`),
  CONSTRAINT `map_course_bloomlevel_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `map_course_bloomlevel_ibfk_2` FOREIGN KEY (`bloom_id`) REFERENCES `cudos_bloom_level` (`bloom_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `map_course_bloomlevel_ibfk_3` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `map_course_bloomlevel_ibfk_4` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `map_course_bloomlevel_ibfk_5` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `map_course_bloomlevel_ibfk_6` FOREIGN KEY (`term_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=3285 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_qpf_bloom_level`
--
DROP TABLE IF EXISTS `cudos_qpf_bloom_level`;
CREATE TABLE `cudos_qpf_bloom_level` (
  `qpf_bl_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qpf_id` mediumint(8) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  `qpf_bl_weightage` mediumint(8) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`qpf_bl_id`),
  KEY `qpf_id` (`qpf_id`),
  KEY `bloom_id` (`bloom_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  CONSTRAINT `qpf_bloom_level_ibfk_2` FOREIGN KEY (`bloom_id`) REFERENCES `cudos_bloom_level` (`bloom_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=301 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_codirectattainment`
--
DROP TABLE IF EXISTS `cudos_codirectattainment`;
CREATE TABLE `cudos_codirectattainment` (
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `clo_statement` text CHARACTER SET utf8,
  `Attainment` double DEFAULT NULL,
  `AttainmentLevel` double DEFAULT NULL
) ENGINE=MyISAM DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_direct_attainment_clo`
--
DROP TABLE IF EXISTS `cudos_direct_attainment_clo`;
CREATE TABLE `cudos_direct_attainment_clo` (
  `da_clo_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `da_weightage` mediumint(8) unsigned DEFAULT NULL,
  `ia_weightage` mediumint(8) unsigned DEFAULT NULL,
  `da_percentage` float(8,2) unsigned DEFAULT NULL,
  `ia_percentage` float(8,2) unsigned DEFAULT NULL,
  `overall_attainment` float(8,2) unsigned DEFAULT NULL,
  PRIMARY KEY (`da_clo_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  CONSTRAINT `direct_attainment_clo_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `direct_attainment_clo_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `direct_attainment_clo_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `direct_attainment_clo_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_indirect_attainment`
--
DROP TABLE IF EXISTS `cudos_indirect_attainment`;
CREATE TABLE `cudos_indirect_attainment` (
  `ia_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `survey_id` int(11) DEFAULT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `entity_id` mediumint(8) unsigned DEFAULT NULL,
  `actual_id` mediumint(8) DEFAULT NULL,
  `ia_percentage` float(8,2) DEFAULT NULL,
  `attainment_level` float(8,2) unsigned DEFAULT NULL,
  `average_score` float(8,2) unsigned DEFAULT NULL,
  `co_indirect_weightage` tinyint(3) DEFAULT NULL,
  PRIMARY KEY (`ia_id`),
  KEY `survey_id` (`survey_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `entity_id` (`entity_id`),
  CONSTRAINT `indirect_attainment_ibfk_1` FOREIGN KEY (`survey_id`) REFERENCES `cudos_su_survey` (`survey_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `indirect_attainment_ibfk_2` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=123 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_qp_unit_definition`
--
DROP TABLE IF EXISTS `cudos_qp_unit_definition`;
CREATE TABLE `cudos_qp_unit_definition` (
  `qpd_unitd_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qpd_id` mediumint(8) unsigned DEFAULT NULL,
  `qp_unit_code` varchar(50) DEFAULT NULL,
  `qp_total_unitquestion` mediumint(8) DEFAULT NULL,
  `qp_attempt_unitquestion` mediumint(8) DEFAULT NULL,
  `qp_utotal_marks` float unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `FM` int(5) NOT NULL,
  `import_ref_qpd_unitd_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`qpd_unitd_id`),
  KEY `qpd_id` (`qpd_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  CONSTRAINT `qp_unit_definition_ibfk_1` FOREIGN KEY (`qpd_id`) REFERENCES `cudos_qp_definition` (`qpd_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `qp_unit_definition_ibfk_2` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `qp_unit_definition_ibfk_3` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=6669 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_student_assessment`
--
DROP TABLE IF EXISTS `cudos_student_assessment`;
CREATE TABLE `cudos_student_assessment` (
  `assessment_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `qp_mq_id` mediumint(8) unsigned NOT NULL,
  `roll_number` varchar(200) DEFAULT NULL,
  `student_name` varchar(100) CHARACTER SET latin1 DEFAULT NULL,
  `student_usn` varchar(50) CHARACTER SET latin1 DEFAULT NULL,
  `total_marks` float unsigned DEFAULT NULL,
  `qp_mq_code` varchar(50) CHARACTER SET latin1 DEFAULT NULL,
  `qp_subq_code` varchar(50) CHARACTER SET latin1 DEFAULT NULL,
  `secured_marks` float(8,2) DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `status_flag` int(10) unsigned DEFAULT '1',
  `academic_batch_name` varchar(100) DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modify_date` datetime DEFAULT NULL,
  PRIMARY KEY (`assessment_id`),
  KEY `qp_mq_id` (`qp_mq_id`),
  KEY `student_assessment_ibfk_2` (`section_id`),
  KEY `IDX_student_usn` (`student_usn`),
  KEY `IDX_assessment` (`qp_subq_code`,`qp_mq_id`,`student_usn`),
  CONSTRAINT `student_assessment_ibfk_1` FOREIGN KEY (`qp_mq_id`) REFERENCES `cudos_qp_mainquestion_definition` (`qp_mq_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `student_assessment_ibfk_2` FOREIGN KEY (`section_id`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=254261 DEFAULT CHARSET=utf8;

--
-- Definition of table `cudos_su_student_stakeholder_details`
--
DROP TABLE IF EXISTS `cudos_su_student_stakeholder_details`;
CREATE TABLE `cudos_su_student_stakeholder_details` (
  `ssd_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `stakeholder_group_id` int(11) DEFAULT NULL,
  `dept_id` int(10) unsigned DEFAULT NULL,
  `pgm_id` int(10) unsigned DEFAULT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `user_id` int(10) unsigned DEFAULT NULL,
  `roll_number` varchar(10) DEFAULT NULL,
  `prev_student_usn` varchar(50) DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `admmission_type` mediumint(8) unsigned DEFAULT NULL,
  `title` varchar(10) DEFAULT NULL,
  `first_name` varchar(100) DEFAULT NULL,
  `middle_name` varchar(100) DEFAULT NULL,
  `last_name` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `contact_number` bigint(20) unsigned DEFAULT NULL,
  `aadhar_number` varchar(20) DEFAULT NULL,
  `dob` date DEFAULT NULL,
  `personal_email` varchar(50) DEFAULT NULL,
  `parent_name` varchar(200) DEFAULT NULL,
  `parent_gender` mediumint(8) unsigned DEFAULT NULL,
  `parent_email` varchar(200) DEFAULT NULL,
  `parent_contact` bigint(20) unsigned DEFAULT NULL,
  `parent2_name` varchar(200) DEFAULT NULL,
  `parent2_gender` mediumint(8) unsigned DEFAULT NULL,
  `parent2_email` varchar(200) DEFAULT NULL,
  `parent2_contact` bigint(20) unsigned DEFAULT NULL,
  `student_category` mediumint(8) unsigned DEFAULT NULL,
  `student_gender` mediumint(8) unsigned DEFAULT NULL,
  `student_nationality` mediumint(8) unsigned DEFAULT NULL,
  `any_other_nationality` varchar(200) DEFAULT NULL,
  `student_state` varchar(200) DEFAULT NULL,
  `entrance_exam` mediumint(8) unsigned DEFAULT NULL,
  `any_other_entrance_exam` varchar(200) DEFAULT NULL,
  `student_rank` mediumint(8) unsigned DEFAULT NULL,
  `created_on` datetime DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_on` datetime DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `status_active` int(1) unsigned DEFAULT '1',
  `department_acronym` varchar(45) DEFAULT NULL,
  `import_crclm_id` int(10) unsigned DEFAULT NULL,
  `profile_image` varchar(45) DEFAULT NULL,
  `application_no` varchar(45) DEFAULT NULL,
  `sslc_percentage` decimal(5,2) DEFAULT NULL,
  `puc_percentage` decimal(5,2) DEFAULT NULL,
  `present_address` varchar(500) DEFAULT NULL,
  `permanent_address` varchar(500) DEFAULT NULL,
  `fathers_name` varchar(45) DEFAULT NULL,
  `mothers_name` varchar(45) DEFAULT NULL,
  `fathers_occupation` varchar(65) DEFAULT NULL,
  `mothers_occupation` varchar(65) DEFAULT NULL,
  `guardian_name` varchar(120) DEFAULT NULL,
  `guardian_gender` mediumint(8) unsigned DEFAULT NULL,
  `guardian_phone` varchar(20) DEFAULT NULL,
  `guardian_email` varchar(80) DEFAULT NULL,
  `guardian_contact` bigint(20) unsigned DEFAULT NULL,
  `user_pic` varchar(255) DEFAULT NULL,
  `mother_tongue` varchar(60) DEFAULT NULL,
  `semester` int(10) unsigned DEFAULT '1',
  `branch_cycle` int(10) unsigned DEFAULT '1',
  `doj` date DEFAULT NULL,
  `ems_std_usno` varchar(45) DEFAULT NULL,
  `ems_std_regno` varchar(45) DEFAULT NULL,
  `ems_section` varchar(45) DEFAULT NULL,
  `stud_admission_dept_id` int(11) DEFAULT NULL,
  `stud_admission_pgm_id` int(11) DEFAULT NULL,
  `active_semester` int(1) DEFAULT NULL,
  `student_intake_dept` int(10) unsigned DEFAULT NULL,
  `student_intake_pgm` int(10) unsigned DEFAULT NULL,
  PRIMARY KEY (`ssd_id`),
  KEY `stakeholder_group_id` (`stakeholder_group_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `FK_su_student_stakeholder_details_5` (`user_id`),
  KEY `section_id` (`section_id`),
  KEY `student_category` (`student_category`),
  KEY `student_gender` (`student_gender`),
  KEY `student_nationality` (`student_nationality`),
  KEY `entrance_exam` (`entrance_exam`),
  KEY `admmission_type` (`admmission_type`),
  KEY `email` (`email`),
  KEY `import_crclm_id` (`import_crclm_id`),
  KEY `idx_student_usn` (`student_usn`),
  KEY `fk_su_student_intake_dept` (`student_intake_dept`),
  KEY `fk_su_student_intake_pgm` (`student_intake_pgm`),
  CONSTRAINT `fk_su_student_intake_dept` FOREIGN KEY (`student_intake_dept`) REFERENCES `cudos_department` (`dept_id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_su_student_intake_pgm` FOREIGN KEY (`student_intake_pgm`) REFERENCES `cudos_program` (`pgm_id`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_1` FOREIGN KEY (`dept_id`) REFERENCES `cudos_department` (`dept_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_10` FOREIGN KEY (`admmission_type`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_11` FOREIGN KEY (`import_crclm_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_2` FOREIGN KEY (`pgm_id`) REFERENCES `cudos_program` (`pgm_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_3` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_4` FOREIGN KEY (`stakeholder_group_id`) REFERENCES `cudos_su_stakeholder_groups` (`stakeholder_group_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_5` FOREIGN KEY (`section_id`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_6` FOREIGN KEY (`student_category`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_7` FOREIGN KEY (`student_gender`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_8` FOREIGN KEY (`student_nationality`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `su_student_stakeholder_details_ibfk_9` FOREIGN KEY (`entrance_exam`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=937 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_su_survey`
--
DROP TABLE IF EXISTS `cudos_su_survey`;
CREATE TABLE `cudos_su_survey` (
  `survey_id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) NOT NULL,
  `sub_title` varchar(500) CHARACTER SET utf8 DEFAULT NULL,
  `template_id` int(11) NOT NULL,
  `dept_id` int(10) unsigned NOT NULL,
  `pgm_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` mediumint(8) DEFAULT NULL,
  `section_id` varchar(50) DEFAULT NULL,
  `su_type_id` int(11) NOT NULL,
  `su_for` int(11) NOT NULL,
  `bulk_name` varchar(200) DEFAULT NULL,
  `intro_text` text CHARACTER SET utf8,
  `end_text` text CHARACTER SET utf8,
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `status` tinyint(1) DEFAULT NULL,
  `threshold_value` mediumint(8) unsigned DEFAULT NULL,
  `su_ans_tmplts` int(11) DEFAULT NULL,
  `su_stakeholder_group` tinyint(4) unsigned DEFAULT NULL,
  `created_on` datetime DEFAULT NULL,
  `created_by` int(11) DEFAULT NULL,
  `modified_on` datetime DEFAULT NULL,
  `modified_by` int(11) DEFAULT NULL,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `host_option` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`survey_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `crs_id` (`crs_id`),
  KEY `semester_id` (`semester_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  CONSTRAINT `su_survey_ibfk_1` FOREIGN KEY (`dept_id`) REFERENCES `cudos_department` (`dept_id`),
  CONSTRAINT `su_survey_ibfk_2` FOREIGN KEY (`pgm_id`) REFERENCES `cudos_program` (`pgm_id`)
) ENGINE=InnoDB AUTO_INCREMENT=57 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_su_survey_qstn_options`
--
DROP TABLE IF EXISTS `cudos_su_survey_qstn_options`;
CREATE TABLE `cudos_su_survey_qstn_options` (
  `survey_qstn_option_id` int(11) NOT NULL AUTO_INCREMENT,
  `survey_question_id` int(11) NOT NULL,
  `survey_id` int(11) NOT NULL,
  `option` varchar(500) DEFAULT NULL,
  `option_val` tinyint(4) DEFAULT '1',
  `response_count` int(11) DEFAULT NULL,
  PRIMARY KEY (`survey_qstn_option_id`),
  KEY `survey_question_id` (`survey_question_id`),
  KEY `survey_id` (`survey_id`),
  CONSTRAINT `su_survey_qstn_options_ibfk_1` FOREIGN KEY (`survey_question_id`) REFERENCES `cudos_su_survey_questions` (`survey_question_id`),
  CONSTRAINT `su_survey_qstn_options_ibfk_2` FOREIGN KEY (`survey_id`) REFERENCES `cudos_su_survey` (`survey_id`)
) ENGINE=InnoDB AUTO_INCREMENT=1509 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_su_survey_questions`
--
DROP TABLE IF EXISTS `cudos_su_survey_questions`;
CREATE TABLE `cudos_su_survey_questions` (
  `survey_question_id` int(11) NOT NULL AUTO_INCREMENT,
  `survey_id` int(11) NOT NULL,
  `question_type_id` int(11) NOT NULL,
  `question` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `is_multiple_choice` mediumint(8) unsigned DEFAULT '0' COMMENT '0: single, 1: multiple choice, 595: descriptive',
  `is_option_type` tinyint(2) NOT NULL DEFAULT '0',
  `peo` mediumint(8) DEFAULT NULL,
  `cudos_po` mediumint(8) DEFAULT NULL,
  `co` varchar(45) DEFAULT NULL,
  `total_count` int(11) DEFAULT NULL,
  `attainment` float(8,2) DEFAULT NULL,
  PRIMARY KEY (`survey_question_id`),
  KEY `survey_id` (`survey_id`),
  KEY `question_type_id` (`question_type_id`),
  CONSTRAINT `su_survey_questions_ibfk_1` FOREIGN KEY (`survey_id`) REFERENCES `cudos_su_survey` (`survey_id`)
) ENGINE=InnoDB AUTO_INCREMENT=357 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_su_survey_resp_options`
--
DROP TABLE IF EXISTS `cudos_su_survey_resp_options`;
CREATE TABLE `cudos_su_survey_resp_options` (
  `resp_option_id` int(11) NOT NULL AUTO_INCREMENT,
  `survey_question_id` int(11) NOT NULL,
  `survey_qstn_option_id` int(11) NOT NULL,
  `survey_response_id` int(11) NOT NULL,
  PRIMARY KEY (`resp_option_id`),
  KEY `survey_question_id` (`survey_question_id`),
  KEY `survey_qstn_option_id` (`survey_qstn_option_id`),
  KEY `survey_response_id` (`survey_response_id`),
  CONSTRAINT `su_survey_resp_options_ibfk_1` FOREIGN KEY (`survey_question_id`) REFERENCES `cudos_su_survey_questions` (`survey_question_id`),
  CONSTRAINT `su_survey_resp_options_ibfk_2` FOREIGN KEY (`survey_qstn_option_id`) REFERENCES `cudos_su_survey_qstn_options` (`survey_qstn_option_id`)
) ENGINE=InnoDB AUTO_INCREMENT=1730 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier1_attainment_levels`
--
DROP TABLE IF EXISTS `cudos_tier1_attainment_levels`;
CREATE TABLE `cudos_tier1_attainment_levels` (
  `tal_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `direct_lb_marks` mediumint(3) unsigned DEFAULT NULL,
  `direct_hb_marks` mediumint(3) unsigned DEFAULT NULL,
  `attainment_level` int(1) unsigned DEFAULT NULL,
  `dal_justification` varchar(2000) DEFAULT NULL,
  `indirect_lb_marks` mediumint(3) unsigned DEFAULT NULL,
  `indirect_hb_marks` mediumint(3) unsigned DEFAULT NULL,
  `ial_justification` varchar(2000) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`tal_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  CONSTRAINT `tier1_attainment_levels_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_attainment_levels_ibfk_2` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_attainment_levels_ibfk_3` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_attainment_levels_ibfk_4` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_attainment_levels_ibfk_5` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=193 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier1_section_clo_ao_attainment`
--
DROP TABLE IF EXISTS `cudos_tier1_section_clo_ao_attainment`;
CREATE TABLE `cudos_tier1_section_clo_ao_attainment` (
  `sclo_ao_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `assess_type` mediumint(8) unsigned DEFAULT NULL,
  `ao_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `ao_weightage` mediumint(8) unsigned DEFAULT NULL,
  `threshold_ao_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_ao_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `average_ao_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_ao_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`sclo_ao_id`),
  KEY `assess_type` (`assess_type`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `section_id` (`section_id`),
  CONSTRAINT `tier1_section_clo_ao_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_section_clo_ao_attainment_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_section_clo_ao_attainment_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_section_clo_ao_attainment_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_section_clo_ao_attainment_ibfk_5` FOREIGN KEY (`assess_type`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_section_clo_ao_attainment_ibfk_6` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_section_clo_ao_attainment_ibfk_7` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_section_clo_ao_attainment_ibfk_8` FOREIGN KEY (`section_id`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=2835 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier1_student_crs_clo_overall_attainment`
--
DROP TABLE IF EXISTS `cudos_tier1_student_crs_clo_overall_attainment`;
CREATE TABLE `cudos_tier1_student_crs_clo_overall_attainment` (
  `stud_crs_oa_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `student_name` varchar(100) DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `crs_da_weightage` mediumint(8) unsigned DEFAULT NULL,
  `crs_ia_weightage` mediumint(8) unsigned DEFAULT NULL,
  `threshold_clo_da_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_clo_da_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `threshold_clo_ia_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_clo_da_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_clo_da_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `average_clo_ia_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_clo_overall_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_clo_overall_attainment` float(8,2) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`stud_crs_oa_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  CONSTRAINT `tier1_student_crs_clo_overall_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_crs_clo_overall_attainment_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_crs_clo_overall_attainment_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_crs_clo_overall_attainment_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_crs_clo_overall_attainment_ibfk_5` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_crs_clo_overall_attainment_ibfk_6` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=68259 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier1_student_po_direct_attainment`
--
DROP TABLE IF EXISTS `cudos_tier1_student_po_direct_attainment`;
CREATE TABLE `cudos_tier1_student_po_direct_attainment` (
  `stud_po_da_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `student_name` varchar(100) DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `average_po_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_po_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `threshold_average_da` float(8,2) unsigned DEFAULT NULL,
  `threshold_average_da_level` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_average_da` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_average_da_level` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_multiply_maplevel_da` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_multiply_maplevel_da_level` float(8,2) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`stud_po_da_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `po_id` (`po_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  CONSTRAINT `tier1_student_po_direct_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_po_direct_attainment_ibfk_2` FOREIGN KEY (`po_id`) REFERENCES `cudos_po` (`po_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_po_direct_attainment_ibfk_3` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_po_direct_attainment_ibfk_4` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_po_direct_attainment_ibfk_5` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_po_direct_attainment_ibfk_6` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=45596 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier1_student_section_clo_ao_attainment`
--
DROP TABLE IF EXISTS `cudos_tier1_student_section_clo_ao_attainment`;
CREATE TABLE `cudos_tier1_student_section_clo_ao_attainment` (
  `ssclo_ao_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `assess_type` mediumint(8) unsigned DEFAULT NULL,
  `ao_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `student_name` varchar(100) DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `ao_weightage` mediumint(8) unsigned DEFAULT NULL,
  `threshold_ao_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_ao_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `average_ao_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_ao_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`ssclo_ao_id`),
  KEY `assess_type` (`assess_type`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `section_id` (`section_id`),
  KEY `IDX_student_usn` (`student_usn`),
  CONSTRAINT `tier1_student_section_clo_ao_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_ao_attainment_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_ao_attainment_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_ao_attainment_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_ao_attainment_ibfk_5` FOREIGN KEY (`assess_type`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_ao_attainment_ibfk_6` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_ao_attainment_ibfk_7` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_ao_attainment_ibfk_8` FOREIGN KEY (`section_id`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=146890 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier1_student_section_clo_overall_cia_attainment`
--
DROP TABLE IF EXISTS `cudos_tier1_student_section_clo_overall_cia_attainment`;
CREATE TABLE `cudos_tier1_student_section_clo_overall_cia_attainment` (
  `ssclo_cia_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `student_name` varchar(100) DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `cia_weightage` mediumint(8) unsigned DEFAULT NULL,
  `threshold_ao_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_ao_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `average_ao_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_ao_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`ssclo_cia_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `section_id` (`section_id`),
  KEY `IDX_student_usn` (`student_usn`),
  CONSTRAINT `tier1_student_section_clo_overall_cia_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_overall_cia_attainment_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_overall_cia_attainment_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_overall_cia_attainment_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_overall_cia_attainment_ibfk_5` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_overall_cia_attainment_ibfk_6` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier1_student_section_clo_overall_cia_attainment_ibfk_7` FOREIGN KEY (`section_id`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=59245 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier_ii_crs_clo_overall_attainment`
--
DROP TABLE IF EXISTS `cudos_tier_ii_crs_clo_overall_attainment`;
CREATE TABLE `cudos_tier_ii_crs_clo_overall_attainment` (
  `clo_oall_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `da_weightage` mediumint(8) unsigned DEFAULT NULL,
  `ia_weightage` mediumint(8) unsigned DEFAULT NULL,
  `da_percentage` float(8,2) unsigned DEFAULT NULL,
  `average_clo_da_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_clo_da_attainment` float(8,2) unsigned DEFAULT NULL,
  `ia_percentage` float(8,2) unsigned DEFAULT NULL,
  `overall_attainment` float(8,2) unsigned DEFAULT NULL,
  `attainment_level` float(8,2) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`clo_oall_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  CONSTRAINT `tier_ii_crs_clo_overall_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_crs_clo_overall_attainment_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_crs_clo_overall_attainment_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_crs_clo_overall_attainment_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_crs_clo_overall_attainment_ibfk_5` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_crs_clo_overall_attainment_ibfk_6` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=1801 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier_ii_po_direct_attainment`
--
DROP TABLE IF EXISTS `cudos_tier_ii_po_direct_attainment`;
CREATE TABLE `cudos_tier_ii_po_direct_attainment` (
  `po_da_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `attainment_level` float(8,2) DEFAULT NULL,
  `average_po_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_po_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `threshold_po_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_po_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_average_da` float(8,2) unsigned DEFAULT NULL,
  `hml_wtd_avg_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_multiply_maplevel_da` float(8,2) unsigned DEFAULT NULL,
  `hml_wtd_avg_mul_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`po_da_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `po_id` (`po_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  CONSTRAINT `tier_ii_po_direct_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_po_direct_attainment_ibfk_2` FOREIGN KEY (`po_id`) REFERENCES `cudos_po` (`po_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_po_direct_attainment_ibfk_3` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_po_direct_attainment_ibfk_4` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_po_direct_attainment_ibfk_5` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_po_direct_attainment_ibfk_6` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=1098 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier_ii_section_clo_ao_attainment`
--
DROP TABLE IF EXISTS `cudos_tier_ii_section_clo_ao_attainment`;
CREATE TABLE `cudos_tier_ii_section_clo_ao_attainment` (
  `sclo_ao_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `assess_type` mediumint(8) unsigned DEFAULT NULL,
  `ao_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `average_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `attainment_level` float(8,2) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`sclo_ao_id`),
  KEY `assess_type` (`assess_type`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `section_id` (`section_id`),
  CONSTRAINT `tier_ii_section_clo_ao_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_ao_attainment_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_ao_attainment_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_ao_attainment_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_ao_attainment_ibfk_5` FOREIGN KEY (`assess_type`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_ao_attainment_ibfk_6` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_ao_attainment_ibfk_7` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_ao_attainment_ibfk_8` FOREIGN KEY (`section_id`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=6458 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier_ii_section_clo_overall_cia_attainment`
--
DROP TABLE IF EXISTS `cudos_tier_ii_section_clo_overall_cia_attainment`;
CREATE TABLE `cudos_tier_ii_section_clo_overall_cia_attainment` (
  `clo_oa_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `assess_type` mediumint(8) unsigned DEFAULT NULL,
  `ao_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `individual_weightage` mediumint(8) unsigned DEFAULT NULL,
  `individual_da_percentage` float(8,2) unsigned DEFAULT NULL,
  `average_clo_da_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_clo_da_attainment` float(8,2) unsigned DEFAULT NULL,
  `attainment_level` float(8,2) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`clo_oa_id`),
  KEY `assess_type` (`assess_type`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `section_id` (`section_id`),
  CONSTRAINT `tier_ii_section_clo_overall_cia_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_overall_cia_attainment_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_overall_cia_attainment_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_overall_cia_attainment_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_overall_cia_attainment_ibfk_5` FOREIGN KEY (`assess_type`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_overall_cia_attainment_ibfk_6` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_section_clo_overall_cia_attainment_ibfk_7` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=1714 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier_ii_student_crs_clo_overall_attainment`
--
DROP TABLE IF EXISTS `cudos_tier_ii_student_crs_clo_overall_attainment`;
CREATE TABLE `cudos_tier_ii_student_crs_clo_overall_attainment` (
  `std_crs_oa_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `student_name` varchar(100) DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `crs_da_weightage` mediumint(8) unsigned DEFAULT NULL,
  `crs_ia_weightage` mediumint(8) unsigned DEFAULT NULL,
  `average_clo_da_attainment` float(8,2) unsigned DEFAULT NULL,
  `attainment_level` float(8,2) DEFAULT NULL,
  `threshold_clo_da_attainment` float(8,2) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`std_crs_oa_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  CONSTRAINT `tier_ii_student_crs_clo_overall_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_crs_clo_overall_attainment_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_crs_clo_overall_attainment_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_crs_clo_overall_attainment_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_crs_clo_overall_attainment_ibfk_5` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_crs_clo_overall_attainment_ibfk_6` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=185285 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier_ii_student_po_direct_attainment`
--
DROP TABLE IF EXISTS `cudos_tier_ii_student_po_direct_attainment`;
CREATE TABLE `cudos_tier_ii_student_po_direct_attainment` (
  `std_po_da_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `student_name` varchar(100) DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `average_po_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_po_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `threshold_po_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_po_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_average_da` float(8,2) unsigned DEFAULT NULL,
  `hml_wtd_avg_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_multiply_maplevel_da` float(8,2) unsigned DEFAULT NULL,
  `hml_wtd_avg_mul_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`std_po_da_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `po_id` (`po_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  CONSTRAINT `tier_ii_student_po_direct_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_po_direct_attainment_ibfk_2` FOREIGN KEY (`po_id`) REFERENCES `cudos_po` (`po_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_po_direct_attainment_ibfk_3` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_po_direct_attainment_ibfk_4` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_po_direct_attainment_ibfk_5` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_po_direct_attainment_ibfk_6` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=52272 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier_ii_student_section_clo_ao_attainment`
--
DROP TABLE IF EXISTS `cudos_tier_ii_student_section_clo_ao_attainment`;
CREATE TABLE `cudos_tier_ii_student_section_clo_ao_attainment` (
  `ssclo_ao_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `assess_type` mediumint(8) unsigned DEFAULT NULL,
  `ao_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `student_name` varchar(100) DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `average_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `attainment_level` float(8,2) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`ssclo_ao_id`),
  KEY `assess_type` (`assess_type`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `section_id` (`section_id`),
  CONSTRAINT `tier_ii_student_section_clo_ao_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_ao_attainment_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_ao_attainment_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_ao_attainment_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_ao_attainment_ibfk_5` FOREIGN KEY (`assess_type`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_ao_attainment_ibfk_6` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_ao_attainment_ibfk_7` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=359514 DEFAULT CHARSET=latin1;

--
-- Definition of table `cudos_tier_ii_student_section_clo_overall_cia_attainment`
--
DROP TABLE IF EXISTS `cudos_tier_ii_student_section_clo_overall_cia_attainment`;
CREATE TABLE `cudos_tier_ii_student_section_clo_overall_cia_attainment` (
  `std_sclo_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `student_name` varchar(100) DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `cia_weightage` mediumint(8) unsigned DEFAULT NULL,
  `average_ao_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_ao_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `attainment_level` float(8,2) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`std_sclo_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `section_id` (`section_id`),
  CONSTRAINT `tier_ii_student_section_clo_overall_cia_attainment_ibfk_1` FOREIGN KEY (`academic_batch_id`) REFERENCES `iems_academic_batch` (`academic_batch_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_overall_cia_attainment_ibfk_2` FOREIGN KEY (`crs_id`) REFERENCES `cudos_course` (`crs_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_overall_cia_attainment_ibfk_3` FOREIGN KEY (`clo_id`) REFERENCES `cudos_clo` (`clo_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_overall_cia_attainment_ibfk_4` FOREIGN KEY (`semester_id`) REFERENCES `iems_semester` (`semester_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_overall_cia_attainment_ibfk_5` FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_overall_cia_attainment_ibfk_6` FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `tier_ii_student_section_clo_overall_cia_attainment_ibfk_7` FOREIGN KEY (`section_id`) REFERENCES `cudos_master_type_details` (`mt_details_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=86642 DEFAULT CHARSET=latin1;

SET FOREIGN_KEY_CHECKS=1;
