SET FOREIGN_KEY_CHECKS=0;
-- Definition of table `cudos_academic_performance_t1ug_c4`
--

DROP TABLE IF EXISTS `cudos_academic_performance_t1ug_c4`;
CREATE TABLE `cudos_academic_performance_t1ug_c4` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `academic_year` varchar(10) NOT NULL,
  `academic_type` varchar(10) NOT NULL,
  `x_value` decimal(5,2) DEFAULT NULL,
  `y_value` int(11) DEFAULT NULL,
  `z_value` int(11) DEFAULT NULL,
  `api_value` decimal(5,2) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `pgm_id` int(11) DEFAULT NULL,
  `academic_batch_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=64 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_academy_data`
--

DROP TABLE IF EXISTS `cudos_academy_data`;
CREATE TABLE `cudos_academy_data` (
  `acd_member_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `academy` varchar(45) NOT NULL,
  `institute_name` varchar(45) NOT NULL,
  `created_by` varchar(45) NOT NULL,
  `created_date` date NOT NULL,
  PRIMARY KEY (`acd_member_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_accreditation_type`
--

DROP TABLE IF EXISTS `cudos_accreditation_type`;
CREATE TABLE `cudos_accreditation_type` (
  `atype_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `atype_name` varchar(100) NOT NULL,
  `atype_description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `entity_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`atype_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `entity_id` (`entity_id`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_accreditation_type_details`
--

DROP TABLE IF EXISTS `cudos_accreditation_type_details`;
CREATE TABLE `cudos_accreditation_type_details` (
  `atype_details_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `atype_id` mediumint(8) NOT NULL,
  `atype_details_name` varchar(100) NOT NULL,
  `atype_details_description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `po_type_id` mediumint(8) unsigned NOT NULL,
  `po_code` varchar(10) NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`atype_details_id`),
  KEY `atype_id` (`atype_id`),
  KEY `created_by` (`created_by`,`modified_by`),
  KEY `created_by_2` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `po_type_id` (`po_type_id`)
) ENGINE=InnoDB AUTO_INCREMENT=81 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_additional_facilities`
--

DROP TABLE IF EXISTS `cudos_additional_facilities`;
CREATE TABLE `cudos_additional_facilities` (
  `af_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `facility_name` varchar(5000) NOT NULL,
  `details` varchar(5000) DEFAULT NULL,
  `purpose` varchar(5000) NOT NULL,
  `utilization` varchar(5000) NOT NULL,
  `relevance` varchar(5000) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`af_id`),
  KEY `additional_facilities_ibfk_1` (`dept_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_ao_method`
--

DROP TABLE IF EXISTS `cudos_ao_method`;
CREATE TABLE `cudos_ao_method` (
  `ao_method_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `ao_method_pgm_id` int(10) unsigned DEFAULT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `term_id` mediumint(8) unsigned DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `ao_method_name` varchar(255) NOT NULL,
  `ao_method_description` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_ao_method_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`ao_method_id`),
  KEY `created_by` (`created_by`,`modified_by`),
  KEY `modified_by` (`modified_by`),
  KEY `ao_method_pgm_id` (`ao_method_pgm_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_ao_rubrics_criteria`
--

DROP TABLE IF EXISTS `cudos_ao_rubrics_criteria`;
CREATE TABLE `cudos_ao_rubrics_criteria` (
  `rubrics_criteria_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `ao_method_id` mediumint(8) unsigned NOT NULL,
  `criteria` varchar(2000) NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_rubrics_criteria_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`rubrics_criteria_id`),
  KEY `ao_method_id` (`ao_method_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=238 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_ao_rubrics_criteria_desc`
--

DROP TABLE IF EXISTS `cudos_ao_rubrics_criteria_desc`;
CREATE TABLE `cudos_ao_rubrics_criteria_desc` (
  `criteria_description_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `rubrics_range_id` mediumint(8) unsigned NOT NULL,
  `rubrics_criteria_id` mediumint(8) unsigned NOT NULL,
  `criteria_description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_criteria_description_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`criteria_description_id`),
  KEY `rubrics_range_id` (`rubrics_range_id`),
  KEY `rubrics_criteria_id` (`rubrics_criteria_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=269 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_ao_rubrics_range`
--

DROP TABLE IF EXISTS `cudos_ao_rubrics_range`;
CREATE TABLE `cudos_ao_rubrics_range` (
  `rubrics_range_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `ao_method_id` mediumint(8) unsigned NOT NULL,
  `rubrics_criteria_id` mediumint(8) unsigned DEFAULT NULL,
  `criteria_range_name` varchar(100) DEFAULT NULL,
  `criteria_range` varchar(20) NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_rubrics_range_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`rubrics_range_id`),
  KEY `ao_method_id` (`ao_method_id`),
  KEY `rubrics_criteria_id` (`rubrics_criteria_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `ao_rubrics_range_ibfk_4` (`rubrics_criteria_id`)
) ENGINE=InnoDB AUTO_INCREMENT=316 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_artifacts_tbl`
--

DROP TABLE IF EXISTS `cudos_artifacts_tbl`;
CREATE TABLE `cudos_artifacts_tbl` (
  `af_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `artifacts_entity_id` mediumint(8) unsigned NOT NULL,
  `af_folder_name` varchar(100) NOT NULL,
  `af_file_name` varchar(260) NOT NULL,
  `dept_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) unsigned DEFAULT NULL,
  `crs_id` mediumint(8) DEFAULT NULL,
  `af_description` varchar(2000) DEFAULT NULL,
  `af_actual_date` varchar(20) DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`af_id`),
  KEY `artifacts_entity_id` (`artifacts_entity_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `FK_artifacts_tbl_3` (`dept_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_assessment_methods`
--

DROP TABLE IF EXISTS `cudos_assessment_methods`;
CREATE TABLE `cudos_assessment_methods` (
  `assess_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `assess_name` varchar(500) DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned NOT NULL,
  PRIMARY KEY (`assess_id`),
  KEY `bloom_id` (`bloom_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `fk_ass_occ_sot` (`sot_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_attainment_level_course`
--

DROP TABLE IF EXISTS `cudos_attainment_level_course`;
CREATE TABLE `cudos_attainment_level_course` (
  `alp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(11) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(11) unsigned DEFAULT NULL,
  `attainment_level_name` varchar(255) DEFAULT NULL,
  `attainment_level_name_alias` varchar(255) DEFAULT NULL,
  `attainment_level_value` int(11) DEFAULT NULL,
  `cia_direct_percentage` mediumint(8) unsigned DEFAULT NULL,
  `mte_direct_percentage` mediumint(8) NOT NULL,
  `tee_direct_percentage` mediumint(8) unsigned DEFAULT NULL,
  `indirect_percentage` mediumint(8) unsigned DEFAULT NULL,
  `conditional_opr` varchar(4) DEFAULT NULL,
  `cia_target_percentage` mediumint(8) unsigned DEFAULT NULL,
  `mte_target_percentage` mediumint(8) NOT NULL,
  `tee_target_percentage` mediumint(8) unsigned DEFAULT NULL,
  `justify` varchar(2000) DEFAULT NULL,
  `created_by` int(11) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(11) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `assess_level_name_alias` varchar(50) DEFAULT NULL,
  `assess_level_value` mediumint(8) unsigned DEFAULT NULL,
  `assess_level_name` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`alp_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8;

-- Definition of table `cudos_attainment_level_crclm`
--

DROP TABLE IF EXISTS `cudos_attainment_level_crclm`;
CREATE TABLE `cudos_attainment_level_crclm` (
  `al_crclm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(11) unsigned DEFAULT NULL,
  `attainment_level_name` varchar(255) DEFAULT NULL,
  `attainment_level_name_alias` varchar(255) DEFAULT NULL,
  `attainment_level_value` int(11) DEFAULT NULL,
  `direct_percentage` mediumint(8) unsigned DEFAULT NULL,
  `indirect_percentage` mediumint(8) unsigned DEFAULT NULL,
  `conditional_opr` varchar(4) DEFAULT NULL,
  `target_percentage` mediumint(8) unsigned DEFAULT NULL,
  `justify` varchar(2000) DEFAULT NULL,
  `created_by` int(11) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(11) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `assess_level_name_alias` varchar(50) DEFAULT NULL,
  `assess_level_value` mediumint(8) unsigned DEFAULT NULL,
  `assess_level_name` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`al_crclm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_attendees_notes`
--

DROP TABLE IF EXISTS `cudos_attendees_notes`;
CREATE TABLE `cudos_attendees_notes` (
  `attendees_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `attendees_name` varchar(200) NOT NULL,
  `attendees_notes` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`attendees_id`),
  KEY `academic_batch_id` (`academic_batch_id`)
) ENGINE=InnoDB AUTO_INCREMENT=313 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_bloom_domain`
--

DROP TABLE IF EXISTS `cudos_bloom_domain`;
CREATE TABLE `cudos_bloom_domain` (
  `bld_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `bld_code` varchar(50) DEFAULT NULL,
  `bld_name` varchar(100) CHARACTER SET utf8 NOT NULL,
  `bld_acronym` varchar(20) DEFAULT NULL,
  `bld_description` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`bld_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=latin1;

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
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_board_member`
--

DROP TABLE IF EXISTS `cudos_board_member`;
CREATE TABLE `cudos_board_member` (
  `members_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `member_position` text NOT NULL,
  `journal_name` varchar(45) NOT NULL,
  `created_by` varchar(45) DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  PRIMARY KEY (`members_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_book`
--

DROP TABLE IF EXISTS `cudos_book`;
CREATE TABLE `cudos_book` (
  `book_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `book_sl_no` varchar(20) NOT NULL,
  `book_author` varchar(100) DEFAULT NULL,
  `book_title` varchar(100) CHARACTER SET utf8 DEFAULT NULL,
  `book_edition` varchar(100) CHARACTER SET utf8 DEFAULT NULL,
  `book_publication` varchar(100) CHARACTER SET utf8 DEFAULT NULL,
  `book_publication_year` year(4) DEFAULT NULL,
  `book_website` varchar(100) CHARACTER SET utf8 DEFAULT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `book_type` tinyint(3) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`book_id`),
  KEY `crs_id` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_book_chapter`
--

DROP TABLE IF EXISTS `cudos_book_chapter`;
CREATE TABLE `cudos_book_chapter` (
  `bc_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `book_title` varchar(200) NOT NULL,
  `chapter_title` varchar(200) NOT NULL,
  `authors` varchar(200) DEFAULT NULL,
  `editor` varchar(200) DEFAULT NULL,
  `isbn_no` varchar(2000) DEFAULT NULL,
  `description` mediumtext,
  `publisher_details` varchar(5000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  `year` date DEFAULT NULL,
  PRIMARY KEY (`bc_id`),
  KEY `book_chapter_ibfk_1` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_bos`
--

DROP TABLE IF EXISTS `cudos_bos`;
CREATE TABLE `cudos_bos` (
  `bos_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `bos_user_id` int(10) unsigned NOT NULL,
  `bos_dept_id` int(10) unsigned NOT NULL,
  `create_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`bos_id`),
  KEY `bos_user_id` (`bos_user_id`),
  KEY `bos_dept_id` (`bos_dept_id`),
  KEY `create_by` (`create_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_bulk_email_broadcast`
--

DROP TABLE IF EXISTS `cudos_bulk_email_broadcast`;
CREATE TABLE `cudos_bulk_email_broadcast` (
  `beb_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `from` varchar(200) DEFAULT NULL,
  `to` text,
  `subject` varchar(2000) DEFAULT NULL,
  `email_body` text,
  `signature` varchar(2000) DEFAULT NULL,
  `created_date` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `email_status` int(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`beb_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_cie_evaluation_scheme`
--

DROP TABLE IF EXISTS `cudos_cie_evaluation_scheme`;
CREATE TABLE `cudos_cie_evaluation_scheme` (
  `assessment_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `assessment_name` varchar(30) NOT NULL,
  `assessment_mode` tinyint(4) NOT NULL,
  `weightage_in_marks` float NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_assessment_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`assessment_id`),
  KEY `crs_id` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_clo`
--

DROP TABLE IF EXISTS `cudos_clo`;
CREATE TABLE `cudos_clo` (
  `clo_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `clo_statement` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `clo_code` varchar(10) DEFAULT NULL,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `cia_clo_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `mte_clo_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `tee_clo_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `clo_studentthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `justify` varchar(1000) DEFAULT NULL,
  `import_ref_clo_id` mediumint(8) unsigned DEFAULT NULL,
  `status` tinyint(1) DEFAULT '1',
  `term_id` mediumint(8) NOT NULL,
  PRIMARY KEY (`clo_id`),
  KEY `idx_academic_batch_id` (`academic_batch_id`),
  KEY `idx_semester_id` (`semester_id`),
  KEY `idx_crs_id` (`crs_id`),
  KEY `idx_created_by` (`created_by`),
  KEY `idx_modified_by` (`modified_by`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `crs_id` (`crs_id`),
  KEY `modified_by` (`modified_by`),
  KEY `term_id` (`term_id`)
) ENGINE=InnoDB AUTO_INCREMENT=77 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_clo_po_map`
--

DROP TABLE IF EXISTS `cudos_clo_po_map`;
CREATE TABLE `cudos_clo_po_map` (
  `clo_po_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `clo_id` mediumint(8) unsigned NOT NULL,
  `po_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `pi_id` mediumint(8) unsigned DEFAULT NULL,
  `msr_id` mediumint(8) unsigned DEFAULT NULL,
  `map_level` varchar(15) DEFAULT NULL,
  `justification` text,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`clo_po_id`),
  KEY `clo_id` (`clo_id`),
  KEY `po_id` (`po_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `pi_id` (`pi_id`),
  KEY `msr_id` (`msr_id`),
  KEY `crs_id` (`crs_id`)
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_codirectattainment`
--

DROP TABLE IF EXISTS `cudos_codirectattainment`;
CREATE TABLE `cudos_codirectattainment` (
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `clo_statement` text CHARACTER SET utf8,
  `Attainment` double DEFAULT NULL,
  `AttainmentLevel` double DEFAULT NULL
) ENGINE=MyISAM DEFAULT CHARSET=latin1;

-- Definition of table `cudos_coindirectsurveyactivity`
--

DROP TABLE IF EXISTS `cudos_coindirectsurveyactivity`;
CREATE TABLE `cudos_coindirectsurveyactivity` (
  `su_act_ID` int(11) DEFAULT NULL,
  `su_act_per` int(11) DEFAULT NULL,
  `su_act_type` int(11) DEFAULT NULL
) ENGINE=MyISAM DEFAULT CHARSET=latin1;

-- Definition of table `cudos_comment`
--

DROP TABLE IF EXISTS `cudos_comment`;
CREATE TABLE `cudos_comment` (
  `comment_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `entity_id` mediumint(8) unsigned DEFAULT NULL,
  `actual_id` mediumint(8) unsigned DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `cmt_statement` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `status` tinyint(4) DEFAULT NULL,
  `commented_by` mediumint(8) unsigned DEFAULT NULL,
  `in_reply_to` mediumint(8) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`comment_id`),
  KEY `entity_id` (`entity_id`),
  KEY `po_id` (`po_id`),
  KEY `clo_id` (`clo_id`),
  KEY `academic_batch_id` (`academic_batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_companies_list_upload`
--

DROP TABLE IF EXISTS `cudos_companies_list_upload`;
CREATE TABLE `cudos_companies_list_upload` (
  `upload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `company_id` mediumint(8) unsigned NOT NULL,
  `upload_file_name` varchar(260) NOT NULL,
  `upload_desc` varchar(2000) DEFAULT NULL,
  `upload_actual_date` date DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  PRIMARY KEY (`upload_id`),
  KEY `company_id` (`company_id`),
  KEY `created_by` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_companies_visited`
--

DROP TABLE IF EXISTS `cudos_companies_visited`;
CREATE TABLE `cudos_companies_visited` (
  `company_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `company_name` varchar(100) DEFAULT NULL,
  `description` varchar(2000) DEFAULT NULL,
  `collaboration_date` date DEFAULT NULL,
  `sector_type_id` mediumint(8) unsigned NOT NULL,
  `company_type_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`company_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `sector_type_id` (`sector_type_id`),
  KEY `company_type_id` (`company_type_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_companies_visited_upload`
--

DROP TABLE IF EXISTS `cudos_companies_visited_upload`;
CREATE TABLE `cudos_companies_visited_upload` (
  `upload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `company_id` mediumint(8) unsigned NOT NULL,
  `file_name` varchar(260) NOT NULL,
  `description` varchar(2000) DEFAULT NULL,
  `actual_date` date DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  PRIMARY KEY (`upload_id`),
  KEY `company_id` (`company_id`),
  KEY `created_by` (`created_by`),
  KEY `company_id_2` (`company_id`),
  KEY `created_by_2` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_conferences`
--

DROP TABLE IF EXISTS `cudos_conferences`;
CREATE TABLE `cudos_conferences` (
  `conference_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `semester_id` mediumint(8) NOT NULL,
  `title` varchar(5000) DEFAULT NULL,
  `co_authors` varchar(5000) DEFAULT NULL,
  `conference_name` varchar(5000) DEFAULT NULL,
  `organized_by` varchar(50) DEFAULT NULL,
  `organized_date` date NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`conference_id`),
  KEY `conferences_ibfk_2` (`dept_id`),
  KEY `conferences_ibfk_3` (`pgm_id`),
  KEY `conferences_ibfk_4` (`academic_batch_id`),
  KEY `conferences_ibfk_5` (`semester_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_consultancy_projects`
--

DROP TABLE IF EXISTS `cudos_consultancy_projects`;
CREATE TABLE `cudos_consultancy_projects` (
  `c_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `project_code` varchar(5000) NOT NULL,
  `project_title` varchar(5000) NOT NULL,
  `client` varchar(5000) NOT NULL,
  `user_role` mediumint(8) unsigned NOT NULL,
  `consultant` varchar(5000) NOT NULL,
  `co_consultant` varchar(5000) DEFAULT NULL,
  `amount` decimal(19,2) unsigned NOT NULL,
  `abstract` varchar(5000) NOT NULL,
  `status` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  `year` date DEFAULT NULL,
  `completion_year` date DEFAULT NULL,
  PRIMARY KEY (`c_id`),
  KEY `user_id` (`user_id`,`status`),
  KEY `status` (`status`),
  KEY `user_role` (`user_role`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_contact_support`
--

DROP TABLE IF EXISTS `cudos_contact_support`;
CREATE TABLE `cudos_contact_support` (
  `cs_id` mediumint(9) unsigned NOT NULL AUTO_INCREMENT,
  `to` varchar(100) DEFAULT NULL,
  `from` varchar(100) DEFAULT NULL,
  `subject` varchar(1000) DEFAULT NULL,
  `body` varchar(2000) DEFAULT NULL,
  `contact_number` varchar(100) DEFAULT NULL,
  `mail` varchar(100) DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  PRIMARY KEY (`cs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `crs_domain_id` (`crs_domain_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_course_clo_approver`
--

DROP TABLE IF EXISTS `cudos_course_clo_approver`;
CREATE TABLE `cudos_course_clo_approver` (
  `aid` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `terms_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `approver_id` mediumint(8) unsigned DEFAULT NULL,
  `last_date` date DEFAULT NULL,
  `dept_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `entity_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`aid`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `terms_id` (`terms_id`),
  KEY `crs_id` (`crs_id`),
  KEY `approver_id` (`approver_id`),
  KEY `dept_id` (`dept_id`),
  KEY `created_by` (`created_by`,`modified_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_course_clo_owner`
--

DROP TABLE IF EXISTS `cudos_course_clo_owner`;
CREATE TABLE `cudos_course_clo_owner` (
  `oid` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `clo_owner_id` int(10) unsigned DEFAULT NULL,
  `dept_id` int(10) unsigned NOT NULL,
  `last_date` date DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `mte_finalize_flag` tinyint(4) DEFAULT NULL,
  PRIMARY KEY (`oid`),
  KEY `idx_academic_batch_id` (`academic_batch_id`),
  KEY `idx_semester_id` (`semester_id`),
  KEY `idx_crs_id` (`crs_id`),
  KEY `idx_clo_owner_id` (`clo_owner_id`),
  KEY `idx_dept_id` (`dept_id`),
  KEY `idx_created_by` (`created_by`),
  KEY `idx_modified_by` (`modified_by`),
  KEY `clo_owner_id` (`clo_owner_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `created_by` (`created_by`),
  KEY `crs_id` (`crs_id`),
  KEY `dept_id` (`dept_id`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_course_clo_validator`
--

DROP TABLE IF EXISTS `cudos_course_clo_validator`;
CREATE TABLE `cudos_course_clo_validator` (
  `vid` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `validator_id` int(10) unsigned DEFAULT NULL,
  `last_date` date NOT NULL,
  `dept_id` int(10) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `term_id` mediumint(8) NOT NULL,
  PRIMARY KEY (`vid`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `validator_id` (`validator_id`),
  KEY `dept_id` (`dept_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `term_id` (`term_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_course_completed`
--

DROP TABLE IF EXISTS `cudos_course_completed`;
CREATE TABLE `cudos_course_completed` (
  `course_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `course_title` varchar(45) NOT NULL,
  `from_date` date NOT NULL,
  `to_date` date NOT NULL,
  `duration` varchar(45) NOT NULL,
  `platform` varchar(45) NOT NULL,
  `created_by` varchar(45) NOT NULL,
  `created_date` date NOT NULL,
  PRIMARY KEY (`course_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_course_domain`
--

DROP TABLE IF EXISTS `cudos_course_domain`;
CREATE TABLE `cudos_course_domain` (
  `crs_domain_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` int(10) unsigned NOT NULL,
  `crs_domain_name` varchar(50) CHARACTER SET utf8 NOT NULL,
  `crs_domain_description` text CHARACTER SET utf8 NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`crs_domain_id`),
  KEY `dept_id` (`dept_id`),
  KEY `modified_by` (`modified_by`),
  KEY `created_by` (`created_by`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_course_po_map`
--

DROP TABLE IF EXISTS `cudos_course_po_map`;
CREATE TABLE `cudos_course_po_map` (
  `cp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `semester_id` mediumint(8) NOT NULL,
  `po_id` mediumint(8) unsigned NOT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `map_level` varchar(15) DEFAULT NULL,
  `justification` text,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`cp_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `po_id` (`po_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_course_type`
--

DROP TABLE IF EXISTS `cudos_course_type`;
CREATE TABLE `cudos_course_type` (
  `crs_type_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `core_crs_flag` tinyint(1) unsigned DEFAULT '0',
  `elective_crs_flag` tinyint(1) unsigned DEFAULT '0',
  `crclm_component_id` mediumint(8) DEFAULT NULL,
  `crs_type_name` varchar(100) DEFAULT NULL,
  `crs_type_description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `crs_type_cie` mediumint(2) unsigned DEFAULT NULL,
  `crs_type_see` mediumint(2) unsigned DEFAULT NULL,
  `crs_import_flag` tinyint(1) NOT NULL DEFAULT '1',
  `crs_type_cieoccassions` mediumint(2) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`crs_type_id`),
  UNIQUE KEY `crs_type_name` (`crs_type_name`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_course_type_weightage`
--

DROP TABLE IF EXISTS `cudos_course_type_weightage`;
CREATE TABLE `cudos_course_type_weightage` (
  `course_type_weightage_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgm_id` int(10) unsigned NOT NULL,
  `course_type_id` int(10) unsigned NOT NULL,
  `cia_weightage` mediumint(8) NOT NULL,
  `tee_weightage` mediumint(8) NOT NULL,
  `cia_occasion` mediumint(8) NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`course_type_weightage_id`),
  KEY `idx_course_type_id` (`course_type_id`),
  KEY `idx_pgm_id` (`pgm_id`),
  KEY `idx_created_by` (`created_by`),
  KEY `idx_modified_by` (`modified_by`),
  KEY `course_type_id` (`course_type_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `pgm_id` (`pgm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_course_unitization`
--

DROP TABLE IF EXISTS `cudos_course_unitization`;
CREATE TABLE `cudos_course_unitization` (
  `crs_unitization_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `t_unit_id` mediumint(8) unsigned NOT NULL,
  `topic_id` mediumint(8) unsigned NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `no_of_questions` float(8,2) DEFAULT NULL,
  `assessment_id` mediumint(8) NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`crs_unitization_id`),
  KEY `t_unit_id` (`t_unit_id`),
  KEY `topic_id` (`topic_id`),
  KEY `crs_id` (`crs_id`),
  KEY `assessment_id` (`assessment_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_crclm_component`
--

DROP TABLE IF EXISTS `cudos_crclm_component`;
CREATE TABLE `cudos_crclm_component` (
  `cc_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `crclm_component_name` varchar(100) DEFAULT NULL,
  `crclm_comp_alias_name` varchar(100) DEFAULT NULL,
  `crclm_component_desc` varchar(2000) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`cc_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_crclm_crs_type_map`
--

DROP TABLE IF EXISTS `cudos_crclm_crs_type_map`;
CREATE TABLE `cudos_crclm_crs_type_map` (
  `crclm_crs_type_map_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `course_type_id` int(10) unsigned NOT NULL,
  `cia_weightage` mediumint(8) NOT NULL,
  `tee_weightage` mediumint(8) NOT NULL,
  `cia_occasion` mediumint(8) NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`crclm_crs_type_map_id`),
  KEY `idx_course_type_id` (`course_type_id`),
  KEY `idx_crclm_id` (`academic_batch_id`),
  KEY `idx_created_by` (`created_by`),
  KEY `idx_modified_by` (`modified_by`),
  KEY `course_type_id` (`course_type_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_crclm_stud_graduate`
--

DROP TABLE IF EXISTS `cudos_crclm_stud_graduate`;
CREATE TABLE `cudos_crclm_stud_graduate` (
  `grad_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `grad_year` float unsigned DEFAULT '0',
  `num_stud` mediumint(8) unsigned DEFAULT '0',
  `without_backlog` mediumint(8) unsigned DEFAULT '0',
  `mean_grade` float unsigned DEFAULT '0',
  `successful_stud` mediumint(8) unsigned NOT NULL DEFAULT '0',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`grad_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_crclm_stud_intake`
--

DROP TABLE IF EXISTS `cudos_crclm_stud_intake`;
CREATE TABLE `cudos_crclm_stud_intake` (
  `intake_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `stud_intake` mediumint(8) unsigned DEFAULT '0',
  `stud_admitted` mediumint(8) unsigned DEFAULT '0',
  `stud_migrated_other_pgm` mediumint(8) unsigned DEFAULT '0',
  `stud_migrated_this_pgm` mediumint(8) unsigned DEFAULT '0',
  `stud_lateral` mediumint(8) unsigned DEFAULT '0',
  `stud_division` mediumint(8) unsigned DEFAULT '0',
  `rank_from` mediumint(8) unsigned DEFAULT NULL,
  `rank_to` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `stud_admitted_counselling` mediumint(8) unsigned DEFAULT '0',
  `stud_admitted_quota` mediumint(8) unsigned DEFAULT '0',
  `stud_ug_first_year` mediumint(8) unsigned DEFAULT '0',
  `within_state_m` mediumint(8) unsigned DEFAULT '0',
  `within_state_f` mediumint(8) unsigned DEFAULT '0',
  `outside_state_m` mediumint(8) unsigned DEFAULT '0',
  `outside_state_f` mediumint(8) unsigned DEFAULT '0',
  `other_country_m` mediumint(8) unsigned DEFAULT '0',
  `other_country_f` mediumint(8) unsigned DEFAULT '0',
  `management_stream_m` mediumint(8) unsigned DEFAULT '0',
  `management_stream_f` mediumint(8) unsigned DEFAULT '0',
  `other_stream_m` mediumint(8) unsigned DEFAULT '0',
  `other_stream_f` mediumint(8) unsigned DEFAULT '0',
  `fresher_m` mediumint(8) unsigned DEFAULT '0',
  `fresher_f` mediumint(8) unsigned DEFAULT '0',
  `experienced_m` mediumint(8) unsigned DEFAULT '0',
  `experienced_f` mediumint(8) unsigned DEFAULT '0',
  `all_supnumqota_count` int(11) DEFAULT '0',
  `stud_admitted_2yr` mediumint(8) unsigned DEFAULT '0',
  `stud_admitted_3yr` mediumint(8) unsigned DEFAULT '0',
  `stud_admitted_4yr` mediumint(8) unsigned DEFAULT '0',
  `stud_exit_after_1yr` mediumint(8) unsigned DEFAULT '0',
  `stud_exit_after_2yr` mediumint(8) unsigned DEFAULT '0',
  `stud_exit_after_3yr` mediumint(8) unsigned DEFAULT '0',
  PRIMARY KEY (`intake_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_crclm_stud_placement`
--

DROP TABLE IF EXISTS `cudos_crclm_stud_placement`;
CREATE TABLE `cudos_crclm_stud_placement` (
  `plcmt_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `stud_companies` mediumint(8) unsigned DEFAULT '0',
  `stud_higher_studies` mediumint(8) unsigned DEFAULT '0',
  `stud_entrepreneur` mediumint(8) unsigned DEFAULT '0',
  `stud_salary` float unsigned DEFAULT '0',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`plcmt_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_dashboard`
--

DROP TABLE IF EXISTS `cudos_dashboard`;
CREATE TABLE `cudos_dashboard` (
  `dashboard_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `entity_id` mediumint(8) unsigned NOT NULL,
  `particular_id` mediumint(8) unsigned DEFAULT NULL,
  `sender_id` int(10) unsigned NOT NULL,
  `receiver_id` int(10) unsigned NOT NULL,
  `url` varchar(500) NOT NULL,
  `description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `state` int(8) NOT NULL,
  `status` mediumint(1) unsigned DEFAULT NULL,
  `action_date` date DEFAULT NULL,
  `action_by` int(10) unsigned DEFAULT NULL,
  PRIMARY KEY (`dashboard_id`),
  KEY `idx_state` (`state`),
  KEY `idx_entity_id` (`entity_id`),
  KEY `idx_academic_batch_id` (`academic_batch_id`),
  KEY `idx_sender_id` (`sender_id`),
  KEY `idx_receiver_id` (`receiver_id`),
  KEY `idx_action_by` (`action_by`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `dashboard_ibfk_9` (`action_by`),
  KEY `entity_id` (`entity_id`),
  KEY `receiver_id` (`receiver_id`),
  KEY `sender_id` (`sender_id`),
  KEY `state` (`state`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_delivery_method`
--

DROP TABLE IF EXISTS `cudos_delivery_method`;
CREATE TABLE `cudos_delivery_method` (
  `delivery_mtd_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `delivery_mtd_name` varchar(800) NOT NULL,
  `delivery_mtd_desc` varchar(2000) DEFAULT NULL,
  `status` int(11) NOT NULL DEFAULT '1',
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`delivery_mtd_id`),
  KEY `idx_created_by` (`created_by`),
  KEY `idx_modified_by` (`modified_by`),
  KEY `created_by` (`created_by`,`modified_by`,`created_date`,`modified_date`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=latin1;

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
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_dept_mission_element_map`
--

DROP TABLE IF EXISTS `cudos_dept_mission_element_map`;
CREATE TABLE `cudos_dept_mission_element_map` (
  `dept_me_map_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `dept_id` int(10) unsigned NOT NULL,
  `map_id` mediumint(8) NOT NULL,
  `dept_me` text CHARACTER SET utf8,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`dept_me_map_id`),
  KEY `dept_id` (`dept_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_dept_mission_map`
--

DROP TABLE IF EXISTS `cudos_dept_mission_map`;
CREATE TABLE `cudos_dept_mission_map` (
  `map_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `dept_id` int(10) unsigned NOT NULL,
  `dept_mission` text CHARACTER SET utf8,
  `dept_vision` text CHARACTER SET utf8,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `year` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`map_id`),
  KEY `dept_id` (`dept_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `clo_id` (`clo_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  `crclm_name` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`distribute_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `new_crs_id` (`new_crs_id`),
  KEY `created_by` (`created_by`),
  KEY `distribute_crs_data_ibfk_3` (`academic_batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_dlvry_dashboard`
--

DROP TABLE IF EXISTS `cudos_dlvry_dashboard`;
CREATE TABLE `cudos_dlvry_dashboard` (
  `dlvry_dashboard_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `semester_id` mediumint(8) NOT NULL,
  `crs_id` mediumint(8) unsigned NOT NULL,
  `section_id` mediumint(8) unsigned NOT NULL,
  `entity_id` mediumint(8) unsigned NOT NULL,
  `particular_id` mediumint(8) unsigned DEFAULT NULL,
  `sender_id` mediumint(8) unsigned NOT NULL,
  `receiver_id` mediumint(8) unsigned NOT NULL,
  `is_student` tinyint(2) DEFAULT NULL,
  `url` varchar(500) NOT NULL,
  `description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `state` int(8) NOT NULL,
  `status` mediumint(1) unsigned DEFAULT NULL,
  `action_date` date DEFAULT NULL,
  `action_by` mediumint(5) unsigned DEFAULT NULL,
  PRIMARY KEY (`dlvry_dashboard_id`),
  KEY `state` (`state`),
  KEY `entity_id` (`entity_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_email_template`
--

DROP TABLE IF EXISTS `cudos_email_template`;
CREATE TABLE `cudos_email_template` (
  `template_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `entity_id` mediumint(8) unsigned NOT NULL,
  `particular_id` mediumint(8) unsigned DEFAULT NULL,
  `state_id` int(8) NOT NULL,
  `subject` varchar(200) CHARACTER SET utf8 NOT NULL,
  `opening` varchar(30) CHARACTER SET utf8 NOT NULL,
  `body` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `links` varchar(255) CHARACTER SET utf8 NOT NULL,
  `footer` varchar(30) CHARACTER SET utf8 NOT NULL,
  `signature` varchar(255) CHARACTER SET utf8 NOT NULL,
  `created_by` mediumint(8) unsigned NOT NULL,
  `modified_by` mediumint(8) unsigned NOT NULL,
  `created_date` date NOT NULL,
  `modified_date` date NOT NULL,
  PRIMARY KEY (`template_id`),
  KEY `entity_id` (`entity_id`),
  KEY `state_id` (`state_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_entity`
--

DROP TABLE IF EXISTS `cudos_entity`;
CREATE TABLE `cudos_entity` (
  `entity_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `entity_name` varchar(50) CHARACTER SET utf8 NOT NULL,
  `alias_entity_name` varchar(60) CHARACTER SET utf8 NOT NULL,
  `order_by` mediumint(8) unsigned DEFAULT NULL,
  `display` mediumint(8) DEFAULT NULL,
  `help_display` mediumint(8) NOT NULL,
  `history_display` mediumint(8) unsigned DEFAULT NULL,
  `import_display` tinyint(2) DEFAULT NULL,
  `import_dipendency` tinyint(2) DEFAULT NULL,
  `qpf_config` mediumint(8) DEFAULT NULL,
  `qpf_config_orderby` mediumint(8) DEFAULT NULL,
  `skip_approval` tinyint(2) unsigned DEFAULT '0',
  `skip_review` tinyint(2) unsigned DEFAULT '0',
  `created_by` int(10) unsigned NOT NULL,
  `modified_by` int(10) unsigned NOT NULL,
  `created_date` date NOT NULL,
  `modified_date` date NOT NULL,
  `synch_entity` tinyint(2) unsigned DEFAULT '0',
  `synch_entity_order` tinyint(2) unsigned DEFAULT '0',
  PRIMARY KEY (`entity_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_entity_delete_audit_trial`
--

DROP TABLE IF EXISTS `cudos_entity_delete_audit_trial`;
CREATE TABLE `cudos_entity_delete_audit_trial` (
  `audit_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(11) NOT NULL,
  `entity` varchar(45) NOT NULL,
  `ip_address` varchar(75) DEFAULT NULL,
  `unique_column` varchar(75) DEFAULT NULL,
  `column_name` varchar(75) NOT NULL,
  `deleted_by` int(11) unsigned DEFAULT NULL,
  `deleted_date` datetime DEFAULT NULL,
  `unique_id` int(11) unsigned NOT NULL,
  PRIMARY KEY (`audit_id`),
  KEY `IDX_Entity` (`entity`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_entity_update_audit_trial`
--

DROP TABLE IF EXISTS `cudos_entity_update_audit_trial`;
CREATE TABLE `cudos_entity_update_audit_trial` (
  `audit_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(11) NOT NULL,
  `entity` varchar(45) NOT NULL,
  `unique_column` varchar(75) DEFAULT NULL,
  `column_name` varchar(75) NOT NULL,
  `prev_value` text,
  `changed_value` text,
  `changed_by` int(11) unsigned DEFAULT NULL,
  `changed_date` datetime DEFAULT NULL,
  `unique_id` int(11) unsigned NOT NULL,
  PRIMARY KEY (`audit_id`),
  KEY `IDX_Entity_uniqueid` (`entity`,`unique_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_equipment`
--

DROP TABLE IF EXISTS `cudos_equipment`;
CREATE TABLE `cudos_equipment` (
  `equipment_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `equipment_at` varchar(200) NOT NULL,
  `equipment_name` varchar(200) NOT NULL,
  `make_model` varchar(200) NOT NULL,
  `sop_name_code` varchar(200) NOT NULL,
  `sop` varchar(200) DEFAULT NULL,
  `log_book` varchar(200) DEFAULT NULL,
  `purchase_date` date DEFAULT NULL,
  `price` mediumint(8) DEFAULT NULL,
  `remarks` varchar(2000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`equipment_id`),
  KEY `dept_id` (`dept_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_date` (`modified_date`),
  KEY `equipment_ibfk_3` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_error_info`
--

DROP TABLE IF EXISTS `cudos_error_info`;
CREATE TABLE `cudos_error_info` (
  `error_desc` varchar(100) NOT NULL,
  `insertion_date` date NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_extra_curricular_activity_upload`
--

DROP TABLE IF EXISTS `cudos_extra_curricular_activity_upload`;
CREATE TABLE `cudos_extra_curricular_activity_upload` (
  `upload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `po_extca_id` mediumint(8) unsigned NOT NULL,
  `upload_file_name` varchar(260) NOT NULL,
  `upload_desc` varchar(2000) DEFAULT NULL,
  `upload_actual_date` date DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  PRIMARY KEY (`upload_id`),
  KEY `po_extca_id` (`po_extca_id`),
  KEY `created_by` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_facilities_adequate`
--

DROP TABLE IF EXISTS `cudos_facilities_adequate`;
CREATE TABLE `cudos_facilities_adequate` (
  `fa_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `lab_name` varchar(5000) NOT NULL,
  `no_of_stud` mediumint(8) unsigned NOT NULL,
  `equipment_name` varchar(5000) NOT NULL,
  `utilization_status` varchar(5000) NOT NULL,
  `technical_staff_name` varchar(5000) NOT NULL,
  `designation` varchar(5000) NOT NULL,
  `qualification` varchar(5000) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`fa_id`),
  KEY `facilities_adequate_ibfk_1` (`dept_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_faculty_phd_guidance`
--

DROP TABLE IF EXISTS `cudos_faculty_phd_guidance`;
CREATE TABLE `cudos_faculty_phd_guidance` (
  `g_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `guided_faculty` mediumint(8) unsigned NOT NULL,
  `year` date DEFAULT NULL,
  `candidate_name` varchar(500) NOT NULL,
  `university_name` varchar(1000) NOT NULL,
  `phd_topic` varchar(1000) NOT NULL,
  `status` mediumint(8) unsigned NOT NULL DEFAULT '583',
  PRIMARY KEY (`g_id`),
  KEY `guided_faculty` (`guided_faculty`),
  KEY `status_fk_1` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_faculty_teaching_workload`
--

DROP TABLE IF EXISTS `cudos_faculty_teaching_workload`;
CREATE TABLE `cudos_faculty_teaching_workload` (
  `person_name` varchar(100) NOT NULL,
  `designation` varchar(50) NOT NULL,
  `organisation` varchar(100) NOT NULL,
  `crs_name` varchar(100) NOT NULL,
  `faculty_type` varchar(255) NOT NULL,
  `hrs_handled` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_failed_login`
--

DROP TABLE IF EXISTS `cudos_failed_login`;
CREATE TABLE `cudos_failed_login` (
  `fl_id` int(11) NOT NULL AUTO_INCREMENT,
  `user_name` varchar(100) DEFAULT NULL,
  `ip_address` varchar(255) NOT NULL,
  `date` datetime NOT NULL,
  PRIMARY KEY (`fl_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_fc_econtent_certification`
--

DROP TABLE IF EXISTS `cudos_fc_econtent_certification`;
CREATE TABLE `cudos_fc_econtent_certification` (
  `fec_id` int(11) NOT NULL AUTO_INCREMENT,
  `econtent_type` varchar(255) DEFAULT NULL,
  `econtent_crs_dev` varchar(255) DEFAULT NULL,
  `econtent_crs_passed` varchar(255) DEFAULT NULL,
  `econtent_crs_offered` varchar(255) DEFAULT NULL,
  `grade_obtained` varchar(10) DEFAULT NULL,
  `econtent_dev_cert_flag` tinyint(1) DEFAULT NULL,
  `ass_year` date DEFAULT NULL,
  `user_id` varchar(20) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`fec_id`),
  KEY `user_id` (`user_id`)
) ENGINE=MyISAM AUTO_INCREMENT=63 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_fc_intrn_train_collab_industry`
--

DROP TABLE IF EXISTS `cudos_fc_intrn_train_collab_industry`;
CREATE TABLE `cudos_fc_intrn_train_collab_industry` (
  `fc_itci_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `user_itci_name` varchar(5000) NOT NULL,
  `user_itci_comp_place` varchar(5000) NOT NULL,
  `outcome_itci` varchar(5000) NOT NULL,
  `duration` mediumint(8) NOT NULL,
  `duration_unit` mediumint(8) unsigned DEFAULT NULL,
  `ass_year` date NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`fc_itci_id`),
  KEY `user_id` (`user_id`),
  KEY `duration_unit` (`duration_unit`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_fc_stud_innovative_projects`
--

DROP TABLE IF EXISTS `cudos_fc_stud_innovative_projects`;
CREATE TABLE `cudos_fc_stud_innovative_projects` (
  `fcsip_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `event_name` varchar(5000) NOT NULL,
  `date_of_event` date NOT NULL,
  `place_of_event` varchar(5000) NOT NULL,
  `website` varchar(5000) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`fcsip_id`),
  KEY `user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_fdp_sttp_events`
--

DROP TABLE IF EXISTS `cudos_fdp_sttp_events`;
CREATE TABLE `cudos_fdp_sttp_events` (
  `event_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `semester_id` mediumint(8) NOT NULL,
  `event_type` mediumint(8) unsigned NOT NULL,
  `program_name` varchar(500) NOT NULL,
  `program_date` date DEFAULT NULL,
  `duration` mediumint(8) unsigned NOT NULL,
  `speaker_name_details` varchar(2000) DEFAULT NULL,
  `people_attended` mediumint(8) unsigned NOT NULL DEFAULT '0',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`event_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_forgot_password_expiry`
--

DROP TABLE IF EXISTS `cudos_forgot_password_expiry`;
CREATE TABLE `cudos_forgot_password_expiry` (
  `fpe_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `created_time` varchar(200) NOT NULL,
  `reset_status` mediumint(8) unsigned DEFAULT '1',
  `link_status` mediumint(8) unsigned DEFAULT '1',
  PRIMARY KEY (`fpe_id`),
  KEY `forgot_password_expiry_ibfk_1` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_ga_po_map`
--

DROP TABLE IF EXISTS `cudos_ga_po_map`;
CREATE TABLE `cudos_ga_po_map` (
  `ga_po_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `ga_id` mediumint(8) DEFAULT NULL,
  `po_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `map_level` mediumint(8) NOT NULL,
  `justification` text,
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`ga_po_id`),
  KEY `ga_id` (`ga_id`),
  KEY `po_id` (`po_id`),
  KEY `academic_batch_id` (`academic_batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_graduate_attributes`
--

DROP TABLE IF EXISTS `cudos_graduate_attributes`;
CREATE TABLE `cudos_graduate_attributes` (
  `ga_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgmtype_id` int(10) unsigned DEFAULT NULL,
  `ga_reference` mediumint(8) unsigned NOT NULL,
  `ga_statement` varchar(800) NOT NULL,
  `ga_description` varchar(2000) NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`ga_id`),
  KEY `idx_pgmtype_id` (`pgmtype_id`),
  KEY `pgmtype_id` (`pgmtype_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_groups`
--

DROP TABLE IF EXISTS `cudos_groups`;
CREATE TABLE `cudos_groups` (
  `id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `name` varchar(50) NOT NULL,
  `alias` varchar(50) NOT NULL,
  `description` varchar(500) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_help_content`
--

DROP TABLE IF EXISTS `cudos_help_content`;
CREATE TABLE `cudos_help_content` (
  `serial_no` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `entity_id` mediumint(8) unsigned NOT NULL,
  `entity_data` varchar(200) NOT NULL,
  `help_desc` longtext CHARACTER SET utf8 NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`serial_no`),
  KEY `entity_id` (`entity_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_help_detail_faqs`
--

DROP TABLE IF EXISTS `cudos_help_detail_faqs`;
CREATE TABLE `cudos_help_detail_faqs` (
  `hdf_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `help_detail_id` int(10) unsigned NOT NULL,
  `help_faq_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`hdf_id`),
  KEY `FK_help_detail_faqs_1` (`help_detail_id`),
  KEY `FK_help_detail_faqs_2` (`help_faq_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_help_detail_links`
--

DROP TABLE IF EXISTS `cudos_help_detail_links`;
CREATE TABLE `cudos_help_detail_links` (
  `hdl_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `help_detail_id` int(10) unsigned NOT NULL,
  `help_link_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`hdl_id`),
  KEY `FK_help_detail_links_1` (`help_detail_id`),
  KEY `FK_help_detail_links_2` (`help_link_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_help_detail_topics`
--

DROP TABLE IF EXISTS `cudos_help_detail_topics`;
CREATE TABLE `cudos_help_detail_topics` (
  `hdt_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `help_topic_id` int(10) unsigned NOT NULL,
  `help_detail_id` int(10) unsigned NOT NULL,
  PRIMARY KEY (`hdt_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_help_details`
--

DROP TABLE IF EXISTS `cudos_help_details`;
CREATE TABLE `cudos_help_details` (
  `help_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `help_title` varchar(45) NOT NULL,
  `help_code` varchar(45) NOT NULL,
  `help_description` text NOT NULL,
  `help_status` tinyint(3) unsigned NOT NULL DEFAULT '1',
  `draft_version` tinyint(3) unsigned NOT NULL DEFAULT '0',
  `help_order` tinyint(3) unsigned NOT NULL DEFAULT '0',
  PRIMARY KEY (`help_id`),
  UNIQUE KEY `unique` (`help_code`,`draft_version`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_help_faqs`
--

DROP TABLE IF EXISTS `cudos_help_faqs`;
CREATE TABLE `cudos_help_faqs` (
  `help_faq_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `help_faq_question` varchar(256) NOT NULL,
  `help_faq_answer` text NOT NULL,
  `faq_flag` tinyint(3) unsigned NOT NULL,
  PRIMARY KEY (`help_faq_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_help_links`
--

DROP TABLE IF EXISTS `cudos_help_links`;
CREATE TABLE `cudos_help_links` (
  `help_link_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `link_title` varchar(256) NOT NULL,
  `link_reference` varchar(512) NOT NULL,
  PRIMARY KEY (`help_link_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_help_topics`
--

DROP TABLE IF EXISTS `cudos_help_topics`;
CREATE TABLE `cudos_help_topics` (
  `topic_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `topic_title` varchar(256) NOT NULL,
  `topic_desc` text NOT NULL,
  PRIMARY KEY (`topic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_imported_student_assessment`
--

DROP TABLE IF EXISTS `cudos_imported_student_assessment`;
CREATE TABLE `cudos_imported_student_assessment` (
  `assessment_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `qp_mq_id` mediumint(8) unsigned NOT NULL,
  `roll_number` varchar(200) DEFAULT NULL,
  `student_name` varchar(100) CHARACTER SET latin1 DEFAULT NULL,
  `student_usn` varchar(50) CHARACTER SET latin1 DEFAULT NULL,
  `total_marks` float unsigned DEFAULT NULL,
  `qp_mq_code` varchar(50) CHARACTER SET latin1 DEFAULT NULL,
  `qp_subq_code` varchar(50) CHARACTER SET latin1 DEFAULT NULL,
  `secured_marks` float(8,2) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `status_flag` int(10) unsigned DEFAULT '1',
  `crclm_name` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`assessment_id`),
  KEY `qp_mq_id` (`qp_mq_id`),
  KEY `imported_student_assessment_ibfk_2` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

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
  KEY `entity_id` (`entity_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_indirect_attainment_level_crclm_po`
--

DROP TABLE IF EXISTS `cudos_indirect_attainment_level_crclm_po`;
CREATE TABLE `cudos_indirect_attainment_level_crclm_po` (
  `indirect_level_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(11) unsigned DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `attainment_level_name` varchar(255) DEFAULT NULL,
  `attainment_level_name_alias` varchar(255) DEFAULT NULL,
  `attainment_level_value` int(11) DEFAULT NULL,
  `conditional_opr` varchar(4) DEFAULT NULL,
  `indirect_percentage` mediumint(8) unsigned DEFAULT NULL,
  `justify` varchar(2000) DEFAULT NULL,
  `created_by` int(11) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(11) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `assess_level_name_alias` varchar(50) DEFAULT NULL,
  `assess_level_value` mediumint(8) unsigned DEFAULT NULL,
  `assess_level_name` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`indirect_level_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `po_id` (`po_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `indirect_attainment_level_crclm_po_ibfk_2` (`po_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_internship`
--

DROP TABLE IF EXISTS `cudos_internship`;
CREATE TABLE `cudos_internship` (
  `intrshp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `title` varchar(100) DEFAULT NULL,
  `batch_members` varchar(1000) DEFAULT NULL,
  `guide_id` mediumint(8) unsigned DEFAULT NULL,
  `location` varchar(100) DEFAULT NULL,
  `stipend` decimal(10,2) unsigned DEFAULT '0.00',
  `cut_off_percent` float unsigned DEFAULT '0',
  `company_id` mediumint(8) unsigned NOT NULL,
  `intrshp_type` mediumint(8) unsigned NOT NULL,
  `from_duration` date DEFAULT NULL,
  `to_duration` date DEFAULT NULL,
  `status` mediumint(8) unsigned NOT NULL,
  `description` varchar(2000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`intrshp_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `guide_id` (`guide_id`),
  KEY `company_id` (`company_id`),
  KEY `intrshp_type` (`intrshp_type`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_internship_upload`
--

DROP TABLE IF EXISTS `cudos_internship_upload`;
CREATE TABLE `cudos_internship_upload` (
  `upload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `intrshp_id` mediumint(8) unsigned NOT NULL,
  `file_name` varchar(260) NOT NULL,
  `description` varchar(2000) DEFAULT NULL,
  `actual_date` date DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  PRIMARY KEY (`upload_id`),
  KEY `intrshp_id` (`intrshp_id`),
  KEY `created_by` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lab_research`
--

DROP TABLE IF EXISTS `cudos_lab_research`;
CREATE TABLE `cudos_lab_research` (
  `lr_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `lab_name` varchar(5000) NOT NULL,
  `description` varchar(5000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`lr_id`),
  KEY `lab_research_ibfk_1` (`dept_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_laboratory`
--

DROP TABLE IF EXISTS `cudos_laboratory`;
CREATE TABLE `cudos_laboratory` (
  `lab_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `lab_description` varchar(2000) NOT NULL,
  `batch_size` mediumint(8) unsigned NOT NULL,
  `manual_availabitity` varchar(200) NOT NULL,
  `instrument_quality` varchar(200) DEFAULT NULL,
  `safety_measures` varchar(2000) DEFAULT NULL,
  `remarks` varchar(2000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`lab_id`),
  KEY `dept_id` (`dept_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_date` (`modified_date`),
  KEY `laboratory_ibfk_3` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_assignment_bloom_mapping`
--

DROP TABLE IF EXISTS `cudos_lms_assignment_bloom_mapping`;
CREATE TABLE `cudos_lms_assignment_bloom_mapping` (
  `map_assignment_bloom_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `lms_assignment_id` mediumint(11) unsigned NOT NULL,
  `bloom_id` int(11) unsigned NOT NULL,
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`map_assignment_bloom_id`),
  KEY `FK_lms_assignment_bloom_mapping_1` (`lms_assignment_id`)
) ENGINE=MyISAM AUTO_INCREMENT=9 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_assignment_clo_mapping`
--

DROP TABLE IF EXISTS `cudos_lms_assignment_clo_mapping`;
CREATE TABLE `cudos_lms_assignment_clo_mapping` (
  `map_assignment_clo_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `lms_assignment_id` mediumint(11) unsigned NOT NULL,
  `clo_id` int(11) unsigned NOT NULL,
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`map_assignment_clo_id`),
  KEY `FK_lms_assignment_clo_mapping_1` (`lms_assignment_id`)
) ENGINE=MyISAM AUTO_INCREMENT=12 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_attendance_type_map`
--

DROP TABLE IF EXISTS `cudos_lms_attendance_type_map`;
CREATE TABLE `cudos_lms_attendance_type_map` (
  `a_type_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `a_type_id` int(11) unsigned DEFAULT NULL,
  `type_acronym` varchar(100) DEFAULT NULL,
  `variable_name` varchar(100) DEFAULT NULL,
  `variable_value` varchar(20) DEFAULT NULL,
  `created_by` int(11) DEFAULT NULL,
  `created_date` varchar(45) DEFAULT NULL,
  `modified_by` int(11) DEFAULT NULL,
  `modified_date` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`a_type_map_id`),
  KEY `lms_attendance_type_map_1` (`a_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_attendance_type_master`
--

DROP TABLE IF EXISTS `cudos_lms_attendance_type_master`;
CREATE TABLE `cudos_lms_attendance_type_master` (
  `a_type_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `type_name` varchar(500) DEFAULT NULL,
  `created_by` int(11) DEFAULT NULL,
  `created_date` varchar(45) DEFAULT NULL,
  `modified_by` int(11) DEFAULT NULL,
  `modified_date` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`a_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_config_type`
--

DROP TABLE IF EXISTS `cudos_lms_config_type`;
CREATE TABLE `cudos_lms_config_type` (
  `config_type_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `config_type_name` varchar(100) NOT NULL,
  `min_mentees` mediumint(8) NOT NULL,
  `max_mentees` mediumint(8) NOT NULL,
  `allow_mentee_rating` tinyint(1) DEFAULT '0',
  `rating_type_id` mediumint(8) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`config_type_id`),
  KEY `rating_type_id` (`rating_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_crclm_term_crs_structure`
--

DROP TABLE IF EXISTS `cudos_lms_crclm_term_crs_structure`;
CREATE TABLE `cudos_lms_crclm_term_crs_structure` (
  `ctcs_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `term_id` mediumint(8) NOT NULL,
  `crs_type_id` mediumint(8) unsigned NOT NULL,
  `crs_type_total` decimal(3,1) DEFAULT NULL,
  `stud_min_crs_enroll` decimal(3,1) DEFAULT NULL,
  `stud_max_crs_enroll` decimal(3,1) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`ctcs_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `term_id` (`term_id`),
  KEY `crs_type_id` (`crs_type_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_cross_dept_users`
--

DROP TABLE IF EXISTS `cudos_lms_cross_dept_users`;
CREATE TABLE `cudos_lms_cross_dept_users` (
  `cross_dept_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `to_dept_id` mediumint(8) unsigned DEFAULT NULL,
  `from_dept_id` mediumint(8) unsigned DEFAULT NULL,
  `faculty_user_id` mediumint(8) unsigned DEFAULT NULL,
  `notify_dept_hod` tinyint(1) DEFAULT '0',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`cross_dept_id`),
  KEY `to_dept_id` (`to_dept_id`),
  KEY `from_dept_id` (`from_dept_id`),
  KEY `faculty_user_id` (`faculty_user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_crs_material_upload`
--

DROP TABLE IF EXISTS `cudos_lms_crs_material_upload`;
CREATE TABLE `cudos_lms_crs_material_upload` (
  `mat_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `document_name` varchar(1000) DEFAULT NULL,
  `file_name` varchar(1000) DEFAULT NULL,
  `docment_url` text,
  `url_flag` mediumint(9) DEFAULT NULL,
  `before_after_class_flag` tinyint(4) DEFAULT NULL,
  `license_flag` tinyint(4) DEFAULT NULL,
  `description` text,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `section_ids` varchar(1000) DEFAULT NULL,
  `topic_ids` varchar(1000) DEFAULT NULL,
  `created_by` mediumint(8) DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `update_cnt` int(11) NOT NULL,
  PRIMARY KEY (`mat_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_delete_lesson_schedule_comments`
--

DROP TABLE IF EXISTS `cudos_lms_delete_lesson_schedule_comments`;
CREATE TABLE `cudos_lms_delete_lesson_schedule_comments` (
  `ldlsc_id` int(10) NOT NULL AUTO_INCREMENT,
  `tt_day_map_id` int(11) NOT NULL,
  `time_table_id` int(11) NOT NULL,
  `tt_detail_id` int(11) NOT NULL,
  `academic_batch_id` mediumint(8) NOT NULL,
  `semester_id` mediumint(8) NOT NULL,
  `crs_id` mediumint(8) NOT NULL,
  `section_id` mediumint(8) NOT NULL,
  `attendance_id` mediumint(8) DEFAULT NULL,
  `attendance_plan_date` date DEFAULT NULL,
  `delete_description` text NOT NULL,
  `created_by` mediumint(8) DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  PRIMARY KEY (`ldlsc_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COMMENT='Backup table for lms_lesson_schedule';

-- Definition of table `cudos_lms_firebase_notification`
--

DROP TABLE IF EXISTS `cudos_lms_firebase_notification`;
CREATE TABLE `cudos_lms_firebase_notification` (
  `lfn_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `student_usn` varchar(45) DEFAULT NULL,
  `title` varchar(500) DEFAULT NULL,
  `notification_msg` text,
  `date` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`lfn_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_issues_observations`
--

DROP TABLE IF EXISTS `cudos_lms_issues_observations`;
CREATE TABLE `cudos_lms_issues_observations` (
  `lms_isnob_id` int(11) NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `term_id` mediumint(8) DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `report_title` varchar(200) NOT NULL,
  `counselling_date` datetime DEFAULT NULL,
  `mentor_users_id` mediumint(8) unsigned NOT NULL,
  `purpose_of_meeting_desc` text,
  `observation_desc` text,
  `comm_parent_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Not Discussed, 1 => Discussed with Parents',
  `comm_high_auth_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Not Discussed, 1 => Discussed with Higer Authorities',
  `mentor_status` tinyint(1) DEFAULT '0' COMMENT '0 => Not Agree, 1 => Save, 2 => Save and Agree',
  `mentee_status` tinyint(1) DEFAULT '0' COMMENT '0 => Not Agree, 1 => Save and Agree',
  `parent_guardian_status` tinyint(1) DEFAULT '0' COMMENT '0 => Not Agree, 1 => Save and Agree',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `is_deleted` tinyint(1) DEFAULT '0' COMMENT '0 => Not Deleted, 1 => Deleted',
  `delete_reason_desc` text,
  PRIMARY KEY (`lms_isnob_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `term_id` (`term_id`),
  KEY `ssd_id` (`ssd_id`),
  KEY `mentor_users_id` (`mentor_users_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_issues_observations_history`
--

DROP TABLE IF EXISTS `cudos_lms_issues_observations_history`;
CREATE TABLE `cudos_lms_issues_observations_history` (
  `history_id` int(11) NOT NULL AUTO_INCREMENT,
  `lms_isnob_id` int(11) NOT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `term_id` mediumint(8) DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `report_title` varchar(200) NOT NULL,
  `counselling_date` datetime DEFAULT NULL,
  `mentor_users_id` mediumint(8) unsigned NOT NULL,
  `purpose_of_meeting_desc` text,
  `observation_desc` text,
  `comm_parent_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Not Discussed, 1 => Discussed with Parents',
  `comm_high_auth_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Not Discussed, 1 => Discussed with Higher Authorities',
  `mentor_status` tinyint(1) DEFAULT '0' COMMENT '0 => Not Agree, 1 => Save, 2 => Save and Agree',
  `mentee_status` tinyint(1) DEFAULT '0' COMMENT '0 => Not Agree, 1 => Save and Agree',
  `parent_guardian_status` tinyint(1) DEFAULT '0' COMMENT '0 => Not Agree, 1 => Save and Agree',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  `is_deleted` tinyint(1) DEFAULT '0' COMMENT '0 => Not Deleted, 1 => Deleted',
  `delete_reason_desc` text,
  `action_type` enum('insert','update') NOT NULL,
  `action_timestamp` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`history_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_lesson_schedule`
--

DROP TABLE IF EXISTS `cudos_lms_lesson_schedule`;
CREATE TABLE `cudos_lms_lesson_schedule` (
  `lls_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `lesson_schedule_id` mediumint(8) DEFAULT NULL,
  `tt_day_map_id` int(11) unsigned DEFAULT NULL,
  `time_table_id` int(11) DEFAULT NULL,
  `tt_detail_id` int(11) DEFAULT NULL,
  `portion_ref` varchar(500) DEFAULT NULL,
  `portion_per_hour` text,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `topic_id` mediumint(8) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `plan_date` varchar(50) DEFAULT NULL,
  `actual_start_date` varchar(50) DEFAULT NULL,
  `completion_date` varchar(50) DEFAULT NULL,
  `video_link` varchar(5000) DEFAULT NULL,
  `start_time` varchar(45) DEFAULT NULL,
  `end_time` varchar(45) DEFAULT NULL,
  `status` tinyint(4) DEFAULT '0',
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` varchar(45) DEFAULT NULL,
  `modified_date` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`lls_id`),
  KEY `FK_lms_lesson_schedule_1` (`academic_batch_id`),
  KEY `FK_lms_lesson_schedule_2` (`semester_id`),
  KEY `FK_lms_lesson_schedule_3` (`crs_id`),
  KEY `FK_lms_lesson_schedule_4` (`section_id`),
  KEY `FK_lms_lesson_schedule_5` (`topic_id`),
  KEY `FK_lms_lesson_schedule_6` (`tt_day_map_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_ls_bloom_map`
--

DROP TABLE IF EXISTS `cudos_lms_ls_bloom_map`;
CREATE TABLE `cudos_lms_ls_bloom_map` (
  `lls_bl_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `lls_id` int(11) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(45) DEFAULT NULL,
  `modified_date` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`lls_bl_map_id`),
  KEY `FK_lms_ls_bloom_map_1` (`lls_id`),
  KEY `FK_lms_ls_bloom_map_2` (`bloom_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_ls_delivery_method_map`
--

DROP TABLE IF EXISTS `cudos_lms_ls_delivery_method_map`;
CREATE TABLE `cudos_lms_ls_delivery_method_map` (
  `lls_dm_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `lls_id` int(11) unsigned DEFAULT NULL,
  `delivery_mtd_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(45) DEFAULT NULL,
  `modified_date` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`lls_dm_map_id`),
  KEY `FK_lms_ls_dlvry_mthd_map_1` (`lls_id`),
  KEY `FK_lms_ls_dlvry_mthd_map_2` (`delivery_mtd_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_ls_lesson_schedule_map`
--

DROP TABLE IF EXISTS `cudos_lms_ls_lesson_schedule_map`;
CREATE TABLE `cudos_lms_ls_lesson_schedule_map` (
  `lls_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `lls_id` int(10) unsigned NOT NULL,
  `lesson_schedule_id` mediumint(8) unsigned DEFAULT NULL,
  `mtp_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`lls_map_id`),
  KEY `FK_lms_ls_lesson_schedule_map_1` (`lls_id`),
  KEY `lms_ls_lesson_schedule_map_ibfk_2` (`mtp_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_ls_student_map`
--

DROP TABLE IF EXISTS `cudos_lms_ls_student_map`;
CREATE TABLE `cudos_lms_ls_student_map` (
  `lls_st_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `lls_id` int(11) unsigned DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(20) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(45) DEFAULT NULL,
  `modified_date` varchar(45) DEFAULT NULL,
  `video_link` varchar(10000) DEFAULT NULL,
  PRIMARY KEY (`lls_st_map_id`),
  KEY `FK_lms_ls_student_map_1` (`lls_id`),
  KEY `FK_lms_ls_student_map_2` (`ssd_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_ls_topic_map`
--

DROP TABLE IF EXISTS `cudos_lms_ls_topic_map`;
CREATE TABLE `cudos_lms_ls_topic_map` (
  `lls_topic_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `lls_id` int(10) unsigned NOT NULL,
  `topic_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`lls_topic_map_id`),
  KEY `FK_lms_ls_topic_map_1` (`lls_id`),
  KEY `FK_lms_ls_topic_map_2` (`topic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_manage_assignment`
--

DROP TABLE IF EXISTS `cudos_lms_manage_assignment`;
CREATE TABLE `cudos_lms_manage_assignment` (
  `lms_assignment_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `assignment_name` varchar(1000) DEFAULT NULL,
  `additional_info` text,
  `file_name` varchar(2000) DEFAULT NULL,
  `file_path` varchar(5000) DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `issue_date` varchar(50) DEFAULT '0000-00-00',
  `due_date` varchar(50) DEFAULT NULL,
  `marks` float(8,2) unsigned DEFAULT NULL,
  `status` tinyint(2) unsigned DEFAULT NULL,
  `assess_attain_flag` tinyint(2) NOT NULL DEFAULT '0' COMMENT '''Comments 0 => In-Active, 1 => Active''',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(50) DEFAULT NULL,
  `modfified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`lms_assignment_id`),
  KEY `FK_lms_manage_assignment_1` (`academic_batch_id`),
  KEY `FK_lms_manage_assignment_2` (`semester_id`),
  KEY `FK_lms_manage_assignment_3` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_manage_attendance`
--

DROP TABLE IF EXISTS `cudos_lms_manage_attendance`;
CREATE TABLE `cudos_lms_manage_attendance` (
  `attendance_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `attendance_date` varchar(50) DEFAULT NULL,
  `tt_detail_id` int(11) unsigned DEFAULT NULL,
  `created_by` int(11) DEFAULT NULL,
  `created_at` date DEFAULT NULL,
  `modified_by` int(11) DEFAULT NULL,
  `modified_at` date DEFAULT NULL,
  `status` tinyint(2) DEFAULT NULL,
  `attendance_class_count` mediumint(6) DEFAULT NULL,
  PRIMARY KEY (`attendance_id`),
  KEY `FK_lms_manage_attendance_1` (`academic_batch_id`),
  KEY `FK_lms_manage_attendance_3_idx` (`crs_id`),
  KEY `FK_lms_manage_attendance_4_idx` (`section_id`),
  KEY `FK_lms_manage_attendance_5_idx` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_manage_quiz`
--

DROP TABLE IF EXISTS `cudos_lms_manage_quiz`;
CREATE TABLE `cudos_lms_manage_quiz` (
  `quiz_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_title` varchar(500) DEFAULT NULL,
  `quiz_instruction` text,
  `quiz_description` text,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `quiz_date` varchar(45) DEFAULT NULL,
  `quiz_time` varchar(45) DEFAULT NULL,
  `duration` varchar(45) DEFAULT NULL,
  `file_name` varchar(1000) DEFAULT NULL,
  `file_path` varchar(5000) DEFAULT NULL,
  `marks_flag` tinyint(2) DEFAULT NULL,
  `co_map_flag` tinyint(2) DEFAULT NULL,
  `bl_map_flag` tinyint(2) DEFAULT NULL,
  `practice_quiz` tinyint(2) DEFAULT NULL,
  `shuffle_questions` tinyint(2) DEFAULT NULL,
  `shuffle_options` tinyint(2) DEFAULT NULL,
  `assess_attain_flag` tinyint(2) NOT NULL DEFAULT '0' COMMENT '''Comments 0 => In-Active, 1 => Active''',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(45) DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`quiz_id`),
  KEY `FK_lms_manage_quiz_1` (`academic_batch_id`),
  KEY `FK_lms_manage_quiz_2` (`semester_id`),
  KEY `FK_lms_manage_quiz_3` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_assignment_to_stud_history`
--

DROP TABLE IF EXISTS `cudos_lms_map_assignment_to_stud_history`;
CREATE TABLE `cudos_lms_map_assignment_to_stud_history` (
  `history_id` int(11) NOT NULL AUTO_INCREMENT,
  `map_assignment_student_id` mediumint(8) unsigned DEFAULT NULL,
  `lms_assignment_id` mediumint(8) unsigned DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `stud_file_name` varchar(200) NOT NULL,
  `stud_file_path` varchar(5000) NOT NULL,
  `seen_on` varchar(500) NOT NULL,
  `accept_rework_flag` tinyint(5) DEFAULT '0',
  `secured_marks` int(11) DEFAULT NULL,
  `rework` text,
  `assignment_justification` text,
  `faculty_rework_file_name` varchar(2000) NOT NULL,
  `faculty_rework_file_path` varchar(2000) NOT NULL,
  `history_current_comments` text,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `action_type` enum('insert','update') NOT NULL,
  `action_timestamp` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`history_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_assignment_to_students`
--

DROP TABLE IF EXISTS `cudos_lms_map_assignment_to_students`;
CREATE TABLE `cudos_lms_map_assignment_to_students` (
  `map_assignment_student_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `lms_assignment_id` mediumint(8) unsigned DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(20) DEFAULT NULL,
  `file_name` varchar(2000) DEFAULT NULL,
  `file_path` varchar(5000) DEFAULT NULL,
  `seen_on` varchar(500) DEFAULT NULL,
  `accept_rework_flag` tinyint(5) unsigned DEFAULT '0',
  `secured_marks` int(11) DEFAULT NULL,
  `remark` text,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(50) DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` varchar(50) DEFAULT NULL,
  `assignment_justification` text,
  `remark_file_name` varchar(2000) DEFAULT NULL,
  `remark_file_path` varchar(2000) DEFAULT NULL,
  `current_comments` text,
  PRIMARY KEY (`map_assignment_student_id`),
  KEY `FK_lms_map_assignment_to_students_1` (`lms_assignment_id`),
  KEY `FK_lms_map_assignment_to_students_2` (`ssd_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_assignment_upload`
--

DROP TABLE IF EXISTS `cudos_lms_map_assignment_upload`;
CREATE TABLE `cudos_lms_map_assignment_upload` (
  `map_assignment_upload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `lms_assignment_id` mediumint(8) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `topic_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(50) DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`map_assignment_upload_id`),
  KEY `FK_lms_map_assignment_upload_1` (`lms_assignment_id`),
  KEY `FK_lms_map_assignment_upload_2` (`section_id`),
  KEY `FK_lms_map_assignment_upload_3` (`topic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_crs_material_upload`
--

DROP TABLE IF EXISTS `cudos_lms_map_crs_material_upload`;
CREATE TABLE `cudos_lms_map_crs_material_upload` (
  `crs_material_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `mat_id` mediumint(8) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `topic_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`crs_material_map_id`),
  KEY `FK_lms_map_crs_material_upload_1` (`mat_id`),
  KEY `FK_lms_map_crs_material_upload_2` (`topic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_faculty_notifications`
--

DROP TABLE IF EXISTS `cudos_lms_map_faculty_notifications`;
CREATE TABLE `cudos_lms_map_faculty_notifications` (
  `lms_mfn_id` int(11) NOT NULL AUTO_INCREMENT,
  `lmsn_id` mediumint(8) NOT NULL,
  `lmsn_det_id` int(11) DEFAULT NULL,
  `faculty_id` mediumint(8) unsigned NOT NULL,
  `notify_seen_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Not Seen, 1 => Seen the Notification',
  `notify_seenon_datetime` datetime DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`lms_mfn_id`),
  KEY `lmsn_id_idx` (`lmsn_id`),
  KEY `lmsn_det_id_idx` (`lmsn_det_id`),
  KEY `faculty_id_idx` (`faculty_id`),
  KEY `created_by_idx` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_instructor_topic`
--

DROP TABLE IF EXISTS `cudos_lms_map_instructor_topic`;
CREATE TABLE `cudos_lms_map_instructor_topic` (
  `inst_map_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `section_id` mediumint(8) DEFAULT NULL,
  `topic_id` mediumint(8) unsigned DEFAULT NULL,
  `instructor_id` mediumint(8) unsigned DEFAULT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '0',
  `created_by` mediumint(8) DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`inst_map_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `topic_id` (`topic_id`),
  KEY `instructor_id` (`instructor_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_mentee_schedule`
--

DROP TABLE IF EXISTS `cudos_lms_map_mentee_schedule`;
CREATE TABLE `cudos_lms_map_mentee_schedule` (
  `map_mentee_schedule_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `schedule_id` mediumint(8) NOT NULL,
  `ssd_id` mediumint(8) unsigned NOT NULL,
  `mentors_group_id` mediumint(8) NOT NULL,
  PRIMARY KEY (`map_mentee_schedule_id`),
  KEY `schedule_id` (`schedule_id`),
  KEY `ssd_id` (`ssd_id`),
  KEY `lms_map_mentee_schedule_ibfk_3` (`mentors_group_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_mentor`
--

DROP TABLE IF EXISTS `cudos_lms_map_mentor`;
CREATE TABLE `cudos_lms_map_mentor` (
  `map_mentor_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `mentors_group_id` mediumint(8) DEFAULT NULL,
  `mentor_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`map_mentor_id`),
  KEY `mentors_group_id` (`mentors_group_id`),
  KEY `mentor_id` (`mentor_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_mentor_mentee`
--

DROP TABLE IF EXISTS `cudos_lms_map_mentor_mentee`;
CREATE TABLE `cudos_lms_map_mentor_mentee` (
  `map_mentor_mentee_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `mentors_group_id` mediumint(8) DEFAULT NULL,
  `mentee_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`map_mentor_mentee_id`),
  KEY `mentors_group_id` (`mentors_group_id`),
  KEY `mentee_id` (`mentee_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_parent_notifications`
--

DROP TABLE IF EXISTS `cudos_lms_map_parent_notifications`;
CREATE TABLE `cudos_lms_map_parent_notifications` (
  `lms_mpn_id` int(11) NOT NULL AUTO_INCREMENT,
  `lmsn_id` mediumint(8) NOT NULL,
  `lmsn_det_id` int(11) DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `notify_seen_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Not Seen, 1 => Seen the Notification',
  `notify_seenon_datetime` datetime DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`lms_mpn_id`),
  KEY `lmsn_id_idx` (`lmsn_id`),
  KEY `lmsn_det_id_idx` (`lmsn_det_id`),
  KEY `ssd_id_idx` (`ssd_id`),
  KEY `created_by_idx` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_portion_ls`
--

DROP TABLE IF EXISTS `cudos_lms_map_portion_ls`;
CREATE TABLE `cudos_lms_map_portion_ls` (
  `mtp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `topic_id` mediumint(8) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `lesson_schedule_id` mediumint(8) unsigned DEFAULT NULL,
  `portion_ref` varchar(8) DEFAULT NULL,
  `portion_per_hour` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `planned_date` date DEFAULT NULL,
  `delivery_date` date DEFAULT NULL,
  `start_time` varchar(45) DEFAULT NULL,
  `end_time` varchar(45) DEFAULT NULL,
  `status` tinyint(4) NOT NULL DEFAULT '0',
  `created_by` mediumint(9) DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_by` mediumint(9) DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`mtp_id`),
  KEY `topic_id` (`topic_id`),
  KEY `lesson_schedule_id` (`lesson_schedule_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_share_materials_to_student`
--

DROP TABLE IF EXISTS `cudos_lms_map_share_materials_to_student`;
CREATE TABLE `cudos_lms_map_share_materials_to_student` (
  `material_student_map_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `mat_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`material_student_map_id`),
  KEY `FK_lms_map_share_materials_to_student_1` (`ssd_id`),
  KEY `FK_lms_map_share_materials_to_student_2` (`mat_id`),
  KEY `FK_lms_map_share_materials_to_student_3` (`academic_batch_id`),
  KEY `FK_lms_map_share_materials_to_student_4` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_student_attendance`
--

DROP TABLE IF EXISTS `cudos_lms_map_student_attendance`;
CREATE TABLE `cudos_lms_map_student_attendance` (
  `stud_attendance_id` int(11) unsigned NOT NULL,
  `attendance_id` int(11) unsigned DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(20) DEFAULT NULL,
  `a_type_id` int(11) unsigned NOT NULL,
  `attendance_status` varchar(10) DEFAULT NULL,
  `refer_absent_status` tinyint(2) DEFAULT NULL COMMENT ' > 0 is absent',
  `remarks` text,
  `activity` tinyint(1) DEFAULT '0',
  `sms_sent` tinyint(1) DEFAULT '0',
  `notification_sent` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 - notification not sent, 1 - notification sent',
  `stud_attendance_doc_url` varchar(1000) DEFAULT NULL,
  `accept_flag` tinyint(4) DEFAULT '0'
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_map_student_notifications`
--

DROP TABLE IF EXISTS `cudos_lms_map_student_notifications`;
CREATE TABLE `cudos_lms_map_student_notifications` (
  `lms_msn_id` int(11) NOT NULL AUTO_INCREMENT,
  `lmsn_id` mediumint(8) NOT NULL,
  `lmsn_det_id` int(11) DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `notify_seen_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Not Seen, 1 => Seen the Notification',
  `notify_seenon_datetime` datetime DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`lms_msn_id`),
  KEY `lmsn_id_idx` (`lmsn_id`),
  KEY `lmsn_det_id_idx` (`lmsn_det_id`),
  KEY `ssd_id_idx` (`ssd_id`),
  KEY `created_by_idx` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_mentee_questionnaire_response`
--

DROP TABLE IF EXISTS `cudos_lms_mentee_questionnaire_response`;
CREATE TABLE `cudos_lms_mentee_questionnaire_response` (
  `questionnaire_response_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `mentee_id` mediumint(8) unsigned DEFAULT NULL,
  `questionnaire_id` mediumint(8) DEFAULT NULL,
  `mentors_group_id` mediumint(8) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`questionnaire_response_id`),
  KEY `questionnaire_id` (`questionnaire_id`),
  KEY `mentee_id` (`mentee_id`),
  KEY `lms_mentee_questionnaire_response_ibfk_3` (`mentors_group_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_mentee_questionnaire_response_option`
--

DROP TABLE IF EXISTS `cudos_lms_mentee_questionnaire_response_option`;
CREATE TABLE `cudos_lms_mentee_questionnaire_response_option` (
  `questionnaire_response_option_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `questionnaire_response_que_id` mediumint(8) DEFAULT NULL,
  `questionnaire_options_id` mediumint(8) DEFAULT NULL,
  `specification` varchar(500) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`questionnaire_response_option_id`),
  KEY `questionnaire_response_que_id` (`questionnaire_response_que_id`),
  KEY `questionnaire_options_id` (`questionnaire_options_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_mentee_questionnaire_response_que`
--

DROP TABLE IF EXISTS `cudos_lms_mentee_questionnaire_response_que`;
CREATE TABLE `cudos_lms_mentee_questionnaire_response_que` (
  `questionnaire_response_que_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `questionnaire_response_id` mediumint(8) DEFAULT NULL,
  `questionnaire_que_id` mediumint(8) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`questionnaire_response_que_id`),
  KEY `questionnaire_response_id` (`questionnaire_response_id`),
  KEY `questionnaire_que_id` (`questionnaire_que_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_mentoring_schedule`
--

DROP TABLE IF EXISTS `cudos_lms_mentoring_schedule`;
CREATE TABLE `cudos_lms_mentoring_schedule` (
  `schedule_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `term_id` mediumint(8) NOT NULL,
  `group_name` varchar(100) NOT NULL,
  `status` tinyint(1) DEFAULT '0',
  `mentoring_date` date NOT NULL,
  `mentoring_time` time NOT NULL,
  `location` varchar(100) NOT NULL,
  `mentors_group_id` mediumint(8) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `session_agenda` varchar(1000) DEFAULT NULL,
  PRIMARY KEY (`schedule_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `term_id` (`term_id`),
  KEY `mentors_group_id` (`mentors_group_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_mentors_group`
--

DROP TABLE IF EXISTS `cudos_lms_mentors_group`;
CREATE TABLE `cudos_lms_mentors_group` (
  `mentors_group_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `term_id` mediumint(8) DEFAULT NULL,
  `config_type_id` mediumint(8) DEFAULT NULL,
  `questionnaire_id` mediumint(8) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `mentors_pgm_title` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`mentors_group_id`),
  KEY `questionnaire_id` (`questionnaire_id`),
  KEY `config_type_id` (`config_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_mmp_session_suggestion`
--

DROP TABLE IF EXISTS `cudos_lms_mmp_session_suggestion`;
CREATE TABLE `cudos_lms_mmp_session_suggestion` (
  `session_suggestion_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `schedule_id` mediumint(8) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`session_suggestion_id`),
  KEY `schedule_id` (`schedule_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_mmp_session_suggestion_generic_comments`
--

DROP TABLE IF EXISTS `cudos_lms_mmp_session_suggestion_generic_comments`;
CREATE TABLE `cudos_lms_mmp_session_suggestion_generic_comments` (
  `generic_comment_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `session_suggestion_id` mediumint(8) DEFAULT NULL,
  `comment` varchar(2000) DEFAULT NULL,
  `attachment` varchar(200) DEFAULT NULL,
  `suggestion_type` tinyint(1) DEFAULT '0',
  `user_type` tinyint(1) DEFAULT '0',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`generic_comment_id`),
  KEY `session_suggestion_id` (`session_suggestion_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_mmp_session_suggestion_individual_comments`
--

DROP TABLE IF EXISTS `cudos_lms_mmp_session_suggestion_individual_comments`;
CREATE TABLE `cudos_lms_mmp_session_suggestion_individual_comments` (
  `individual_comment_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `session_suggestion_id` mediumint(8) DEFAULT NULL,
  `comment` varchar(2000) DEFAULT NULL,
  `attachment` varchar(200) DEFAULT NULL,
  `suggestion_type` tinyint(1) DEFAULT '0',
  `from_user_id` mediumint(8) DEFAULT NULL,
  `mentee_id` mediumint(8) DEFAULT NULL,
  `from_user_type` tinyint(1) DEFAULT '0',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`individual_comment_id`),
  KEY `session_suggestion_id` (`session_suggestion_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_notifications`
--

DROP TABLE IF EXISTS `cudos_lms_notifications`;
CREATE TABLE `cudos_lms_notifications` (
  `lmsn_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `delivery_date` date DEFAULT NULL,
  `delivery_time` time DEFAULT NULL,
  `delivery_hide_date` date DEFAULT NULL,
  `delivery_hide_time` time DEFAULT NULL,
  `notify_description` text,
  `notify_attachment` varchar(255) DEFAULT NULL,
  `notify_document_url` text,
  `display_to_timetable` tinyint(1) DEFAULT '0' COMMENT '0 => Do Not Display in TimeTable, 1 => Display in TimeTable',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`lmsn_id`),
  KEY `created_by_idx` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_notifications_details`
--

DROP TABLE IF EXISTS `cudos_lms_notifications_details`;
CREATE TABLE `cudos_lms_notifications_details` (
  `lmsn_det_id` int(11) NOT NULL AUTO_INCREMENT,
  `lmsn_id` mediumint(8) NOT NULL,
  `dept_id` mediumint(8) DEFAULT NULL,
  `pgm_id` mediumint(8) DEFAULT NULL,
  `academic_batch_id` mediumint(8) DEFAULT NULL COMMENT 'Do not consider for Faculty',
  `faculty_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Not Selected, 1 => Selected Faculty',
  `student_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Not Selected, 1 => Selected Student',
  `parent_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Not Selected, 1 => Selected Parent',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`lmsn_det_id`),
  KEY `lmsn_id_idx` (`lmsn_id`),
  KEY `created_by` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_portion_revision`
--

DROP TABLE IF EXISTS `cudos_lms_portion_revision`;
CREATE TABLE `cudos_lms_portion_revision` (
  `pr_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `lls_id` int(10) unsigned DEFAULT NULL,
  `lls_map_id` int(10) unsigned DEFAULT NULL,
  `duration` time DEFAULT NULL,
  `created_by` mediumint(9) DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_by` mediumint(9) DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`pr_id`),
  KEY `lls_id` (`lls_id`),
  KEY `lls_map_id` (`lls_map_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_question_type`
--

DROP TABLE IF EXISTS `cudos_lms_question_type`;
CREATE TABLE `cudos_lms_question_type` (
  `que_type_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `que_type_name` varchar(100) NOT NULL,
  `que_type_desc` varchar(200) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`que_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_questionnaire_type`
--

DROP TABLE IF EXISTS `cudos_lms_questionnaire_type`;
CREATE TABLE `cudos_lms_questionnaire_type` (
  `questionnaire_type_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `questionnaire_type_name` varchar(100) NOT NULL,
  `questionnaire_type_desc` varchar(200) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`questionnaire_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_questionnaires`
--

DROP TABLE IF EXISTS `cudos_lms_questionnaires`;
CREATE TABLE `cudos_lms_questionnaires` (
  `questionnaire_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `questionnaire_name` varchar(100) NOT NULL,
  `message_to_mentees` varchar(300) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`questionnaire_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_questionnaires_options`
--

DROP TABLE IF EXISTS `cudos_lms_questionnaires_options`;
CREATE TABLE `cudos_lms_questionnaires_options` (
  `questionnaire_options_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `questionnaire_que_id` mediumint(8) DEFAULT NULL,
  `que_option` varchar(300) NOT NULL,
  `specify_flag` tinyint(1) DEFAULT '0',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`questionnaire_options_id`),
  KEY `questionnaire_que_id` (`questionnaire_que_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_questionnaires_questions`
--

DROP TABLE IF EXISTS `cudos_lms_questionnaires_questions`;
CREATE TABLE `cudos_lms_questionnaires_questions` (
  `questionnaire_que_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `questionnaire_id` mediumint(8) DEFAULT NULL,
  `que_type_id` mediumint(8) DEFAULT NULL,
  `que_no` mediumint(8) NOT NULL,
  `question` varchar(300) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `questionnaire_type_id` mediumint(8) DEFAULT NULL,
  `que_is_mandatory` tinyint(1) DEFAULT '1',
  PRIMARY KEY (`questionnaire_que_id`),
  KEY `questionnaire_id` (`questionnaire_id`),
  KEY `que_type_id` (`que_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_quiz_app_minimize_log`
--

DROP TABLE IF EXISTS `cudos_lms_quiz_app_minimize_log`;
CREATE TABLE `cudos_lms_quiz_app_minimize_log` (
  `qminimize_log_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_id` int(10) unsigned DEFAULT NULL,
  `quiz_one_time_id` varchar(45) DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `app_minimize_datetime` varchar(100) DEFAULT NULL,
  `created_datetime` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`qminimize_log_id`),
  KEY `FK_lms_quiz_app_minimize_log_1` (`quiz_id`),
  KEY `FK_lms_quiz_app_minimize_log_2` (`ssd_id`),
  KEY `FK_lms_quiz_app_minimize_log_3` (`academic_batch_id`),
  KEY `FK_lms_quiz_app_minimize_log_4` (`semester_id`),
  KEY `FK_lms_quiz_app_minimize_log_5` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_quiz_que_bloom_mapping`
--

DROP TABLE IF EXISTS `cudos_lms_quiz_que_bloom_mapping`;
CREATE TABLE `cudos_lms_quiz_que_bloom_mapping` (
  `qq_bloom_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_id` int(11) unsigned DEFAULT NULL,
  `qq_id` int(11) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`qq_bloom_map_id`),
  KEY `FK_lms_quiz_que_bloom_mapping_1` (`quiz_id`),
  KEY `FK_lms_quiz_que_bloom_mapping_2` (`qq_id`),
  KEY `FK_lms_quiz_que_bloom_mapping_3` (`bloom_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_quiz_que_clo_mapping`
--

DROP TABLE IF EXISTS `cudos_lms_quiz_que_clo_mapping`;
CREATE TABLE `cudos_lms_quiz_que_clo_mapping` (
  `qq_co_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_id` int(11) unsigned DEFAULT NULL,
  `qq_id` int(11) unsigned DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`qq_co_map_id`),
  KEY `FK_lms_quiz_que_clo_mapping_1` (`quiz_id`),
  KEY `FK_lms_quiz_que_clo_mapping_2` (`clo_id`),
  KEY `FK_lms_quiz_que_clo_mapping_3` (`qq_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_quiz_que_options`
--

DROP TABLE IF EXISTS `cudos_lms_quiz_que_options`;
CREATE TABLE `cudos_lms_quiz_que_options` (
  `qq_option_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_id` int(11) unsigned DEFAULT NULL,
  `qq_id` int(11) unsigned DEFAULT NULL,
  `question_type` tinyint(2) DEFAULT NULL,
  `option_value` varchar(500) CHARACTER SET utf8 NOT NULL,
  `is_answer` tinyint(1) DEFAULT '0',
  `option_explanation` text NOT NULL,
  PRIMARY KEY (`qq_option_id`),
  KEY `FK_lms_quiz_que_options_1` (`quiz_id`),
  KEY `FK_lms_quiz_que_options_2` (`qq_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_quiz_questions`
--

DROP TABLE IF EXISTS `cudos_lms_quiz_questions`;
CREATE TABLE `cudos_lms_quiz_questions` (
  `qq_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_id` int(11) unsigned DEFAULT NULL,
  `main_que_code` varchar(45) DEFAULT NULL,
  `sub_que_code` varchar(45) DEFAULT NULL,
  `question` text CHARACTER SET utf8mb4 NOT NULL,
  `question_type` tinyint(2) DEFAULT NULL,
  `marks` double DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(45) DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`qq_id`),
  KEY `FK_lms_quiz_questions_1` (`quiz_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_quiz_section_mapping`
--

DROP TABLE IF EXISTS `cudos_lms_quiz_section_mapping`;
CREATE TABLE `cudos_lms_quiz_section_mapping` (
  `q_sec_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_id` int(11) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`q_sec_map_id`),
  KEY `FK_lms_quiz_section_mapping_1` (`quiz_id`),
  KEY `FK_lms_quiz_section_mapping_2` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_quiz_start_log`
--

DROP TABLE IF EXISTS `cudos_lms_quiz_start_log`;
CREATE TABLE `cudos_lms_quiz_start_log` (
  `quiz_log_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_id` int(10) unsigned DEFAULT NULL,
  `quiz_one_time_id` varchar(45) DEFAULT NULL,
  `quiz_start_datetime` varchar(100) DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(50) NOT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `quiz_from_app` tinyint(4) DEFAULT '0',
  `phone_imei_no` varchar(200) DEFAULT NULL,
  `phone_no` varchar(45) DEFAULT NULL,
  `quiz_from_web` tinyint(4) DEFAULT '0',
  `web_ip` varchar(100) DEFAULT NULL,
  `created_datetime` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`quiz_log_id`),
  KEY `FK_lms_quiz_start_log_1` (`quiz_id`),
  KEY `FK_lms_quiz_start_log_2` (`ssd_id`),
  KEY `FK_lms_quiz_start_log_3` (`academic_batch_id`),
  KEY `FK_lms_quiz_start_log_4` (`semester_id`),
  KEY `FK_lms_quiz_start_log_5` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_quiz_student_answer`
--

DROP TABLE IF EXISTS `cudos_lms_quiz_student_answer`;
CREATE TABLE `cudos_lms_quiz_student_answer` (
  `sqa_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_id` int(11) unsigned DEFAULT NULL,
  `qq_id` int(11) unsigned DEFAULT NULL,
  `qq_option_id` int(11) unsigned DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `created_by` int(11) DEFAULT NULL,
  `created_date` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`sqa_id`),
  KEY `FK_lms_quiz_student_answer_1` (`quiz_id`),
  KEY `FK_lms_quiz_student_answer_2` (`qq_id`),
  KEY `FK_lms_quiz_student_answer_3` (`qq_option_id`),
  KEY `FK_lms_quiz_student_answer_4` (`ssd_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_quiz_student_mapping`
--

DROP TABLE IF EXISTS `cudos_lms_quiz_student_mapping`;
CREATE TABLE `cudos_lms_quiz_student_mapping` (
  `qs_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_id` int(11) unsigned DEFAULT NULL,
  `ssd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_usn` varchar(45) DEFAULT NULL,
  `q_secured_marks` double DEFAULT NULL,
  `accept_rework_flag` tinyint(3) DEFAULT '0',
  `rework_comment` text,
  `remarks` text,
  `viewed_on` varchar(45) DEFAULT NULL,
  `remaining_time` varchar(50) DEFAULT NULL,
  `secured_marks` int(11) unsigned DEFAULT NULL,
  `is_submitted` tinyint(2) unsigned DEFAULT '0',
  `answer_key_flag` tinyint(2) DEFAULT '0',
  PRIMARY KEY (`qs_map_id`),
  KEY `FK_lms_quiz_student_mapping_1` (`quiz_id`),
  KEY `FK_lms_quiz_student_mapping_2` (`ssd_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_quiz_topic_mapping`
--

DROP TABLE IF EXISTS `cudos_lms_quiz_topic_mapping`;
CREATE TABLE `cudos_lms_quiz_topic_mapping` (
  `q_top_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `quiz_id` int(11) unsigned DEFAULT NULL,
  `topic_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`q_top_map_id`),
  KEY `FK_lms_quiz_topic_mapping_1` (`quiz_id`),
  KEY `FK_lms_quiz_topic_mapping_2` (`topic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_ratings`
--

DROP TABLE IF EXISTS `cudos_lms_ratings`;
CREATE TABLE `cudos_lms_ratings` (
  `rating_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `rating_type_id` mediumint(8) DEFAULT NULL,
  `rating_name` varchar(100) NOT NULL,
  `rating_desc` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`rating_id`),
  KEY `rating_type_id` (`rating_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_ratings_type`
--

DROP TABLE IF EXISTS `cudos_lms_ratings_type`;
CREATE TABLE `cudos_lms_ratings_type` (
  `rating_type_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `rating_type_name` varchar(100) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`rating_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_secret_questions`
--

DROP TABLE IF EXISTS `cudos_lms_secret_questions`;
CREATE TABLE `cudos_lms_secret_questions` (
  `ques_id` mediumint(4) unsigned NOT NULL AUTO_INCREMENT,
  `question_title` varchar(1000) DEFAULT NULL,
  `question_desc` text,
  `status` tinyint(2) NOT NULL DEFAULT '0' COMMENT '"Comments 0 => Active , 1 => In-Active"',
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`ques_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_stud_attendance_range`
--

DROP TABLE IF EXISTS `cudos_lms_stud_attendance_range`;
CREATE TABLE `cudos_lms_stud_attendance_range` (
  `range_id` tinyint(2) NOT NULL AUTO_INCREMENT,
  `range_name` varchar(30) NOT NULL,
  `range_desc` text NOT NULL,
  `range_status` tinyint(2) NOT NULL DEFAULT '0' COMMENT '''Comments 0 => In-Active, 1 => Active''',
  `created_at` date NOT NULL,
  `updated_at` date NOT NULL,
  PRIMARY KEY (`range_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Definition of table `cudos_lms_stud_secret_question_ans`
--

DROP TABLE IF EXISTS `cudos_lms_stud_secret_question_ans`;
CREATE TABLE `cudos_lms_stud_secret_question_ans` (
  `stud_ques_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `student_id` mediumint(8) unsigned NOT NULL,
  `question_id` mediumint(4) unsigned NOT NULL,
  `question_title` varchar(1000) NOT NULL,
  `question_answer` varchar(1000) NOT NULL,
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`stud_ques_id`),
  KEY `FK_lms_stud_secret_question_ans_1` (`question_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_lms_tt_time_table`
--

DROP TABLE IF EXISTS `cudos_lms_tt_time_table`;
CREATE TABLE `cudos_lms_tt_time_table` (
  `time_table_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `tt_detail_id` int(11) unsigned NOT NULL,
  `day_id` int(11) NOT NULL,
  `week_day_name` varchar(50) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned NOT NULL,
  `crs_code` varchar(45) NOT NULL,
  `class_start_time` varchar(45) NOT NULL,
  `class_end_time` varchar(45) NOT NULL,
  `extra_class_flag` tinyint(2) DEFAULT '0' COMMENT '0 => Normal Class, 1 => Extra Class, 2 => Copy Class',
  `extra_class_created` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(50) DEFAULT NULL,
  `modified_date` varchar(50) DEFAULT NULL,
  `bg_color` varchar(45) DEFAULT NULL,
  PRIMARY KEY (`time_table_id`),
  KEY `tt_detail_id` (`tt_detail_id`),
  KEY `day_id` (`day_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_lms_tt_time_table_batch_map`
--

DROP TABLE IF EXISTS `cudos_lms_tt_time_table_batch_map`;
CREATE TABLE `cudos_lms_tt_time_table_batch_map` (
  `tt_batch_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `time_table_id` int(11) unsigned NOT NULL,
  `tt_detail_id` int(11) unsigned NOT NULL,
  `batch_id` mediumint(8) unsigned NOT NULL,
  `crs_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`tt_batch_map_id`),
  KEY `tt_detail_id` (`tt_detail_id`),
  KEY `lms_tt_time_table_batch_map_2_idx` (`time_table_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_lms_tt_time_table_day_mapping`
--

DROP TABLE IF EXISTS `cudos_lms_tt_time_table_day_mapping`;
CREATE TABLE `cudos_lms_tt_time_table_day_mapping` (
  `tt_day_map_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `time_table_id` int(11) unsigned NOT NULL,
  `tt_detail_id` int(11) unsigned NOT NULL,
  `day_id` int(11) NOT NULL,
  `week_day_name` varchar(50) DEFAULT NULL,
  `class_date` varchar(45) NOT NULL,
  `allot_crs_id` mediumint(8) unsigned DEFAULT NULL,
  `allot_by` mediumint(8) unsigned DEFAULT NULL,
  `extra_class_flag` tinyint(2) DEFAULT '0' COMMENT '0 => Normal Class, 1 => Extra Class, 2 => Copy Class',
  `extra_class_created` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(50) DEFAULT NULL,
  `modified_date` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`tt_day_map_id`),
  KEY `time_table_id` (`time_table_id`),
  KEY `tt_detail_id` (`tt_detail_id`),
  KEY `day_id` (`day_id`),
  KEY `tt_time_table_map_3_idx` (`allot_crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_lms_tt_time_table_details`
--

DROP TABLE IF EXISTS `cudos_lms_tt_time_table_details`;
CREATE TABLE `cudos_lms_tt_time_table_details` (
  `tt_detail_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `semester_id` mediumint(8) NOT NULL,
  `section_id` mediumint(8) unsigned NOT NULL,
  `tt_start_date` varchar(50) NOT NULL,
  `tt_end_date` varchar(50) NOT NULL,
  `tt_start_time` varchar(50) NOT NULL,
  `tt_end_time` varchar(50) NOT NULL,
  `tt_time_slot_gap` varchar(50) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(50) DEFAULT NULL,
  `modified_date` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`tt_detail_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `section_id` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_lms_tt_weekdays`
--

DROP TABLE IF EXISTS `cudos_lms_tt_weekdays`;
CREATE TABLE `cudos_lms_tt_weekdays` (
  `day_id` int(11) NOT NULL AUTO_INCREMENT,
  `week_day_name` varchar(50) DEFAULT NULL,
  `short_name` varchar(10) DEFAULT NULL,
  `days_order` tinyint(1) DEFAULT NULL,
  `is_active` tinyint(1) unsigned DEFAULT '1',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` varchar(50) DEFAULT NULL,
  `modified_date` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`day_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_map_bloomlevel_actionverb`
--

DROP TABLE IF EXISTS `cudos_map_bloomlevel_actionverb`;
CREATE TABLE `cudos_map_bloomlevel_actionverb` (
  `mbla_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  `action_verb` varchar(100) CHARACTER SET utf8 NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mbla_id`),
  KEY `bloom_id` (`bloom_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_clo_bloom_level`
--

DROP TABLE IF EXISTS `cudos_map_clo_bloom_level`;
CREATE TABLE `cudos_map_clo_bloom_level` (
  `map_clo_bloom_level_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `clo_id` mediumint(8) unsigned NOT NULL,
  `bld_id` mediumint(8) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`map_clo_bloom_level_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`,`modified_by`),
  KEY `modified_by` (`modified_by`),
  KEY `bloom_id` (`bloom_id`),
  KEY `bld_id` (`bld_id`)
) ENGINE=InnoDB AUTO_INCREMENT=39 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_clo_delivery_method`
--

DROP TABLE IF EXISTS `cudos_map_clo_delivery_method`;
CREATE TABLE `cudos_map_clo_delivery_method` (
  `map_clo_delivery_method_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `clo_id` mediumint(8) unsigned NOT NULL,
  `delivery_method_id` mediumint(8) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`map_clo_delivery_method_id`),
  KEY `clo_id` (`clo_id`),
  KEY `delivery_method_id` (`delivery_method_id`),
  KEY `created_by` (`created_by`,`modified_by`,`created_date`,`modified_date`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=latin1;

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
  KEY `bld_id` (`bld_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_courseto_course_instructor`
--

DROP TABLE IF EXISTS `cudos_map_courseto_course_instructor`;
CREATE TABLE `cudos_map_courseto_course_instructor` (
  `mcci_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `course_instructor_id` int(10) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `student_finalize_flag` tinyint(1) unsigned DEFAULT '0',
  `cia_finalise_flag` tinyint(1) DEFAULT '0',
  `cia_marks_finalise_flag` tinyint(1) DEFAULT NULL,
  `tee_section_wise_marks_uploaded_flag` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_mcci_id` mediumint(8) unsigned DEFAULT NULL,
  `lms_section_attendance_finalize` tinyint(1) DEFAULT '1',
  `sec_stud_reg_flag` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`mcci_id`),
  KEY `idx_academic_batch_id` (`academic_batch_id`),
  KEY `idx_semester_id` (`semester_id`),
  KEY `idx_crs_id` (`crs_id`),
  KEY `idx_course_instructor_id` (`course_instructor_id`),
  KEY `idx_created_by` (`created_by`),
  KEY `idx_modified_by` (`modified_by`),
  KEY `idx_section_id` (`section_id`),
  KEY `course_instructor_id` (`course_instructor_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `created_by` (`created_by`),
  KEY `crs_id` (`crs_id`),
  KEY `modified_by` (`modified_by`),
  KEY `section_id` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_courseto_student`
--

DROP TABLE IF EXISTS `cudos_map_courseto_student`;
CREATE TABLE `cudos_map_courseto_student` (
  `mcstd_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `semester_id` mediumint(8) NOT NULL,
  `crs_id` mediumint(8) unsigned NOT NULL,
  `section_id` mediumint(8) unsigned NOT NULL,
  `batch_id` mediumint(8) unsigned DEFAULT NULL,
  `student_id` mediumint(8) unsigned NOT NULL,
  `std_crclm_id` mediumint(8) unsigned NOT NULL,
  `std_term_id` int(10) DEFAULT NULL,
  `status` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  `crs_reg_flag` tinyint(2) NOT NULL DEFAULT '0',
  `opel_crs_flag` tinyint(2) NOT NULL DEFAULT '0' COMMENT '0 => other crs, 1 => open elective crs',
  `active_semester` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`mcstd_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `section_id` (`section_id`),
  KEY `batch_id` (`batch_id`),
  KEY `student_id` (`student_id`),
  KEY `map_courseto_student_ibfk_7` (`std_crclm_id`),
  KEY `map_courseto_student_ibfk_8` (`created_by`),
  KEY `map_courseto_student_ibfk_9` (`modified_by`),
  KEY `map_courseto_student_ibfk_10` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_crclm_bloomlevel`
--

DROP TABLE IF EXISTS `cudos_map_crclm_bloomlevel`;
CREATE TABLE `cudos_map_crclm_bloomlevel` (
  `map_crclm_blm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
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
  PRIMARY KEY (`map_crclm_blm_id`),
  KEY `academic_batch_id` (`academic_batch_id`,`bloom_id`,`created_by`,`modified_by`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `bloom_id` (`bloom_id`),
  KEY `bld_id` (`bld_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_crclm_cudos_ems`
--

DROP TABLE IF EXISTS `cudos_map_crclm_cudos_ems`;
CREATE TABLE `cudos_map_crclm_cudos_ems` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `cudos_crclm_id` int(11) NOT NULL,
  `ems_crclm_id` int(11) NOT NULL,
  `created_date` date NOT NULL,
  `created_by` int(11) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_crclm_deliverymethod`
--

DROP TABLE IF EXISTS `cudos_map_crclm_deliverymethod`;
CREATE TABLE `cudos_map_crclm_deliverymethod` (
  `crclm_dm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `crs_id` int(11) unsigned DEFAULT NULL,
  `delivery_mtd_name` varchar(100) DEFAULT NULL,
  `delivery_mtd_desc` varchar(800) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_crclm_dm_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`crclm_dm_id`),
  UNIQUE KEY `unique_index` (`academic_batch_id`,`delivery_mtd_name`),
  KEY `academic_batch_id` (`academic_batch_id`,`created_by`,`modified_by`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `crs_id` (`crs_id`)
) ENGINE=InnoDB AUTO_INCREMENT=1516 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_crclm_dm_bloomlevel`
--

DROP TABLE IF EXISTS `cudos_map_crclm_dm_bloomlevel`;
CREATE TABLE `cudos_map_crclm_dm_bloomlevel` (
  `map_crclm_dm_bloomlevel_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `crclm_dm_id` mediumint(8) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`map_crclm_dm_bloomlevel_id`),
  KEY `crclm_dm_id` (`crclm_dm_id`),
  KEY `bloom_id` (`bloom_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_crs_main_occasion_type`
--

DROP TABLE IF EXISTS `cudos_map_crs_main_occasion_type`;
CREATE TABLE `cudos_map_crs_main_occasion_type` (
  `cmot_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `mot_id` mediumint(8) unsigned NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `max_mks` mediumint(8) unsigned DEFAULT NULL,
  `min_mks` mediumint(8) unsigned DEFAULT NULL,
  `weightage` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`cmot_id`),
  KEY `fk_map_mot` (`mot_id`),
  KEY `fk_map_course` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_map_dm_bloomlevel`
--

DROP TABLE IF EXISTS `cudos_map_dm_bloomlevel`;
CREATE TABLE `cudos_map_dm_bloomlevel` (
  `map_dm_bloomlevel_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `delivery_mtd_id` mediumint(8) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`map_dm_bloomlevel_id`),
  KEY `delivery_mtd_id` (`delivery_mtd_id`),
  KEY `bloom_id` (`bloom_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_level_weightage`
--

DROP TABLE IF EXISTS `cudos_map_level_weightage`;
CREATE TABLE `cudos_map_level_weightage` (
  `mlw_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `map_level_name` varchar(100) DEFAULT NULL,
  `map_level_name_alias` varchar(100) DEFAULT NULL,
  `map_level_short_form` varchar(10) DEFAULT NULL,
  `map_level` mediumint(8) DEFAULT NULL,
  `map_level_weightage` float(8,2) DEFAULT NULL,
  `status` tinyint(3) unsigned DEFAULT '0',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mlw_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_po_attributes`
--

DROP TABLE IF EXISTS `cudos_map_po_attributes`;
CREATE TABLE `cudos_map_po_attributes` (
  `mpa_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `entity_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mpa_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `po_id` (`po_id`),
  KEY `entity_id` (`entity_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_po_bloom_domain`
--

DROP TABLE IF EXISTS `cudos_map_po_bloom_domain`;
CREATE TABLE `cudos_map_po_bloom_domain` (
  `mp_bd_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `po_id` mediumint(8) unsigned NOT NULL,
  `bld_id` mediumint(8) unsigned DEFAULT NULL,
  `map_level` mediumint(8) NOT NULL,
  `justification` text,
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mp_bd_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `po_id` (`po_id`),
  KEY `bld_id` (`bld_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_po_pgm_kp`
--

DROP TABLE IF EXISTS `cudos_map_po_pgm_kp`;
CREATE TABLE `cudos_map_po_pgm_kp` (
  `mpp_kp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `pkp_id` mediumint(8) unsigned DEFAULT NULL,
  `map_level` mediumint(8) DEFAULT NULL,
  `justification` text,
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mpp_kp_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `po_id` (`po_id`),
  KEY `pkp_id` (`pkp_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_po_rubrics_criteria_to_po`
--

DROP TABLE IF EXISTS `cudos_map_po_rubrics_criteria_to_po`;
CREATE TABLE `cudos_map_po_rubrics_criteria_to_po` (
  `mprctp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `po_extca_id` mediumint(8) unsigned NOT NULL,
  `rubrics_criteria_id` mediumint(8) unsigned NOT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mprctp_id`),
  KEY `po_extca_id` (`po_extca_id`),
  KEY `rubrics_criteria_id` (`rubrics_criteria_id`),
  KEY `po_id` (`po_id`),
  KEY `created_by` (`created_by`,`modified_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_rubrics_criteria_clo`
--

DROP TABLE IF EXISTS `cudos_map_rubrics_criteria_clo`;
CREATE TABLE `cudos_map_rubrics_criteria_clo` (
  `mrcc_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `ao_method_id` mediumint(8) unsigned NOT NULL,
  `rubrics_criteria_id` mediumint(8) unsigned NOT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mrcc_id`),
  KEY `ao_method_id` (`ao_method_id`),
  KEY `rubrics_criteria_id` (`rubrics_criteria_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`,`modified_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_term_cudos_ems`
--

DROP TABLE IF EXISTS `cudos_map_term_cudos_ems`;
CREATE TABLE `cudos_map_term_cudos_ems` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `cudos_crclm_id` int(11) NOT NULL,
  `ems_crclm_id` int(11) NOT NULL,
  `cudos_term_id` int(11) NOT NULL,
  `ems_term_id` int(11) NOT NULL,
  `created_date` date NOT NULL,
  `created_by` int(11) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_tlo_bloom_level`
--

DROP TABLE IF EXISTS `cudos_map_tlo_bloom_level`;
CREATE TABLE `cudos_map_tlo_bloom_level` (
  `mtbl_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `tlo_id` mediumint(8) unsigned NOT NULL,
  `bld_id` mediumint(8) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mtbl_id`),
  KEY `tlo_id` (`tlo_id`),
  KEY `created_by` (`created_by`,`modified_by`),
  KEY `modified_by` (`modified_by`),
  KEY `bloom_id` (`bloom_id`),
  KEY `bld_id` (`bld_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_tlo_delivery_method`
--

DROP TABLE IF EXISTS `cudos_map_tlo_delivery_method`;
CREATE TABLE `cudos_map_tlo_delivery_method` (
  `map_tlo_dm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `tlo_id` mediumint(8) unsigned DEFAULT NULL,
  `delivery_mtd_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`map_tlo_dm_id`),
  KEY `tlo_id` (`tlo_id`),
  KEY `delivery_mtd_id` (`delivery_mtd_id`),
  KEY `map_tlo_delivery_method_3` (`created_by`),
  KEY `map_tlo_delivery_method_4` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_user_dept`
--

DROP TABLE IF EXISTS `cudos_map_user_dept`;
CREATE TABLE `cudos_map_user_dept` (
  `map_user_dept_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `base_dept_id` int(10) unsigned NOT NULL,
  `assigned_dept_id` int(10) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`map_user_dept_id`),
  KEY `user_id` (`user_id`),
  KEY `base_dept_id` (`base_dept_id`),
  KEY `assigned_dept_id` (`assigned_dept_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_map_user_dept_role`
--

DROP TABLE IF EXISTS `cudos_map_user_dept_role`;
CREATE TABLE `cudos_map_user_dept_role` (
  `map_user_dept_role_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `dept_id` int(10) unsigned NOT NULL,
  `role_id` mediumint(8) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`map_user_dept_role_id`),
  KEY `user_id` (`user_id`),
  KEY `dept_id` (`dept_id`),
  KEY `role_id` (`role_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_master_login_details`
--

DROP TABLE IF EXISTS `cudos_master_login_details`;
CREATE TABLE `cudos_master_login_details` (
  `id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `userid` mediumint(8) unsigned NOT NULL,
  `login_time` datetime DEFAULT NULL,
  `last_login_time` datetime DEFAULT NULL,
  `logout_time` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `FK_master_login_details_1_userid` (`userid`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_master_type`
--

DROP TABLE IF EXISTS `cudos_master_type`;
CREATE TABLE `cudos_master_type` (
  `master_type_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `master_type_name` varchar(100) NOT NULL,
  `master_type_alias_name` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`master_type_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=79 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_master_type_details`
--

DROP TABLE IF EXISTS `cudos_master_type_details`;
CREATE TABLE `cudos_master_type_details` (
  `mt_details_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `master_type_id` mediumint(8) DEFAULT NULL,
  `mt_details_name` varchar(100) NOT NULL,
  `org_type` varchar(100) DEFAULT NULL,
  `parent_id` mediumint(8) unsigned NOT NULL DEFAULT '0',
  `master_type_details_alias_name` varchar(100) DEFAULT NULL,
  `mt_details_name_desc` varchar(2000) DEFAULT NULL,
  `mtd_status` tinyint(1) unsigned DEFAULT '0',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mt_details_id`) USING BTREE,
  KEY `master_type_id` (`master_type_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=699 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_measures`
--

DROP TABLE IF EXISTS `cudos_measures`;
CREATE TABLE `cudos_measures` (
  `msr_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `msr_statement` text CHARACTER SET utf8 NOT NULL,
  `pi_id` mediumint(8) unsigned NOT NULL,
  `pi_codes` varchar(10) DEFAULT NULL,
  `import_ref_msr_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`msr_id`),
  KEY `pi_id` (`pi_id`),
  KEY `pi_codes` (`pi_codes`)
) ENGINE=InnoDB AUTO_INCREMENT=24 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_my_qualification`
--

DROP TABLE IF EXISTS `cudos_my_qualification`;
CREATE TABLE `cudos_my_qualification` (
  `my_qua_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned DEFAULT NULL,
  `degree` mediumint(8) unsigned DEFAULT NULL,
  `university` varchar(500) DEFAULT NULL,
  `yog` date DEFAULT NULL,
  `specialization` mediumint(8) unsigned DEFAULT NULL,
  `specialization_detl` varchar(500) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`my_qua_id`),
  KEY `user_id` (`user_id`),
  KEY `degree` (`degree`),
  KEY `specialization` (`specialization`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_my_workload`
--

DROP TABLE IF EXISTS `cudos_my_workload`;
CREATE TABLE `cudos_my_workload` (
  `my_wid` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned DEFAULT NULL,
  `program_type` mediumint(8) unsigned DEFAULT NULL,
  `program` mediumint(8) unsigned DEFAULT NULL,
  `dept_id` mediumint(8) unsigned DEFAULT NULL,
  `program_category` varchar(500) DEFAULT NULL,
  `year` mediumint(8) unsigned DEFAULT NULL,
  `accademic_year` date DEFAULT NULL,
  `workload_percent` float(8,2) unsigned DEFAULT NULL,
  `workload_hours` float DEFAULT NULL,
  `work_type` mediumint(8) unsigned NOT NULL,
  `type_of_work` varchar(500) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`my_wid`),
  KEY `user_id` (`user_id`),
  KEY `program_type` (`program_type`),
  KEY `dept_id` (`dept_id`),
  KEY `program` (`program`),
  KEY `work_type` (`work_type`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_email`
--

DROP TABLE IF EXISTS `cudos_nba_email`;
CREATE TABLE `cudos_nba_email` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `email_id` varchar(100) NOT NULL,
  `nba_id` int(11) unsigned NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_filters`
--

DROP TABLE IF EXISTS `cudos_nba_filters`;
CREATE TABLE `cudos_nba_filters` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `nba_sar_view_id` int(11) unsigned NOT NULL,
  `filter_ids` varchar(45) DEFAULT NULL,
  `filter_value` varchar(45) NOT NULL,
  `nba_id` int(11) unsigned DEFAULT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  KEY `nba_report_id` (`nba_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_guidelines`
--

DROP TABLE IF EXISTS `cudos_nba_guidelines`;
CREATE TABLE `cudos_nba_guidelines` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `nba_sar_id` int(11) unsigned NOT NULL,
  `nba_identity_id` varchar(45) DEFAULT NULL,
  `guideline` text,
  PRIMARY KEY (`id`),
  KEY `nba_sar_id` (`nba_sar_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_guidelines_master`
--

DROP TABLE IF EXISTS `cudos_nba_guidelines_master`;
CREATE TABLE `cudos_nba_guidelines_master` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `guideline` text CHARACTER SET utf8 NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_required_faculties`
--

DROP TABLE IF EXISTS `cudos_nba_required_faculties`;
CREATE TABLE `cudos_nba_required_faculties` (
  `id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `start_year` varchar(5000) NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `RF1` varchar(5000) NOT NULL,
  `RF2` varchar(5000) NOT NULL,
  `RF3` varchar(5000) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `dept_id` (`dept_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_sar`
--

DROP TABLE IF EXISTS `cudos_nba_sar`;
CREATE TABLE `cudos_nba_sar` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `label` text CHARACTER SET utf8 NOT NULL,
  `parent_id` int(11) NOT NULL,
  `has_child` tinyint(1) unsigned NOT NULL,
  `tier_id` int(11) unsigned DEFAULT NULL,
  `order_by` int(11) unsigned NOT NULL,
  `input_val` int(11) unsigned NOT NULL DEFAULT '0',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_sar_description`
--

DROP TABLE IF EXISTS `cudos_nba_sar_description`;
CREATE TABLE `cudos_nba_sar_description` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `nba_sar_id` int(11) unsigned NOT NULL,
  `description` text CHARACTER SET utf8,
  `identity_id` varchar(45) NOT NULL,
  `nba_id` int(11) unsigned NOT NULL,
  PRIMARY KEY (`id`),
  KEY `FK_nba_sar_description_1` (`nba_sar_id`),
  KEY `FK_nba_sar_description_nba_id` (`nba_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_sar_js`
--

DROP TABLE IF EXISTS `cudos_nba_sar_js`;
CREATE TABLE `cudos_nba_sar_js` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `js_path` varchar(100) NOT NULL,
  `tier_id` int(11) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_sar_report`
--

DROP TABLE IF EXISTS `cudos_nba_sar_report`;
CREATE TABLE `cudos_nba_sar_report` (
  `nba_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `tier_id` mediumint(8) unsigned NOT NULL,
  `start_year` year(4) NOT NULL,
  `end_year` year(4) NOT NULL,
  `report_acronym` varchar(100) NOT NULL,
  `sar_template_revision` varchar(200) DEFAULT NULL,
  `ug_type` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`nba_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `tier_id` (`tier_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_sar_view`
--

DROP TABLE IF EXISTS `cudos_nba_sar_view`;
CREATE TABLE `cudos_nba_sar_view` (
  `id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `nba_sar_id` int(11) unsigned NOT NULL,
  `view_type` varchar(45) NOT NULL,
  `view_name` varchar(100) DEFAULT NULL,
  `identity_id` varchar(45) NOT NULL,
  `order_by` int(11) unsigned NOT NULL,
  PRIMARY KEY (`id`),
  KEY `FK_nba_view_1` (`nba_sar_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nba_tier`
--

DROP TABLE IF EXISTS `cudos_nba_tier`;
CREATE TABLE `cudos_nba_tier` (
  `tier_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgmtype_name` varchar(100) NOT NULL,
  `tier` varchar(10) NOT NULL,
  `pgmtype_name_alias` varchar(255) DEFAULT NULL,
  `nba_sar_type_id` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`tier_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nirf_criterias_marks`
--

DROP TABLE IF EXISTS `cudos_nirf_criterias_marks`;
CREATE TABLE `cudos_nirf_criterias_marks` (
  `ncm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `start_year` mediumint(8) unsigned DEFAULT NULL,
  `sanctioned_intake_marks` mediumint(8) unsigned DEFAULT NULL,
  `total_actual_student_strength` mediumint(8) DEFAULT NULL,
  `placement_higher_studies` mediumint(8) unsigned NOT NULL,
  `phd_details` mediumint(8) unsigned NOT NULL,
  `financial_resources_capital_expenditure` mediumint(8) DEFAULT NULL,
  `financial_resources_operational_expenditure` mediumint(8) DEFAULT NULL,
  `ipr_details` mediumint(8) DEFAULT NULL,
  `sponsored_research_details` mediumint(8) DEFAULT NULL,
  `consultancy_project_details` mediumint(8) DEFAULT NULL,
  `pcs_details` mediumint(8) DEFAULT NULL,
  `faculty_details` mediumint(8) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`ncm_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_nirf_document`
--

DROP TABLE IF EXISTS `cudos_nirf_document`;
CREATE TABLE `cudos_nirf_document` (
  `nirf_doc_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `start_year` year(4) DEFAULT NULL,
  `end_year` year(4) DEFAULT NULL,
  `link` varchar(300) DEFAULT NULL,
  `yr_count` varchar(255) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`nirf_doc_id`),
  KEY `nirf_document_ibfk_1` (`created_by`),
  KEY `nirf_document_ibfk_2` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_non_teaching_support`
--

DROP TABLE IF EXISTS `cudos_non_teaching_support`;
CREATE TABLE `cudos_non_teaching_support` (
  `nts_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `staff_name` varchar(200) NOT NULL,
  `designation` varchar(200) NOT NULL,
  `joining_date` date DEFAULT NULL,
  `quali_at_joining` varchar(200) NOT NULL,
  `quali_now` varchar(200) NOT NULL,
  `other_tech_skill_gained` varchar(200) NOT NULL,
  `responsibility` varchar(2000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`nts_id`),
  KEY `dept_id` (`dept_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_date` (`modified_date`),
  KEY `non_teaching_support_ibfk_3` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_notes`
--

DROP TABLE IF EXISTS `cudos_notes`;
CREATE TABLE `cudos_notes` (
  `notes_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `notes` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `term_id` mediumint(8) DEFAULT NULL,
  `particular_id` mediumint(8) DEFAULT NULL,
  `entity_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) DEFAULT NULL,
  `modified_by` mediumint(8) DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`notes_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `term_id` (`term_id`),
  KEY `entity_id` (`entity_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_online_resources`
--

DROP TABLE IF EXISTS `cudos_online_resources`;
CREATE TABLE `cudos_online_resources` (
  `resource_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `resource_link` varchar(100) NOT NULL,
  `description` varchar(200) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`resource_id`),
  KEY `fk_online_resources_course` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_org_complex_activities`
--

DROP TABLE IF EXISTS `cudos_org_complex_activities`;
CREATE TABLE `cudos_org_complex_activities` (
  `oca_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `oca_attr_code` varchar(10) NOT NULL,
  `oca_attr_desc` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `oca_attr_characteristics` varchar(5000) CHARACTER SET utf8 NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`oca_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_org_complex_problems`
--

DROP TABLE IF EXISTS `cudos_org_complex_problems`;
CREATE TABLE `cudos_org_complex_problems` (
  `ocp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `ocp_attr_code` varchar(10) NOT NULL,
  `ocp_attr_desc` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `ocp_attr_characteristics` varchar(5000) CHARACTER SET utf8 NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`ocp_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_org_config`
--

DROP TABLE IF EXISTS `cudos_org_config`;
CREATE TABLE `cudos_org_config` (
  `org_config_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `org_id` mediumint(8) unsigned NOT NULL,
  `config` varchar(50) CHARACTER SET utf8 DEFAULT NULL,
  `value` varchar(50) CHARACTER SET utf8 DEFAULT NULL,
  `value_description` text,
  PRIMARY KEY (`org_config_id`),
  KEY `org_id` (`org_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_org_knowledge_profiles`
--

DROP TABLE IF EXISTS `cudos_org_knowledge_profiles`;
CREATE TABLE `cudos_org_knowledge_profiles` (
  `okp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `okp_attr_code` varchar(10) NOT NULL,
  `okp_attr_description` varchar(5000) CHARACTER SET utf8 NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`okp_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_org_main_occasion_type`
--

DROP TABLE IF EXISTS `cudos_org_main_occasion_type`;
CREATE TABLE `cudos_org_main_occasion_type` (
  `mot_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `mot_name` varchar(150) NOT NULL,
  `mot_description` varchar(500) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mot_id`),
  UNIQUE KEY `uq_org_main_occasion_type_name` (`mot_name`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8;

-- Definition of table `cudos_org_mission_map`
--

DROP TABLE IF EXISTS `cudos_org_mission_map`;
CREATE TABLE `cudos_org_mission_map` (
  `org_mission_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `org_id` mediumint(8) unsigned NOT NULL,
  `mission_element` text CHARACTER SET utf8,
  PRIMARY KEY (`org_mission_id`),
  KEY `org_id` (`org_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_org_sub_occasion_type`
--

DROP TABLE IF EXISTS `cudos_org_sub_occasion_type`;
CREATE TABLE `cudos_org_sub_occasion_type` (
  `sot_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `mot_id` mediumint(8) unsigned NOT NULL,
  `sot_name` varchar(150) NOT NULL,
  `sot_description` varchar(500) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`sot_id`),
  UNIQUE KEY `uq_org_sub_occasion_type` (`mot_id`,`sot_name`)
) ENGINE=InnoDB AUTO_INCREMENT=25 DEFAULT CHARSET=utf8;

-- Definition of table `cudos_organisation`
--

DROP TABLE IF EXISTS `cudos_organisation`;
CREATE TABLE `cudos_organisation` (
  `org_id` mediumint(8) unsigned NOT NULL,
  `org_type` varchar(10) DEFAULT NULL,
  `org_society` varchar(200) CHARACTER SET utf8 DEFAULT NULL,
  `org_name` varchar(500) CHARACTER SET utf8 NOT NULL,
  `org_desc` varchar(2500) CHARACTER SET utf8 DEFAULT NULL,
  `vision` text CHARACTER SET utf8,
  `mandate` text CHARACTER SET utf8,
  `mission` text CHARACTER SET utf8,
  `theory_iso_code` varchar(50) DEFAULT NULL,
  `lab_iso_code` varchar(50) DEFAULT NULL,
  `education_system_flag` tinyint(1) unsigned DEFAULT '0',
  `oe_pi_flag` tinyint(1) unsigned DEFAULT '0',
  `clo_bl_flag` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `faculty_display_mode_flag` mediumint(4) unsigned NOT NULL DEFAULT '0',
  `indv_mapping_justify_flag` tinyint(1) DEFAULT '0',
  `mte_flag` tinyint(1) unsigned DEFAULT '0',
  `base_url` varchar(500) DEFAULT NULL,
  `tee_section_flag` mediumint(4) unsigned NOT NULL,
  `captcha_status` int(1) NOT NULL DEFAULT '0',
  `captcha_attempts` int(1) NOT NULL DEFAULT '1',
  `crs_unitization_flag` int(1) NOT NULL DEFAULT '0',
  `bos_approval` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `reviewer_approval` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `target_set_by` tinyint(1) unsigned NOT NULL DEFAULT '1',
  `FY_section` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `BW_section` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `roll_number_flag` tinyint(1) NOT NULL DEFAULT '0',
  `lesson_plan_type` int(2) NOT NULL DEFAULT '0',
  `tlo_flag` int(11) NOT NULL DEFAULT '1',
  `bos_flag` tinyint(1) NOT NULL DEFAULT '0',
  `ionlms_flag` tinyint(1) NOT NULL DEFAULT '0',
  `po_dirt_indirt_flag` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `co_wise_threshold_flag` tinyint(1) DEFAULT '0',
  `univ_type_flag` tinyint(4) DEFAULT '0',
  `lms_academic_monitor_rpt_flag` tinyint(1) NOT NULL DEFAULT '0',
  `qp_or_mapping_flag` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `fp_max_attempts` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `student_target` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `tee_student_marks_import_section_wise` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `student_passing_marks` tinyint(1) unsigned NOT NULL DEFAULT '3',
  `stud_marks_download` tinyint(1) unsigned DEFAULT '0',
  `crclm_stud_record_flag` tinyint(1) unsigned DEFAULT '0',
  `sms_alert_flag` tinyint(1) unsigned DEFAULT '0',
  `sms_user` varchar(45) DEFAULT NULL,
  `sms_pass` varchar(500) DEFAULT NULL,
  `sms_from` varchar(45) DEFAULT NULL,
  `sms_url` varchar(250) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `marks_fetch_from` mediumint(8) unsigned DEFAULT NULL,
  `lms_stud_crs_reg` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `email` int(11) NOT NULL DEFAULT '0' COMMENT '0 - disabled, 1 - enabled',
  `lms_mmp_flag` tinyint(1) NOT NULL DEFAULT '0',
  `lms_student_picture_flag` tinyint(1) NOT NULL DEFAULT '0',
  `std_app_flag` int(11) NOT NULL COMMENT '0 - disabled, 1 - enabled',
  `parent_app_flag` int(11) NOT NULL COMMENT '0 - disabled, 1 - enabled',
  `ems_integration` tinyint(4) NOT NULL DEFAULT '0',
  `whatsapp_notification` tinyint(1) DEFAULT '0',
  `whatsapp_integration_type` tinyint(1) DEFAULT '0',
  `student_show_quiz_marks` tinyint(1) DEFAULT '0',
  `ionedu_flag` tinyint(4) NOT NULL DEFAULT '0',
  PRIMARY KEY (`org_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_peo`
--

DROP TABLE IF EXISTS `cudos_peo`;
CREATE TABLE `cudos_peo` (
  `peo_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `peo_reference` varchar(10) DEFAULT NULL,
  `peo_statement` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `peo_type_id` mediumint(8) unsigned DEFAULT NULL,
  `state_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `import_ref_peo_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`peo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `peo_type_id` (`peo_type_id`),
  KEY `state_id` (`state_id`),
  KEY `state_id_2` (`state_id`),
  KEY `state_id_3` (`state_id`)
) ENGINE=InnoDB AUTO_INCREMENT=1334 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_peo_me_map`
--

DROP TABLE IF EXISTS `cudos_peo_me_map`;
CREATE TABLE `cudos_peo_me_map` (
  `pm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `peo_id` mediumint(8) unsigned NOT NULL,
  `me_id` mediumint(8) NOT NULL,
  `dept_id` int(10) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `map_level` varchar(100) DEFAULT NULL,
  `justification` text,
  `created_date` date DEFAULT NULL,
  `created_by` int(10) unsigned NOT NULL,
  PRIMARY KEY (`pm_id`),
  KEY `peo_id` (`peo_id`),
  KEY `me_id` (`me_id`),
  KEY `dept_id` (`dept_id`),
  KEY `academic_batch_id` (`academic_batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_peo_po_approver`
--

DROP TABLE IF EXISTS `cudos_peo_po_approver`;
CREATE TABLE `cudos_peo_po_approver` (
  `aid` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `entity_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `approver_id` int(10) unsigned NOT NULL,
  `dept_id` int(10) unsigned NOT NULL,
  `last_date` date NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`aid`),
  KEY `idx_cudos_peo_po_entity` (`entity_id`),
  KEY `idx_cudos_peo_po_batch` (`academic_batch_id`),
  KEY `idx_cudos_peo_po_approver` (`approver_id`),
  KEY `idx_cudos_peo_po_dept` (`dept_id`),
  KEY `idx_cudos_peo_po_created_by` (`created_by`),
  KEY `idx_cudos_peo_po_modified_by` (`modified_by`),
  KEY `approver_id` (`approver_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `dept_id` (`dept_id`),
  KEY `entity_id` (`entity_id`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_peo_po_owner`
--

DROP TABLE IF EXISTS `cudos_peo_po_owner`;
CREATE TABLE `cudos_peo_po_owner` (
  `oid` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `entity_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `owner_id` mediumint(8) unsigned NOT NULL,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `last_date` date NOT NULL,
  `created_by` mediumint(8) unsigned NOT NULL,
  `modified_by` mediumint(8) unsigned NOT NULL,
  `created_date` date NOT NULL,
  `modified_date` date NOT NULL,
  PRIMARY KEY (`oid`),
  KEY `entity_id` (`entity_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `owner_id` (`owner_id`),
  KEY `dept_id` (`dept_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_peo_po_validator`
--

DROP TABLE IF EXISTS `cudos_peo_po_validator`;
CREATE TABLE `cudos_peo_po_validator` (
  `vid` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `entity_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `validator_id` mediumint(8) unsigned NOT NULL,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `last_date` date NOT NULL,
  `created_by` mediumint(8) unsigned NOT NULL,
  `modified_by` mediumint(8) unsigned NOT NULL,
  `created_date` date NOT NULL,
  `modified_date` date NOT NULL,
  PRIMARY KEY (`vid`),
  KEY `entity_id` (`entity_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `validator_id` (`validator_id`),
  KEY `dept_id` (`dept_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_performance_indicator`
--

DROP TABLE IF EXISTS `cudos_performance_indicator`;
CREATE TABLE `cudos_performance_indicator` (
  `pi_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pi_statement` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `po_id` mediumint(8) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `import_ref_pi_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`pi_id`),
  KEY `po_id` (`po_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=34 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_performance_level_po`
--

DROP TABLE IF EXISTS `cudos_performance_level_po`;
CREATE TABLE `cudos_performance_level_po` (
  `plp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(11) unsigned DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `performance_level_name` varchar(50) DEFAULT NULL,
  `performance_level_name_alias` varchar(50) DEFAULT NULL,
  `performance_level_value` mediumint(8) unsigned DEFAULT NULL,
  `description` varchar(2000) DEFAULT NULL,
  `start_range` float(8,2) DEFAULT NULL,
  `conditional_opr` varchar(4) DEFAULT NULL,
  `end_range` float(8,2) DEFAULT NULL,
  `created_by` int(11) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(11) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`plp_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `po_id` (`po_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_permission`
--

DROP TABLE IF EXISTS `cudos_permission`;
CREATE TABLE `cudos_permission` (
  `permission_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `permission_function` varchar(200) NOT NULL,
  `permission_type` enum('create','delete','read','update','status','review','approve') NOT NULL,
  `permission_category` enum('admin','program_owner','course_owner') NOT NULL,
  `description` varchar(500) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`permission_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_pgm_complex_activities`
--

DROP TABLE IF EXISTS `cudos_pgm_complex_activities`;
CREATE TABLE `cudos_pgm_complex_activities` (
  `pca_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgm_id` int(10) unsigned NOT NULL,
  `pca_attr_code` varchar(10) NOT NULL,
  `pca_attr_desc` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `pca_attr_characteristics` varchar(5000) CHARACTER SET utf8 NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`pca_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_pgm_complex_problems`
--

DROP TABLE IF EXISTS `cudos_pgm_complex_problems`;
CREATE TABLE `cudos_pgm_complex_problems` (
  `pcp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgm_id` int(10) unsigned NOT NULL,
  `pcp_attr_code` varchar(10) NOT NULL,
  `pcp_attr_desc` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `pcp_attr_characteristics` varchar(5000) CHARACTER SET utf8 NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`pcp_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_pgm_knowledge_profiles`
--

DROP TABLE IF EXISTS `cudos_pgm_knowledge_profiles`;
CREATE TABLE `cudos_pgm_knowledge_profiles` (
  `pkp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgm_id` int(10) unsigned NOT NULL,
  `pkp_attr_code` varchar(10) NOT NULL,
  `pkp_attr_description` varchar(5000) CHARACTER SET utf8 NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`pkp_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=178 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_phd_stud_info`
--

DROP TABLE IF EXISTS `cudos_phd_stud_info`;
CREATE TABLE `cudos_phd_stud_info` (
  `phd_stud_id` int(11) NOT NULL AUTO_INCREMENT,
  `stud_enrolled` int(11) DEFAULT NULL,
  `stud_grad` int(11) DEFAULT NULL,
  `acc_year` int(11) DEFAULT NULL,
  `dept_id` int(11) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`phd_stud_id`) USING BTREE
) ENGINE=MyISAM AUTO_INCREMENT=7 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_pi_type`
--

DROP TABLE IF EXISTS `cudos_pi_type`;
CREATE TABLE `cudos_pi_type` (
  `pi_type_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pi_type_name` varchar(100) NOT NULL,
  `pi_type_description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date NOT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date NOT NULL,
  PRIMARY KEY (`pi_type_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_placement`
--

DROP TABLE IF EXISTS `cudos_placement`;
CREATE TABLE `cudos_placement` (
  `plmt_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `company_id` mediumint(8) unsigned NOT NULL,
  `role_offered` varchar(100) DEFAULT NULL,
  `pay` decimal(10,2) DEFAULT NULL,
  `place_posting` varchar(100) DEFAULT NULL,
  `no_of_vacancies` mediumint(8) unsigned DEFAULT NULL,
  `cut_off_percent` float(8,2) unsigned DEFAULT NULL,
  `visit_date` date DEFAULT NULL,
  `interview_date` date DEFAULT NULL,
  `description` varchar(2000) DEFAULT NULL,
  `company_university` smallint(1) unsigned NOT NULL DEFAULT '0',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`plmt_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `company_id` (`company_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_placement_curriculum`
--

DROP TABLE IF EXISTS `cudos_placement_curriculum`;
CREATE TABLE `cudos_placement_curriculum` (
  `plmt_crclm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `plmt_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`plmt_crclm_id`),
  KEY `plmt_id` (`plmt_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_placement_dept`
--

DROP TABLE IF EXISTS `cudos_placement_dept`;
CREATE TABLE `cudos_placement_dept` (
  `plmt_dept_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `plmt_id` mediumint(8) unsigned NOT NULL,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`plmt_dept_id`),
  KEY `plmt_id` (`plmt_id`),
  KEY `dept_id` (`dept_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_placement_entrepreneur`
--

DROP TABLE IF EXISTS `cudos_placement_entrepreneur`;
CREATE TABLE `cudos_placement_entrepreneur` (
  `e_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `name` varchar(100) DEFAULT NULL,
  `start_date` date DEFAULT NULL,
  `sector` varchar(100) DEFAULT NULL,
  `location` varchar(100) DEFAULT NULL,
  `name_of_company` varchar(100) DEFAULT NULL,
  `description` varchar(2000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`e_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_placement_intake`
--

DROP TABLE IF EXISTS `cudos_placement_intake`;
CREATE TABLE `cudos_placement_intake` (
  `plmt_intake_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `company_id` mediumint(8) unsigned NOT NULL,
  `plmt_id` mediumint(8) unsigned NOT NULL,
  `caste_id` mediumint(8) unsigned NOT NULL,
  `intake_male` mediumint(8) unsigned DEFAULT '0',
  `intake_female` mediumint(8) unsigned DEFAULT '0',
  `stud_usn` mediumint(4) unsigned DEFAULT NULL,
  `placed_flag` tinyint(2) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`plmt_intake_id`),
  KEY `plmt_id` (`plmt_id`),
  KEY `company_id` (`company_id`),
  KEY `caste_id` (`caste_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `stud_usn` (`stud_usn`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_placement_program`
--

DROP TABLE IF EXISTS `cudos_placement_program`;
CREATE TABLE `cudos_placement_program` (
  `plmt_prgm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `plmt_id` mediumint(8) unsigned NOT NULL,
  `prgm_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`plmt_prgm_id`),
  KEY `plmt_id` (`plmt_id`,`prgm_id`,`created_by`,`modified_by`),
  KEY `prgm_id` (`prgm_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_placement_sector`
--

DROP TABLE IF EXISTS `cudos_placement_sector`;
CREATE TABLE `cudos_placement_sector` (
  `plmt_sector_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `plmt_id` mediumint(8) unsigned NOT NULL,
  `sector_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`plmt_sector_id`),
  KEY `plmt_id` (`plmt_id`),
  KEY `sector_id` (`sector_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_placement_student_intake`
--

DROP TABLE IF EXISTS `cudos_placement_student_intake`;
CREATE TABLE `cudos_placement_student_intake` (
  `stud_placed_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `plmt_univ_entr_id` mediumint(8) unsigned NOT NULL,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `ssd_id` mediumint(8) unsigned NOT NULL,
  `psi_pnr` varchar(50) DEFAULT NULL,
  `psi_stud_name` varchar(100) DEFAULT NULL,
  `psi_ug_pg` varchar(100) DEFAULT NULL,
  `psi_gradua_year` year(4) DEFAULT NULL,
  `psi_ppo` varchar(100) DEFAULT NULL,
  `psi_domain` varchar(100) DEFAULT NULL,
  `psi_salary` varchar(100) DEFAULT NULL,
  `psi_offer_ltr` varchar(100) DEFAULT NULL,
  `flag` tinyint(1) unsigned NOT NULL,
  `details` varchar(200) DEFAULT NULL,
  `created_on` date NOT NULL,
  `created_by` mediumint(8) unsigned NOT NULL,
  `modified_on` date NOT NULL,
  `modified_by` mediumint(8) unsigned NOT NULL,
  PRIMARY KEY (`stud_placed_id`),
  KEY `plmt_univ_entr_id` (`plmt_univ_entr_id`),
  KEY `dept_id` (`dept_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `ssd_id` (`ssd_id`),
  KEY `ssd_id_2` (`ssd_id`),
  KEY `pgm_id` (`pgm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_placement_upload`
--

DROP TABLE IF EXISTS `cudos_placement_upload`;
CREATE TABLE `cudos_placement_upload` (
  `upload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `plmt_id` mediumint(8) unsigned NOT NULL,
  `file_name` varchar(260) NOT NULL,
  `description` varchar(2000) DEFAULT NULL,
  `actual_date` date DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `type` mediumint(8) unsigned NOT NULL,
  PRIMARY KEY (`upload_id`),
  KEY `plmt_id` (`plmt_id`),
  KEY `created_by` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_plct_companies_list`
--

DROP TABLE IF EXISTS `cudos_plct_companies_list`;
CREATE TABLE `cudos_plct_companies_list` (
  `company_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `company_name` varchar(100) DEFAULT NULL,
  `company_desc` varchar(2000) DEFAULT NULL,
  `company_first_visit` date DEFAULT NULL,
  `category_id` mediumint(8) unsigned DEFAULT NULL,
  `other_type` varchar(100) NOT NULL,
  `sector_id` mediumint(8) unsigned DEFAULT NULL,
  `contact_name` varchar(200) DEFAULT NULL,
  `contact_number` varchar(10) DEFAULT NULL,
  `email` varchar(50) NOT NULL,
  `mom_flag` tinyint(1) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`company_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `category_id` (`category_id`),
  KEY `sector_id` (`sector_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_plct_companies_sector_list`
--

DROP TABLE IF EXISTS `cudos_plct_companies_sector_list`;
CREATE TABLE `cudos_plct_companies_sector_list` (
  `plct_companies_sector_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `company_id` mediumint(8) unsigned NOT NULL,
  `sector_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`plct_companies_sector_id`),
  KEY `company_id` (`company_id`),
  KEY `sector_id` (`sector_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_plct_univ_colg_list`
--

DROP TABLE IF EXISTS `cudos_plct_univ_colg_list`;
CREATE TABLE `cudos_plct_univ_colg_list` (
  `univ_colg_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `univ_colg_name` varchar(100) DEFAULT NULL,
  `univ_colg_desc` varchar(2000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`univ_colg_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `modified_date` (`modified_date`),
  KEY `modified_by_2` (`modified_by`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `dept_id_2` (`dept_id`),
  KEY `pgm_id_2` (`pgm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_plct_univ_colg_upload`
--

DROP TABLE IF EXISTS `cudos_plct_univ_colg_upload`;
CREATE TABLE `cudos_plct_univ_colg_upload` (
  `upload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `univ_colg_id` mediumint(8) unsigned NOT NULL,
  `file_name` varchar(260) NOT NULL,
  `description` varchar(2000) DEFAULT NULL,
  `actual_date` date DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  PRIMARY KEY (`upload_id`),
  KEY `company_id` (`univ_colg_id`),
  KEY `univ_colg_id` (`univ_colg_id`),
  KEY `created_by` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_po`
--

DROP TABLE IF EXISTS `cudos_po`;
CREATE TABLE `cudos_po` (
  `po_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `po_code` varchar(10) NOT NULL,
  `po_reference` varchar(10) DEFAULT NULL,
  `pso_flag` tinyint(1) unsigned DEFAULT '0',
  `po_statement` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `po_type_id` mediumint(8) unsigned DEFAULT NULL,
  `state_id` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `po_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `po_studentthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `justify` varchar(1000) DEFAULT NULL,
  `import_ref_po_id` mediumint(8) unsigned DEFAULT NULL,
  `direct_attainment` int(11) DEFAULT NULL,
  `indirect_attainment` int(11) DEFAULT NULL,
  `extra_curricular` int(11) DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`po_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `po_type` (`po_type_id`),
  KEY `po_type_2` (`po_type_id`),
  KEY `po_type_id` (`po_type_id`)
) ENGINE=InnoDB AUTO_INCREMENT=99 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_po_extra_cocurricular_activity`
--

DROP TABLE IF EXISTS `cudos_po_extra_cocurricular_activity`;
CREATE TABLE `cudos_po_extra_cocurricular_activity` (
  `po_extca_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgm_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `term_id` mediumint(8) unsigned DEFAULT NULL,
  `activity_name` varchar(255) NOT NULL,
  `activity_description` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `organized_by_address` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `conducted_date` date NOT NULL,
  `completion_date` date NOT NULL,
  `finalized` enum('yes','no') NOT NULL DEFAULT 'no',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`po_extca_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `pgm_id` (`pgm_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_po_peo_map`
--

DROP TABLE IF EXISTS `cudos_po_peo_map`;
CREATE TABLE `cudos_po_peo_map` (
  `pp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `peo_id` mediumint(8) unsigned NOT NULL,
  `po_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `map_level` varchar(15) DEFAULT NULL,
  `justification` text,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  PRIMARY KEY (`pp_id`),
  KEY `peo_id` (`peo_id`),
  KEY `po_id` (`po_id`),
  KEY `academic_batch_id` (`academic_batch_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5144 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_po_rubrics_criteria`
--

DROP TABLE IF EXISTS `cudos_po_rubrics_criteria`;
CREATE TABLE `cudos_po_rubrics_criteria` (
  `rubrics_criteria_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `po_extca_id` mediumint(8) unsigned NOT NULL,
  `criteria` varchar(100) CHARACTER SET utf8 NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`rubrics_criteria_id`),
  KEY `po_extca_id` (`po_extca_id`),
  KEY `created_by` (`created_by`,`modified_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_po_rubrics_criteria_desc`
--

DROP TABLE IF EXISTS `cudos_po_rubrics_criteria_desc`;
CREATE TABLE `cudos_po_rubrics_criteria_desc` (
  `criteria_description_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `rubrics_range_id` mediumint(8) unsigned NOT NULL,
  `rubrics_criteria_id` mediumint(8) unsigned NOT NULL,
  `criteria_description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`criteria_description_id`),
  KEY `rubrics_range_id` (`rubrics_range_id`),
  KEY `rubrics_criteria_id` (`rubrics_criteria_id`),
  KEY `created_by` (`created_by`,`modified_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_po_rubrics_direct_attainment`
--

DROP TABLE IF EXISTS `cudos_po_rubrics_direct_attainment`;
CREATE TABLE `cudos_po_rubrics_direct_attainment` (
  `po_rda_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `po_extca_id` mediumint(8) unsigned NOT NULL,
  `rubrics_criteria_id` mediumint(8) unsigned NOT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `po_rubrics_attainment` float(8,2) unsigned DEFAULT NULL,
  `attainment_level` float(8,2) unsigned DEFAULT '0.00',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`po_rda_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `po_extca_id` (`po_extca_id`),
  KEY `rubrics_criteria_id` (`rubrics_criteria_id`),
  KEY `po_id` (`po_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_po_rubrics_range`
--

DROP TABLE IF EXISTS `cudos_po_rubrics_range`;
CREATE TABLE `cudos_po_rubrics_range` (
  `rubrics_range_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `po_extca_id` mediumint(8) unsigned NOT NULL,
  `criteria_range_name` varchar(100) DEFAULT NULL,
  `criteria_range` varchar(20) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`rubrics_range_id`),
  KEY `po_extca_id` (`po_extca_id`),
  KEY `created_by` (`created_by`,`modified_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_po_rubrics_student_assessment_data`
--

DROP TABLE IF EXISTS `cudos_po_rubrics_student_assessment_data`;
CREATE TABLE `cudos_po_rubrics_student_assessment_data` (
  `po_assess_id` int(11) unsigned NOT NULL AUTO_INCREMENT,
  `rubrics_criteria_id` mediumint(8) unsigned NOT NULL,
  `student_name` varchar(100) CHARACTER SET latin1 DEFAULT NULL,
  `student_usn` varchar(50) CHARACTER SET latin1 DEFAULT NULL,
  `secured_marks` float(8,2) unsigned DEFAULT NULL,
  `total_marks` float(8,2) DEFAULT NULL,
  PRIMARY KEY (`po_assess_id`),
  KEY `rubrics_criteria_id` (`rubrics_criteria_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_po_type`
--

DROP TABLE IF EXISTS `cudos_po_type`;
CREATE TABLE `cudos_po_type` (
  `po_type_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `po_type_name` varchar(1000) NOT NULL,
  `po_type_description` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`po_type_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_poactivityavg`
--

DROP TABLE IF EXISTS `cudos_poactivityavg`;
CREATE TABLE `cudos_poactivityavg` (
  `actID` int(11) DEFAULT NULL,
  `actPercentageTbl` int(11) DEFAULT NULL,
  `activityType` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_poattainment`
--

DROP TABLE IF EXISTS `cudos_poattainment`;
CREATE TABLE `cudos_poattainment` (
  `po_id` int(11) DEFAULT NULL,
  `po_reference` varchar(10) DEFAULT NULL,
  `totalDirectAttaintment` decimal(8,2) DEFAULT NULL,
  `directPercentage` decimal(8,2) DEFAULT NULL,
  `directAttaintment` decimal(8,2) DEFAULT NULL,
  `directAttaintment_level` decimal(8,2) DEFAULT NULL,
  `totalIndirectAttaintment` decimal(8,2) DEFAULT NULL,
  `indirectPercentage` decimal(8,2) DEFAULT NULL,
  `indirectAttaintment` decimal(8,2) DEFAULT NULL,
  `indirectAttaintment_level` decimal(8,2) DEFAULT NULL,
  `Attaintment` decimal(8,2) DEFAULT NULL,
  `Attaintment_level` decimal(8,2) DEFAULT NULL
) ENGINE=MyISAM DEFAULT CHARSET=latin1;

-- Definition of table `cudos_poindirectsurveyavg`
--

DROP TABLE IF EXISTS `cudos_poindirectsurveyavg`;
CREATE TABLE `cudos_poindirectsurveyavg` (
  `surveyID` int(11) DEFAULT NULL,
  `surveyPercentageTbl` int(11) DEFAULT NULL,
  `suType` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_predecessor_courses`
--

DROP TABLE IF EXISTS `cudos_predecessor_courses`;
CREATE TABLE `cudos_predecessor_courses` (
  `predecessor_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `crs_id` mediumint(8) unsigned NOT NULL,
  `predecessor_course` text CHARACTER SET utf8,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`predecessor_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_product_release_version`
--

DROP TABLE IF EXISTS `cudos_product_release_version`;
CREATE TABLE `cudos_product_release_version` (
  `id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `org_id` mediumint(8) unsigned NOT NULL,
  `version_code` varchar(50) CHARACTER SET utf8 DEFAULT NULL,
  `description` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `release_date` date DEFAULT NULL,
  `footer_caption` varchar(50) CHARACTER SET utf8 DEFAULT NULL,
  `status` tinyint(3) unsigned DEFAULT NULL,
  `released_by` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `org_id` (`org_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_prof_society_chapter`
--

DROP TABLE IF EXISTS `cudos_prof_society_chapter`;
CREATE TABLE `cudos_prof_society_chapter` (
  `prof_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `prof_dept_id` mediumint(8) unsigned NOT NULL,
  `prof_name` varchar(100) DEFAULT NULL,
  `event` varchar(1000) DEFAULT NULL,
  `resource_person` varchar(50) DEFAULT NULL,
  `level` mediumint(8) unsigned NOT NULL DEFAULT '67',
  `prof_year` date DEFAULT NULL,
  `prof_desc` varchar(2000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`prof_id`),
  KEY `prof_dept_id` (`prof_dept_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `prof_dept_id_2` (`prof_dept_id`),
  KEY `created_by_2` (`created_by`),
  KEY `modified_by_2` (`modified_by`),
  KEY `level_fk_1` (`level`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_prof_society_chapter_upload`
--

DROP TABLE IF EXISTS `cudos_prof_society_chapter_upload`;
CREATE TABLE `cudos_prof_society_chapter_upload` (
  `upload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `prof_id` mediumint(8) unsigned NOT NULL,
  `upload_file_name` varchar(260) NOT NULL,
  `upload_desc` varchar(2000) DEFAULT NULL,
  `upload_actual_date` date DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  PRIMARY KEY (`upload_id`),
  KEY `prof_id` (`prof_id`),
  KEY `created_by` (`created_by`),
  KEY `created_by_2` (`created_by`),
  KEY `prof_id_2` (`prof_id`),
  KEY `created_by_3` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_professional_bodies`
--

DROP TABLE IF EXISTS `cudos_professional_bodies`;
CREATE TABLE `cudos_professional_bodies` (
  `prof_body_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `organization_name` varchar(1000) NOT NULL,
  `membership_no` varchar(100) NOT NULL,
  `membership_type` varchar(100) NOT NULL,
  `from_date` date DEFAULT NULL,
  `to_date` date DEFAULT NULL,
  `description` mediumtext,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`prof_body_id`),
  KEY `professional_bodies_ibfk_1` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `nba_sar_type_id` (`nba_sar_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_program_mode`
--

DROP TABLE IF EXISTS `cudos_program_mode`;
CREATE TABLE `cudos_program_mode` (
  `mode_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `mode_name` varchar(40) NOT NULL,
  `mode_description` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`mode_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by_2` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_program_type`
--

DROP TABLE IF EXISTS `cudos_program_type`;
CREATE TABLE `cudos_program_type` (
  `pgmtype_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgmtype_name` varchar(100) NOT NULL,
  `pgmtype_description` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '1',
  PRIMARY KEY (`pgmtype_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_publ_tech_magazine`
--

DROP TABLE IF EXISTS `cudos_publ_tech_magazine`;
CREATE TABLE `cudos_publ_tech_magazine` (
  `publ_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `publ_dept_id` mediumint(8) unsigned NOT NULL,
  `publ_name` varchar(200) DEFAULT NULL,
  `publ_type` mediumint(8) unsigned DEFAULT NULL,
  `publ_date` date DEFAULT NULL,
  `publ_desc` varchar(2000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`publ_id`),
  KEY `publ_dept_id` (`publ_dept_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `publ_type` (`publ_type`),
  KEY `publ_dept_id_2` (`publ_dept_id`),
  KEY `created_by_2` (`created_by`),
  KEY `modified_by_2` (`modified_by`),
  KEY `publ_type_2` (`publ_type`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_publ_tech_magazine_upload`
--

DROP TABLE IF EXISTS `cudos_publ_tech_magazine_upload`;
CREATE TABLE `cudos_publ_tech_magazine_upload` (
  `upload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `publ_id` mediumint(8) unsigned NOT NULL,
  `upload_file_name` varchar(260) NOT NULL,
  `upload_desc` varchar(2000) DEFAULT NULL,
  `upload_actual_date` date DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  PRIMARY KEY (`upload_id`),
  KEY `publ_id` (`publ_id`),
  KEY `created_by` (`created_by`),
  KEY `publ_id_2` (`publ_id`),
  KEY `created_by_2` (`created_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_publications`
--

DROP TABLE IF EXISTS `cudos_publications`;
CREATE TABLE `cudos_publications` (
  `publication_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `semester_id` mediumint(8) NOT NULL,
  `title` varchar(5000) DEFAULT NULL,
  `co_authors` varchar(5000) DEFAULT NULL,
  `journal_name` varchar(5000) DEFAULT NULL,
  `vol_no` varchar(50) DEFAULT NULL,
  `issue_no` int(10) unsigned DEFAULT NULL,
  `page_no` varchar(50) DEFAULT NULL,
  `year` int(4) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`publication_id`),
  KEY `publications_ibfk_2` (`dept_id`),
  KEY `publications_ibfk_3` (`pgm_id`),
  KEY `publications_ibfk_4` (`academic_batch_id`),
  KEY `publications_ibfk_5` (`semester_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_publications_awards`
--

DROP TABLE IF EXISTS `cudos_publications_awards`;
CREATE TABLE `cudos_publications_awards` (
  `publ_award_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `semester_id` mediumint(8) NOT NULL,
  `crs_id` mediumint(8) unsigned NOT NULL,
  `title` varchar(5000) NOT NULL,
  `participants` varchar(5000) NOT NULL,
  `level_of_presentation` mediumint(8) unsigned NOT NULL,
  `position` varchar(5000) NOT NULL,
  `venue` varchar(100) NOT NULL,
  `abstract` varchar(5000) NOT NULL,
  `date` date NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`publ_award_id`),
  KEY `publications_awards_ibfk_2` (`dept_id`),
  KEY `publications_awards_ibfk_3` (`pgm_id`),
  KEY `publications_awards_ibfk_4` (`academic_batch_id`),
  KEY `publications_awards_ibfk_5` (`semester_id`),
  KEY `level_of_presentation` (`level_of_presentation`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_qp_definition`
--

DROP TABLE IF EXISTS `cudos_qp_definition`;
CREATE TABLE `cudos_qp_definition` (
  `qpd_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qpf_id` mediumint(8) unsigned DEFAULT NULL,
  `qpd_type` mediumint(8) unsigned DEFAULT NULL,
  `cia_model_qp` mediumint(8) unsigned DEFAULT '0',
  `qp_rollout` tinyint(4) DEFAULT NULL,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) unsigned DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `lms_ciatee_stud_avg_score` float(10,2) DEFAULT NULL,
  `qpd_title` varchar(100) CHARACTER SET utf8 DEFAULT NULL,
  `qpd_timing` varchar(8) DEFAULT NULL,
  `qpd_gt_marks` float unsigned DEFAULT NULL,
  `qpd_max_marks` float DEFAULT NULL,
  `qpd_notes` text CHARACTER SET utf8,
  `qpd_num_units` mediumint(8) DEFAULT NULL,
  `rubrics_flag` tinyint(1) DEFAULT '0',
  `ao_method_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_qpd_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`qpd_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `semester_id` (`semester_id`),
  KEY `qpd_type` (`qpd_type`),
  KEY `ao_method_id` (`ao_method_id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_qp_framework`
--

DROP TABLE IF EXISTS `cudos_qp_framework`;
CREATE TABLE `cudos_qp_framework` (
  `qpf_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `pgm_id` int(10) unsigned DEFAULT NULL,
  `qpf_type` varchar(100) DEFAULT NULL,
  `qpf_title` varchar(100) CHARACTER SET utf8 DEFAULT NULL,
  `qpf_num_units` mediumint(8) DEFAULT NULL,
  `qpf_gt_marks` float DEFAULT NULL,
  `qpf_max_marks` float DEFAULT NULL,
  `qpf_notes` text CHARACTER SET utf8,
  `qpf_instructions` text CHARACTER SET utf8,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `pgmtype_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`qpf_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `pgmtype_id` (`pgmtype_id`)
) ENGINE=InnoDB AUTO_INCREMENT=133 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_qp_mainquestion_definition`
--

DROP TABLE IF EXISTS `cudos_qp_mainquestion_definition`;
CREATE TABLE `cudos_qp_mainquestion_definition` (
  `qp_mq_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qp_unitd_id` mediumint(8) unsigned DEFAULT NULL,
  `qp_mq_flag` mediumint(8) DEFAULT NULL,
  `qp_mq_code` varchar(50) DEFAULT NULL,
  `qp_subq_code` varchar(50) DEFAULT NULL,
  `qp_content` mediumtext CHARACTER SET utf8,
  `qp_subq_marks` decimal(19,2) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_qp_mq_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`qp_mq_id`),
  KEY `qp_unitd_id` (`qp_unitd_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=159 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_qp_mapping_definition`
--

DROP TABLE IF EXISTS `cudos_qp_mapping_definition`;
CREATE TABLE `cudos_qp_mapping_definition` (
  `qp_map_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qp_mq_id` mediumint(8) unsigned DEFAULT NULL,
  `entity_id` mediumint(8) unsigned DEFAULT NULL,
  `actual_mapped_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `mapped_marks` float NOT NULL,
  `mapped_percentage` int(10) unsigned NOT NULL,
  `import_ref_qp_map_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`qp_map_id`),
  KEY `qp_mq_id` (`qp_mq_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `entity_id` (`entity_id`),
  KEY `IDX_actual_mapping_id` (`actual_mapped_id`)
) ENGINE=InnoDB AUTO_INCREMENT=381 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_qp_mq_upload`
--

DROP TABLE IF EXISTS `cudos_qp_mq_upload`;
CREATE TABLE `cudos_qp_mq_upload` (
  `qp_mq_upl_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qp_mq_id` mediumint(8) unsigned DEFAULT NULL,
  `qp_upl_filename` varchar(100) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`qp_mq_upl_id`),
  KEY `qp_mq_id` (`qp_mq_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_qp_or_mapping_definition`
--

DROP TABLE IF EXISTS `cudos_qp_or_mapping_definition`;
CREATE TABLE `cudos_qp_or_mapping_definition` (
  `qp_or_map_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qpd_id` mediumint(8) unsigned DEFAULT NULL,
  `question_one` varchar(1000) DEFAULT NULL,
  `question_two` varchar(1000) DEFAULT NULL,
  `or_type` tinyint(1) unsigned NOT NULL DEFAULT '0',
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`qp_or_map_id`),
  KEY `qpd_id` (`qpd_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=108 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_qp_tee_upload`
--

DROP TABLE IF EXISTS `cudos_qp_tee_upload`;
CREATE TABLE `cudos_qp_tee_upload` (
  `qp_tee_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qpd_id` mediumint(8) unsigned DEFAULT NULL,
  `qpd_type` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `file_name` varchar(300) CHARACTER SET utf8 DEFAULT NULL,
  `upload_by` mediumint(8) unsigned DEFAULT NULL,
  `uplaod_date` date DEFAULT NULL,
  PRIMARY KEY (`qp_tee_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `upload_by` (`upload_by`),
  KEY `qpd_type` (`qpd_type`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_qp_upload`
--

DROP TABLE IF EXISTS `cudos_qp_upload`;
CREATE TABLE `cudos_qp_upload` (
  `doc_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(10) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned DEFAULT NULL,
  `qpd_type` mediumint(8) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `ao_id` mediumint(8) unsigned DEFAULT NULL,
  `qpd_id` mediumint(8) unsigned DEFAULT NULL,
  `file_name` varchar(300) CHARACTER SET utf8 DEFAULT NULL,
  `upload_by` int(10) unsigned DEFAULT NULL,
  `uplaod_date` date DEFAULT NULL,
  PRIMARY KEY (`doc_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `upload_by` (`upload_by`),
  KEY `qpd_type` (`qpd_type`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_qpf_mquestion`
--

DROP TABLE IF EXISTS `cudos_qpf_mquestion`;
CREATE TABLE `cudos_qpf_mquestion` (
  `qpf_mq_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qpf_id` mediumint(8) unsigned DEFAULT NULL,
  `qpf_unit_id` mediumint(8) unsigned DEFAULT NULL,
  `qpf_unit_code` varchar(50) DEFAULT NULL,
  `qpf_mq_code` varchar(50) DEFAULT NULL,
  `qpf_mtotal_marks` float DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`qpf_mq_id`),
  KEY `qpf_id` (`qpf_id`),
  KEY `qpf_unit_id` (`qpf_unit_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=186 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_qpf_unit`
--

DROP TABLE IF EXISTS `cudos_qpf_unit`;
CREATE TABLE `cudos_qpf_unit` (
  `qpf_unit_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qpf_id` mediumint(8) unsigned NOT NULL,
  `qpf_unit_code` varchar(50) DEFAULT NULL,
  `qpf_num_mquestions` mediumint(8) DEFAULT NULL,
  `qpf_utotal_marks` float DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`qpf_unit_id`),
  KEY `qpf_id` (`qpf_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=150 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_question_bank`
--

DROP TABLE IF EXISTS `cudos_question_bank`;
CREATE TABLE `cudos_question_bank` (
  `qb_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `semester_id` mediumint(8) NOT NULL,
  `crs_id` mediumint(8) unsigned NOT NULL,
  `question_type` mediumint(8) unsigned DEFAULT NULL,
  `question_content` mediumtext,
  `topic_id` mediumint(8) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  `difficulty_level` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`qb_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `bloom_id` (`bloom_id`),
  KEY `difficulty_level` (`difficulty_level`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_question_bank_map_bloom_level`
--

DROP TABLE IF EXISTS `cudos_question_bank_map_bloom_level`;
CREATE TABLE `cudos_question_bank_map_bloom_level` (
  `qb_mqb_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qb_id` mediumint(8) unsigned DEFAULT NULL,
  `bld_id` mediumint(8) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`qb_mqb_id`),
  KEY `qb_id` (`qb_id`),
  KEY `bld_id` (`bld_id`),
  KEY `bloom_id` (`bloom_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_question_bank_map_co`
--

DROP TABLE IF EXISTS `cudos_question_bank_map_co`;
CREATE TABLE `cudos_question_bank_map_co` (
  `qb_mqc_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qb_id` mediumint(8) unsigned DEFAULT NULL,
  `co_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`qb_mqc_id`),
  KEY `qb_id` (`qb_id`),
  KEY `co_id` (`co_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_question_bank_map_question_type`
--

DROP TABLE IF EXISTS `cudos_question_bank_map_question_type`;
CREATE TABLE `cudos_question_bank_map_question_type` (
  `qb_mqqt_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qb_id` mediumint(8) unsigned DEFAULT NULL,
  `question_type_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`qb_mqqt_id`),
  KEY `qb_id` (`qb_id`),
  KEY `question_type_id` (`question_type_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_question_bank_map_topic`
--

DROP TABLE IF EXISTS `cudos_question_bank_map_topic`;
CREATE TABLE `cudos_question_bank_map_topic` (
  `qb_mqt_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `qb_id` mediumint(8) unsigned DEFAULT NULL,
  `topic_id` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`qb_mqt_id`),
  KEY `qb_id` (`qb_id`),
  KEY `topic_id` (`topic_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_research_projects`
--

DROP TABLE IF EXISTS `cudos_research_projects`;
CREATE TABLE `cudos_research_projects` (
  `research_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `program_title` varchar(1000) NOT NULL,
  `user_role` mediumint(8) unsigned NOT NULL,
  `team_members` varchar(1000) NOT NULL,
  `sanctioned_date` date NOT NULL,
  `duration` mediumint(8) unsigned NOT NULL,
  `funding_agency` varchar(5000) NOT NULL,
  `amount` mediumint(8) unsigned NOT NULL,
  `amt_utilized` mediumint(8) unsigned NOT NULL,
  `proj_outcome` varchar(500) DEFAULT NULL,
  `status` mediumint(8) unsigned NOT NULL,
  `collabration` varchar(5000) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`research_id`),
  KEY `user_id` (`user_id`),
  KEY `research_projects_ibfk_2` (`user_role`),
  KEY `research_projects_ibfk_3` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_safety_measures_in_laboratories`
--

DROP TABLE IF EXISTS `cudos_safety_measures_in_laboratories`;
CREATE TABLE `cudos_safety_measures_in_laboratories` (
  `safety_lab_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `lab_name` varchar(5000) NOT NULL,
  `safety_measures` varchar(5000) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`safety_lab_id`),
  KEY `safety_measures_in_laboratories_ibfk_1` (`dept_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_samltp`
--

DROP TABLE IF EXISTS `cudos_samltp`;
CREATE TABLE `cudos_samltp` (
  `satd` varchar(100) DEFAULT NULL,
  `sama1` varchar(100) NOT NULL,
  `sama2` varchar(100) NOT NULL,
  `salt` varchar(100) NOT NULL,
  `sanp` varchar(100) NOT NULL,
  `sanpgm` int(11) NOT NULL,
  `license` varchar(100) NOT NULL,
  `amc_date` varchar(100) DEFAULT NULL,
  `sclip` varchar(100) NOT NULL,
  `install_date` datetime NOT NULL,
  `last_access` datetime NOT NULL,
  `license_message` varchar(1000) DEFAULT NULL,
  `amc_message` varchar(1000) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_samltp_log_record`
--

DROP TABLE IF EXISTS `cudos_samltp_log_record`;
CREATE TABLE `cudos_samltp_log_record` (
  `sid` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `sama` varchar(100) DEFAULT NULL,
  `update_date` datetime NOT NULL,
  `updated_by` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`sid`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_schedule_report`
--

DROP TABLE IF EXISTS `cudos_schedule_report`;
CREATE TABLE `cudos_schedule_report` (
  `report_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `report_name` varchar(100) NOT NULL,
  `procedure_name` varchar(100) NOT NULL,
  PRIMARY KEY (`report_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_schedule_report_cc`
--

DROP TABLE IF EXISTS `cudos_schedule_report_cc`;
CREATE TABLE `cudos_schedule_report_cc` (
  `report_cc_id` mediumint(8) NOT NULL,
  `cc_email` varchar(500) DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  KEY `report_cc_id` (`report_cc_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_schedule_report_to`
--

DROP TABLE IF EXISTS `cudos_schedule_report_to`;
CREATE TABLE `cudos_schedule_report_to` (
  `report_to_id` mediumint(8) NOT NULL,
  `to_email` varchar(500) NOT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  KEY `report_to_id` (`report_to_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_send_email`
--

DROP TABLE IF EXISTS `cudos_send_email`;
CREATE TABLE `cudos_send_email` (
  `se_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `role_id` mediumint(8) unsigned DEFAULT NULL,
  `pgm_id` mediumint(8) unsigned DEFAULT NULL,
  `from` varchar(200) DEFAULT NULL,
  `to` text,
  `cc` varchar(200) DEFAULT NULL,
  `subject` varchar(2000) DEFAULT NULL,
  `email_body` text,
  `signature` varchar(2000) DEFAULT NULL,
  `sent_by` mediumint(8) unsigned DEFAULT NULL,
  `sent_date` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `email_status` int(1) NOT NULL DEFAULT '0',
  `attachments` varchar(500) DEFAULT NULL,
  PRIMARY KEY (`se_id`),
  KEY `sent_by` (`sent_by`),
  KEY `pgm_id` (`pgm_id`),
  KEY `role_id` (`role_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_session_login`
--

DROP TABLE IF EXISTS `cudos_session_login`;
CREATE TABLE `cudos_session_login` (
  `sn_lgn_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `id` mediumint(8) unsigned NOT NULL,
  `dept_id` mediumint(8) unsigned DEFAULT NULL,
  `pgm_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `last_logout` date NOT NULL,
  PRIMARY KEY (`sn_lgn_id`),
  KEY `id` (`id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `crclm_term_id_2` (`semester_id`),
  KEY `crclm_term_id_3` (`semester_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_sms_details`
--

DROP TABLE IF EXISTS `cudos_sms_details`;
CREATE TABLE `cudos_sms_details` (
  `sms_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `mobile` char(12) DEFAULT NULL,
  `text` text,
  `sms_subject` varchar(100) DEFAULT NULL,
  `ref_table_col` varchar(45) NOT NULL,
  `ref_id` varchar(45) NOT NULL,
  `gateway_response` text,
  `created` datetime DEFAULT NULL,
  `status` tinyint(1) unsigned DEFAULT '1',
  PRIMARY KEY (`sms_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_sms_template`
--

DROP TABLE IF EXISTS `cudos_sms_template`;
CREATE TABLE `cudos_sms_template` (
  `template_id` int(11) NOT NULL AUTO_INCREMENT,
  `code` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `content` varchar(255) NOT NULL,
  `status` tinyint(4) DEFAULT '1',
  `create_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_sponsored_projects`
--

DROP TABLE IF EXISTS `cudos_sponsored_projects`;
CREATE TABLE `cudos_sponsored_projects` (
  `s_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `project_code` varchar(5000) DEFAULT '',
  `project_title` varchar(5000) NOT NULL,
  `spo_oganization` varchar(5000) NOT NULL,
  `collaborating_organization` varchar(5000) NOT NULL,
  `investigator` varchar(5000) CHARACTER SET latin1 COLLATE latin1_bin NOT NULL,
  `co_investigator` varchar(5000) NOT NULL,
  `amount` decimal(19,2) unsigned NOT NULL,
  `sanc_dept` varchar(255) DEFAULT NULL,
  `project_type` varchar(255) DEFAULT NULL,
  `duration` mediumint(8) unsigned NOT NULL,
  `abstract` varchar(5000) NOT NULL,
  `status` mediumint(8) unsigned NOT NULL,
  `spo_status` varchar(255) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  `year` date DEFAULT NULL,
  PRIMARY KEY (`s_id`),
  KEY `user_id` (`user_id`,`status`),
  KEY `status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_stud_improvement_action_item`
--

DROP TABLE IF EXISTS `cudos_stud_improvement_action_item`;
CREATE TABLE `cudos_stud_improvement_action_item` (
  `siai_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `sip_id` mediumint(8) unsigned NOT NULL,
  `action_item` text CHARACTER SET utf8,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`siai_id`),
  KEY `sip_id` (`sip_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_stud_improvement_plan`
--

DROP TABLE IF EXISTS `cudos_stud_improvement_plan`;
CREATE TABLE `cudos_stud_improvement_plan` (
  `sip_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `entity_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `qpd_type` mediumint(8) unsigned DEFAULT NULL,
  `qpd_id` mediumint(8) unsigned DEFAULT NULL,
  `ao_name` varchar(50) DEFAULT NULL,
  `threshold_filter_id` mediumint(8) unsigned NOT NULL,
  `threshold_percent` float NOT NULL,
  `problem_statement` text CHARACTER SET utf8,
  `root_cause` text CHARACTER SET utf8,
  `corrective_action` text CHARACTER SET utf8,
  `status` tinyint(3) unsigned DEFAULT NULL,
  `student_usn` varchar(50000) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`sip_id`),
  KEY `entity_id` (`entity_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `qpd_type` (`qpd_type`),
  KEY `qpd_id` (`qpd_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_stud_improvement_plan_uploads`
--

DROP TABLE IF EXISTS `cudos_stud_improvement_plan_uploads`;
CREATE TABLE `cudos_stud_improvement_plan_uploads` (
  `uload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `sip_id` mediumint(8) unsigned DEFAULT NULL,
  `file_name` varchar(5000) DEFAULT NULL,
  `actual_date` date DEFAULT NULL,
  `description` varchar(5000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`uload_id`),
  KEY `sip_id` (`sip_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_student`
--

DROP TABLE IF EXISTS `cudos_student`;
CREATE TABLE `cudos_student` (
  `student_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `student_unique_id` varchar(100) NOT NULL,
  `student_usn` varchar(50) DEFAULT NULL,
  `ip_address` varbinary(16) DEFAULT NULL,
  `username` varchar(40) DEFAULT NULL,
  `previous_password` varchar(80) DEFAULT NULL,
  `password` varchar(80) DEFAULT NULL,
  `parent_password` varchar(100) NOT NULL,
  `master_password` varchar(80) DEFAULT NULL,
  `salt` varchar(40) DEFAULT NULL,
  `email` varchar(50) NOT NULL,
  `alertnative_email` varchar(50) NOT NULL,
  `activation_code` varchar(40) DEFAULT NULL,
  `last_login` int(11) unsigned DEFAULT NULL,
  `logout_time` datetime DEFAULT NULL,
  `user_pic` varchar(5000) NOT NULL,
  `login_failed` datetime DEFAULT NULL,
  `login_attempt` int(10) NOT NULL,
  `active_status` tinyint(1) unsigned DEFAULT NULL,
  `device_token` varchar(1000) NOT NULL,
  `device_token_p2` varchar(1000) NOT NULL,
  `student_device_token` varchar(1000) DEFAULT NULL,
  `token` varchar(1000) NOT NULL,
  `prnt_otp` int(11) DEFAULT NULL,
  `otp_attempts` int(11) NOT NULL DEFAULT '0',
  `student_otp` int(11) DEFAULT NULL,
  `isviewed_student_otp` int(11) DEFAULT '0',
  `student_otp_attempts` int(11) NOT NULL DEFAULT '0',
  `parent_student_flag` int(11) DEFAULT NULL,
  `student_active_status` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 => Active, 1 => In-Active',
  `parent_active_status` tinyint(1) NOT NULL DEFAULT '0' COMMENT '0 => Active, 1 => In-Active',
  `prod_def_pwd_flag` tinyint(1) DEFAULT '0' COMMENT '0 => Defacult Password, 1 => Changed Password',
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `firebase_id` text,
  `parent_salt` varchar(40) DEFAULT NULL,
  PRIMARY KEY (`student_id`),
  KEY `email` (`email`),
  KEY `idx_student_usn` (`student_usn`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  `crclm_name` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`assessment_id`),
  KEY `qp_mq_id` (`qp_mq_id`),
  KEY `student_assessment_ibfk_2` (`section_id`),
  KEY `IDX_student_usn` (`student_usn`),
  KEY `IDX_assessment` (`qp_subq_code`,`qp_mq_id`,`student_usn`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_student_assessment_totalmarks`
--

DROP TABLE IF EXISTS `cudos_student_assessment_totalmarks`;
CREATE TABLE `cudos_student_assessment_totalmarks` (
  `sat_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `term_id` int(11) DEFAULT NULL,
  `crs_id` int(11) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `ao_id` mediumint(8) unsigned DEFAULT NULL,
  `qpd_type` mediumint(8) unsigned DEFAULT NULL,
  `qpd_id` mediumint(8) unsigned DEFAULT NULL,
  `student_name` varchar(100) CHARACTER SET latin1 DEFAULT NULL,
  `student_usn` varchar(50) CHARACTER SET latin1 DEFAULT NULL,
  `total_marks` float(8,2) DEFAULT NULL,
  `crclm_name` varchar(100) DEFAULT NULL,
  `roll_number` varchar(200) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`sat_id`) USING BTREE,
  KEY `idx_crclm_id` (`academic_batch_id`) USING BTREE,
  KEY `idx_term_id` (`term_id`) USING BTREE,
  KEY `idx_crs_id` (`crs_id`) USING BTREE,
  KEY `idx_qpd_type` (`qpd_type`) USING BTREE,
  KEY `idx_qpd_id` (`qpd_id`) USING BTREE,
  KEY `idx_created_by` (`created_by`) USING BTREE,
  KEY `idx_modified_by` (`modified_by`) USING BTREE,
  KEY `idx_section_id` (`section_id`) USING BTREE,
  KEY `idx_student_usn` (`student_usn`) USING BTREE,
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `created_by` (`created_by`),
  KEY `crs_id` (`crs_id`),
  KEY `modified_by` (`modified_by`),
  KEY `qpd_id` (`qpd_id`),
  KEY `qpd_type` (`qpd_type`),
  KEY `student_assessment_totalmarks_ibfk_8` (`section_id`),
  KEY `term_id` (`term_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_student_awards`
--

DROP TABLE IF EXISTS `cudos_student_awards`;
CREATE TABLE `cudos_student_awards` (
  `stud_award_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `pgm_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `award_for` varchar(5000) NOT NULL,
  `participants` varchar(5000) NOT NULL,
  `sponsored_by` varchar(5000) NOT NULL,
  `venue` varchar(5000) NOT NULL,
  `abstract` varchar(5000) NOT NULL,
  `date` date NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`stud_award_id`),
  KEY `student_awards_ibfk_2` (`dept_id`),
  KEY `student_awards_ibfk_3` (`pgm_id`),
  KEY `student_awards_ibfk_4` (`academic_batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_student_forgot_password_expiry`
--

DROP TABLE IF EXISTS `cudos_student_forgot_password_expiry`;
CREATE TABLE `cudos_student_forgot_password_expiry` (
  `sfpe_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `ssd_id` mediumint(8) unsigned NOT NULL,
  `created_time` datetime DEFAULT CURRENT_TIMESTAMP,
  `reset_status` mediumint(8) unsigned DEFAULT '1',
  `link_status` mediumint(8) unsigned DEFAULT '1',
  PRIMARY KEY (`sfpe_id`),
  KEY `student_forgot_password_expiry_ibfk_1` (`ssd_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_student_higher_study`
--

DROP TABLE IF EXISTS `cudos_student_higher_study`;
CREATE TABLE `cudos_student_higher_study` (
  `shs_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `ssd_id` mediumint(8) unsigned NOT NULL,
  `univ_colg_id` mediumint(8) unsigned NOT NULL,
  `univ_pnr` varchar(50) DEFAULT NULL,
  `univ_stud_name` varchar(100) DEFAULT NULL,
  `univ_graduation_year` year(4) DEFAULT NULL,
  `univ_pgm_name` varchar(50) DEFAULT NULL,
  `univ_addmision_prof_sub` varchar(50) DEFAULT NULL,
  `crs_specialization` varchar(500) DEFAULT NULL,
  `admission_year` year(4) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`shs_id`),
  KEY `ssd_id` (`ssd_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `univ_colg_id` (`univ_colg_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_answer_options`
--

DROP TABLE IF EXISTS `cudos_su_answer_options`;
CREATE TABLE `cudos_su_answer_options` (
  `answer_options_id` int(11) NOT NULL AUTO_INCREMENT,
  `answer_template_id` int(11) NOT NULL,
  `options` varchar(200) NOT NULL,
  `option_val` tinyint(4) DEFAULT '1',
  PRIMARY KEY (`answer_options_id`),
  KEY `fk_su_answer_options_1_idx` (`answer_template_id`)
) ENGINE=InnoDB AUTO_INCREMENT=70 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_answer_templates`
--

DROP TABLE IF EXISTS `cudos_su_answer_templates`;
CREATE TABLE `cudos_su_answer_templates` (
  `answer_template_id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(45) NOT NULL,
  `status` tinyint(3) unsigned NOT NULL DEFAULT '1',
  `feedbk_flag` tinyint(4) DEFAULT '0',
  `modify_date` date DEFAULT NULL,
  `modified_by` mediumint(9) DEFAULT NULL,
  PRIMARY KEY (`answer_template_id`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_email_scheduler`
--

DROP TABLE IF EXISTS `cudos_su_email_scheduler`;
CREATE TABLE `cudos_su_email_scheduler` (
  `email_details_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `su_survey_for` int(11) DEFAULT NULL,
  `su_survey_id` int(11) NOT NULL,
  `stakeholder_id` int(11) unsigned DEFAULT NULL,
  `stakeholder_group_id` int(11) unsigned DEFAULT NULL,
  `from` varchar(200) DEFAULT NULL,
  `to` varchar(200) DEFAULT NULL,
  `subject` varchar(2000) DEFAULT NULL,
  `email_body` varchar(2000) DEFAULT NULL,
  `footer` varchar(2000) DEFAULT NULL,
  `added_by` mediumint(8) unsigned DEFAULT NULL,
  `added_date` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `email_status` int(1) NOT NULL DEFAULT '0',
  `response_status` int(1) NOT NULL DEFAULT '0',
  `last_email_sent` timestamp NULL DEFAULT NULL,
  PRIMARY KEY (`email_details_id`),
  KEY `su_survey_id` (`su_survey_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_question_types`
--

DROP TABLE IF EXISTS `cudos_su_question_types`;
CREATE TABLE `cudos_su_question_types` (
  `question_type_id` int(11) NOT NULL AUTO_INCREMENT,
  `question_type_name` varchar(250) NOT NULL,
  `description` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '1',
  `modify_date` date DEFAULT NULL,
  `modified_by` mediumint(9) DEFAULT NULL,
  PRIMARY KEY (`question_type_id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_response_uploads`
--

DROP TABLE IF EXISTS `cudos_su_response_uploads`;
CREATE TABLE `cudos_su_response_uploads` (
  `resp_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `survey_id` int(11) DEFAULT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `entity_id` mediumint(8) unsigned DEFAULT NULL,
  `file_path` text,
  `uploaded_by` mediumint(8) DEFAULT NULL,
  `uploaded_date` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`resp_id`),
  KEY `survey_id` (`survey_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `entity_id` (`entity_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_stakeholder_details`
--

DROP TABLE IF EXISTS `cudos_su_stakeholder_details`;
CREATE TABLE `cudos_su_stakeholder_details` (
  `stakeholder_detail_id` int(11) NOT NULL AUTO_INCREMENT,
  `stakeholder_group_id` int(11) NOT NULL,
  `first_name` varchar(50) NOT NULL,
  `last_name` varchar(50) NOT NULL,
  `email` varchar(200) NOT NULL,
  `qualification` varchar(45) DEFAULT NULL,
  `contact` bigint(20) DEFAULT NULL,
  `created_on` datetime NOT NULL,
  `created_by` int(11) NOT NULL,
  `modified_on` datetime DEFAULT NULL,
  `modified_by` int(11) DEFAULT NULL,
  `status` tinyint(4) DEFAULT NULL,
  `academic_batch_id` int(10) DEFAULT '0',
  `student_usn` varchar(45) DEFAULT 'null',
  `dept_id` mediumint(8) unsigned DEFAULT '0',
  `pgm_id` mediumint(9) DEFAULT '0',
  PRIMARY KEY (`stakeholder_detail_id`),
  KEY `stakeholder_group_id` (`stakeholder_group_id`)
) ENGINE=InnoDB AUTO_INCREMENT=393 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_stakeholder_groups`
--

DROP TABLE IF EXISTS `cudos_su_stakeholder_groups`;
CREATE TABLE `cudos_su_stakeholder_groups` (
  `stakeholder_group_id` int(11) NOT NULL AUTO_INCREMENT,
  `title` varchar(256) CHARACTER SET utf8 NOT NULL,
  `description` varchar(2000) CHARACTER SET utf8 DEFAULT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '1',
  `created_on` datetime NOT NULL,
  `created_by` int(11) NOT NULL,
  `modified_on` datetime DEFAULT NULL,
  `modified_by` int(11) DEFAULT NULL,
  `student_group` tinyint(4) DEFAULT '0',
  PRIMARY KEY (`stakeholder_group_id`)
) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=latin1;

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
  KEY `fk_su_student_intake_pgm` (`student_intake_pgm`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `academic_batch_id` (`academic_batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_survey_bulk_reminder`
--

DROP TABLE IF EXISTS `cudos_su_survey_bulk_reminder`;
CREATE TABLE `cudos_su_survey_bulk_reminder` (
  `br_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `to` text,
  `email_status` int(1) NOT NULL DEFAULT '0',
  `created_date` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `sent_date` timestamp NOT NULL DEFAULT '2022-10-30 00:00:00',
  PRIMARY KEY (`br_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `survey_id` (`survey_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  `po` mediumint(8) DEFAULT NULL,
  PRIMARY KEY (`survey_question_id`),
  KEY `survey_id` (`survey_id`),
  KEY `question_type_id` (`question_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `survey_response_id` (`survey_response_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_survey_response`
--

DROP TABLE IF EXISTS `cudos_su_survey_response`;
CREATE TABLE `cudos_su_survey_response` (
  `survey_response_id` int(11) NOT NULL AUTO_INCREMENT,
  `survey_id` int(11) NOT NULL,
  `survey_user_id` int(11) NOT NULL,
  `comment` varchar(5000) DEFAULT NULL,
  `survey_question_id` int(11) NOT NULL,
  `responded_on` date DEFAULT NULL,
  PRIMARY KEY (`survey_response_id`),
  KEY `survey_id` (`survey_id`),
  KEY `survey_user_id` (`survey_user_id`),
  KEY `idx_survey_response_question_id` (`survey_question_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_survey_section`
--

DROP TABLE IF EXISTS `cudos_su_survey_section`;
CREATE TABLE `cudos_su_survey_section` (
  `su_survey_section_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `survey_id` int(11) DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`su_survey_section_id`),
  KEY `survey_id` (`survey_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_survey_users`
--

DROP TABLE IF EXISTS `cudos_su_survey_users`;
CREATE TABLE `cudos_su_survey_users` (
  `survey_user_id` int(11) NOT NULL AUTO_INCREMENT,
  `survey_id` int(11) NOT NULL,
  `stakeholder_detail_id` int(11) NOT NULL,
  `status` enum('0','1','2') DEFAULT NULL COMMENT '0: not started, 1: In middle, 2: Complete',
  `link_key` varchar(256) DEFAULT NULL COMMENT 'Unique key for survey link sent to user',
  PRIMARY KEY (`survey_user_id`),
  KEY `survey_id` (`survey_id`),
  KEY `stakeholder_detail_id` (`stakeholder_detail_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_template`
--

DROP TABLE IF EXISTS `cudos_su_template`;
CREATE TABLE `cudos_su_template` (
  `template_id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(200) CHARACTER SET utf8 NOT NULL,
  `description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `dept_id` int(10) unsigned NOT NULL,
  `pgm_id` int(10) unsigned NOT NULL,
  `crs_id` mediumint(9) DEFAULT NULL,
  `su_type_id` int(11) NOT NULL,
  `answer_template_id` int(11) DEFAULT NULL,
  `su_for` int(11) NOT NULL,
  `status` tinyint(4) DEFAULT '0',
  `created_on` datetime NOT NULL,
  `created_by` int(11) NOT NULL,
  `modified_on` datetime DEFAULT NULL,
  `modified_by` int(11) DEFAULT NULL,
  PRIMARY KEY (`template_id`),
  KEY `dept_id` (`dept_id`),
  KEY `pgm_id` (`pgm_id`),
  KEY `crs_id` (`crs_id`),
  KEY `answer_template_id` (`answer_template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_template_qstn_options`
--

DROP TABLE IF EXISTS `cudos_su_template_qstn_options`;
CREATE TABLE `cudos_su_template_qstn_options` (
  `template_qstn_option_id` int(11) NOT NULL AUTO_INCREMENT,
  `template_question_id` int(11) NOT NULL,
  `template_id` int(11) NOT NULL,
  `option` varchar(200) NOT NULL,
  `option_val` tinyint(4) DEFAULT '1',
  PRIMARY KEY (`template_qstn_option_id`),
  KEY `fk_su_template_qstn_options_1_idx` (`template_question_id`),
  KEY `fk_su_template_qstn_options_2_idx` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_su_template_questions`
--

DROP TABLE IF EXISTS `cudos_su_template_questions`;
CREATE TABLE `cudos_su_template_questions` (
  `template_question_id` int(11) NOT NULL AUTO_INCREMENT,
  `template_id` int(11) NOT NULL,
  `question_type_id` int(11) NOT NULL,
  `question` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `is_multiple_choice` mediumint(8) unsigned DEFAULT '0' COMMENT '0: single, 1: multiple choice, 595: descriptive',
  `is_option_type` tinyint(4) NOT NULL DEFAULT '0',
  PRIMARY KEY (`template_question_id`),
  KEY `fk_su_template_questions_1_idx` (`template_id`),
  KEY `question_type_id` (`question_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_success_rate_t1ug_c4`
--

DROP TABLE IF EXISTS `cudos_success_rate_t1ug_c4`;
CREATE TABLE `cudos_success_rate_t1ug_c4` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(11) NOT NULL,
  `academic_year` varchar(10) NOT NULL,
  `admitted_students` int(11) DEFAULT NULL,
  `graduated_students` int(11) DEFAULT NULL,
  `success_rate` decimal(5,2) DEFAULT NULL,
  `pgm_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `academic_batch_id` (`academic_batch_id`)
) ENGINE=MyISAM AUTO_INCREMENT=26 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_successor_courses`
--

DROP TABLE IF EXISTS `cudos_successor_courses`;
CREATE TABLE `cudos_successor_courses` (
  `successor_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `crs_id` mediumint(8) unsigned NOT NULL,
  `successor_course_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned NOT NULL,
  `modified_by` mediumint(8) unsigned NOT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`successor_id`),
  KEY `modified_by` (`modified_by`),
  KEY `created_by` (`created_by`),
  KEY `successor_course_id` (`successor_course_id`),
  KEY `crs_id` (`crs_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tech_delivery`
--

DROP TABLE IF EXISTS `cudos_tech_delivery`;
CREATE TABLE `cudos_tech_delivery` (
  `topic_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `topic_of_lecture` varchar(45) NOT NULL,
  `nationality` varchar(45) NOT NULL,
  `date` date NOT NULL,
  `institution` varchar(45) NOT NULL,
  `created_by` varchar(45) NOT NULL,
  `created_date` varchar(45) NOT NULL,
  PRIMARY KEY (`topic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_edit_student_155`
--

DROP TABLE IF EXISTS `cudos_temp_edit_student_155`;
CREATE TABLE `cudos_temp_edit_student_155` (
  `Remarks` text,
  `duplicate` int(11) NOT NULL DEFAULT '0',
  `previous_usn` varchar(200) DEFAULT NULL,
  `student_usn` varchar(200) DEFAULT NULL,
  `title` varchar(200) DEFAULT NULL,
  `first_name` varchar(200) DEFAULT NULL,
  `middle_name` varchar(200) DEFAULT NULL,
  `last_name` varchar(200) DEFAULT NULL,
  `contact_number` varchar(20) DEFAULT NULL,
  `dob` varchar(25) DEFAULT NULL,
  `aadhar_number` varchar(20) DEFAULT NULL,
  `personal_email` varchar(50) DEFAULT NULL,
  `parent_name` varchar(200) DEFAULT NULL,
  `parent_email` varchar(200) DEFAULT NULL,
  `parent_gender` varchar(200) DEFAULT NULL,
  `parent_contact` varchar(25) DEFAULT NULL,
  `parent2_name` varchar(200) DEFAULT NULL,
  `parent2_email` varchar(200) DEFAULT NULL,
  `parent2_gender` varchar(200) DEFAULT NULL,
  `parent2_contact` varchar(25) DEFAULT NULL,
  `guardian_name` varchar(200) DEFAULT NULL,
  `guardian_email` varchar(200) DEFAULT NULL,
  `guardian_gender` varchar(200) DEFAULT NULL,
  `guardian_contact` varchar(25) DEFAULT NULL,
  `status_active` int(11) NOT NULL DEFAULT '1'
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_temp_edit_student_162`
--

DROP TABLE IF EXISTS `cudos_temp_edit_student_162`;
CREATE TABLE `cudos_temp_edit_student_162` (
  `Remarks` text,
  `duplicate` int(11) NOT NULL DEFAULT '0',
  `previous_usn` varchar(200) DEFAULT NULL,
  `student_usn` varchar(200) DEFAULT NULL,
  `title` varchar(200) DEFAULT NULL,
  `first_name` varchar(200) DEFAULT NULL,
  `middle_name` varchar(200) DEFAULT NULL,
  `last_name` varchar(200) DEFAULT NULL,
  `contact_number` varchar(20) DEFAULT NULL,
  `dob` varchar(25) DEFAULT NULL,
  `aadhar_number` varchar(20) DEFAULT NULL,
  `personal_email` varchar(50) DEFAULT NULL,
  `parent_name` varchar(200) DEFAULT NULL,
  `parent_email` varchar(200) DEFAULT NULL,
  `parent_gender` varchar(200) DEFAULT NULL,
  `parent_contact` varchar(25) DEFAULT NULL,
  `parent2_name` varchar(200) DEFAULT NULL,
  `parent2_email` varchar(200) DEFAULT NULL,
  `parent2_gender` varchar(200) DEFAULT NULL,
  `parent2_contact` varchar(25) DEFAULT NULL,
  `guardian_name` varchar(200) DEFAULT NULL,
  `guardian_email` varchar(200) DEFAULT NULL,
  `guardian_gender` varchar(200) DEFAULT NULL,
  `guardian_contact` varchar(25) DEFAULT NULL,
  `branch_cycle` varchar(200) DEFAULT NULL,
  `doj` varchar(25) DEFAULT NULL,
  `status_active` int(11) NOT NULL DEFAULT '1'
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_temp_question_bank`
--

DROP TABLE IF EXISTS `cudos_temp_question_bank`;
CREATE TABLE `cudos_temp_question_bank` (
  `Remarks` text,
  `duplicate` int(11) NOT NULL DEFAULT '0',
  `question` text,
  `topic` varchar(200) DEFAULT NULL,
  `course_outcome` varchar(200) DEFAULT NULL,
  `p1_blooms_level` varchar(200) DEFAULT NULL,
  `p2_blooms_level` varchar(200) DEFAULT NULL,
  `difficulty_level` varchar(200) DEFAULT NULL,
  `question_type` varchar(200) DEFAULT NULL,
  `crclm` varchar(200) DEFAULT NULL,
  `course` varchar(200) DEFAULT NULL
) ENGINE=MyISAM DEFAULT CHARSET=utf8;

-- Definition of table `cudos_temp_student_crs_2269_143`
--

DROP TABLE IF EXISTS `cudos_temp_student_crs_2269_143`;
CREATE TABLE `cudos_temp_student_crs_2269_143` (
  `id` int(9) NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `duplicate` int(11) NOT NULL DEFAULT '0',
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `std_crclm_id` varchar(200) DEFAULT NULL,
  `batch_name` varchar(200) DEFAULT '',
  `crs_id` varchar(200) DEFAULT NULL,
  `section_id` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=MyISAM AUTO_INCREMENT=3 DEFAULT CHARSET=utf8;

-- Definition of table `cudos_temp_student_stakeholders_116`
--

DROP TABLE IF EXISTS `cudos_temp_student_stakeholders_116`;
CREATE TABLE `cudos_temp_student_stakeholders_116` (
  `Remarks` text,
  `duplicate` int(11) NOT NULL DEFAULT '0',
  `department` varchar(200) DEFAULT NULL,
  `section` varchar(25) DEFAULT NULL,
  `admmission_type` varchar(200) DEFAULT NULL,
  `title` varchar(200) DEFAULT NULL,
  `roll_number` varchar(200) DEFAULT NULL,
  `student_usn` varchar(200) DEFAULT NULL,
  `first_name` varchar(200) DEFAULT NULL,
  `middle_name` varchar(200) DEFAULT NULL,
  `last_name` varchar(200) DEFAULT NULL,
  `email` varchar(200) DEFAULT NULL,
  `aadhar_number` varchar(20) DEFAULT NULL,
  `contact_number` varchar(20) DEFAULT NULL,
  `dob` varchar(25) DEFAULT NULL,
  `personal_email` varchar(50) DEFAULT NULL,
  `parent_name` varchar(200) DEFAULT NULL,
  `parent_email` varchar(200) DEFAULT NULL,
  `parent_gender` varchar(200) DEFAULT NULL,
  `parent_contact` varchar(25) DEFAULT NULL,
  `parent2_name` varchar(200) DEFAULT NULL,
  `parent2_email` varchar(200) DEFAULT NULL,
  `parent2_gender` varchar(200) DEFAULT NULL,
  `parent2_contact` varchar(25) DEFAULT NULL,
  `guardian_name` varchar(200) DEFAULT NULL,
  `guardian_email` varchar(200) DEFAULT NULL,
  `guardian_gender` varchar(200) DEFAULT NULL,
  `guardian_contact` varchar(25) DEFAULT NULL,
  `category` varchar(200) DEFAULT NULL,
  `gender` varchar(200) DEFAULT NULL,
  `nationality` varchar(200) DEFAULT NULL,
  `if_any_other_nationality_specify` varchar(200) DEFAULT NULL,
  `state` varchar(200) DEFAULT NULL,
  `entrance_exam` varchar(200) DEFAULT NULL,
  `if_any_other_entrance_exam_specify` varchar(200) DEFAULT NULL,
  `rank` varchar(200) DEFAULT NULL,
  `branch_cycle` varchar(200) DEFAULT NULL,
  `doj` varchar(25) DEFAULT NULL,
  `status_active` int(11) NOT NULL DEFAULT '1'
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_temp_student_stakeholders_158`
--

DROP TABLE IF EXISTS `cudos_temp_student_stakeholders_158`;
CREATE TABLE `cudos_temp_student_stakeholders_158` (
  `Remarks` text,
  `duplicate` int(11) NOT NULL DEFAULT '0',
  `department` varchar(200) DEFAULT NULL,
  `section` varchar(25) DEFAULT NULL,
  `admmission_type` varchar(200) DEFAULT NULL,
  `title` varchar(200) DEFAULT NULL,
  `roll_number` varchar(200) DEFAULT NULL,
  `student_usn` varchar(200) DEFAULT NULL,
  `first_name` varchar(200) DEFAULT NULL,
  `middle_name` varchar(200) DEFAULT NULL,
  `last_name` varchar(200) DEFAULT NULL,
  `email` varchar(200) DEFAULT NULL,
  `aadhar_number` varchar(20) DEFAULT NULL,
  `contact_number` varchar(20) DEFAULT NULL,
  `dob` varchar(25) DEFAULT NULL,
  `personal_email` varchar(50) DEFAULT NULL,
  `parent_name` varchar(200) DEFAULT NULL,
  `parent_email` varchar(200) DEFAULT NULL,
  `parent_gender` varchar(200) DEFAULT NULL,
  `parent_contact` varchar(25) DEFAULT NULL,
  `parent2_name` varchar(200) DEFAULT NULL,
  `parent2_email` varchar(200) DEFAULT NULL,
  `parent2_gender` varchar(200) DEFAULT NULL,
  `parent2_contact` varchar(25) DEFAULT NULL,
  `guardian_name` varchar(200) DEFAULT NULL,
  `guardian_email` varchar(200) DEFAULT NULL,
  `guardian_gender` varchar(200) DEFAULT NULL,
  `guardian_contact` varchar(25) DEFAULT NULL,
  `category` varchar(200) DEFAULT NULL,
  `gender` varchar(200) DEFAULT NULL,
  `nationality` varchar(200) DEFAULT NULL,
  `if_any_other_nationality_specify` varchar(200) DEFAULT NULL,
  `state` varchar(200) DEFAULT NULL,
  `entrance_exam` varchar(200) DEFAULT NULL,
  `if_any_other_entrance_exam_specify` varchar(200) DEFAULT NULL,
  `rank` varchar(200) DEFAULT NULL,
  `status_active` int(11) NOT NULL DEFAULT '1'
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_temp_student_stakeholders_84`
--

DROP TABLE IF EXISTS `cudos_temp_student_stakeholders_84`;
CREATE TABLE `cudos_temp_student_stakeholders_84` (
  `Remarks` text,
  `duplicate` int(11) NOT NULL DEFAULT '0',
  `title` varchar(200) DEFAULT NULL,
  `student_usn` varchar(200) DEFAULT NULL,
  `first_name` varchar(200) DEFAULT NULL,
  `last_name` varchar(200) DEFAULT NULL,
  `email` varchar(200) DEFAULT NULL,
  `contact_number` varchar(20) DEFAULT NULL,
  `dob` varchar(25) DEFAULT NULL,
  `section` varchar(25) DEFAULT NULL,
  `category` varchar(200) DEFAULT NULL,
  `gender` varchar(200) DEFAULT NULL,
  `nationality` varchar(200) DEFAULT NULL,
  `if_any_other_nationality_specify` varchar(200) DEFAULT NULL,
  `state` varchar(200) DEFAULT NULL,
  `entrance_exam` varchar(200) DEFAULT NULL,
  `if_any_other_entrance_exam_specify` varchar(200) DEFAULT NULL,
  `rank` varchar(200) DEFAULT NULL,
  `department` varchar(200) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_temp_upload_marks3413`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks3413`;
CREATE TABLE `cudos_temp_upload_marks3413` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(20.00)` varchar(20) DEFAULT NULL,
  `2(20.00)` varchar(20) DEFAULT NULL,
  `3(20.00)` varchar(20) DEFAULT NULL,
  `4(20.00)` varchar(20) DEFAULT NULL,
  `5(20.00)` varchar(20) DEFAULT NULL,
  `6(20.00)` varchar(20) DEFAULT NULL,
  `7(20.00)` varchar(20) DEFAULT NULL,
  `8(20.00)` varchar(20) DEFAULT NULL,
  `grand_total_marks(160.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=MyISAM AUTO_INCREMENT=62 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks3647`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks3647`;
CREATE TABLE `cudos_temp_upload_marks3647` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `Total_Marks(100.00)` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks3672`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks3672`;
CREATE TABLE `cudos_temp_upload_marks3672` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(25.00)` varchar(20) DEFAULT NULL,
  `2(25.00)` varchar(20) DEFAULT NULL,
  `3(25.00)` varchar(20) DEFAULT NULL,
  `4(25.00)` varchar(20) DEFAULT NULL,
  `total_marks(100.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks3676`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks3676`;
CREATE TABLE `cudos_temp_upload_marks3676` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(25.00)` varchar(20) DEFAULT NULL,
  `2(25.00)` varchar(20) DEFAULT NULL,
  `3(25.00)` varchar(20) DEFAULT NULL,
  `4(25.00)` varchar(20) DEFAULT NULL,
  `total_marks(100.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks3716`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks3716`;
CREATE TABLE `cudos_temp_upload_marks3716` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(25.00)` varchar(20) DEFAULT NULL,
  `2(25.00)` varchar(20) DEFAULT NULL,
  `3(25.00)` varchar(20) DEFAULT NULL,
  `4(25.00)` varchar(20) DEFAULT NULL,
  `total_marks(100.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks3759`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks3759`;
CREATE TABLE `cudos_temp_upload_marks3759` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(100.00)` varchar(20) DEFAULT NULL,
  `2(100.00)` varchar(20) DEFAULT NULL,
  `3(100.00)` varchar(20) DEFAULT NULL,
  `total_marks(300.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks3775`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks3775`;
CREATE TABLE `cudos_temp_upload_marks3775` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(25.00)` varchar(20) DEFAULT NULL,
  `2(25.00)` varchar(20) DEFAULT NULL,
  `3(25.00)` varchar(20) DEFAULT NULL,
  `4(25.00)` varchar(20) DEFAULT NULL,
  `5(25.00)` varchar(20) DEFAULT NULL,
  `6(25.00)` varchar(20) DEFAULT NULL,
  `total_marks(100.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=MyISAM AUTO_INCREMENT=31 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks3996`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks3996`;
CREATE TABLE `cudos_temp_upload_marks3996` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(20.00)` varchar(20) DEFAULT NULL,
  `2(20.00)` varchar(20) DEFAULT NULL,
  `3(20.00)` varchar(20) DEFAULT NULL,
  `4(20.00)` varchar(20) DEFAULT NULL,
  `5(20.00)` varchar(20) DEFAULT NULL,
  `total_marks(100.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks4005`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks4005`;
CREATE TABLE `cudos_temp_upload_marks4005` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(20.00)` varchar(20) DEFAULT NULL,
  `2(20.00)` varchar(20) DEFAULT NULL,
  `3(20.00)` varchar(20) DEFAULT NULL,
  `4(20.00)` varchar(20) DEFAULT NULL,
  `5(20.00)` varchar(20) DEFAULT NULL,
  `total_marks(100.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks4090`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks4090`;
CREATE TABLE `cudos_temp_upload_marks4090` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(25.00)` varchar(20) DEFAULT NULL,
  `2(25.00)` varchar(20) DEFAULT NULL,
  `3(25.00)` varchar(20) DEFAULT NULL,
  `4(25.00)` varchar(20) DEFAULT NULL,
  `total_marks(100.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks4266`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks4266`;
CREATE TABLE `cudos_temp_upload_marks4266` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `Total_Marks(100.00)` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks4269`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks4269`;
CREATE TABLE `cudos_temp_upload_marks4269` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(20.00)` varchar(20) DEFAULT NULL,
  `2(20.00)` varchar(20) DEFAULT NULL,
  `3(20.00)` varchar(20) DEFAULT NULL,
  `4(20.00)` varchar(20) DEFAULT NULL,
  `5(20.00)` varchar(20) DEFAULT NULL,
  `total_marks(100.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks4341`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks4341`;
CREATE TABLE `cudos_temp_upload_marks4341` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(25.00)` varchar(20) DEFAULT NULL,
  `2(25.00)` varchar(20) DEFAULT NULL,
  `3(25.00)` varchar(20) DEFAULT NULL,
  `4(25.00)` varchar(20) DEFAULT NULL,
  `total_marks(100.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks4350`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks4350`;
CREATE TABLE `cudos_temp_upload_marks4350` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(50.00)` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_marks4739`
--

DROP TABLE IF EXISTS `cudos_temp_upload_marks4739`;
CREATE TABLE `cudos_temp_upload_marks4739` (
  `sl_no` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `iems_academic_batch` varchar(200) DEFAULT NULL,
  `student_usn` varchar(200) DEFAULT NULL,
  `student_name` varchar(200) DEFAULT NULL,
  `1(20.00)` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`sl_no`)
) ENGINE=MyISAM AUTO_INCREMENT=11 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_po_activity1`
--

DROP TABLE IF EXISTS `cudos_temp_upload_po_activity1`;
CREATE TABLE `cudos_temp_upload_po_activity1` (
  `temp_id` int(11) NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_name` varchar(200) DEFAULT NULL,
  `student_usn` varchar(200) DEFAULT NULL,
  `1(8.00)` varchar(200) DEFAULT NULL,
  `total_marks(8)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`temp_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_po_activity7`
--

DROP TABLE IF EXISTS `cudos_temp_upload_po_activity7`;
CREATE TABLE `cudos_temp_upload_po_activity7` (
  `temp_id` int(11) NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_name` varchar(200) DEFAULT NULL,
  `student_usn` varchar(200) DEFAULT NULL,
  `1(8.00)` varchar(200) DEFAULT NULL,
  `2(8.00)` varchar(200) DEFAULT NULL,
  `3(8.00)` varchar(200) DEFAULT NULL,
  `4(8.00)` varchar(200) DEFAULT NULL,
  `5(8.00)` varchar(200) DEFAULT NULL,
  `6(8.00)` varchar(200) DEFAULT NULL,
  `total_marks(48.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`temp_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_upload_po_activity8`
--

DROP TABLE IF EXISTS `cudos_temp_upload_po_activity8`;
CREATE TABLE `cudos_temp_upload_po_activity8` (
  `temp_id` int(11) NOT NULL AUTO_INCREMENT,
  `Remarks` text,
  `student_name` varchar(200) DEFAULT NULL,
  `student_usn` varchar(200) DEFAULT NULL,
  `1(14.00)` varchar(200) DEFAULT NULL,
  `2(14.00)` varchar(200) DEFAULT NULL,
  `3(14.00)` varchar(200) DEFAULT NULL,
  `total_marks(42.00)` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`temp_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_user_list`
--

DROP TABLE IF EXISTS `cudos_temp_user_list`;
CREATE TABLE `cudos_temp_user_list` (
  `col_a` mediumint(8) unsigned NOT NULL,
  `col_c` char(40) NOT NULL,
  `col_f` char(50) NOT NULL,
  `col_j` int(8) NOT NULL,
  `col_n` char(40) NOT NULL,
  `col_o` char(50) NOT NULL,
  `col_p` char(50) NOT NULL,
  `col_q` char(50) NOT NULL,
  `col_r` char(50) NOT NULL,
  `col_s` int(3) unsigned NOT NULL,
  `col_y` int(1) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_temp_users_71`
--

DROP TABLE IF EXISTS `cudos_temp_users_71`;
CREATE TABLE `cudos_temp_users_71` (
  `Remarks` text,
  `duplicate` int(11) NOT NULL DEFAULT '0',
  `dept_acronym` varchar(200) DEFAULT NULL,
  `faculty_type` varchar(200) DEFAULT NULL,
  `title` varchar(200) DEFAULT NULL,
  `first_name` varchar(200) DEFAULT NULL,
  `middle_name` varchar(200) DEFAULT NULL,
  `last_name` varchar(200) DEFAULT NULL,
  `email` varchar(200) DEFAULT NULL,
  `aadhar_number` varchar(200) DEFAULT NULL,
  `designation` varchar(200) DEFAULT NULL,
  `qualification` varchar(200) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

-- Definition of table `cudos_temp_users_73`
--

DROP TABLE IF EXISTS `cudos_temp_users_73`;
CREATE TABLE `cudos_temp_users_73` (
  `Remarks` text,
  `duplicate` int(11) NOT NULL DEFAULT '0',
  `dept_acronym` varchar(200) DEFAULT NULL,
  `faculty_type` varchar(200) DEFAULT NULL,
  `title` varchar(200) DEFAULT NULL,
  `first_name` varchar(200) DEFAULT NULL,
  `middle_name` varchar(200) DEFAULT NULL,
  `last_name` varchar(200) DEFAULT NULL,
  `email` varchar(200) DEFAULT NULL,
  `aadhar_number` varchar(200) DEFAULT NULL,
  `designation` varchar(200) DEFAULT NULL,
  `qualification` varchar(200) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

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
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tier1_attainment_levels_crclm`
--

DROP TABLE IF EXISTS `cudos_tier1_attainment_levels_crclm`;
CREATE TABLE `cudos_tier1_attainment_levels_crclm` (
  `talc_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `direct_lb_marks` mediumint(3) unsigned DEFAULT NULL,
  `direct_hb_marks` mediumint(3) unsigned DEFAULT NULL,
  `attainment_level` int(1) unsigned DEFAULT NULL,
  `dal_justification` varchar(2000) DEFAULT NULL,
  `indirect_lb_marks` mediumint(3) unsigned DEFAULT NULL,
  `indirect_hb_marks` mediumint(3) unsigned DEFAULT NULL,
  `ial_justification` varchar(2000) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`talc_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tier1_attainment_threshold_crclm`
--

DROP TABLE IF EXISTS `cudos_tier1_attainment_threshold_crclm`;
CREATE TABLE `cudos_tier1_attainment_threshold_crclm` (
  `tahc_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `cia_course_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `mte_course_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `tee_course_minthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `course_studentthreshhold` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`tahc_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tier1_crs_clo_overall_attainment`
--

DROP TABLE IF EXISTS `cudos_tier1_crs_clo_overall_attainment`;
CREATE TABLE `cudos_tier1_crs_clo_overall_attainment` (
  `crs_clo_oall_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` int(11) unsigned DEFAULT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(11) unsigned DEFAULT NULL,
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
  `threshold_clo_overall_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `average_clo_overall_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_clo_overall_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `created_by` int(11) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` int(11) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`crs_clo_oall_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tier1_crs_direct_indirect_attainment`
--

DROP TABLE IF EXISTS `cudos_tier1_crs_direct_indirect_attainment`;
CREATE TABLE `cudos_tier1_crs_direct_indirect_attainment` (
  `dia_id` int(11) NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned NOT NULL,
  `clo_id` mediumint(8) unsigned NOT NULL,
  `clo_code` varchar(10) DEFAULT NULL,
  `clo_statement` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `totalDirectAttaintment` float(8,2) DEFAULT NULL,
  `totalDirectAttaintmentLevel` float(8,2) unsigned DEFAULT NULL,
  `directPercentage` decimal(8,2) DEFAULT NULL,
  `directAttaintment` decimal(8,2) DEFAULT NULL,
  `directAttaintmentLevel` decimal(8,2) DEFAULT NULL,
  `totalIndirectAttaintment` decimal(8,2) DEFAULT NULL,
  `totalIndirectAttaintmentLevel` decimal(8,2) DEFAULT NULL,
  `indirectPercentage` decimal(8,2) DEFAULT NULL,
  `indirectAttaintment` decimal(8,2) DEFAULT NULL,
  `indirectAttaintmentLevel` decimal(8,2) DEFAULT NULL,
  `survey_activity_type` mediumint(8) unsigned NOT NULL,
  `Attaintment` decimal(8,2) DEFAULT NULL,
  `AttaintmentLevel` decimal(8,2) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`dia_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tier1_po_direct_attainment`
--

DROP TABLE IF EXISTS `cudos_tier1_po_direct_attainment`;
CREATE TABLE `cudos_tier1_po_direct_attainment` (
  `po_da_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `threshold_po_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_po_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `average_po_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_po_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `average_da` float(8,2) unsigned DEFAULT NULL,
  `average_da_level` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_average_da` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_average_da_level` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_multiply_maplevel_da` float(8,2) unsigned DEFAULT NULL,
  `hml_weighted_multiply_maplevel_da_level` float(8,2) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`po_da_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `po_id` (`po_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tier1_po_overall_attainment`
--

DROP TABLE IF EXISTS `cudos_tier1_po_overall_attainment`;
CREATE TABLE `cudos_tier1_po_overall_attainment` (
  `po_oall_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `da_weightage` mediumint(8) unsigned DEFAULT NULL,
  `ia_weightage` mediumint(8) unsigned DEFAULT NULL,
  `threshold_da_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_ia_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_da_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_ia_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_po_overall_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_po_overall_attainment` float(8,2) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`po_oall_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `po_id` (`po_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `section_id` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tier1_section_clo_overall_cia_attainment`
--

DROP TABLE IF EXISTS `cudos_tier1_section_clo_overall_cia_attainment`;
CREATE TABLE `cudos_tier1_section_clo_overall_cia_attainment` (
  `sclo_oall_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `crs_id` mediumint(8) unsigned DEFAULT NULL,
  `section_id` mediumint(8) unsigned DEFAULT NULL,
  `clo_id` mediumint(8) unsigned DEFAULT NULL,
  `threshold_section_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `threshold_section_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `average_section_direct_attainment` float(8,2) unsigned DEFAULT NULL,
  `average_section_direct_attainment_level` float(8,2) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`sclo_oall_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `clo_id` (`clo_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `section_id` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `IDX_student_usn` (`student_usn`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `IDX_student_usn` (`student_usn`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tier_ii_po_overall_attainment`
--

DROP TABLE IF EXISTS `cudos_tier_ii_po_overall_attainment`;
CREATE TABLE `cudos_tier_ii_po_overall_attainment` (
  `po_oall_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `semester_id` mediumint(8) DEFAULT NULL,
  `po_id` mediumint(8) unsigned DEFAULT NULL,
  `da_weightage` mediumint(8) unsigned DEFAULT NULL,
  `ia_weightage` mediumint(8) unsigned DEFAULT NULL,
  `da_percentage` float(8,2) unsigned DEFAULT NULL,
  `ia_percentage` float(8,2) unsigned DEFAULT NULL,
  `overall_attainment` float(8,2) unsigned DEFAULT NULL,
  `attainment_level` float(8,2) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`po_oall_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `po_id` (`po_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `section_id` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `section_id` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `section_id` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `section_id` (`section_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tlo`
--

DROP TABLE IF EXISTS `cudos_tlo`;
CREATE TABLE `cudos_tlo` (
  `tlo_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `tlo_statement` text,
  `tlo_code` varchar(20) DEFAULT NULL,
  `delivery_approach` text,
  `academic_batch_id` mediumint(8) unsigned NOT NULL,
  `semester_id` int(11) NOT NULL,
  `crs_id` int(11) unsigned NOT NULL,
  `topic_id` mediumint(8) unsigned NOT NULL,
  `state_id` mediumint(8) unsigned NOT NULL,
  `bloom_level` varchar(100) DEFAULT NULL,
  `delivery_method` varchar(255) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_tlo_id` mediumint(8) unsigned DEFAULT NULL,
  `term_id` mediumint(8) NOT NULL,
  `course_id` mediumint(8) unsigned NOT NULL,
  `curriculum_id` mediumint(8) unsigned NOT NULL,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`tlo_id`),
  KEY `idx_topic_id` (`topic_id`),
  KEY `idx_created_by` (`created_by`),
  KEY `idx_modified_by` (`modified_by`),
  KEY `idx_academic_batch_id` (`academic_batch_id`),
  KEY `idx_semester_id` (`semester_id`),
  KEY `idx_crs_id` (`crs_id`),
  KEY `idx_state_id` (`state_id`),
  KEY `bloom_id` (`bloom_id`),
  KEY `course_id` (`course_id`),
  KEY `created_by` (`created_by`),
  KEY `curriculum_id` (`curriculum_id`),
  KEY `modified_by` (`modified_by`),
  KEY `term_id` (`term_id`),
  KEY `topic_id` (`topic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tlo_assessment_map`
--

DROP TABLE IF EXISTS `cudos_tlo_assessment_map`;
CREATE TABLE `cudos_tlo_assessment_map` (
  `tlo_assess_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `tlo_id` mediumint(8) unsigned DEFAULT NULL,
  `assess_id` mediumint(8) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (`tlo_assess_id`),
  KEY `tlo_id` (`tlo_id`),
  KEY `assess_id` (`assess_id`),
  KEY `bloom_id` (`bloom_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_tlo_clo_map`
--

DROP TABLE IF EXISTS `cudos_tlo_clo_map`;
CREATE TABLE `cudos_tlo_clo_map` (
  `tlo_map_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `tlo_id` mediumint(8) unsigned NOT NULL,
  `clo_id` mediumint(8) unsigned NOT NULL,
  `outcome_element` mediumint(8) unsigned DEFAULT NULL,
  `pi` mediumint(8) unsigned DEFAULT NULL,
  `pi_codes` varchar(10) DEFAULT NULL,
  `justification` text,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `topic_id` mediumint(8) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `state_id` int(11) DEFAULT '1',
  `term_id` mediumint(8) DEFAULT NULL,
  `course_id` mediumint(8) unsigned NOT NULL,
  `curriculum_id` mediumint(8) unsigned NOT NULL,
  PRIMARY KEY (`tlo_map_id`),
  KEY `tlo_id` (`tlo_id`),
  KEY `clo_id` (`clo_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `crs_id` (`crs_id`),
  KEY `topic_id` (`topic_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `outcome_element` (`outcome_element`),
  KEY `pi` (`pi`),
  KEY `pi_codes` (`pi_codes`),
  KEY `semester_id` (`semester_id`),
  KEY `course_id` (`course_id`),
  KEY `curriculum_id` (`curriculum_id`),
  KEY `term_id` (`term_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_to_do_tasks`
--

DROP TABLE IF EXISTS `cudos_to_do_tasks`;
CREATE TABLE `cudos_to_do_tasks` (
  `task_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `task_type` varchar(50) DEFAULT NULL,
  `task` varchar(500) DEFAULT NULL,
  `assigned_date` date DEFAULT NULL,
  `task_completion_date` date DEFAULT NULL,
  `status` int(10) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  `assigned_to` mediumint(8) unsigned NOT NULL,
  `assigned_by` mediumint(8) unsigned NOT NULL,
  PRIMARY KEY (`task_id`),
  KEY `assigned_to` (`assigned_to`),
  KEY `assigned_by` (`assigned_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_topic`
--

DROP TABLE IF EXISTS `cudos_topic`;
CREATE TABLE `cudos_topic` (
  `topic_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `topic_code` varchar(10) DEFAULT NULL,
  `topic_title` varchar(500) CHARACTER SET utf8 NOT NULL,
  `t_unit_id` mediumint(8) unsigned DEFAULT NULL,
  `topic_content` text CHARACTER SET utf8,
  `topic_hrs` varchar(8) DEFAULT NULL,
  `num_of_sessions` float(8,2) unsigned DEFAULT NULL,
  `marks_expt` float(8,2) unsigned DEFAULT NULL,
  `correlation_with_theory` varchar(200) CHARACTER SET utf8 DEFAULT NULL,
  `conduction_date` date DEFAULT NULL,
  `actual_delivery_date` date DEFAULT NULL,
  `category_id` mediumint(8) unsigned DEFAULT NULL,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `state_id` int(8) DEFAULT '1',
  `created_by` int(10) unsigned NOT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date NOT NULL,
  `modified_date` date DEFAULT NULL,
  `import_ref_topic_id` mediumint(8) unsigned DEFAULT NULL,
  `term_id` mediumint(8) NOT NULL,
  `course_id` mediumint(8) unsigned NOT NULL,
  `curriculum_id` mediumint(8) unsigned NOT NULL,
  PRIMARY KEY (`topic_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `state_id` (`state_id`),
  KEY `t_unit_id` (`t_unit_id`),
  KEY `category_id` (`category_id`),
  KEY `course_id` (`course_id`),
  KEY `curriculum_id` (`curriculum_id`),
  KEY `term_id` (`term_id`)
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_topic_assignments`
--

DROP TABLE IF EXISTS `cudos_topic_assignments`;
CREATE TABLE `cudos_topic_assignments` (
  `assignment_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `assignment_content` text CHARACTER SET utf8,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `topic_id` mediumint(8) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `course_id` mediumint(8) unsigned NOT NULL,
  `curriculum_id` mediumint(8) unsigned NOT NULL,
  `term_id` mediumint(8) NOT NULL,
  PRIMARY KEY (`assignment_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `topic_id` (`topic_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `course_id` (`course_id`),
  KEY `curriculum_id` (`curriculum_id`),
  KEY `term_id` (`term_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_topic_delivery_method`
--

DROP TABLE IF EXISTS `cudos_topic_delivery_method`;
CREATE TABLE `cudos_topic_delivery_method` (
  `topic_dm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `topic_id` mediumint(8) unsigned NOT NULL,
  `delivery_mtd_id` int(10) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`topic_dm_id`),
  KEY `topic_id` (`topic_id`),
  KEY `delivery_mtd_id` (`delivery_mtd_id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_topic_lesson_schedule`
--

DROP TABLE IF EXISTS `cudos_topic_lesson_schedule`;
CREATE TABLE `cudos_topic_lesson_schedule` (
  `lesson_schedule_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `portion_ref` varchar(8) DEFAULT NULL,
  `portion_per_hour` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) DEFAULT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `topic_id` mediumint(8) unsigned NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `conduction_date` date DEFAULT NULL,
  `actual_delivery_date` date DEFAULT NULL,
  `term_id` mediumint(8) DEFAULT NULL,
  `course_id` mediumint(8) unsigned NOT NULL,
  `curriculum_id` mediumint(8) unsigned NOT NULL,
  PRIMARY KEY (`lesson_schedule_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `topic_id` (`topic_id`),
  KEY `modified_by` (`modified_by`),
  KEY `created_by` (`created_by`),
  KEY `course_id` (`course_id`),
  KEY `curriculum_id` (`curriculum_id`),
  KEY `term_id` (`term_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_topic_question`
--

DROP TABLE IF EXISTS `cudos_topic_question`;
CREATE TABLE `cudos_topic_question` (
  `question_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `review_question` mediumtext CHARACTER SET utf8,
  `assignment_question` text CHARACTER SET utf8,
  `academic_batch_id` int(10) unsigned NOT NULL,
  `semester_id` int(11) NOT NULL,
  `crs_id` int(10) unsigned NOT NULL,
  `topic_id` mediumint(8) unsigned NOT NULL,
  `tlo_id` mediumint(8) unsigned DEFAULT NULL,
  `bloom_id` mediumint(8) unsigned DEFAULT NULL,
  `pi_codes` varchar(10) DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `que_id` varchar(20) DEFAULT NULL,
  `term_id` mediumint(8) NOT NULL,
  `course_id` mediumint(8) unsigned NOT NULL,
  `curriculum_id` mediumint(8) unsigned NOT NULL,
  PRIMARY KEY (`question_id`),
  KEY `academic_batch_id` (`academic_batch_id`),
  KEY `semester_id` (`semester_id`),
  KEY `crs_id` (`crs_id`),
  KEY `topic_id` (`topic_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `tlo_id` (`tlo_id`),
  KEY `bloom_id` (`bloom_id`),
  KEY `course_id` (`course_id`),
  KEY `curriculum_id` (`curriculum_id`),
  KEY `term_id` (`term_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_topic_unit`
--

DROP TABLE IF EXISTS `cudos_topic_unit`;
CREATE TABLE `cudos_topic_unit` (
  `t_unit_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `t_unit_name` varchar(50) NOT NULL,
  `t_unit_description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`t_unit_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_unit`
--

DROP TABLE IF EXISTS `cudos_unit`;
CREATE TABLE `cudos_unit` (
  `unit_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `unit_name` varchar(40) NOT NULL,
  `unit_description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`unit_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=latin1;

-- Definition of table `cudos_upload_image`
--

DROP TABLE IF EXISTS `cudos_upload_image`;
CREATE TABLE `cudos_upload_image` (
  `image_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `question_id` mediumint(8) unsigned NOT NULL,
  `image_name` varchar(300) DEFAULT NULL,
  `curriculum_id` mediumint(8) unsigned NOT NULL,
  `term_id` mediumint(8) NOT NULL,
  `course_id` mediumint(8) unsigned NOT NULL,
  `topic_id` mediumint(8) unsigned NOT NULL,
  `uploaded_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `uploaded_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`image_id`),
  KEY `question_id` (`question_id`),
  KEY `curriculum_id` (`curriculum_id`),
  KEY `term_id` (`term_id`),
  KEY `course_id` (`course_id`),
  KEY `topic_id` (`topic_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_upload_user_data_files`
--

DROP TABLE IF EXISTS `cudos_upload_user_data_files`;
CREATE TABLE `cudos_upload_user_data_files` (
  `uload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned DEFAULT NULL,
  `table_ref_id` mediumint(8) unsigned DEFAULT NULL,
  `tab_ref_id` varchar(5000) DEFAULT NULL,
  `table_name` varchar(5000) DEFAULT NULL,
  `file_name` varchar(5000) DEFAULT NULL,
  `actual_date` date DEFAULT NULL,
  `description` varchar(5000) DEFAULT NULL,
  `approved_file` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`uload_id`),
  KEY `user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_uploads`
--

DROP TABLE IF EXISTS `cudos_uploads`;
CREATE TABLE `cudos_uploads` (
  `upload_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `help_entity_id` mediumint(8) unsigned DEFAULT NULL,
  `file_path` varchar(250) DEFAULT NULL,
  `uploaded_by` mediumint(8) unsigned DEFAULT NULL,
  `upload_date` datetime DEFAULT NULL,
  PRIMARY KEY (`upload_id`),
  KEY `help_entity_id` (`help_entity_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_awards_honours`
--

DROP TABLE IF EXISTS `cudos_user_awards_honours`;
CREATE TABLE `cudos_user_awards_honours` (
  `award_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `award_name` varchar(5000) NOT NULL,
  `award_for` varchar(5000) NOT NULL,
  `spo_oganization` varchar(5000) NOT NULL,
  `venue` varchar(5000) NOT NULL,
  `remarks` varchar(5000) NOT NULL,
  `cash_award` decimal(19,2) unsigned NOT NULL,
  `year` year(4) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`award_id`),
  KEY `user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_designation`
--

DROP TABLE IF EXISTS `cudos_user_designation`;
CREATE TABLE `cudos_user_designation` (
  `designation_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `designation_name` varchar(40) NOT NULL,
  `designation_description` varchar(2000) CHARACTER SET utf8 NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`designation_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_designation_list`
--

DROP TABLE IF EXISTS `cudos_user_designation_list`;
CREATE TABLE `cudos_user_designation_list` (
  `user_designation_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `dept_id` mediumint(8) unsigned NOT NULL,
  `designation` mediumint(8) unsigned NOT NULL,
  `year` year(4) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`user_designation_id`),
  KEY `user_designation_list_ibfk_1` (`user_id`),
  KEY `user_designation_list_ibfk_2` (`dept_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_fellowship_scholar`
--

DROP TABLE IF EXISTS `cudos_user_fellowship_scholar`;
CREATE TABLE `cudos_user_fellowship_scholar` (
  `scholar_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `fellow_scholar_for` varchar(5000) NOT NULL,
  `awarded_by` varchar(5000) NOT NULL,
  `awardee_name` varchar(5000) DEFAULT NULL,
  `year` date NOT NULL,
  `end_year` date NOT NULL,
  `amount` decimal(19,2) unsigned NOT NULL,
  `abstract` varchar(5000) NOT NULL,
  `type` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`scholar_id`),
  KEY `user_id` (`user_id`,`type`),
  KEY `type` (`type`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_logs`
--

DROP TABLE IF EXISTS `cudos_user_logs`;
CREATE TABLE `cudos_user_logs` (
  `log_id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `user_type` varchar(50) DEFAULT NULL,
  `action` text,
  `log_type` varchar(20) DEFAULT 'info',
  `ip_address` varchar(45) DEFAULT NULL,
  `url` text,
  `method` varchar(6) DEFAULT NULL,
  `user_agent` text,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`log_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_paper_presentation`
--

DROP TABLE IF EXISTS `cudos_user_paper_presentation`;
CREATE TABLE `cudos_user_paper_presentation` (
  `paper_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `title` varchar(5000) NOT NULL,
  `venue` varchar(5000) NOT NULL,
  `year` date NOT NULL,
  `abstract` varchar(5000) NOT NULL,
  `presentation_level` mediumint(8) unsigned NOT NULL,
  `presentation_type` mediumint(8) unsigned NOT NULL,
  `presentation_role` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`paper_id`),
  KEY `user_id` (`user_id`),
  KEY `presentation_level` (`presentation_level`),
  KEY `presentation_type` (`presentation_type`),
  KEY `presentation_role` (`presentation_role`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_patent`
--

DROP TABLE IF EXISTS `cudos_user_patent`;
CREATE TABLE `cudos_user_patent` (
  `patent_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `patent_title` varchar(5000) NOT NULL,
  `inventors` varchar(5000) DEFAULT '',
  `patent_no` varchar(5000) NOT NULL,
  `abstract` varchar(5000) NOT NULL,
  `link` varchar(5000) DEFAULT '',
  `status` mediumint(8) unsigned DEFAULT NULL,
  `patent_type` mediumint(8) unsigned DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  `year` date DEFAULT NULL,
  PRIMARY KEY (`patent_id`),
  KEY `user_id` (`user_id`,`status`),
  KEY `status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_research_journal_publications`
--

DROP TABLE IF EXISTS `cudos_user_research_journal_publications`;
CREATE TABLE `cudos_user_research_journal_publications` (
  `id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned DEFAULT NULL,
  `title` varchar(5000) DEFAULT NULL,
  `publication_title` varchar(500) NOT NULL,
  `publication_type` mediumint(8) unsigned NOT NULL,
  `publication_level` mediumint(8) unsigned NOT NULL,
  `co_authors` varchar(5000) DEFAULT NULL,
  `citation_count` varchar(100) DEFAULT NULL,
  `hindex` mediumint(8) unsigned NOT NULL DEFAULT '0',
  `i10_index` mediumint(8) unsigned NOT NULL DEFAULT '0',
  `vol_no` varchar(50) NOT NULL,
  `issue_no` varchar(5000) NOT NULL,
  `pages` varchar(5000) NOT NULL,
  `current_version_date` date DEFAULT NULL,
  `issue_date` date DEFAULT NULL,
  `issn` varchar(5000) DEFAULT NULL,
  `doi` varchar(5000) DEFAULT NULL,
  `sponsored_by` varchar(5000) DEFAULT NULL,
  `publisher` varchar(5000) DEFAULT NULL,
  `publication_online` varchar(500) DEFAULT NULL,
  `index_terms` varchar(5000) DEFAULT NULL,
  `amount` decimal(19,4) NOT NULL DEFAULT '0.0000',
  `status` mediumint(8) unsigned DEFAULT NULL,
  `publication_prize_won` varchar(500) NOT NULL,
  `research_journal` mediumint(8) unsigned DEFAULT NULL,
  `abstract` varchar(5000) DEFAULT NULL,
  `page_no` varchar(50) DEFAULT NULL,
  `inst_affiliation_name` varchar(1000) DEFAULT NULL,
  `impact_factor` varchar(5000) DEFAULT NULL,
  `snip` varchar(100) DEFAULT NULL,
  `sjr` varchar(100) DEFAULT NULL,
  `conference_name` varchar(200) DEFAULT NULL,
  `event_organizer_name` varchar(200) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `amt_utilized` decimal(19,4) unsigned DEFAULT '0.0000',
  `proj_outcome` decimal(19,4) unsigned DEFAULT '0.0000',
  `publication_date` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_text_reference_book`
--

DROP TABLE IF EXISTS `cudos_user_text_reference_book`;
CREATE TABLE `cudos_user_text_reference_book` (
  `text_ref_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `book_no` varchar(5000) NOT NULL DEFAULT '',
  `book_title` varchar(5000) NOT NULL,
  `author_id` mediumint(8) unsigned NOT NULL,
  `co_author` varchar(5000) NOT NULL,
  `published_by` varchar(5000) NOT NULL,
  `printed_at` varchar(5000) NOT NULL DEFAULT '',
  `isbn_no` varchar(5000) NOT NULL,
  `about_book` varchar(5000) NOT NULL,
  `book_type` mediumint(8) unsigned NOT NULL,
  `book_type_name` varchar(150) NOT NULL,
  `chapters` varchar(5000) NOT NULL DEFAULT '',
  `no_of_chapters` mediumint(8) unsigned DEFAULT NULL,
  `book_in_the_language` varchar(500) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  `year_of_publication` date DEFAULT NULL,
  `copright_year` date DEFAULT NULL,
  PRIMARY KEY (`text_ref_id`),
  KEY `user_id` (`user_id`),
  KEY `book_type` (`book_type`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_training_type_role`
--

DROP TABLE IF EXISTS `cudos_user_training_type_role`;
CREATE TABLE `cudos_user_training_type_role` (
  `ttr` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `twc_id` mediumint(8) unsigned NOT NULL,
  `training_type` mediumint(8) unsigned NOT NULL,
  `role` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`ttr`),
  KEY `user_id` (`user_id`),
  KEY `twc_id` (`twc_id`),
  KEY `training_type` (`training_type`),
  KEY `user_training_type_role_ibfk_4` (`role`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_training_workshop_conference`
--

DROP TABLE IF EXISTS `cudos_user_training_workshop_conference`;
CREATE TABLE `cudos_user_training_workshop_conference` (
  `twc_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `program_title` varchar(1000) NOT NULL,
  `user_role` varchar(500) NOT NULL,
  `event_organizer` varchar(500) NOT NULL,
  `collaboration` varchar(500) NOT NULL,
  `coodinators` varchar(5000) DEFAULT '',
  `no_of_participants` mediumint(8) unsigned NOT NULL,
  `venue` varchar(1000) NOT NULL,
  `fees` decimal(19,4) unsigned DEFAULT NULL,
  `hours` mediumint(8) unsigned NOT NULL,
  `minute` mediumint(8) unsigned NOT NULL,
  `from_date` date NOT NULL,
  `to_date` date NOT NULL,
  `pedogogy` varchar(5000) DEFAULT NULL,
  `objective` varchar(5000) NOT NULL,
  `sponsored_by` varchar(5000) NOT NULL,
  `level` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`twc_id`),
  KEY `user_id` (`user_id`),
  KEY `level` (`level`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_user_training_workshop_conference_attended`
--

DROP TABLE IF EXISTS `cudos_user_training_workshop_conference_attended`;
CREATE TABLE `cudos_user_training_workshop_conference_attended` (
  `twca_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` mediumint(8) unsigned NOT NULL,
  `program_title` varchar(1000) NOT NULL,
  `event_organizer` varchar(5000) NOT NULL,
  `venue` varchar(1000) NOT NULL,
  `fees` mediumint(8) unsigned DEFAULT NULL,
  `from_date` date NOT NULL,
  `to_date` date NOT NULL,
  `highlight` varchar(5000) NOT NULL,
  `user_role` mediumint(8) unsigned NOT NULL,
  `user_role_specify` varchar(500) NOT NULL,
  `invited` mediumint(8) unsigned NOT NULL,
  `level` mediumint(8) unsigned NOT NULL,
  `training_type` mediumint(8) unsigned NOT NULL,
  `attended_conducted_type` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`twca_id`),
  KEY `user_id` (`user_id`),
  KEY `user_training_workshop_conference_attended_ibfk_2` (`user_role`),
  KEY `user_training_workshop_conference_attended_ibfk_3` (`level`),
  KEY `user_training_workshop_conference_attended_ibfk_4` (`training_type`),
  KEY `user_training_workshop_conference_attended_ibfk_5` (`attended_conducted_type`),
  KEY `invited` (`invited`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_usergroup_permission`
--

DROP TABLE IF EXISTS `cudos_usergroup_permission`;
CREATE TABLE `cudos_usergroup_permission` (
  `userperm_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `usergroup_id` mediumint(8) unsigned NOT NULL,
  `permission_id` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `create_date` date DEFAULT NULL,
  `modify_date` date DEFAULT NULL,
  PRIMARY KEY (`userperm_id`),
  KEY `permission_id` (`permission_id`),
  KEY `usergroup_id` (`usergroup_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_users_groups`
--

DROP TABLE IF EXISTS `cudos_users_groups`;
CREATE TABLE `cudos_users_groups` (
  `id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `group_id` mediumint(8) unsigned NOT NULL,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  KEY `group_id` (`group_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_workflow_history`
--

DROP TABLE IF EXISTS `cudos_workflow_history`;
CREATE TABLE `cudos_workflow_history` (
  `history_id` mediumint(8) NOT NULL AUTO_INCREMENT,
  `entity_id` mediumint(8) unsigned NOT NULL,
  `academic_batch_id` mediumint(8) unsigned DEFAULT NULL,
  `state_id` int(8) NOT NULL,
  `date_time` datetime DEFAULT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  PRIMARY KEY (`history_id`),
  KEY `entity_id` (`entity_id`),
  KEY `state_id` (`state_id`),
  KEY `history_id` (`history_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`),
  KEY `academic_batch_id` (`academic_batch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Definition of table `cudos_workflow_state`
--

DROP TABLE IF EXISTS `cudos_workflow_state`;
CREATE TABLE `cudos_workflow_state` (
  `state_id` int(8) NOT NULL AUTO_INCREMENT,
  `status` varchar(50) NOT NULL,
  `alias_name` varchar(100) DEFAULT NULL,
  `created_by` mediumint(8) unsigned NOT NULL,
  `modified_by` mediumint(8) unsigned NOT NULL,
  `created_date` date DEFAULT NULL,
  `modified_date` date DEFAULT NULL,
  `percent` int(5) unsigned NOT NULL,
  PRIMARY KEY (`state_id`),
  KEY `created_by` (`created_by`),
  KEY `modified_by` (`modified_by`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=latin1;


ALTER TABLE iems_program
ADD COLUMN pgm_min_duration INT NULL AFTER prg_mode,
ADD COLUMN pgm_max_duration INT NULL AFTER pgm_min_duration,
ADD COLUMN total_terms INT NULL AFTER total_credits,
ADD COLUMN total_topic_units INT NULL AFTER total_terms,
ADD COLUMN term_min_credits DECIMAL(5,2) NULL AFTER total_topic_units,
ADD COLUMN term_max_credits DECIMAL(5,2) NULL AFTER term_min_credits,
ADD COLUMN term_min_duration INT NULL AFTER term_max_credits,
ADD COLUMN term_max_duration INT NULL AFTER term_min_duration,
ADD COLUMN mode_id INT NULL AFTER pgmtype_id,
ADD COLUMN max_unit_id INT NULL AFTER mode_id,
ADD COLUMN min_unit_id INT NULL AFTER max_unit_id,
ADD COLUMN term_min_unit_id INT NULL AFTER min_unit_id,
ADD COLUMN term_max_unit_id INT NULL AFTER term_min_unit_id,
ADD COLUMN first_year_flag TINYINT(1) DEFAULT 0 AFTER term_max_unit_id,
ADD COLUMN nba_sar_type_id INT NULL AFTER first_year_flag,
ADD COLUMN ems_dept_id INT NULL AFTER nba_sar_type_id,
ADD COLUMN ems_pgm_id INT NULL AFTER ems_dept_id;

-- iems_academic_batch table alterations from cudos (curriculum table)
ALTER TABLE iems_academic_batch
  ADD COLUMN start_year YEAR(4) NOT NULL,
  ADD COLUMN end_year YEAR(4) NOT NULL,
  ADD COLUMN total_terms INT(3) NOT NULL,
  ADD COLUMN academic_batch_owner MEDIUMINT(8) UNSIGNED NOT NULL,
  ADD COLUMN cia_passing_marks FLOAT(8,2) UNSIGNED DEFAULT '0.00',
  ADD COLUMN tee_passing_marks FLOAT(8,2) UNSIGNED DEFAULT '0.00',
  ADD COLUMN academic_batch_release_status TINYINT(3) NOT NULL DEFAULT '0',
  ADD COLUMN first_year_flag TINYINT(1) NOT NULL DEFAULT '0',
  ADD COLUMN po_matrix_flag MEDIUMINT(8) DEFAULT NULL,
  ADD COLUMN oe_pi_flag TINYINT(4) NOT NULL DEFAULT '1',
  ADD COLUMN clo_bl_flag TINYINT(1) UNSIGNED NOT NULL DEFAULT '0',
  ADD COLUMN edu_sys_flag TINYINT(1) UNSIGNED DEFAULT '0',
  ADD COLUMN avg_po_attnt_flag TINYINT(4) NOT NULL DEFAULT '0',
  ADD COLUMN import_ref_crclm_id MEDIUMINT(8) UNSIGNED DEFAULT NULL,
  ADD COLUMN import_type TINYINT(2) UNSIGNED DEFAULT NULL;

-- iems_students table alterations from cudos
ALTER TABLE iems_students
ADD COLUMN import_academic_batch_id MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN section_id MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN stakeholder_group_id MEDIUMINT(8) UNSIGNED NULL;

-- iems_semester table alterations from cudos
ALTER TABLE `iems_semester`
    ADD COLUMN `crclm_term_id` mediumint(8) DEFAULT NULL,
    ADD COLUMN `term_name` varchar(50) DEFAULT NULL,
    ADD COLUMN `term_code` varchar(10) DEFAULT NULL,
    ADD COLUMN `academic_start_year` year(4) DEFAULT NULL,
    ADD COLUMN `academic_end_year` year(4) DEFAULT NULL,
    ADD COLUMN `academic_year` varchar(50) DEFAULT NULL,
    ADD COLUMN `term_duration` int(5) DEFAULT NULL,
    ADD COLUMN `term_credits` float DEFAULT NULL,
    ADD COLUMN `total_theory_courses` mediumint(8) DEFAULT NULL,
    ADD COLUMN `total_practical_courses` mediumint(8) DEFAULT NULL,
    ADD COLUMN `total_crs_enroll` decimal(3,1) DEFAULT NULL,
    ADD COLUMN `enroll_start_date` datetime DEFAULT NULL,
    ADD COLUMN `enroll_start_time` time DEFAULT NULL,
    ADD COLUMN `enroll_end_date` date DEFAULT NULL,
    ADD COLUMN `enroll_end_time` time DEFAULT NULL,
    ADD COLUMN `crclm_id` mediumint(8) unsigned DEFAULT NULL,
    ADD COLUMN `unit_id` mediumint(8) unsigned DEFAULT '3',
    ADD COLUMN `publish_flag` tinyint(4) DEFAULT '0',
    ADD COLUMN `marks_fetch_from` int(10) NOT NULL DEFAULT '0',
    ADD COLUMN `own_crclm_elective` tinyint(2) DEFAULT NULL,
    ADD COLUMN `other_crclm_elective` tinyint(2) DEFAULT NULL;


-- iems_assessment_occasions table alterations from cudos
ALTER TABLE iems_assessment_occasions
ADD COLUMN mte_flag TINYINT(1) UNSIGNED DEFAULT 0 AFTER ao_id,
ADD COLUMN qpd_id MEDIUMINT(8) UNSIGNED DEFAULT NULL AFTER mte_flag,
ADD COLUMN ao_sl_no VARCHAR(100) NOT NULL AFTER cia_occasion,
ADD COLUMN ao_name VARCHAR(2000) CHARACTER SET utf8 NOT NULL AFTER ao_sl_no,
ADD COLUMN ao_method_id MEDIUMINT(8) UNSIGNED NOT NULL AFTER ao_name,
ADD COLUMN ao_type_id MEDIUMINT(8) UNSIGNED NOT NULL AFTER ao_method_id,
ADD COLUMN avg_cia_marks DECIMAL(8,2) DEFAULT NULL AFTER max_marks,
-- Curriculum Mapping
ADD COLUMN academic_batch_id MEDIUMINT(8) UNSIGNED NOT NULL,
ADD COLUMN semester_id MEDIUMINT(8) NOT NULL,
ADD COLUMN crs_id MEDIUMINT(8) UNSIGNED NOT NULL,
ADD COLUMN section_id MEDIUMINT(8) UNSIGNED DEFAULT NULL,
-- Extra Flags
ADD COLUMN rubrics_qp_status TINYINT(1) DEFAULT NULL,
ADD COLUMN import_ref_ao_id MEDIUMINT(8) UNSIGNED DEFAULT NULL,
ADD COLUMN direct_method INT(8) NOT NULL DEFAULT 1 AFTER import_ref_ao_id,
ADD COLUMN co_indirect_weightage TINYINT(3) DEFAULT NULL AFTER direct_method,
-- Occasion Mapping
ADD COLUMN cmot_id MEDIUMINT(8) UNSIGNED DEFAULT NULL AFTER co_indirect_weightage,
ADD COLUMN sot_id MEDIUMINT(8) UNSIGNED DEFAULT NULL AFTER cmot_id;

--   

-- iems_courses table alterations from cudos
ALTER TABLE iems_courses
-- Course metadata
ADD COLUMN crs_type_id MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN crs_mode TINYINT(1) NOT NULL DEFAULT 0,
ADD COLUMN crs_acronym VARCHAR(30) NULL,
-- ADD COLUMN co_crs_owner VARCHAR(1000) NULL,
ADD COLUMN crs_domain_id MEDIUMINT(8) UNSIGNED NULL,

-- Credit structure
ADD COLUMN lect_credits FLOAT NULL,
ADD COLUMN tutorial_credits FLOAT NULL,
ADD COLUMN practical_credits FLOAT NULL,
ADD COLUMN self_study_credits FLOAT NULL,
ADD COLUMN total_credits FLOAT NULL,

-- CIA/MTE/TEE flags & weightages
ADD COLUMN cia_flag TINYINT(1) UNSIGNED DEFAULT 0,
ADD COLUMN mte_flag TINYINT(1) UNSIGNED DEFAULT 0,
ADD COLUMN tee_flag TINYINT(1) UNSIGNED DEFAULT 0,
ADD COLUMN mte_weightage FLOAT(8,2) UNSIGNED DEFAULT 0.00,

-- Marks / assessment totals
ADD COLUMN contact_hours FLOAT NULL,
-- ADD COLUMN cie_marks FLOAT NULL,
ADD COLUMN mid_term_marks FLOAT NULL,
-- ADD COLUMN see_marks FLOAT NULL,
ADD COLUMN attendance_marks FLOAT DEFAULT 0,
ADD COLUMN ss_marks FLOAT DEFAULT 0,
ADD COLUMN total_marks FLOAT NULL,
ADD COLUMN see_duration VARCHAR(4) NULL,

-- Domain flags
ADD COLUMN cognitive_domain_flag TINYINT(1) NULL,
ADD COLUMN affective_domain_flag TINYINT(1) NULL,
ADD COLUMN psychomotor_domain_flag TINYINT(1) NULL,
-- Workflow / publishing / targets
ADD COLUMN state_id INT(8) DEFAULT 1,
ADD COLUMN topic_publish_flag TINYINT(4) DEFAULT 0,
ADD COLUMN target_status MEDIUMINT(8) UNSIGNED DEFAULT 1,
ADD COLUMN target_comment TEXT NULL,
-- Thresholds / justification
ADD COLUMN cia_course_minthreshhold MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN mte_course_minthreshhold MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN tee_course_minthreshhold MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN course_studentthreshhold MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN justify VARCHAR(1000) NULL,
-- CLO/edu flags + enrollment + reg dates
ADD COLUMN clo_bl_flag TINYINT(1) UNSIGNED NOT NULL DEFAULT 0,
ADD COLUMN edu_sys_flag TINYINT(1) UNSIGNED DEFAULT 0, -- crs_stud_enroll_flag
ADD COLUMN total_stud_enroll MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN reg_start_date DATETIME NULL,
ADD COLUMN reg_end_date DATETIME NULL,
-- Finalization / registration flags
ADD COLUMN crs_attainment_finalize_flag TINYINT(1) UNSIGNED NOT NULL DEFAULT 0,
ADD COLUMN crs_stud_reg_flag TINYINT(1) NOT NULL DEFAULT 0,
ADD COLUMN sec_stud_reg_flag TINYINT(1) NOT NULL DEFAULT 0,
ADD COLUMN crs_mte_finalize_flag TINYINT(1) UNSIGNED NOT NULL DEFAULT 0,
-- Import / elective / attainment notes
ADD COLUMN import_ref_crs_id MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN elective_crs_flag TINYINT(1) UNSIGNED DEFAULT 0,
ADD COLUMN co_attainment_observation TEXT NULL,
ADD COLUMN co_attainment_action_plan TEXT NULL,
ADD COLUMN co_attainment_hod_remarks TEXT NULL,
ADD COLUMN crs_bl_sugg_flag TINYINT(3) UNSIGNED NOT NULL DEFAULT 1,
-- Targets / indirect settings
ADD COLUMN cia_course_target MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN mte_course_target MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN tee_course_target MEDIUMINT(8) UNSIGNED NULL,
ADD COLUMN tutorial TINYINT(1) DEFAULT 0,
ADD COLUMN indirect_flag TINYINT(1) NOT NULL DEFAULT 0,
ADD COLUMN direct_percentage TINYINT(3) NULL,
ADD COLUMN indirect_percentage TINYINT(3) NULL,
ADD COLUMN avg_flag TINYINT(1) DEFAULT 0,
-- LMS/EMS integration flags
ADD COLUMN lms_topic_import_type_flag TINYINT(1) DEFAULT 1,
ADD COLUMN finalize_and_ready_for_ems_flag TINYINT(1) DEFAULT 0,
ADD COLUMN crs_assessment_flag TINYINT(1) UNSIGNED DEFAULT 0,
ADD COLUMN lms_crs_attendance_finalize TINYINT(1) DEFAULT 0,
ADD COLUMN crs_ovrl_cia_finalise_flag TINYINT(1) DEFAULT 0;

ALTER TABLE `iems_department`
    ADD COLUMN `dept_establishment_date` int(4) DEFAULT NULL AFTER `dept_name`,
    ADD COLUMN `professional_bodies` varchar(5000) NOT NULL AFTER `dept_acronym`,
    ADD COLUMN `no_of_journals` mediumint(8) unsigned NOT NULL AFTER `professional_bodies`,
    ADD COLUMN `no_of_magazines` mediumint(8) unsigned NOT NULL AFTER `no_of_journals`,
    ADD COLUMN `first_year_flag` tinyint(1) NOT NULL DEFAULT '0' AFTER `no_of_magazines`,
    ADD COLUMN `pgm_exist_flag` tinyint(1) NOT NULL DEFAULT '0' AFTER `first_year_flag`,
    ADD COLUMN `po_peo_flag` tinyint(1) NOT NULL DEFAULT '0' AFTER `pgm_exist_flag`;

    ALTER TABLE `iems_users`
    ADD COLUMN `master_password` TEXT  DEFAULT NULL AFTER `password`,
    ADD COLUMN `alertnative_email` varchar(50) DEFAULT NULL AFTER `email`,
    ADD COLUMN `organization_name` varchar(40) NOT NULL DEFAULT 'IonCUDOS' AFTER `last_login`,
    ADD COLUMN `middle_name` varchar(50) DEFAULT NULL AFTER `first_name`,
    ADD COLUMN `base_dept_id` mediumint(8) unsigned DEFAULT NULL AFTER `user_dept_id`,
    ADD COLUMN `user_qualification` varchar(50) DEFAULT NULL AFTER `base_dept_id`,
    ADD COLUMN `responsibilities` TEXT  DEFAULT NULL AFTER `user_qualification`,
    ADD COLUMN `faculty_mode` mediumint(8) NOT NULL DEFAULT '1' AFTER `responsibilities`,
    ADD COLUMN `indurtrial_experiance` int(40) unsigned NOT NULL DEFAULT '0' AFTER `faculty_mode`,
    ADD COLUMN `teach_experiance` int(40) unsigned NOT NULL DEFAULT '0' AFTER `indurtrial_experiance`,
    ADD COLUMN `user_experience` float(8,2) unsigned DEFAULT NULL AFTER `teach_experiance`,
    ADD COLUMN `faculty_type` mediumint(8) unsigned DEFAULT NULL AFTER `user_experience`,
    ADD COLUMN `phd_from` TEXT  DEFAULT NULL AFTER `faculty_type`,
    ADD COLUMN `superviser` varchar(500) DEFAULT NULL AFTER `phd_from`,
    ADD COLUMN `phd_status` mediumint(8) unsigned DEFAULT '59' AFTER `superviser`,
    ADD COLUMN `registration_year` year(4) DEFAULT NULL AFTER `phd_status`,
    ADD COLUMN `phd_topic` TEXT  DEFAULT NULL AFTER `registration_year`,
    ADD COLUMN `phd_status_data` TEXT  DEFAULT NULL AFTER `phd_topic`,
    ADD COLUMN `phd_assessment_year` year(4) DEFAULT NULL AFTER `phd_status_data`,
    ADD COLUMN `user_specialization`TEXT  DEFAULT NULL AFTER `phd_assessment_year`,
    ADD COLUMN `guidance_within_org` mediumint(8) unsigned DEFAULT NULL AFTER `user_specialization`,
    ADD COLUMN `guidance_outside_org` mediumint(8) unsigned DEFAULT NULL AFTER `guidance_within_org`,
    ADD COLUMN `research_interrest` varchar(500) DEFAULT NULL AFTER `guidance_outside_org`,
    ADD COLUMN `skills` varchar(500) DEFAULT NULL AFTER `research_interrest`,
    ADD COLUMN `DOB` date DEFAULT NULL AFTER `skills`,
    ADD COLUMN `present_address` TEXT  DEFAULT NULL AFTER `DOB`,
    ADD COLUMN `permanent_address` TEXT  DEFAULT NULL AFTER `present_address`,
    ADD COLUMN `user_website` varchar(500) DEFAULT NULL AFTER `permanent_address`,
    ADD COLUMN `emp_no` TEXT  AFTER `modify_date`,
    ADD COLUMN `faculty_serving` mediumint(8) unsigned DEFAULT NULL AFTER `emp_no`,
    ADD COLUMN `is_student` tinyint(1) NOT NULL DEFAULT '0' AFTER `status`,
    ADD COLUMN `heighest_qualification` mediumint(8) unsigned DEFAULT NULL AFTER `is_student`,
    ADD COLUMN `university` varchar(200) DEFAULT NULL AFTER `heighest_qualification`,
    ADD COLUMN `year_of_joining` date DEFAULT NULL AFTER `university`,
    ADD COLUMN `last_promotion` date DEFAULT NULL AFTER `year_of_joining`,
    ADD COLUMN `salary_pay` decimal(19,2) unsigned NOT NULL DEFAULT '0.00' AFTER `last_promotion`,
    ADD COLUMN `resign_date` date DEFAULT NULL AFTER `salary_pay`,
    ADD COLUMN `retirement_date` date DEFAULT NULL AFTER `resign_date`,
    ADD COLUMN `year_of_graduation` year(4) DEFAULT NULL AFTER `retirement_date`,
    ADD COLUMN `contact` varchar(45) DEFAULT NULL AFTER `year_of_graduation`,
    ADD COLUMN `aadhar_number` varchar(20) DEFAULT NULL AFTER `contact`,
    ADD COLUMN `login_time` datetime DEFAULT NULL AFTER `aadhar_number`,
    ADD COLUMN `last_login_time` datetime DEFAULT NULL AFTER `login_time`,
    ADD COLUMN `logout_time` datetime DEFAULT NULL AFTER `last_login_time`,
    ADD COLUMN `remarks` TEXT  DEFAULT NULL AFTER `logout_time`,
    ADD COLUMN `user_pic` TEXT  DEFAULT NULL AFTER `remarks`,
    ADD COLUMN `blood_group` TEXT  DEFAULT NULL AFTER `user_pic`,
    ADD COLUMN `professional_bodies` TEXT  DEFAULT NULL AFTER `blood_group`,
    ADD COLUMN `login_failed` datetime DEFAULT NULL AFTER `professional_bodies`,
    ADD COLUMN `login_attempt` int(10) DEFAULT NULL AFTER `login_failed`,
    ADD COLUMN `prevent_log_history` int(8) NOT NULL DEFAULT '0' AFTER `login_attempt`,
    ADD COLUMN `phd_url` varchar(200) DEFAULT NULL AFTER `prevent_log_history`,
    ADD COLUMN `recovery_qtn_id` int(11) DEFAULT NULL AFTER `phd_url`,
    ADD COLUMN `recovery_answer` varchar(200) DEFAULT NULL AFTER `recovery_qtn_id`,
    ADD COLUMN `fp_accessed` date DEFAULT NULL AFTER `recovery_answer`,
    ADD COLUMN `fp_security_attempts` tinyint(1) DEFAULT NULL AFTER `fp_accessed`;

    ALTER TABLE `iems_users`
    ADD COLUMN `dpdp_flag` tinyint(1)  NOT NULL DEFAULT '0';

    ALTER TABLE cudos_bloom_level
ADD COLUMN status TINYINT DEFAULT 1;

ALTER TABLE iems_semester
  ADD COLUMN semester_duration INT(5) NOT NULL;

SET FOREIGN_KEY_CHECKS=1;




DROP PROCEDURE IF EXISTS `cudos_distribute_crs_data`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION' */ $$
CREATE  PROCEDURE `cudos_distribute_crs_data`(from_crs_id INT)
BEGIN
	DECLARE done INT DEFAULT 0;
	DECLARE distributeId INT;
	DECLARE to_dept_id INT;
	DECLARE to_pgm_id INT;
	DECLARE to_crclm_id INT;
	DECLARE to_crclm_name VARCHAR(100);
	DECLARE to_term_id INT;
	DECLARE to_crs_id INT;
	DECLARE logged_in_user_id INT;
	DECLARE from_dept_id INT;
	DECLARE from_pgm_id INT;
	DECLARE from_crclm_id INT;
	DECLARE from_crclm_name VARCHAR(100);
	DECLARE from_crclm_term_id INT;
	DECLARE from_section_id INT;

	DECLARE c CURSOR FOR SELECT distribute_id,dept_id, pgm_id, academic_batch_id,academic_batch_name,semester_id, created_by
	FROM cudos_distribute_crs_data
	WHERE crs_id=from_crs_id;

	DECLARE c1 CURSOR FOR SELECT section_id
	FROM cudos_assessment_occasions
	WHERE crs_id=from_crs_id
	GROUP BY section_id;

	DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = 1;

	DECLARE exit handler for sqlexception
	BEGIN

	 SELECT -1 as result;
	ROLLBACK;
	END;

	SELECT d.dept_id,p.pgm_id,cu.academic_batch_id,cu.academic_batch_desc,c.semester_id INTO from_dept_id,from_pgm_id,from_crclm_id,from_crclm_name,from_crclm_term_id
	FROM cudos_course c
	LEFT JOIN iems_academic_batch cu ON cu.academic_batch_id=c.academic_batch_id
	LEFT JOIN cudos_program p ON p.pgm_id=cu.pgm_id
	LEFT JOIN cudos_department d ON d.dept_id=p.dept_id
	WHERE crs_id=from_crs_id;

	SELECT org_type INTO @org_type FROM cudos_organisation LIMIT 1;

	START TRANSACTION;

		OPEN c;
			REPEAT
			FETCH c INTO distributeId,to_dept_id,to_pgm_id,to_crclm_id,to_crclm_name,to_term_id,logged_in_user_id;

			IF NOT done THEN
                CALL import_distribute_course(to_dept_id,to_crclm_id,to_term_id, logged_in_user_id, from_crs_id,to_crs_id);

                UPDATE cudos_distribute_crs_data
                SET new_crs_id=to_crs_id
                WHERE distribute_id=distributeId;

                CALL import_clo(to_crclm_id,to_term_id,to_crs_id,logged_in_user_id,from_crs_id);
                CALL clo_po_mapping(from_crclm_id, from_crclm_term_id, from_crs_id, to_crclm_id,to_term_id,to_crs_id, logged_in_user_id);
                CALL import_topic(to_crclm_id,to_term_id,to_crs_id,logged_in_user_id,from_crs_id);
                CALL import_tlo(to_crclm_id,to_term_id,to_crs_id, logged_in_user_id, from_crs_id);
                CALL import_lesson_schedule(to_crclm_id,to_term_id,to_crs_id,logged_in_user_id,from_crs_id);
                CALL course_unitization(to_crs_id,logged_in_user_id,from_crs_id);
                CALL import_tlo_co_mapping(to_crclm_id,to_term_id,to_crs_id,logged_in_user_id,from_crs_id);
                CALL import_assessment(to_pgm_id,to_crclm_id,to_term_id,to_crs_id, logged_in_user_id,from_pgm_id,from_crclm_id,from_crs_id);
                CALL import_attainment(to_crs_id,to_crclm_name,from_crs_id);
                CALL calculate_co_attainment(to_crs_id);
			END IF;

			UNTIL done END REPEAT;
		CLOSE c;

	CALL calculate_co_attainment(from_crs_id);

	SET done=0;
	OPEN c1;
		REPEAT
		FETCH c1 INTO from_section_id;

		IF NOT done THEN
			IF(@org_type='TIER-I')THEN
				CALL tier_i_finalize_section_co_attainment(from_crclm_id,from_crclm_term_id,from_crs_id,from_section_id,3,'CIA');
			ELSE
				CALL tier_ii_finalize_section_co_attainment(from_crclm_id,from_crclm_term_id,from_crs_id,from_section_id,3,'CIA');
			END IF;
		END IF;

		UNTIL done END REPEAT;
	CLOSE c1;

	IF(@org_type='TIER-I')THEN
	  CALL tier_i_finalize_section_co_attainment(from_crclm_id,from_crclm_term_id,from_crs_id,NULL ,3,'MTE');
	ELSE
	  CALL tier_ii_finalize_section_co_attainment(from_crclm_id,from_crclm_term_id,from_crs_id,NULL ,3,'MTE');
	END IF;

	COMMIT;

  SELECT 1 as result;
END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_fy_survey_distribute`
--

DROP PROCEDURE IF EXISTS `cudos_fy_survey_distribute`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_fy_survey_distribute`(from_survey_id INT)
BEGIN

	DECLARE done INT DEFAULT 0;

	DECLARE distributeId INT;

	DECLARE to_dept_id INT;

	DECLARE to_pgm_id INT;

	DECLARE to_crclm_id INT;

	DECLARE to_crclm_name VARCHAR(100);

	DECLARE to_term_id INT;

	DECLARE to_su_crs_id INT;

	DECLARE logged_in_user_id INT;

	DECLARE from_dept_id INT;

	DECLARE from_pgm_id INT;

	DECLARE from_crclm_id INT;

	DECLARE from_crclm_name VARCHAR(100);

	DECLARE from_crclm_term_id INT;

	DECLARE from_section_id INT;

  DECLARE new_survey_id INT;

  

DECLARE c CURSOR FOR SELECT sdp_id,dept_id, pgm_id, academic_batch_id,semester_id,to_crs_id, created_by

	FROM su_suvery_data_push

	WHERE survey_id = from_survey_id;



DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = 1;



DECLARE exit handler for sqlexception

   BEGIN



	  SELECT -1 as result;

     ROLLBACK;

	 END;



	SELECT org_type INTO @org_type FROM cudos_organisation LIMIT 1;





		OPEN c;

			REPEAT

			FETCH c INTO distributeId,to_dept_id,to_pgm_id,to_crclm_id,to_term_id,to_su_crs_id,logged_in_user_id;

			IF NOT done THEN

	START TRANSACTION;



        INSERT INTO cudos_su_survey (

        name, sub_title, template_id,dept_id ,pgm_id,semester_id ,crs_id , section_id,

        su_type_id, su_for, bulk_name, intro_text, end_text, start_date, end_date, status, threshold_value,

        su_ans_tmplts, su_stakeholder_group, created_on, created_by,

        modified_on, modified_by,academic_batch_id,host_option

    )

    SELECT

        name, sub_title, template_id, to_dept_id, to_pgm_id,to_term_id ,to_su_crs_id , section_id,

        su_type_id, su_for, bulk_name, intro_text, end_text, start_date, end_date, status, threshold_value,

        su_ans_tmplts, su_stakeholder_group, NOW(), created_by,

        NOW(), modified_by, to_crclm_id, host_option

    FROM cudos_su_survey

    WHERE survey_id = from_survey_id;



    SET new_survey_id = LAST_INSERT_ID();



    UPDATE su_suvery_data_push

                    SET new_survey_id=new_survey_id

                    WHERE sdp_id=distributeId;



        SELECT edu_sys_flag

        INTO @edu_sys_flag

        FROM iems_courses

        WHERE crs_id = to_su_crs_id;



        IF(@edu_sys_flag = 1)THEN

        INSERT INTO cudos_su_survey_section(survey_id,section_id)

        SELECT new_survey_id,

            sss.section_id

        FROM cudos_map_courseto_student mcs

        JOIN cudos_su_survey_section sss

            ON sss.section_id = mcs.section_id

        JOIN cudos_su_survey ss

            ON ss.survey_id = sss.survey_id

        WHERE ss.survey_id = from_survey_id

        AND mcs.crs_id = to_su_crs_id

        GROUP BY mcs.section_id;



        ELSE



        INSERT INTO cudos_su_survey_section(survey_id,section_id)

        SELECT new_survey_id,sss.section_id

        FROM cudos_su_survey_section sss WHERE sss.survey_id = from_survey_id;

        END IF;



        INSERT INTO cudos_su_survey_questions (

            survey_id,

            question_type_id,

            question,

            is_multiple_choice,

            is_option_type,

            cudos_peo,

            cudos_po,

            co,

            total_count,

            attainment,

        import_ref_sq_id

        )

        SELECT

            new_survey_id,

            sq.question_type_id,

            sq.question,

            sq.is_multiple_choice,

            sq.is_option_type,

            sq.peo,

            sq.po,

            c.clo_id,

            sq.total_count,

            sq.attainment,

            sq.survey_question_id

        FROM cudos_su_survey_questions sq

        JOIN cudos_clo c

            ON c.import_ref_clo_id = sq.co

            AND c.crs_id = to_su_crs_id

        WHERE sq.survey_id = from_survey_id;





        INSERT INTO cudos_su_survey_qstn_options

            (survey_question_id, survey_id,`option`, option_val, response_count,import_ref_sqo_id)



        SELECT



            qpd1.survey_question_id AS new_qpd_id,

        new_survey_id,

            qud.`option`,

            qud.option_val,

            qud.response_count,qud.survey_qstn_option_id

        FROM cudos_su_survey_qstn_options AS qud

        INNER JOIN cudos_su_survey_questions AS qp

            ON qp.survey_question_id = qud.survey_question_id

        INNER JOIN cudos_su_survey_questions AS qpd1

            ON qpd1.import_ref_sq_id = qud.survey_question_id

        WHERE qp.survey_id = from_survey_id

        AND qpd1.survey_id = new_survey_id;



        INSERT INTO cudos_su_survey_users

            (survey_id, stakeholder_detail_id, status, link_key)



        SELECT 

            new_survey_id,   

            ssu.stakeholder_detail_id,

            ssu.status,

            ssu.link_key

        FROM cudos_su_survey_users ssu

        INNER JOIN cudos_su_student_stakeholder_details s

            ON s.ssd_id = ssu.stakeholder_detail_id

        WHERE ssu.survey_id = from_survey_id

        AND s.academic_batch_id = to_crclm_id;



        INSERT INTO cudos_su_survey_response (survey_id, survey_user_id, cudos_comment, survey_question_id)

        SELECT

            new_survey_id,

            ssu.survey_user_id,

            ssr.comment,

            ssq_1.survey_question_id

        FROM cudos_su_survey_response ssr

        JOIN cudos_su_survey_questions ssq

            ON ssr.survey_question_id = ssq.survey_question_id

        JOIN cudos_su_survey_questions ssq_1 on ssq_1.import_ref_sq_id = ssq.survey_question_id

        JOIN cudos_su_survey_users ssu ON ssu.survey_user_id = ssr.survey_user_id

        JOIN cudos_su_student_stakeholder_details ss on ss.ssd_id = ssu.stakeholder_detail_id

        WHERE ssr.survey_id = from_survey_id and ssq_1.survey_id = new_survey_id

        and ss.academic_batch_id =to_crclm_id;





        INSERT INTO cudos_su_survey_resp_options (

            survey_question_id,

            survey_qstn_option_id,

            survey_response_id

        )

        SELECT

            q_new.survey_question_id        AS survey_question_id,

            opt_new.survey_qstn_option_id   AS survey_qstn_option_id,

            ssr_new.survey_response_id      AS survey_response_id

        FROM cudos_su_survey_resp_options ssro_old



        JOIN cudos_su_survey_response ssr_old

            ON ssr_old.survey_response_id = ssro_old.survey_response_id



        JOIN cudos_su_survey_questions q_old

            ON q_old.survey_question_id = ssr_old.survey_question_id



        JOIN cudos_su_survey_qstn_options opt_old

            ON opt_old.survey_qstn_option_id = ssro_old.survey_qstn_option_id



        JOIN cudos_su_survey_questions q_new

            ON q_new.import_ref_sq_id = q_old.survey_question_id

            AND q_new.survey_id = new_survey_id



        JOIN cudos_su_survey_qstn_options opt_new

            ON opt_new.survey_question_id = q_new.survey_question_id

            AND TRIM(opt_new.option_val) = TRIM(opt_old.option_val)



        JOIN cudos_su_survey_response ssr_new

            ON ssr_new.survey_question_id = q_new.survey_question_id

            AND ssr_new.survey_user_id = ssr_old.survey_user_id



        WHERE q_old.survey_id = from_survey_id    

        AND ssr_new.survey_id = new_survey_id;



        UPDATE su_suvery_data_push

                        SET su_data_flag=2

                        WHERE sdp_id=distributeId;



    COMMIT;

	END IF;



	UNTIL done END REPEAT;

	CLOSE c;

  SELECT 1 as result;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getBloomsLevelMarksDistribution`
--

DROP PROCEDURE IF EXISTS `cudos_getBloomsLevelMarksDistribution`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getBloomsLevelMarksDistribution`(courseID int(11),qpid int(11),qpType char(4))
BEGIN


 
 DECLARE questionTotalSum, qpGrandTotalMarks int;

 

 SELECT cudos_getQPGrandTotalMarks(courseID,qpid,qpType,23) INTO  qpGrandTotalMarks;


 SELECT b.bloom_id, b.description, b.level as BloomsLevel,CAST(SUM(qp_subq_marks) AS DECIMAL(10,2)) AS TotalMarks,
CAST(
    ROUND((SUM(qp_subq_marks)*100)/qpGrandTotalMarks, 2)
AS DECIMAL(10,2)) AS PercentageDistribution,

CAST(
    SUM((q.mapped_percentage / 100) * q.mapped_marks)
AS DECIMAL(10,2)) AS weightage_marks
 FROM cudos_bloom_level b
 LEFT JOIN cudos_qp_mapping_definition q on b.bloom_id=q.actual_mapped_id
 LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
 LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
 LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
 WHERE entity_id=23 and qd.crs_id=courseID AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id)
 AND CASE qpType  WHEN 'TEE' THEN  qd.qpd_type=5
                  WHEN 'CIA' THEN  qd.qpd_type=3
                  WHEN 'MDL'THEN   qd.qpd_type=4
                  ELSE qd.qpd_type in (5,3,4)
      END
 AND (case when qpType!='MDL' Then qp_rollout>=0 Else qp_rollout >=0 end)
 GROUP BY b.bloom_id

 ORDER BY bloom_id ASC;


END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getBloomsLevelMarksDistributionforReport`
--

DROP PROCEDURE IF EXISTS `cudos_getBloomsLevelMarksDistributionforReport`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getBloomsLevelMarksDistributionforReport`(
    IN courseID INT(11),
    IN qpid_list VARCHAR(1000)
)
BEGIN
    DECLARE questionTotalSum, qpGrandTotalMarks INT;

    
    SELECT cudos_getQPGrandTotalMarksforReport(courseID, qpid_list, 6) INTO qpGrandTotalMarks;

    
    SELECT 
        b.bloom_id,
        b.description,
        b.level AS BloomsLevel,
        SUM(qp_subq_marks) AS TotalMarks,
        ROUND((SUM(qp_subq_marks) * 100) / qpGrandTotalMarks, 2) AS PercentageDistribution,
        SUM((q.mapped_percentage / 100) * q.mapped_marks) AS weightage_marks
    FROM cudos_bloom_level b
    LEFT JOIN cudos_qp_mapping_definition q ON b.bloom_id = q.actual_mapped_id
    LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id = qpm.qp_mq_id
    LEFT JOIN cudos_qp_unit_definition qpu ON qpm.qp_unitd_id = qpu.qpd_unitd_id
    LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id = qd.qpd_id
    WHERE entity_id = 6
    AND qd.crs_id = courseID
    AND (qpid_list = '' OR FIND_IN_SET(qd.qpd_id, qpid_list) > 0)
    AND qp_rollout > 0
    GROUP BY b.bloom_id
    ORDER BY b.bloom_id ASC;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getBloomsLevelMarksDistribution_custom`
--

DROP PROCEDURE IF EXISTS `cudos_getBloomsLevelMarksDistribution_custom`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getBloomsLevelMarksDistribution_custom`(courseID int(11),qpid int(11))
BEGIN



 DECLARE questionTotalSum int;

 DECLARE qpType  varchar(4);


 SELECT CASE WHEN q.qpd_type =4 THEN 'MDL'
             WHEN q.qpd_type=3 THEN 'CIA'
             WHEN q.qpd_type=5 THEN 'TEE'
        END
 FROM cudos_qp_definition q WHERE q.qpd_id=qpid INTO qpType;

 SELECT cudos_getQPTotalMarks(courseID,qpid,qpType,23) INTO  questionTotalSum;


 SELECT b.bloom_id, b.description, b.level as BloomsLevel,sum(qp_subq_marks) TotalMarks,round((sum(qp_subq_marks)*100)/questionTotalSum,2)  'PercentageDistribution'
 FROM cudos_bloom_level b
 LEFT JOIN cudos_qp_mapping_definition q on b.bloom_id=q.actual_mapped_id
 LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
 LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
 LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
 WHERE entity_id=23 and qd.crs_id=courseID AND  qd.qpd_id =qpid GROUP BY b.bloom_id

 UNION

 SELECT  b.bloom_id,b.description,b.level as BloomsLevel,0 'TotalMarks',0 'PercentageDIstribution'
 FROM cudos_bloom_level b
 WHERE bloom_id NOT IN
 (SELECT q.actual_mapped_id FROM qp_mapping_definition q
 LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
 LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
 LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
 WHERE entity_id=23 and qd.crs_id=courseID AND  qd.qpd_id =qpid
 )

 ORDER BY bloom_id ASC;


END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getBloomsLevelPlannedCoverageDistribution`
--

DROP PROCEDURE IF EXISTS `cudos_getBloomsLevelPlannedCoverageDistribution`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getBloomsLevelPlannedCoverageDistribution`(courseID int(11),qpid int(11),qpType char(4))
BEGIN



Declare questionCount int;

SELECT getQPQuestionCount(courseID,qpid,qpType) INTO questionCount;

SELECT BloomsLevel ,description, sum(PlannedPercentageDistribution) 'PlannedPercentageDistribution',sum(ActualPercentageDistribution) 'ActualPercentageDistribution'
FROM
(

SELECT BloomsLevel,description,CAST(
    ROUND((levelcount*100)/questionCount, 2)
AS DECIMAL(10,2)) 'ActualPercentageDistribution', 0 as 'PlannedPercentageDistribution' FROM (

    SELECT b.bloom_id, b.description, b.level as BloomsLevel,COUNT(q.actual_mapped_id) levelcount FROM bloom_level b
    LEFT JOIN cudos_qp_mapping_definition q on b.bloom_id=q.actual_mapped_id
    LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
    LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
    LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
    WHERE entity_id=23 and qd.crs_id=courseID AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id)
    AND CASE qpType  WHEN 'TEE' THEN  qd.qpd_type=5
                     WHEN 'CIA' THEN  qd.qpd_type=3
                     WHEN 'MDL' THEN  qd.qpd_type=4
                     ELSE qd.qpd_type in (5,3,4)
      END
    GROUP BY b.level

    UNION

    SELECT  b.bloom_id,b.description,b.level,0 from cudos_bloom_level b
    WHERE bloom_id IN
    (SELECT q.actual_mapped_id FROM cudos_qp_mapping_definition q
     LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
     LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
     LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
      WHERE entity_id=23 AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id) and qd.crs_id=courseID
      AND CASE qpType  WHEN 'TEE' THEN  qd.qpd_type=5
                       WHEN 'CIA' THEN  qd.qpd_type=3
                       WHEN 'MDL' THEN  qd.qpd_type=4
                  ELSE qd.qpd_type in (5,3,4)
      END
    )
) A

UNION
SELECT  b.level as BloomsLevel,b.description,0 'ActualPercentageDistribution',qpf.qpf_bl_weightage 'PlannedPercentageDistribution'
FROM cudos_qpf_bloom_level qpf
LEFT JOIN cudos_qp_definition q on q.qpf_id=qpf.qpf_id
LEFT JOIN cudos_bloom_level b on b.bloom_id=qpf.bloom_id
WHERE q.crs_id=courseID AND q.qpd_id =COALESCE(qpid,q.qpd_id)
AND CASE qpType  WHEN 'TEE' THEN  q.qpd_type=5
                 WHEN 'CIA' THEN  q.qpd_type=3
                 WHEN 'MDL' THEN  q.qpd_type=4
                 ELSE q.qpd_type in (5,3,4)
      END
) B Group BY BloomsLevel
ORDER BY BloomsLevel ASC;


END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getCOBloomLevelList`
--

DROP PROCEDURE IF EXISTS `cudos_getCOBloomLevelList`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getCOBloomLevelList`(crs_id INT, clo_list VARCHAR(255))
BEGIN

  DECLARE bloom_domain_defined INT;

  SELECT IF((cognitive_domain_flag = 0 AND affective_domain_flag = 0 AND psychomotor_domain_flag = 0) OR (cognitive_domain_flag IS NULL AND affective_domain_flag IS NULL AND psychomotor_domain_flag IS NULL) , 0, 1)
  INTO bloom_domain_defined
  FROM iems_courses c
  WHERE c.crs_id = crs_id;

  IF(clo_list = '') THEN
    SET @query = CONCAT('SELECT * FROM  cudos_bloom_level ORDER BY LPAD(LOWER(level),5,0) ASC');
  ELSE

 IF(bloom_domain_defined = 1) THEN 

  SET @query = CONCAT('
	SELECT A.clo_id, A.clo_code, bl.bloom_id , bl.level , bl.learning , bl.description , bl.bloom_actionverbs
	FROM (
    SELECT clo.clo_id, clo.clo_code, blm.bloom_id, blm.level, ""
    FROM cudos_clo clo
    LEFT JOIN iems_courses crs ON clo.crs_id = crs.crs_id
    LEFT JOIN cudos_map_clo_bloom_level clo_blm ON (clo.clo_id = clo_blm.clo_id OR clo_blm.clo_id IS NULL)
    LEFT JOIN cudos_bloom_level blm ON clo_blm.bloom_id = blm.bloom_id
    LEFT JOIN cudos_bloom_domain blm_dom ON blm.bld_id = blm_dom.bld_id
    WHERE clo.crs_id = ',crs_id,'
	
	UNION

    SELECT B.clo_id, B.clo_code, blm.bloom_id, blm.level, B.cognitive_domain_flag
    FROM cudos_bloom_level blm
    JOIN (
      SELECT clo.clo_id, clo.clo_code, blm.bloom_id, blm.level, crs.cognitive_domain_flag
      FROM cudos_clo clo
      LEFT JOIN iems_courses crs ON clo.crs_id = crs.crs_id
      LEFT JOIN cudos_map_clo_bloom_level clo_blm ON (clo.clo_id = clo_blm.clo_id OR clo_blm.clo_id IS NULL)
      LEFT JOIN cudos_bloom_level blm ON clo_blm.bloom_id = blm.bloom_id
      LEFT JOIN cudos_bloom_domain blm_dom ON blm.bld_id = blm_dom.bld_id
      WHERE clo.crs_id = ',crs_id,'
    ) B
    WHERE B.level IS NULL
    AND bld_id = 1
    AND B.cognitive_domain_flag = 1

    UNION

    SELECT B.clo_id, B.clo_code, blm.bloom_id, blm.level, B.affective_domain_flag
    FROM cudos_bloom_level blm
    JOIN (
      SELECT clo.clo_id, clo.clo_code, blm.bloom_id, blm.level, crs.affective_domain_flag
      FROM cudos_clo clo
      LEFT JOIN iems_courses crs ON clo.crs_id = crs.crs_id
      LEFT JOIN cudos_map_clo_bloom_level clo_blm ON (clo.clo_id = clo_blm.clo_id OR clo_blm.clo_id IS NULL)
      LEFT JOIN cudos_bloom_level blm ON clo_blm.bloom_id = blm.bloom_id
      LEFT JOIN cudos_bloom_domain blm_dom ON blm.bld_id = blm_dom.bld_id
      WHERE clo.crs_id = ',crs_id,'
    ) B
    WHERE B.level IS NULL
    AND bld_id = 2
    AND B.affective_domain_flag = 1

    UNION

    SELECT B.clo_id, B.clo_code, blm.bloom_id, blm.level, B.psychomotor_domain_flag
    FROM cudos_bloom_level blm
    JOIN (
      SELECT clo.clo_id, clo.clo_code, blm.bloom_id, blm.level, crs.psychomotor_domain_flag
      FROM cudos_clo clo
      LEFT JOIN iems_courses crs ON clo.crs_id = crs.crs_id
      LEFT JOIN cudos_map_clo_bloom_level clo_blm ON (clo.clo_id = clo_blm.clo_id OR clo_blm.clo_id IS NULL)
      LEFT JOIN cudos_bloom_level blm ON clo_blm.bloom_id = blm.bloom_id
      LEFT JOIN cudos_bloom_domain blm_dom ON blm.bld_id = blm_dom.bld_id
      WHERE clo.crs_id = ',crs_id,'
    ) B
    WHERE B.level IS NULL
    AND bld_id = 3
    AND B.psychomotor_domain_flag = 1

  ) A
  LEFT JOIN cudos_bloom_level bl ON A.bloom_id = bl.bloom_id
  LEFT JOIN cudos_bloom_domain blm_dom ON bl.bld_id = blm_dom.bld_id
  WHERE A.bloom_id IS NOT NULL
  AND blm_dom.status = 1
  AND A.clo_id IN (',clo_list,')
  GROUP BY A.bloom_id
  ORDER BY LPAD(LOWER(A.level),5,0)');

  ELSE

  SET @query = CONCAT('SELECT * FROM  cudos_bloom_level ORDER BY LPAD(LOWER(level),5,0) ASC');

  END IF;

  END IF;

  PREPARE stmt FROM @query;
  EXECUTE stmt;
  DEALLOCATE PREPARE stmt;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getCOLevelMarksDistribution`
--

DROP PROCEDURE IF EXISTS `cudos_getCOLevelMarksDistribution`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getCOLevelMarksDistribution`(courseID int(11),qpid int(11))
BEGIN



 DECLARE questionTotalSum, qpGrandTotalMarks int;
 DECLARE qpType  varchar(4);


 SELECT CASE WHEN q.qpd_type =4 THEN 'MDL'
             WHEN q.qpd_type=3 THEN 'CIA'
             WHEN q.qpd_type=5 THEN 'TEE'
        END
 FROM cudos_qp_definition q WHERE q.qpd_id=qpid INTO qpType;


 SELECT cudos_getQPGrandTotalMarks(courseID,qpid,qpType,11) INTO  qpGrandTotalMarks;
 

 SELECT clo_id, clocode,clo_statement,SUM(TotalMarks) TotalMarks, SUM(PercentageDistribution) PercentageDistribution FROM (

 SELECT c.clo_id, c.clo_code as clocode,clo_statement,sum(qp_subq_marks) TotalMarks,round((sum(qp_subq_marks)*100)/qpGrandTotalMarks,2)  'PercentageDistribution'
 FROM cudos_clo c
 LEFT JOIN cudos_qp_mapping_definition q on c.clo_id=q.actual_mapped_id
 LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
 LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
 LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
 WHERE entity_id=11 and qd.crs_id=courseID AND  qd.qpd_id =qpid GROUP BY c.clo_id
 

 UNION

 SELECT c.clo_id, c.clo_code as clocode,clo_statement,0 TotalMarks,0  'PercentageDistribution'
 FROM cudos_clo c WHERE c.crs_id=courseID
) A GROUP BY clocode

 ORDER BY  LPAD(LOWER(clocode ),5,0) ASC;


END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getConsolidatedTier1DrillDownForPO`
--

DROP PROCEDURE IF EXISTS `cudos_getConsolidatedTier1DrillDownForPO`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getConsolidatedTier1DrillDownForPO`(curriculumID int(11), fy_crclm_id INT(11), terms varchar(200),onlyCoreCourses boolean ,poID int(11))
BEGIN

IF(fy_crclm_id = 0) THEN

    SELECT crclm_name,po_id,po_reference,crs_id,crs_code,crs_title,direct_attainment,attainment_level,po_statement,average_po_direct_attainment ,
    average_po_attainment_level , threshold_po_direct_attainment,threshold_po_attainment_level, hml_weighted_average_da,
    hml_wtd_avg_attainment_level,hml_weighted_multiply_maplevel_da,hml_wtd_avg_mul_attainment_level
    FROM
    (
    SELECT crclm.crclm_name,cudos_po.po_id,cudos_po.po_reference,iems_courses.crs_id,iems_courses.crs_code,iems_courses.crs_title,
    d.average_po_direct_attainment AS direct_attainment,d.average_po_direct_attainment_level AS attainment_level,cudos_po.po_statement,
    d.average_po_direct_attainment,d.average_po_direct_attainment_level AS average_po_attainment_level,
    d.threshold_po_direct_attainment,d.threshold_po_direct_attainment_level AS threshold_po_attainment_level,
    d.hml_weighted_average_da,d.hml_weighted_average_da_level AS hml_wtd_avg_attainment_level,
    d.hml_weighted_multiply_maplevel_da,d.hml_weighted_multiply_maplevel_da_level AS hml_wtd_avg_mul_attainment_level
    FROM  cudos_tier1_po_direct_attainment d
    LEFT JOIN cudos_clo_po_map c  ON d.po_id=c.po_id
    LEFT JOIN cudos_po ON c.po_id=cudos_po.po_id
    LEFT JOIN iems_courses on iems_courses.crs_id=d.crs_id
    LEFT JOIN iems_academic_batch crclm ON crclm.academic_batch_id=d.academic_batch_id
    WHERE FIND_IN_SET(iems_courses.semester_id,COALESCE(terms,iems_courses.semester_id))
    AND d.academic_batch_id=curriculumID AND d.po_id=poID
    GROUP BY c.po_id, iems_courses.crs_id

    UNION ALL

    SELECT crclm.crclm_name,cudos_po.po_id,cudos_po.po_reference,iems_courses.crs_id,iems_courses.crs_code,iems_courses.crs_title,0 direct_attainment,0 attainment_level,0 po_statement,
    0 average_po_direct_attainment ,0 average_po_attainment_level ,0 threshold_po_direct_attainment,0 threshold_po_attainment_level,
    0 hml_weighted_average_da,0 hml_wtd_avg_attainment_level,0 hml_weighted_multiply_maplevel_da, 0 hml_wtd_avg_mul_attainment_level
        FROM cudos_clo_po_map d LEFT JOIN  cudos_po ON d.po_id=cudos_po.po_id
        LEFT JOIN iems_courses on iems_courses.crs_id=d.crs_id
        LEFT JOIN iems_academic_batch crclm ON crclm.academic_batch_id=d.academic_batch_id
        WHERE cudos_po.academic_batch_id=curriculumID
        AND FIND_IN_SET(iems_courses.semester_id,COALESCE(terms,iems_courses.semester_id))
        AND cudos_po.po_id=poID
        GROUP BY d.po_id ,iems_courses.crs_id
    ) A GROUP BY po_id,crs_id;

ELSE

    SELECT crclm_name, po_id, po_reference, crs_id, crs_code, crs_title, direct_attainment, attainment_level
    , po_statement, FORMAT(average_po_direct_attainment, 2) AS average_po_direct_attainment
    , FORMAT(average_po_attainment_level, 2) AS average_po_attainment_level
    , FORMAT(threshold_po_direct_attainment, 2) AS threshold_po_direct_attainment
    , FORMAT(threshold_po_attainment_level, 2) AS threshold_po_attainment_level
    , FORMAT(hml_weighted_average_da, 2) AS hml_weighted_average_da
    , FORMAT(hml_wtd_avg_attainment_level, 2) AS hml_wtd_avg_attainment_level
    , FORMAT(hml_weighted_multiply_maplevel_da, 2) AS hml_weighted_multiply_maplevel_da
    , FORMAT(hml_wtd_avg_mul_attainment_level, 2) AS hml_wtd_avg_mul_attainment_level
    FROM
    (
        SELECT crclm.crclm_name, p.po_id, p.po_reference, crs.crs_id, crs.crs_code, crs.crs_title, 0 AS direct_attainment, 0 AS attainment_level, p.po_statement,
        FORMAT(AVG(IF(stud_att.average_po_direct_attainment is null, 0, stud_att.average_po_direct_attainment)),2) as average_po_direct_attainment,
        FORMAT(IF(stud_att.average_po_direct_attainment_level is null, 0, stud_att.average_po_direct_attainment_level), 2) as average_po_attainment_level,
        FORMAT(AVG(IF(stud_att.threshold_average_da is null, 0, stud_att.threshold_average_da)),2) as threshold_po_direct_attainment,
        FORMAT(IF(stud_att.threshold_average_da_level is null, 0, stud_att.threshold_average_da_level), 2)as threshold_po_attainment_level,
        FORMAT(AVG(IF(stud_att.hml_weighted_average_da is null, 0, stud_att.hml_weighted_average_da)),2) as hml_weighted_average_da,
        FORMAT(IF(stud_att.hml_weighted_average_da_level is null, 0, stud_att.hml_weighted_average_da_level), 2) as hml_wtd_avg_attainment_level,
        FORMAT(AVG(IF(stud_att.hml_weighted_multiply_maplevel_da is null, 0, stud_att.hml_weighted_multiply_maplevel_da)),2) as hml_weighted_multiply_maplevel_da ,
        FORMAT(IF(stud_att.hml_weighted_multiply_maplevel_da_level is null, 0, stud_att.hml_weighted_multiply_maplevel_da_level), 2) as hml_wtd_avg_mul_attainment_level
        FROM cudos_tier1_student_po_direct_attainment stud_att
        LEFT JOIN iems_academic_batch crclm ON stud_att.academic_batch_id = crclm.academic_batch_id
        LEFT JOIN cudos_su_student_stakeholder_details s1 ON stud_att.student_usn = s1.student_usn
        LEFT JOIN iems_semester as term ON term.semester_id = stud_att.semester_id
        LEFT JOIN iems_courses crs ON stud_att.crs_id = crs.crs_id
        LEFT JOIN (SELECT DISTINCT academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE academic_batch_id  IN(fy_crclm_id,curriculumID)) cl ON stud_att.po_id=cl.po_id
        LEFT JOIN cudos_map_level_weightage w ON w.map_level = cl.map_level
        JOIN cudos_po p on cl.po_id=p.po_id
        WHERE stud_att.academic_batch_id = fy_crclm_id AND s1.academic_batch_id = curriculumID AND
        p.po_reference = (SELECT po_reference FROM cudos_po WHERE po_id = poID  GROUP BY po_reference)
        GROUP BY stud_att.po_id, crs.crs_id

        UNION ALL

        SELECT crclm.crclm_name, cudos_po.po_id,cudos_po.po_reference,iems_courses.crs_id,iems_courses.crs_code,iems_courses.crs_title,
        d.average_po_direct_attainment AS direct_attainment,d.average_po_direct_attainment_level AS attainment_level,cudos_po.po_statement,
        d.average_po_direct_attainment,d.average_po_direct_attainment_level AS average_po_attainment_level,
        d.threshold_po_direct_attainment,d.threshold_po_direct_attainment_level AS threshold_po_attainment_level,
        d.hml_weighted_average_da,d.hml_weighted_average_da_level AS hml_wtd_avg_attainment_level,
        d.hml_weighted_multiply_maplevel_da,d.hml_weighted_multiply_maplevel_da_level AS hml_wtd_avg_mul_attainment_level
        FROM  cudos_tier1_po_direct_attainment d
        LEFT JOIN iems_academic_batch crclm ON d.academic_batch_id = crclm.academic_batch_id
        LEFT JOIN cudos_clo_po_map c  ON d.po_id=c.po_id
        LEFT JOIN cudos_po ON c.po_id=cudos_po.po_id
        LEFT JOIN iems_courses on iems_courses.crs_id=d.crs_id
        WHERE FIND_IN_SET(iems_courses.semester_id,COALESCE(terms,iems_courses.semester_id))
        AND d.academic_batch_id = curriculumID
        AND cudos_po.po_id = (SELECT cudos_po.po_id
                        FROM cudos_po WHERE academic_batch_id = curriculumID AND cudos_po.po_reference = (SELECT cudos_po.po_reference FROM cudos_po WHERE po_id = poID))
        GROUP BY c.po_id ,iems_courses.crs_id
    
    ) A GROUP BY po_id,crs_id;

END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getConsolidatedTieriiDrillDownForPO`
--

DROP PROCEDURE IF EXISTS `cudos_getConsolidatedTieriiDrillDownForPO`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getConsolidatedTieriiDrillDownForPO`(curriculumID int(11), fy_crclm_id INT(11), terms varchar(200),onlyCoreCourses boolean ,poID int(11))
BEGIN

IF(fy_crclm_id = 0) THEN

SELECT crclm_name,po_id,po_reference,crs_id,crs_code,crs_title,direct_attainment,attainment_level,po_statement,average_po_direct_attainment ,
average_po_attainment_level , threshold_po_direct_attainment,threshold_po_attainment_level, hml_weighted_average_da,
hml_wtd_avg_attainment_level,hml_weighted_multiply_maplevel_da,hml_wtd_avg_mul_attainment_level
FROM
(
SELECT crclm.crclm_name,cudos_po.po_id,cudos_po.po_reference,iems_courses.crs_id,iems_courses.crs_code,iems_courses.crs_title,d.direct_attainment,d.attainment_level,cudos_po.po_statement,
d.average_po_direct_attainment ,d.average_po_attainment_level  , d.threshold_po_direct_attainment,d.threshold_po_attainment_level,
d.hml_weighted_average_da,d.hml_wtd_avg_attainment_level  ,d.hml_weighted_multiply_maplevel_da,d.hml_wtd_avg_mul_attainment_level
FROM  cudos_tier_ii_po_direct_attainment d
LEFT JOIN cudos_clo_po_map c  ON d.po_id=c.po_id
LEFT JOIN cudos_po ON c.po_id=cudos_po.po_id
LEFT JOIN iems_courses on iems_courses.crs_id=d.crs_id
LEFT JOIN iems_academic_batch crclm ON crclm.academic_batch_id=d.academic_batch_id
WHERE FIND_IN_SET(iems_courses.semester_id,COALESCE(terms,iems_courses.semester_id))
AND d.academic_batch_id=curriculumID AND d.po_id=poID
GROUP BY c.po_id ,iems_courses.crs_id

UNION ALL

SELECT crclm.crclm_name,cudos_po.po_id,cudos_po.po_reference,iems_courses.crs_id,iems_courses.crs_code,iems_courses.crs_title,0 direct_attainment,0 attainment_level,0 po_statement,
0 average_po_direct_attainment ,0 average_po_attainment_level ,0 threshold_po_direct_attainment,0 threshold_po_attainment_level,
0 hml_weighted_average_da,0 hml_wtd_avg_attainment_level,0 hml_weighted_multiply_maplevel_da, 0 hml_wtd_avg_mul_attainment_level
    FROM cudos_clo_po_map d LEFT JOIN  cudos_po ON d.po_id=cudos_po.po_id
    LEFT JOIN iems_courses on iems_courses.crs_id=d.crs_id
    LEFT JOIN iems_academic_batch crclm ON crclm.academic_batch_id=d.academic_batch_id
    WHERE cudos_po.academic_batch_id=curriculumID
    AND FIND_IN_SET(iems_courses.semester_id,COALESCE(terms,iems_courses.semester_id))
    AND cudos_po.po_id=poID
    GROUP BY d.po_id ,iems_courses.crs_id
) A GROUP BY po_id,crs_id;


ELSE

  SELECT crclm_name, po_id, po_reference, crs_id, crs_code, crs_title, direct_attainment, attainment_level
  , po_statement, FORMAT(average_po_direct_attainment, 2) AS average_po_direct_attainment
  , FORMAT(average_po_attainment_level, 2) AS average_po_attainment_level
  , FORMAT(threshold_po_direct_attainment, 2) AS threshold_po_direct_attainment
  , FORMAT(threshold_po_attainment_level, 2) AS threshold_po_attainment_level
  , FORMAT(hml_weighted_average_da, 2) AS hml_weighted_average_da
  , FORMAT(hml_wtd_avg_attainment_level, 2) AS hml_wtd_avg_attainment_level
  , FORMAT(hml_weighted_multiply_maplevel_da, 2) AS hml_weighted_multiply_maplevel_da
  , FORMAT(hml_wtd_avg_mul_attainment_level, 2) AS hml_wtd_avg_mul_attainment_level
  FROM
  (
    SELECT crclm.crclm_name, p.po_id, p.po_reference, crs.crs_id, crs.crs_code, crs.crs_title, 0 AS direct_attainment, 0 AS attainment_level, p.po_statement,
    FORMAT(AVG(IF(stud_att.average_po_direct_attainment is null, 0, stud_att.average_po_direct_attainment)),2) as average_po_direct_attainment,
    FORMAT(IF(stud_att.average_po_attainment_level is null, 0, stud_att.average_po_attainment_level), 2) as average_po_attainment_level ,
    FORMAT(AVG(IF(stud_att.threshold_po_direct_attainment is null, 0, stud_att.threshold_po_direct_attainment)),2) as threshold_po_direct_attainment,
    FORMAT(IF(stud_att.threshold_po_attainment_level is null, 0, stud_att.threshold_po_attainment_level), 2)as threshold_po_attainment_level,
    FORMAT(AVG(IF(stud_att.hml_weighted_average_da is null, 0, stud_att.hml_weighted_average_da)),2) as hml_weighted_average_da,
    FORMAT(IF(stud_att.hml_wtd_avg_attainment_level is null, 0, stud_att.hml_wtd_avg_attainment_level), 2) as hml_wtd_avg_attainment_level,
    FORMAT(AVG(IF(stud_att.hml_weighted_multiply_maplevel_da is null, 0, stud_att.hml_weighted_multiply_maplevel_da)),2) as hml_weighted_multiply_maplevel_da ,
    FORMAT(IF(stud_att.hml_wtd_avg_mul_attainment_level is null, 0, stud_att.hml_wtd_avg_mul_attainment_level), 2) as hml_wtd_avg_mul_attainment_level
    FROM cudos_tier_ii_student_po_direct_attainment stud_att
    LEFT JOIN iems_academic_batch crclm ON stud_att.academic_batch_id = crclm.academic_batch_id
    LEFT JOIN cudos_su_student_stakeholder_details s1 ON stud_att.student_usn = s1.student_usn
    LEFT JOIN iems_semester as term ON term.semester_id = stud_att.semester_id
    LEFT JOIN iems_courses crs ON stud_att.crs_id = crs.crs_id
    LEFT JOIN (SELECT DISTINCT academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE academic_batch_id  IN(fy_crclm_id,curriculumID)) cl ON stud_att.po_id=cl.po_id
    LEFT JOIN cudos_map_level_weightage w ON w.map_level = cl.map_level
    JOIN cudos_po p on cl.po_id=p.po_id
    WHERE stud_att.academic_batch_id = fy_crclm_id AND s1.academic_batch_id = curriculumID AND
    p.po_reference = (SELECT po_reference FROM cudos_po WHERE po_id = poID  GROUP BY po_reference)
    GROUP BY stud_att.po_id, crs.crs_id

    UNION ALL

    SELECT crclm.crclm_name, cudos_po.po_id,cudos_po.po_reference,iems_courses.crs_id,iems_courses.crs_code,iems_courses.crs_title,d.direct_attainment,d.attainment_level,cudos_po.po_statement,
    d.average_po_direct_attainment ,d.average_po_attainment_level ,d.threshold_po_direct_attainment,d.threshold_po_attainment_level,
    d.hml_weighted_average_da,d.hml_wtd_avg_attainment_level,d.hml_weighted_multiply_maplevel_da,d.hml_wtd_avg_mul_attainment_level
    FROM  cudos_tier_ii_po_direct_attainment d
    LEFT JOIN iems_academic_batch crclm ON d.academic_batch_id = crclm.academic_batch_id
    LEFT JOIN cudos_clo_po_map c  ON d.po_id=c.po_id
    LEFT JOIN cudos_po ON c.po_id=cudos_po.po_id
    LEFT JOIN iems_courses on iems_courses.crs_id=d.crs_id
    WHERE FIND_IN_SET(iems_courses.semester_id,COALESCE(terms,iems_courses.semester_id))
    AND d.academic_batch_id = curriculumID
    AND cudos_po.po_id = (SELECT cudos_po.po_id
                    FROM cudos_po WHERE academic_batch_id = curriculumID AND cudos_po.po_reference = (SELECT cudos_po.po_reference FROM cudos_po WHERE po_id = poID))
    GROUP BY c.po_id ,iems_courses.crs_id

    
  ) A GROUP BY po_id,crs_id;

END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getCOSurveyReportData`
--

DROP PROCEDURE IF EXISTS `cudos_getCOSurveyReportData`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION' */ $$
CREATE  PROCEDURE `cudos_getCOSurveyReportData`(surveyID int(11))
BEGIN

Declare maxOption  int;
Declare surveyAttType varchar(10);
Declare threshholdval  int;

SELECT threshold_value FROM cudos_su_survey s where survey_id=surveyID INTO threshholdval;

SELECT value FROM cudos_org_config o WHERE config='SURVEY_ATTAINMENT_TYPE' INTO surveyAttType;

SELECT max(option_val) from cudos_su_survey_qstn_options where survey_id=surveyID  INTO maxOption;

SELECT org_type INTO @org_type FROM cudos_organisation LIMIT 1;

IF surveyAttType='TARGET' THEN


    CREATE TEMPORARY TABLE qAttainment
    select crs_id,co,co_code,co_statement,survey_question_id,ROUND(COALESCE((sum(AboveTarget)/sum(ACount))*100,0),2) questionAttaintment From
    (

      select crs_id,clo_id co,clo.clo_code co_code,clo.clo_statement co_statement,q.survey_question_id,question,o.option answeroption,
      count(survey_response_id) ACount,option_val, case when option_val>=threshholdval then count(survey_response_id) else 0 end AboveTarget  FROM cudos_su_survey_qstn_options  o

      left join cudos_su_survey_questions q on o.survey_question_id=q.survey_question_id

      left join cudos_su_survey_resp_options s on o.survey_qstn_option_id=s.survey_qstn_option_id

      left join cudos_clo on q.co=clo.clo_id
      where q.survey_id=surveyID group by survey_question_id,o.option order by o.survey_qstn_option_id

    ) A Group by co,survey_question_id;


ELSE
    CREATE TEMPORARY TABLE qAttainment
    select crs_id,co,co_code,co_statement,survey_question_id,ROUND(COALESCE(sum(ACount*option_val)/SUM(ACount*maxOption)*100,0),2) questionAttaintment from (


    select crs_id,clo_id co,clo.clo_code co_code,clo.clo_statement co_statement,q.survey_question_id,question,o.option answeroption,count(survey_response_id) ACount,option_val  FROM cudos_su_survey_qstn_options  o

    left join cudos_su_survey_questions q on o.survey_question_id=q.survey_question_id

    left join cudos_su_survey_resp_options s on o.survey_qstn_option_id=s.survey_qstn_option_id

    left join cudos_clo on q.co=clo.clo_id

    where q.survey_id=surveyID group by survey_question_id,o.option order by o.survey_qstn_option_id

    ) A group by co,survey_question_id;
END IF;



CREATE TEMPORARY TABLE pAttainment
SELECT co,ROUND(avg(questionAttaintment),2) coAttaintment from qAttainment group by co;


SELECT

  GROUP_CONCAT(DISTINCT

    CONCAT(

      'GROUP_CONCAT((CASE answeroption when ''',

      answeroption,'''',

      ' then concat(ACount,''*'',option_val)  END)) AS ''',

      answeroption,''''

    )

  ) INTO @sql

FROM (select q.survey_question_id,question,o.option answeroption,count(survey_response_id) ACount FROM cudos_su_survey_qstn_options  o

left join cudos_su_survey_questions q on o.survey_question_id=q.survey_question_id

left join cudos_su_survey_resp_options s on o.survey_qstn_option_id=s.survey_qstn_option_id

where q.survey_id=surveyID group by survey_question_id,o.option order by o.survey_qstn_option_id

) A;

IF(@org_type = 'TIER-I')THEN
  SET @level_col ='tier_i_getCrsIndirectAttaintmentLevel(B.crs_id,coAttaintment) attainment_level';
ELSE
  SET @level_col = ' getCrsIndirectAttaintmentLevel(B.crs_id,coAttaintment)  attainment_level';
END IF;

SET @sql = CONCAT('SELECT A.co,A.co_code,A.co_statement,A.survey_question_id,question,max(option_val) maxrating, ', @sql, '

           ,B.questionAttaintment ,C.coAttaintment,',@level_col,'    FROM (select clo_id co,clo.clo_code co_code,clo.clo_statement co_statement,q.survey_question_id,question,o.option answeroption,count(survey_response_id) ACount,option_val  FROM cudos_su_survey_qstn_options  o

left join cudos_su_survey_questions q on o.survey_question_id=q.survey_question_id

left join cudos_su_survey_resp_options s on o.survey_qstn_option_id=s.survey_qstn_option_id

left join cudos_clo on q.co=clo.clo_id

where q.survey_id=', surveyID ,' group by survey_question_id,o.option order by o.survey_qstn_option_id

) A

LEFT JOIN qAttainment B ON A.survey_question_id=B.survey_question_id
LEFT JOIN pAttainment C ON A.co=C.co
group by survey_question_id Order by co,survey_question_id');



  PREPARE stmt FROM @sql;

  EXECUTE stmt;

  DEALLOCATE PREPARE stmt;





   DROP TABLE qAttainment;
   DROP TABLE pAttainment;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getCourseBloomsLevelAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getCourseBloomsLevelAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getCourseBloomsLevelAttainment`(courseID int(11),qpid int(11),studentUSN varchar(50),qpType char(4),sectionId int(11))
BEGIN

DECLARE questionTotalSum int;

SELECT getQPTotalMarks(courseID,qpid,qpType,23) INTO  questionTotalSum;


SELECT level,description,MaxMarks,SecuredMarks,ROUND((SecuredMarks*100)/MaxMarks,2) AS Attainment,questionTotalSum,
ROUND((MaxMarks*100)/ questionTotalSum,2) AS  MaxContribution,
ROUND((SecuredMarks*100)/ questionTotalSum,2) AS  ActualContribution

 FROM
(

SELECT level,description,ROUND(SUM(MaxMarks),2) MaxMarks, ROUND(SUM(SecuredMarks),2) SecuredMarks
FROM (

 SELECT b.level,b.description,sum(q.mapped_marks) MaxMarks, 0 SecuredMarks
 FROM cudos_bloom_level b
 LEFT JOIN cudos_qp_mapping_definition q on b.bloom_id=q.actual_mapped_id
 LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
 LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
 LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
 LEFT JOIN cudos_assessment_occasions as ao  on ao.qpd_id = qd.qpd_id
 WHERE entity_id=23 AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id) and qd.crs_id=COALESCE(courseID,qd.crs_id)
 AND CASE qpType  WHEN 'CIA' THEN  qd.qpd_type=3 AND ao.section_id = sectionId
                  WHEN 'MTE' THEN  qd.qpd_type=3 AND ao.section_id = 0
                  WHEN 'TEE' THEN  qd.qpd_type=5
                  ELSE qd.qpd_type in (5,3)
 END
  AND qp_rollout=2
 GROUP BY b.level

UNION

SELECT level,description,0 MaxMarks, SUM(AvgMarks) SecuredMarks FROM
(
SELECT b.level,b.description,s.qp_mq_id,AVG(secured_marks) * (q.mapped_percentage/100) AS AvgMarks FROM cudos_student_assessment s
LEFT JOIN cudos_qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id
LEFT JOIN cudos_bloom_level b ON b.bloom_id=q.actual_mapped_id
LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
LEFT JOIN cudos_qp_unit_definition qpu  ON qpm.qp_unitd_id=qpu.qpd_unitd_id
LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id=qd.qpd_id
LEFT JOIN cudos_assessment_occasions as ao  on ao.qpd_id = qd.qpd_id
WHERE entity_id=23 AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id) AND qd.crs_id=COALESCE(courseID,qd.crs_id) AND secured_marks IS NOT NULL
AND student_usn=COALESCE(studentUSN,student_usn)
AND CASE qpType  WHEN 'CIA' THEN  qd.qpd_type=3 AND ao.section_id = sectionId
                 WHEN 'MTE' THEN  qd.qpd_type=3 AND ao.section_id = 0
                 WHEN 'TEE' THEN  qd.qpd_type=5
                 ELSE qd.qpd_type in (5,3)
      END
 AND qp_rollout=2
GROUP BY b.level,s.qp_mq_id
) A  Group by level

) B Group by level
) C ;



END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getCourseBLThreshholdAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getCourseBLThreshholdAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getCourseBLThreshholdAttainment`(courseID int(11),qpid int(11),studentUSN varchar(50),qpType char(4),sectionId int(11))
BEGIN




DECLARE grand_Total int;
DECLARE max_Marks int;




SELECT SUM(qpd_gt_marks), SUM(qpd_max_marks)  FROM cudos_qp_definition q
LEFT JOIN iems_assessment_occasions as ao  on ao.qpd_id = q.qpd_id
WHERE q.crs_id=courseID AND   q.qpd_id=COALESCE(qpid,q.qpd_id)
AND CASE qpType   WHEN 'CIA' THEN  q.qpd_type=3 and ao.section_id =sectionId
                  WHEN 'MTE' THEN  q.qpd_type=3 and ao.section_id =0
                  WHEN 'TEE' THEN  q.qpd_type=5
                  ELSE qpd_type in (5,3)
END AND qp_rollout=2  INTO grand_Total,max_Marks;


SELECT  Bloom_id,level,description,cia_bloomlevel_minthreshhold, mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,SUM(blMaxMarks) blMaxMarks,SUM(blSecuredMarks) blSecuredMarks,
SUM(Attainment) Attainment,SUM(StudentAboveThreshhold) PercentStudentAboveThreshhold,grand_Total,max_Marks  FROM
(

SELECT Bloom_id,level,description,cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,blMaxMarks,blSecuredMarks,
ROUND((blSecuredMarks*100)/blMaxMarks,2) AS Attainment,
0 StudentAboveThreshhold
FROM
(

SELECT Bloom_id,level,description,cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,ROUND(SUM(blMaxMarks),2) blMaxMarks, ROUND(SUM(blSecuredMarks),2) blSecuredMarks
FROM (

 SELECT b.Bloom_id,level,description,cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,sum(q.mapped_marks) blMaxMarks, 0 blSecuredMarks
 FROM cudos_bloom_level b
 LEFT JOIN cudos_qp_mapping_definition q on b.Bloom_id=q.actual_mapped_id
 LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
 LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
 LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
 LEFT JOIN cudos_map_course_bloomlevel mbl ON mbl.crs_id=qd.crs_id  and mbl.bloom_id=b.bloom_id
 LEFT JOIN iems_assessment_occasions as ao on ao.qpd_id = qd.qpd_id
 WHERE entity_id=23 AND qd.crs_id=courseID AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id)
 AND CASE qpType  WHEN 'CIA' THEN  qd.qpd_type=3 and ao.section_id = sectionId
                  WHEN 'MTE' THEN  qd.qpd_type=3 and ao.section_id = 0
                  WHEN 'TEE' THEN  qd.qpd_type=5
                  ELSE qd.qpd_type in (5,3)
      END
 AND qpm.qp_mq_id IN (SELECT s.qp_mq_id FROM cudos_student_assessment s WHERE s.qp_mq_id=qpm.qp_mq_id and secured_marks is not null
 and student_usn=COALESCE(studentUSN,s.student_usn) )
 GROUP BY b.Bloom_id

UNION

 SELECT b.Bloom_id,level,description,cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,0  blMaxMarks, 0 blSecuredMarks
 FROM cudos_bloom_level b
 LEFT JOIN cudos_qp_mapping_definition q on b.Bloom_id=q.actual_mapped_id
 LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
 LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
 LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
 LEFT JOIN cudos_map_course_bloomlevel mbl ON mbl.crs_id=qd.crs_id  and mbl.bloom_id=b.bloom_id
 LEFT JOIN iems_assessment_occasions as ao on ao.qpd_id = qd.qpd_id
 WHERE entity_id=23 AND qd.crs_id=courseID AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id)
  AND CASE qpType   WHEN 'CIA' THEN  qd.qpd_type=3 and ao.section_id = sectionId
                    WHEN 'MTE' THEN  qd.qpd_type=3 and ao.section_id = 0
                    WHEN 'TEE' THEN  qd.qpd_type=5
                    ELSE qd.qpd_type in (5,3)
      END
 GROUP BY b.Bloom_id


UNION

SELECT Bloom_id,level,description,cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,0 blMaxMarks, SUM(AvgMarks) blSecuredMarks FROM
(
SELECT b.Bloom_id,level,description,cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,s.qp_mq_id,AVG((secured_marks * q.mapped_percentage)/100) AS AvgMarks FROM cudos_student_assessment s
LEFT JOIN cudos_qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id
LEFT JOIN cudos_bloom_level b ON b.Bloom_id=q.actual_mapped_id
LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
LEFT JOIN cudos_qp_unit_definition qpu  ON qpm.qp_unitd_id=qpu.qpd_unitd_id
LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id=qd.qpd_id
LEFT JOIN cudos_map_course_bloomlevel mbl ON mbl.crs_id=qd.crs_id  and mbl.bloom_id=b.bloom_id
LEFT JOIN iems_assessment_occasions as ao on ao.qpd_id = qd.qpd_id
WHERE entity_id=23 AND qd.crs_id=courseID AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id) AND secured_marks IS NOT NULL
AND student_usn=COALESCE(studentUSN,student_usn)
AND CASE qpType   WHEN 'CIA' THEN  qd.qpd_type=3 and ao.section_id = sectionId
                  WHEN 'MTE' THEN  qd.qpd_type=3 and ao.section_id = 0
                  WHEN 'TEE' THEN  qd.qpd_type=5
                  ELSE qd.qpd_type in (5,3)
      END
GROUP BY b.Bloom_id,s.qp_mq_id
) A  Group by Bloom_id




) B Group by Bloom_id
) C

UNION

SELECT Bloom_id,level,description,cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,0,0,0, avg(StudentAboveThreshhold) from (

SELECT qp_mq_id,Bloom_id,level,description,cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,Round((sum(StudentAboveThreshhold)*100)/sum(totalStudentCount),2) StudentAboveThreshhold,1 Qpno
FROM
(

SELECT student_usn,qp_mq_id,Bloom_id,level,description,cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,MaxMarks,SecuredMarks,
CASE qpType
  WHEN 'CIA'  and  ROUND((SecuredMarks*100)/MaxMarks,2)>=cia_bloomlevel_minthreshhold THEN 1
  WHEN 'TEE'  and  ROUND((SecuredMarks*100)/MaxMarks,2)>=tee_bloomlevel_minthreshhold THEN 1
  WHEN 'BOTH' and  ROUND((SecuredMarks*100)/MaxMarks,2)>= (tee_bloomlevel_minthreshhold + cia_bloomlevel_minthreshhold) / 2 THEN 1
ELSE 0 end StudentAboveThreshhold,
1 as totalStudentCount

FROM
(
SELECT student_usn,q.qp_mq_id,b.Bloom_id,level,description,cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold, bloomlevel_studentthreshhold,
SUM(q.mapped_marks) MaxMarks,
SUM((secured_marks * q.mapped_percentage)/100) AS SecuredMarks
FROM student_assessment s
LEFT JOIN qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id
LEFT JOIN bloom_level b ON b.Bloom_id=q.actual_mapped_id
LEFT JOIN qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
LEFT JOIN qp_unit_definition qpu  ON qpm.qp_unitd_id=qpu.qpd_unitd_id
LEFT JOIN qp_definition qd ON qpu.qpd_id=qd.qpd_id
LEFT JOIN map_course_bloomlevel mbl ON mbl.crs_id=qd.crs_id  and mbl.bloom_id=b.bloom_id
 LEFT JOIN assessment_occasions as ao on ao.qpd_id = qd.qpd_id
WHERE entity_id=23 AND qd.crs_id=courseID AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id)
AND secured_marks IS NOT NULL
AND student_usn=COALESCE(studentUSN,student_usn)
AND CASE qpType   WHEN 'CIA' THEN  qd.qpd_type=3 and ao.section_id = sectionId
                  WHEN 'MTE' THEN  qd.qpd_type=3 and ao.section_id = 0
                  WHEN 'TEE' THEN  qd.qpd_type=5
                  ELSE qd.qpd_type in (5,3)
      END

GROUP BY q.qp_mq_id,b.Bloom_id,student_usn
) A

) B GROUP BY qp_mq_id,Bloom_id

) E GROUP BY Bloom_id

) D GROUP BY Bloom_id;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getCourseCOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getCourseCOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getCourseCOAttainment`(courseID int(11),qpid int(11),studentUSN varchar(50),qpType char(4))
BEGIN


DECLARE coAttaintment_query VARCHAR(60000);

Select buildCourseCOAttainmentQuery(courseID,qpid,studentUSN,qpType)  INTO coAttaintment_query;

SET @s = CONCAT( coAttaintment_query,' ');


 PREPARE stmt1 FROM @s;
 EXECUTE stmt1;
 DEALLOCATE PREPARE stmt1;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getCourseCOThreshholdAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getCourseCOThreshholdAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getCourseCOThreshholdAttainment`(courseID int(11),qpid int(11),studentUSN varchar(50),qpType char(4),sectionId int(11))
BEGIN

DECLARE coAttaintment_query VARCHAR(60000);
DECLARE coTargetAttaintment_query VARCHAR(60000);
DECLARE finalQuery VARCHAR(60000);

SELECT  buildCourseCOAttainmentQuery(courseID,qpid,studentUSN,qpType,sectionId) INTO coAttaintment_query;
SELECT  buildCOTargetAttainmentQuery(courseID,qpid,studentUSN,qpType,sectionId) INTO coTargetAttaintment_query;

Set @s = Concat('
SELECT clo_code,clo_statement,cia_clo_minthreshhold, mte_clo_minthreshhold ,clo_studentthreshhold,tee_clo_minthreshhold ,SUM(cloMaxMarks) cloMaxMarks,SUM(cloActualSecuredMarks) cloSecuredMarks,
SUM(Attainment) Attainment,SUM(PercentStudentAboveThreshhold) PercentStudentAboveThreshhold  FROM
(
', coAttaintment_query , ' UNION ' , coTargetAttaintment_query , '
) E GROUP BY clo_code; ', '' );


   PREPARE stmt1 FROM @s;
   EXECUTE stmt1;
   DEALLOCATE PREPARE stmt1;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getCoursePOCOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getCoursePOCOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getCoursePOCOAttainment`(poID int(11),courseID int(11),qpID int(11),studentUSN varchar(50),qpType char(4))
BEGIN



DECLARE questionTotalSum int;

SELECT getQPTotalMarks(courseID,qpid,qpType,6) INTO  questionTotalSum;


SELECT questionTotalSum,clo_code,cloMaxMarks,cloSecuredMarks,IFNULL(ROUND((cloSecuredMarks*100)/cloMaxMarks,0),2) AS Attainment,
ROUND((cloMaxMarks*100)/ questionTotalSum,2) AS  MaxContribution,
ROUND((cloSecuredMarks*100)/ questionTotalSum,2) AS  ActualContribution

 FROM
(

SELECT crs_id,clo_code,clo_statement,qpd_id,ROUND(SUM(cloMaxMarks),2) cloMaxMarks, ROUND(SUM(cloSecuredMarks),2) cloSecuredMarks
FROM (

 SELECT distinct qpm.qp_mq_id , qd.crs_id,c.clo_id,c.clo_code,clo_statement,qd.qpd_id,
 case when cp.actual_mapped_id is null then 0
 else (q.mapped_marks) end as cloMaxMarks,
 0 cloSecuredMarks
 FROM cudos_clo c
 LEFT JOIN cudos_qp_mapping_definition q on c.clo_id=q.actual_mapped_id and entity_id=11
 LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
 LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
 LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
 LEFT JOIN cudos_qp_mapping_definition cp on cp.qp_mq_id=qpm.qp_mq_id and cp.actual_mapped_id=poID
 WHERE  qd.crs_id=COALESCE(courseID,qd.crs_id)
 and qd.qpd_id=COALESCE(qpID,qd.qpd_id)
AND CASE qpType  WHEN 'TEE' THEN  qd.qpd_type=5
                  WHEN 'CIA' THEN  qd.qpd_type=3
                  ELSE qd.qpd_type in (5,3)
      END
 and qp_rollout>=1


UNION

SELECT qp_mq_id,crs_id,clo_id,clo_code,clo_statement,qpd_id,0 cloMaxMarks, SUM(AvgMarks) cloSecuredMarks FROM
(
SELECT  qd.crs_id,c.clo_id,c.clo_code,clo_statement,qd.qpd_id,s.qp_mq_id,
AVG(case when cp.actual_mapped_id is null then 0
 else (((secured_marks) * q.mapped_percentage)/100) end) AS AvgMarks FROM cudos_student_assessment s
LEFT JOIN cudos_qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id AND entity_id=11
LEFT JOIN cudos_clo c ON c.clo_id=q.actual_mapped_id
LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
LEFT JOIN cudos_qp_unit_definition qpu  ON qpm.qp_unitd_id=qpu.qpd_unitd_id
LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id=qd.qpd_id
LEFT JOIN cudos_qp_mapping_definition cp on cp.qp_mq_id=qpm.qp_mq_id and cp.actual_mapped_id=poID
WHERE qd.crs_id=COALESCE(courseID,qd.crs_id)
 AND   secured_marks IS NOT NULL and qp_rollout>=1
 AND qd.qpd_id=COALESCE(qpID,qd.qpd_id)
AND CASE qpType  WHEN 'TEE' THEN  qd.qpd_type=5
                  WHEN 'CIA' THEN  qd.qpd_type=3
                  ELSE qd.qpd_type in (5,3)
END
AND student_usn=COALESCE(studentUSN,student_usn)
GROUP BY qd.crs_id,c.clo_id,s.qp_mq_id
) A  Group by clo_id

) B Group by clo_code
) C ;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getDirectIndirectCOAttaintmentData`
--

DROP PROCEDURE IF EXISTS `cudos_getDirectIndirectCOAttaintmentData`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getDirectIndirectCOAttaintmentData`(courseID int(11),qpid int(11),studentUSN varchar(50),qpType char(4),directPercentage int(11),indirectPercentage int(11),surveyID int(11),finalizeCO boolean)
BEGIN


DECLARE coAttaintmentType VARCHAR(10);
DECLARE coTaregetQuery VARCHAR(60000);
DECLARE crclmid INT;
DECLARE crclm_termid INT;


SELECT value FROM cudos_org_config o where config='CLO_ATTAINMENT_TYPE' INTO coAttaintmentType ;

SELECT academic_batch_id,semester_id FROM cudos_course WHERE crs_id=courseID INTO crclmid,crclm_termid;

IF coAttaintmentType='TARGET' THEN
BEGIN

    SELECT buildCOTargetAttainmentQuery(courseID,qpid,studentUSN,qpType) INTO coTaregetQuery;
    SET @s=Concat('	CREATE TEMPORARY TABLE cudos_codirectattainment  ' , coTaregetQuery , ' ;');

    PREPARE stmt1 FROM @s;

    EXECUTE stmt1;
    DEALLOCATE PREPARE stmt1;

END;
ELSE

 	 SELECT buildCourseCOAttainmentQuery(courseID,qpid,studentUSN,qpType) INTO coTaregetQuery;
    SET @s=Concat('	CREATE TEMPORARY TABLE cudos_codirectattainment  ' , coTaregetQuery , ' ;');

    PREPARE stmt1 FROM @s;

    EXECUTE stmt1;
    DEALLOCATE PREPARE stmt1;


END IF;



IF finalizeCO=0 THEN

BEGIN

  
  IF coAttaintmentType='TARGET' THEN
		Select cd.clo_id,cd.clo_code,cd.PercentStudentAboveThreshhold totalDirectAttaintment,directPercentage,
		Round((cd.PercentStudentAboveThreshhold*directPercentage)/100,2)  directAttaintment,COALESCE(i.ia_percentage,0) AttaintmentPercentage,indirectPercentage,
		Round((COALESCE(i.ia_percentage,0)*indirectPercentage)/100,2)  indirectAttaintment,
		Sum(Round((cd.PercentStudentAboveThreshhold*directPercentage)/100,2) + Round((COALESCE(i.ia_percentage,0)*indirectPercentage)/100,2)) Attaintment

		From cudos_codirectattainment cd
		Left Join cudos_indirect_attainment i on cd.clo_id=i.actual_id and survey_id=surveyID
		Left Join cudos_clo on i.actual_id=clo.clo_id
		Group by cd.clo_id;

  ELSE

    Select cd.clo_id,cd.clo_code,cd.Attainment totalDirectAttaintment,directPercentage,
		Round((cd.Attainment*directPercentage)/100,2)  directAttaintment,COALESCE(i.ia_percentage,0) AttaintmentPercentage,indirectPercentage,
		Round((COALESCE(i.ia_percentage,0)*indirectPercentage)/100,2)  indirectAttaintment,
		Sum(Round((cd.Attainment*directPercentage)/100,2) + Round((COALESCE(i.ia_percentage,0)*indirectPercentage)/100,2)) Attaintment

		From cudos_codirectattainment cd
		Left Join cudos_indirect_attainment i on cd.clo_id=i.actual_id and survey_id=surveyID
		Left Join cudos_clo on i.actual_id=clo.clo_id
		Group by cd.clo_id;
  END IF;
END;

ELSE
BEGIN

    DELETE FROM cudos_direct_attainment_clo Where crs_id=courseID;
  IF coAttaintmentType='TARGET' THEN
    INSERT INTO cudos_direct_attainment_clo ( academic_batch_id, semester_id, crs_id, clo_id, da_weightage, ia_weightage, da_percentage,
    ia_percentage, overall_attainment)
		Select crclmid,crclm_termid,courseID,cd.clo_id,directPercentage,indirectPercentage,
  	Round((cd.PercentStudentAboveThreshhold*directPercentage)/100,2)  ,
		Round((COALESCE(i.ia_percentage,0)*indirectPercentage)/100,2)  ,
		Sum(Round((cd.PercentStudentAboveThreshhold*directPercentage)/100,2) + Round((COALESCE(i.ia_percentage,0)*indirectPercentage)/100,2)) Attaintment

		From cudos_codirectattainment cd
		Left Join cudos_indirect_attainment i on cd.clo_id=i.actual_id and survey_id=surveyID
		Left Join cudos_clo on i.actual_id=clo.clo_id
		Group by cd.clo_id;

  ELSE

      INSERT INTO cudos_direct_attainment_clo ( academic_batch_id, semester_id, crs_id, clo_id, da_weightage, ia_weightage, da_percentage,
    ia_percentage, overall_attainment)
		Select crclmid,crclm_termid,courseID,cd.clo_id,directPercentage,indirectPercentage,
  	Round((cd.Attainment*directPercentage)/100,2)  ,
		Round((COALESCE(i.ia_percentage,0)*indirectPercentage)/100,2)  ,
		Sum(Round((cd.Attainment*directPercentage)/100,2) + Round((COALESCE(i.ia_percentage,0)*indirectPercentage)/100,2)) Attaintment

		From cudos_codirectattainment cd
		Left Join cudos_indirect_attainment i on cd.clo_id=i.actual_id and survey_id=surveyID
		Left Join cudos_clo on i.actual_id=clo.clo_id
		Group by cd.clo_id;



  END IF;
 END ;
 END IF;


 DROP TABLE cudos_codirectattainment;


END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getDirectIndirectPOAttaintmentTableData`
--

DROP PROCEDURE IF EXISTS `cudos_getDirectIndirectPOAttaintmentTableData`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getDirectIndirectPOAttaintmentTableData`(crclmID int(11),termID varchar(100),onlyCoreCourses boolean, courseID int(11),qpid int(11),studentUSN varchar(50),qpType char(4),directPercentage int(11),indirectPercentage int(11), activityPercentage int(11), surveyList varchar(100),surveyPercentage varchar(100), actList varchar(100),actPercentage varchar(100), suType varchar(100), activityType varchar(100), avgPoAttntFlag int(1))
BEGIN

DECLARE survey_ID int;
DECLARE survey_percent int;
DECLARE su_act_type int;

DECLARE act_ID int;
DECLARE act_percent int;
DECLARE act_type int;

DECLARE po_attainment_type_value VARCHAR(5);

DROP TABLE IF EXISTS poDirectAttainment;
DROP TABLE IF EXISTS poInDirectSurveyAvg;
DROP TABLE IF EXISTS poActivityAvg;

SELECT oc.value INTO po_attainment_type_value
FROM org_config oc
WHERE oc.config = 'PO_ATTAINMENT_TYPE';

CREATE TEMPORARY TABLE poDirectAttainment

SELECT po_id,po_reference,po_statement, COALESCE(poMaxMarks,0) Attainment,COALESCE(poLevel,0) AttainmentLevel
FROM (
      SELECT po_id,po_reference,po_statement,po_minthreshhold,po_studentthreshhold,poMaxMarks,poLevel,poSecuredMarks,
      ROUND((poSecuredMarks*100)/poMaxMarks,2) AS Attainment, 0 StudentAboveThreshhold
      FROM (
            SELECT po_id,po_reference,po_statement,po_minthreshhold,po_studentthreshhold,ROUND(SUM(poMaxMarks),2) poMaxMarks,ROUND(SUM(poLevel),2) poLevel, ROUND(SUM(poSecuredMarks),2) poSecuredMarks
            FROM (
                  SELECT p.po_id,po_reference,po_statement,po_minthreshhold,po_studentthreshhold,
                  IF( po_attainment_type_value = 1, AVG(average_po_direct_attainment),
                      IF( po_attainment_type_value = 2, AVG(threshold_po_direct_attainment),
                          IF( po_attainment_type_value = 3, AVG(hml_weighted_average_da),
                             IF( po_attainment_type_value = 4, AVG(hml_weighted_multiply_maplevel_da),
                               IF( po_attainment_type_value = 5, AVG(average_da),
                                 AVG(threshold_po_direct_attainment)
                                )
                              )
                          )
                       )
                   )poMaxMarks,
                  IF( po_attainment_type_value = 1, AVG(average_po_direct_attainment_level),
                      IF( po_attainment_type_value = 2, AVG(threshold_po_direct_attainment_level),
                          IF( po_attainment_type_value = 3, AVG(hml_weighted_average_da_level),
                             IF( po_attainment_type_value = 4, AVG(hml_weighted_multiply_maplevel_da_level),
                               IF( po_attainment_type_value = 5, AVG(average_da_level),
                                 AVG(threshold_po_direct_attainment_level)
                                )
                              )
                          )
                       )
                   )poLevel,0 poSecuredMarks
                  FROM cudos_tier1_po_direct_attainment pda
                  LEFT JOIN cudos_po p ON pda.po_id = p.po_id
                  WHERE pda.academic_batch_id = crclmID
                  AND FIND_IN_SET(pda.semester_id,termID)
                  GROUP BY pda.po_id
          ) B Group by po_reference
    ) C

    UNION

    SELECT po_id,po_reference,po_statement,po_minthreshhold,po_studentthreshhold,0,0,0,0,
    Round((sum(StudentAboveThreshhold)*100)/sum(totalStudentCount),2)
    FROM (
            SELECT student_usn,po_id,po_reference,po_statement,po_minthreshhold,po_studentthreshhold,MaxMarks,SecuredMarks,
            CASE WHEN ROUND((SecuredMarks*100)/MaxMarks,2)>=po_minthreshhold THEN 1 ELSE 0 end StudentAboveThreshhold, 1 as totalStudentCount
            FROM (
                  SELECT student_usn,p.po_id,po_reference,po_statement,po_minthreshhold,po_studentthreshhold,
                  SUM(q.mapped_marks) MaxMarks,
                  SUM((secured_marks * q.mapped_percentage)/100) AS SecuredMarks
                  FROM student_assessment s
                  LEFT JOIN cudos_qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id
                  LEFT JOIN cudos_tier1_po_direct_attainment pda ON q.actual_mapped_id = pda.po_id
                  LEFT JOIN cudos_po p ON pda.po_id = p.po_id
                  LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
                  LEFT JOIN cudos_qp_unit_definition qpu  ON qpm.qp_unitd_id=qpu.qpd_unitd_id
                  LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id=qd.qpd_id
                  LEFT JOIN iems_courses on course.crs_id=qd.crs_id
                  WHERE entity_id=6 AND qd.academic_batch_id = crclmID
                  AND FIND_IN_SET(qd.semester_id,COALESCE(termID,qd.semester_id))
                  AND qd.crs_id=COALESCE(courseID,qd.crs_id) AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id)
                  AND secured_marks IS NOT NULL
                  AND student_usn=COALESCE(studentUSN,student_usn)
                  AND CASE qpType  WHEN 'TEE'  THEN  qd.qpd_type=5 and qp_rollout>=1
                                   WHEN 'CIA' THEN  qd.qpd_type=3
                                   ELSE qd.qpd_type in (5,3)
                      END

                  AND CASE WHEN onlyCoreCourses=1 THEN course.crs_type_id=5 ELSE 1=1 END
                  GROUP BY p.po_id,student_usn
                ) A
         ) B GROUP BY po_id

) D
WHERE D.po_id IS NOT NULL
GROUP BY po_reference;

CREATE TABLE poInDirectSurveyAvg (surveyID int,surveyPercentageTbl int, suType int);

        SET @Occurrences = LENGTH(surveyList) - LENGTH(REPLACE(surveyList, ',', ''));

        myloop: WHILE (@Occurrences > 0)
        DO
            SET survey_ID = CAST(SUBSTRING_INDEX(surveyList, ',', 1) AS UNSIGNED);
            SET su_act_type = CAST(SUBSTRING_INDEX(suType, ',', 1) AS UNSIGNED);

            SET survey_percent = CAST(SUBSTRING_INDEX(surveyPercentage, ',', 1) AS UNSIGNED);
            IF (survey_ID != '') THEN

                INSERT INTO poInDirectSurveyAvg
                SELECT survey_ID, survey_percent, su_act_type;
            ELSE
                LEAVE myloop;
            END IF;
            SET @Occurrences = LENGTH(surveyList) - LENGTH(REPLACE(surveyList, ',', ''));
            IF (@occurrences = 0) THEN
                LEAVE myloop;
            END IF;
            SET surveyList = SUBSTRING(surveyList,LENGTH(SUBSTRING_INDEX(surveyList, ',', 1))+2);
            SET surveyPercentage = SUBSTRING(surveyPercentage,LENGTH(SUBSTRING_INDEX(surveyPercentage, ',', 1))+2);
            SET activityType = SUBSTRING(suType,LENGTH(SUBSTRING_INDEX(suType, ',', 1))+2);

        END WHILE;

CREATE TABLE poActivityAvg (actID int,actPercentageTbl int, activityType int);

        SET @Occurrences = LENGTH(actList) - LENGTH(REPLACE(actList, ',', ''));

        myloop: WHILE (@Occurrences > 0)
        DO
            SET act_ID = CAST(SUBSTRING_INDEX(actList, ',', 1) AS UNSIGNED);
            SET act_type = CAST(SUBSTRING_INDEX(activityType, ',', 1) AS UNSIGNED);

            SET act_percent = CAST(SUBSTRING_INDEX(actPercentage, ',', 1) AS UNSIGNED);
            IF (act_ID != '') THEN

                INSERT INTO poActivityAvg
                SELECT act_ID, act_percent, act_type;
            ELSE
                LEAVE myloop;
            END IF;
            SET @Occurrences = LENGTH(actList) - LENGTH(REPLACE(actList, ',', ''));
            IF (@occurrences = 0) THEN
                LEAVE myloop;
            END IF;
            SET actList = SUBSTRING(actList,LENGTH(SUBSTRING_INDEX(actList, ',', 1))+2);
            SET actPercentage = SUBSTRING(actPercentage,LENGTH(SUBSTRING_INDEX(actPercentage, ',', 1))+2);
            

        END WHILE;

    IF (avgPoAttntFlag = 1) THEN
        SELECT p.po_id,p.po_reference,p.po_statement,
            ROUND(poDirect,2) totalDirectAttaintment,
            ROUND(poDirectLevel,2) totalDirectAttaintmentLevel,
            p.direct_attainment ,
            COALESCE(Round((poDirect*p.direct_attainment)/100,2),0)  directAttaintment,
            COALESCE(Round((poDirectLevel*p.direct_attainment)/100,2),0)  directAttaintmentLevel,
            COALESCE(ROUND(R.indirectPoOut,2),0) totalIndirectAttaintment,
            COALESCE(ROUND(R.indirectPoOutLevel,2),0) totalIndirectAttaintmentLevel,
            p.indirect_attainment,
            COALESCE(Round((indirectPoOut*p.indirect_attainment)/100,2),0)  indirectAttaintment,
            COALESCE(Round((indirectPoOutLevel*p.indirect_attainment)/100,2),0)  indirectAttaintmentLevel,
            COALESCE(ROUND(R.actPoOut,2),0) totalActivityAttaintment,
            COALESCE(ROUND(R.actPoOutLevel,2),0) totalActivityAttaintmentLevel,
            p.extra_curricular,
            COALESCE(Round((actPoOut*p.extra_curricular)/100,2),0)  activityAttainment,
            COALESCE(ROUND((actPoOutLevel*p.extra_curricular)/100,2),0) activityAttainmentLevel,

            FORMAT(Sum(COALESCE(Round((poDirect*p.direct_attainment)/100,2),0) + Round((COALESCE(indirectPoOut,0)*COALESCE(p.indirect_attainment,0))/100,2) + Round((COALESCE(actPoOut,0)*COALESCE(p.extra_curricular,0))/100,2)), 2) Attaintment,
            Sum(COALESCE(Round((poDirectLevel*p.direct_attainment)/100,2),0) + Round((COALESCE(indirectPoOutLevel,0)*COALESCE(p.indirect_attainment,0))/100,2) + Round((COALESCE(actPoOutLevel,0)*COALESCE(p.extra_curricular,0))/100,2)) AttaintmentLevel

            FROM (
            SELECT po_id,SUM(poDirect) poDirect,SUM(poDirectLevel) poDirectLevel,SUM(A.indirectPo) indirectPoOut,
            SUM(A.indirectPoLevel) indirectPoOutLevel, SUM(A.actPo) actPoOut, SUM(A.actPoLevel) actPoOutLevel ,direct_attainment,indirect_attainment,extra_curricular FROM
            (
                SELECT po_id,0 poDirect,0 poDirectLevel, 0 indirectPo, 0 indirectPoLevel, 0 actPo, 0 actPoLevel,direct_attainment,indirect_attainment,extra_curricular FROM cudos_po WHERE academic_batch_id=crclmID

                UNION ALL

                SELECT actual_id,0 poDirect,0 poDirectLevel,
                AVG(ia_percentage) indirectPo,
                AVG(attainment_level) indirectPoLevel,
                0 actPo, 0 actPoLevel,0 as direct_attainment,0 as indirect_attainment, 0 as extra_curricular
                from indirect_attainment id
                JOIN poInDirectSurveyAvg pid ON id.survey_id=pid.surveyID
                LEFT JOIN iems_courses on course.crs_id=id.crs_id
                WHERE id.academic_batch_id=crclmID
                AND CASE WHEN onlyCoreCourses=1 THEN course.crs_type_id=5 ELSE 1=1 END
                group by actual_id

                UNION ALL

                SELECT po_id, 0 poDirect,0 poDirectLevel,
                0 indirectPo, 0 indirectPoLevel,
                AVG(po_rubrics_attainment) actPo,
                AVG(attainment_level) actPoLevel,0 as direct_attainment,0 as indirect_attainment,0 as extra_curricular
                FROM
                (SELECT po_id, pid.actPercentageTbl,
                AVG(po_rubrics_attainment) po_rubrics_attainment,
                AVG(attainment_level) attainment_level
                from cudos_po_rubrics_direct_attainment id
                JOIN poActivityAvg pid ON id.po_extca_id=pid.actID
                WHERE id.academic_batch_id=crclmID
                AND FIND_IN_SET(id.semester_id,COALESCE(termID,id.semester_id))
                group by po_id) AS A GROUP BY po_id

                UNION ALL

                SELECT po_id,(Attainment) poDirect,(AttainmentLevel) poDirectLevel,0 indirectPo,0 indirectPoLevel, 0 actPo, 0 actPoLevel,0 as direct_attainment,0 as indirect_attainment,0 as extra_curricular FROM poDirectAttainment d

                ) A GROUP BY po_id
            ) R JOIN cudos_po p on R.po_id=p.po_id
            Group by R.po_id ;

    ELSE

        SELECT p.po_id,p.po_reference,p.po_statement,
            ROUND(poDirect,2) totalDirectAttaintment,
            ROUND(poDirectLevel,2) totalDirectAttaintmentLevel,
            p.direct_attainment ,
            COALESCE(Round((poDirect*p.direct_attainment)/100,2),0)  directAttaintment,
            COALESCE(Round((poDirectLevel*p.direct_attainment)/100,2),0)  directAttaintmentLevel,
            COALESCE(ROUND(R.indirectPoOut,2),0) totalIndirectAttaintment,
            COALESCE(ROUND(R.indirectPoOutLevel,2),0) totalIndirectAttaintmentLevel,
            p.indirect_attainment,
            COALESCE(Round((indirectPoOut*p.indirect_attainment)/100,2),0)  indirectAttaintment,
            COALESCE(Round((indirectPoOutLevel*p.indirect_attainment)/100,2),0)  indirectAttaintmentLevel,
            COALESCE(ROUND(R.actPoOut,2),0) totalActivityAttaintment,
            COALESCE(ROUND(R.actPoOutLevel,2),0) totalActivityAttaintmentLevel,
           p.extra_curricular,
COALESCE(Round((actPoOut*p.extra_curricular)/100,2),0)  activityAttainment,
COALESCE(ROUND((actPoOutLevel*p.extra_curricular)/100,2),0) activityAttainmentLevel,

FORMAT(Sum(COALESCE(Round((poDirect*p.direct_attainment)/100,2),0) + Round((COALESCE(indirectPoOut,0)*COALESCE(p.indirect_attainment,0))/100,2) + Round((COALESCE(actPoOut,0)*COALESCE(p.extra_curricular,0))/100,2)), 2) Attaintment,
Sum(COALESCE(Round((poDirectLevel*p.direct_attainment)/100,2),0) + Round((COALESCE(indirectPoOutLevel,0)*COALESCE(p.indirect_attainment,0))/100,2) + Round((COALESCE(actPoOutLevel,0)*COALESCE(p.extra_curricular,0))/100,2)) AttaintmentLevel

FROM (
  SELECT po_id,SUM(poDirect) poDirect,SUM(poDirectLevel) poDirectLevel,SUM(A.indirectPo) indirectPoOut,
  SUM(A.indirectPoLevel) indirectPoOutLevel, SUM(A.actPo) actPoOut, SUM(A.actPoLevel) actPoOutLevel ,direct_attainment,indirect_attainment,extra_curricular FROM
  (
    SELECT po_id,0 poDirect,0 poDirectLevel, 0 indirectPo, 0 indirectPoLevel, 0 actPo, 0 actPoLevel,direct_attainment,indirect_attainment,extra_curricular FROM cudos_po WHERE academic_batch_id=crclmID

    UNION ALL

    SELECT actual_id,0 poDirect,0 poDirectLevel,
    SUM((ia_percentage*pid.surveyPercentageTbl)/100) indirectPo,
    SUM((attainment_level*pid.surveyPercentageTbl)/100) indirectPoLevel,
    0 actPo, 0 actPoLevel,0 as direct_attainment,0 as indirect_attainment, 0 as extra_curricular
    from indirect_attainment id
    JOIN poInDirectSurveyAvg pid ON id.survey_id=pid.surveyID
    LEFT JOIN course on course.crs_id=id.crs_id
    WHERE id.academic_batch_id=crclmID
    AND CASE WHEN onlyCoreCourses=1 THEN course.crs_type_id=5 ELSE 1=1 END
    group by actual_id

    UNION ALL

    SELECT po_id, 0 poDirect,0 poDirectLevel,
    0 indirectPo, 0 indirectPoLevel,
    SUM((po_rubrics_attainment*actPercentageTbl)/100) actPo,
    SUM((attainment_level*actPercentageTbl)/100) actPoLevel,0 as direct_attainment,0 as indirect_attainment,0 as extra_curricular
    FROM
    (SELECT po_id, pid.actPercentageTbl,
    AVG(po_rubrics_attainment) po_rubrics_attainment,
    AVG(attainment_level) attainment_level
    from po_rubrics_direct_attainment id
    JOIN poActivityAvg pid ON id.po_extca_id=pid.actID
    WHERE id.academic_batch_id=crclmID
    AND FIND_IN_SET(id.semester_id,COALESCE(termID,id.semester_id))
    group by po_id) AS A GROUP BY po_id

    UNION ALL

    SELECT po_id,(Attainment) poDirect,(AttainmentLevel) poDirectLevel,0 indirectPo,0 indirectPoLevel, 0 actPo, 0 actPoLevel,0 as direct_attainment,0 as indirect_attainment,0 as extra_curricular FROM poDirectAttainment d

                ) A GROUP BY po_id
            ) R JOIN cudos_po p on R.po_id=p.po_id
            Group by R.po_id ;

    END IF;


END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getPOAttainment`(termid int(11) ,poID int(11))
BEGIN




SELECT po_id,po_reference,po_statement,po_minthreshhold,po_studentthreshhold,SecuredMarks,MaxMarks,
ROUND((SecuredMarks*100)/MaxMarks,2) AS Attainment,
ROUND((MaxMarks*100)/ cudos_getQPTotalMarksForTerm(termid),2) AS MaxContribution,
ROUND((SecuredMarks*100)/ cudos_getQPTotalMarksForTerm(termid),2) AS ActualContribution

 FROM
(

SELECT crs_id,po_id,po_reference,po_statement,po_minthreshhold,po_studentthreshhold,qpd_id,ROUND(SUM(MaxMarks),2) MaxMarks, ROUND(SUM(SecuredMarks),2) SecuredMarks
FROM (

 SELECT qd.crs_id,p.po_id,p.po_reference,p.po_statement,p.po_minthreshhold,p.po_studentthreshhold,qd.qpd_id,sum(qp_subq_marks) MaxMarks, 0 SecuredMarks
 FROM cudos_po p
 LEFT JOIN cudos_qp_mapping_definition q on p.po_id=q.actual_mapped_id
 LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
 LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
 LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
 WHERE entity_id=6 AND qd.semester_id=COALESCE(termid,qd.semester_id)
AND p.po_id=COALESCE(poID,p.po_id)  and qp_rollout>=1 and qpd_type = 5
 GROUP BY qd.crs_id,p.po_id

UNION

SELECT crs_id,po_id,po_reference,po_statement,po_minthreshhold,po_studentthreshhold,qpd_id,0 MaxMarks, SUM(AvgMarks) SecuredMarks FROM
(
SELECT qd.crs_id,p.po_id,p.po_reference,p.po_statement,p.po_minthreshhold,p.po_studentthreshhold,qd.qpd_id,s.qp_mq_id,AVG(secured_marks) AS AvgMarks FROM cudos_student_assessment s
LEFT JOIN cudos_qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id
LEFT JOIN cudos_po p ON p.po_id=q.actual_mapped_id
LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
LEFT JOIN cudos_qp_unit_definition qpu  ON qpm.qp_unitd_id=qpu.qpd_unitd_id
LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id=qd.qpd_id

WHERE entity_id=6 AND qd.semester_id=COALESCE(termid,qd.semester_id)
AND p.po_id=COALESCE(poID,p.po_id) AND   secured_marks IS NOT NULL and qp_rollout>=1 and qpd_type = 5
GROUP BY qd.crs_id,p.po_id,s.qp_mq_id
) A  Group by po_id

) B Group by po_id
) C ;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getStudentAttainmentAnalysis`
--

DROP PROCEDURE IF EXISTS `cudos_getStudentAttainmentAnalysis`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER' */ $$
CREATE  PROCEDURE `cudos_getStudentAttainmentAnalysis`(qpID int(11),studentUSN varchar(50))
BEGIN

  DECLARE str VARCHAR(8000);
  DECLARE questionCode VARCHAR(50);
  DECLARE done BOOLEAN DEFAULT 0;
  DECLARE QuestionQuery VARCHAR(8000);
  DECLARE qpmq_id INT;
  DECLARE v_finished INTEGER DEFAULT 0;

  DECLARE AnalysisQueryMarks VARCHAR(8000);
  DECLARE AnalysisQueryCO VARCHAR(8000);
  DECLARE AnalysisQueryPO VARCHAR(8000);
  DECLARE AnalysisQueryBL VARCHAR(8000);
  DECLARE studentSecuredMarks VARCHAR(8000);

  DECLARE cur CURSOR FOR
  SELECT qp_mq_id,replace(qp_subq_code,'Q_No_','')  FROM cudos_qp_mainquestion_definition q
    LEFT JOIN cudos_qp_unit_definition qu ON qu.qpd_unitd_id=q.qp_unitd_id
    WHERE qu.qpd_id=qpID ORDER BY qp_subq_code;

  DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_finished = 1;

   Set str=' Select ''Question''  ';

   
   OPEN cur;

   get_Question: LOOP

   

      
    FETCH cur INTO qpmq_id,questionCode;

    IF v_finished = 1 THEN
        LEAVE get_Question;
    END IF;

    IF(qpmq_id IS NOT NULL) THEN

        SET QuestionQuery =concat(' , ''',questionCode ,'''');

        SELECT CONCAT(str , QuestionQuery) INTO str;

    END IF;

   END LOOP get_Question;

   
   CLOSE cur;

    
    
    
    Select getAttainmentAnalysisData(qpID,'CO') INTO AnalysisQueryCO;
    
    Select getAttainmentAnalysisData(qpID,'BLOOM_LEVEL') INTO AnalysisQueryBL;
    
    
    
    Select getAttainmentAnalysisData(qpID,'MARKS') INTO AnalysisQueryMarks;
    
    
    
    SET @s=concat(str,' Union All ' , AnalysisQueryCO ,' Union All ', AnalysisQueryBL, ' Union All ' , AnalysisQueryMarks);

   PREPARE stmt1 FROM @s;

   EXECUTE stmt1;
   DEALLOCATE PREPARE stmt1;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getTier1POAttainmentLevelConsolidated`
--

DROP PROCEDURE IF EXISTS `cudos_getTier1POAttainmentLevelConsolidated`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getTier1POAttainmentLevelConsolidated`(crclmID int(11),termID varchar(50), onlyCoreCourses boolean, fyCrclmId INT(11))
BEGIN

  IF(fyCrclmId = 0) THEN

    SELECT t.po_id,p.po_reference,p.po_statement,
    ROUND(AVG(t.average_po_direct_attainment),2) as average_po_direct_attainment,
    ROUND(AVG(t.average_po_direct_attainment_level),2) as average_po_attainment_level,
    ROUND(AVG(t.threshold_po_direct_attainment),2) as threshold_po_direct_attainment,
    ROUND(AVG(t.threshold_po_direct_attainment_level),2) as threshold_po_attainment_level,
    ROUND(AVG(t.hml_weighted_average_da),2) as hml_weighted_average_da,
    ROUND(AVG(t.hml_weighted_average_da_level),2) as hml_wtd_avg_attainment_level,
    ROUND(AVG(t.hml_weighted_multiply_maplevel_da),2) as hml_weighted_multiply_maplevel_da,
    ROUND(AVG(t.hml_weighted_multiply_maplevel_da_level),2) as hml_wtd_avg_mul_attainment_level,
    p.po_minthreshhold
    FROM cudos_tier1_po_direct_attainment t,cudos_po p,iems_courses c
    WHERE t.academic_batch_id=crclmID AND FIND_IN_SET(t.semester_id,COALESCE(termID,t.semester_id))
    AND t.po_id=p.po_id AND t.crs_id=c.crs_id
    AND CASE WHEN onlyCoreCourses=1 THEN c.crs_type_id=5 ELSE 1=1 END
    GROUP BY t.po_id;

  ELSE

    SELECT A.po_id,A.po_reference,A.po_statement,
      ROUND(AVG(A.average_po_direct_attainment),2) as average_po_direct_attainment,
      ROUND(AVG(A.average_po_attainment_level),2) as average_po_attainment_level,
      ROUND(AVG(A.threshold_po_direct_attainment),2) as threshold_po_direct_attainment,
      ROUND(AVG(A.threshold_po_attainment_level),2) as threshold_po_attainment_level,
      ROUND(AVG(A.hml_weighted_average_da),2) as hml_weighted_average_da,
      ROUND(AVG(A.hml_wtd_avg_attainment_level),2) as hml_wtd_avg_attainment_level,
      ROUND(AVG(A.hml_weighted_multiply_maplevel_da),2) as hml_weighted_multiply_maplevel_da,
      ROUND(AVG(A.hml_wtd_avg_mul_attainment_level),2) as hml_wtd_avg_mul_attainment_level,
      A.po_minthreshhold
    FROM (
        SELECT t.po_id,p.po_reference,p.po_statement,
        ROUND(AVG(t.average_po_direct_attainment),2) as average_po_direct_attainment,
        ROUND(AVG(t.average_po_direct_attainment_level),2) as average_po_attainment_level,
        ROUND(AVG(t.threshold_po_direct_attainment),2) as threshold_po_direct_attainment,
        ROUND(AVG(t.threshold_po_direct_attainment_level),2) as threshold_po_attainment_level,
        ROUND(AVG(t.hml_weighted_average_da),2) as hml_weighted_average_da,
        ROUND(AVG(t.hml_weighted_average_da_level),2) as hml_wtd_avg_attainment_level,
        ROUND(AVG(t.hml_weighted_multiply_maplevel_da),2) as hml_weighted_multiply_maplevel_da,
        ROUND(AVG(t.hml_weighted_multiply_maplevel_da_level),2) as hml_wtd_avg_mul_attainment_level,
        p.po_minthreshhold
        FROM cudos_tier1_po_direct_attainment t, cudos_po p, iems_courses c
        WHERE t.academic_batch_id=crclmID AND FIND_IN_SET(t.semester_id,COALESCE(termID,t.semester_id))
        AND t.po_id=p.po_id AND t.crs_id=c.crs_id
        AND CASE WHEN onlyCoreCourses=1 THEN c.crs_type_id=5 ELSE 1=1 END
        GROUP BY t.po_id

        UNION

        SELECT t.po_id,p.po_reference,p.po_statement,
        ROUND(AVG(t.average_po_direct_attainment),2) as average_po_direct_attainment,
        ROUND(AVG(t.average_po_direct_attainment_level),2) as average_po_attainment_level,
        ROUND(AVG(t.threshold_average_da),2) as threshold_po_direct_attainment,
        ROUND(AVG(t.threshold_average_da_level),2) as threshold_po_attainment_level,
        ROUND(AVG(t.hml_weighted_average_da),2) as hml_weighted_average_da,
        ROUND(AVG(t.hml_weighted_average_da_level),2) as hml_wtd_avg_attainment_level,
        ROUND(AVG(t.hml_weighted_multiply_maplevel_da),2) as hml_weighted_multiply_maplevel_da,
        ROUND(AVG(t.hml_weighted_multiply_maplevel_da_level),2) as hml_wtd_avg_mul_attainment_level,
        p.po_minthreshhold
        FROM  cudos_po p
        LEFT JOIN iems_courses crs ON p.academic_batch_id = crs.academic_batch_id
        LEFT JOIN cudos_tier1_student_po_direct_attainment t ON (p.po_id = t.po_id AND t.crs_id = crs.crs_id)
        LEFT JOIN cudos_su_student_stakeholder_details s ON t.student_usn = s.student_usn
        WHERE t.academic_batch_id = fyCrclmId AND s.academic_batch_id = crclmID AND FIND_IN_SET(t.semester_id,COALESCE(termID,t.semester_id))
        AND CASE WHEN onlyCoreCourses=1 THEN crs.crs_type_id=5 ELSE 1=1 END
        GROUP BY p.po_id
    ) A
    GROUP BY A.po_reference;

  END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getTier2DirectIndirectCOAttaintmentTableData`
--

DROP PROCEDURE IF EXISTS `cudos_getTier2DirectIndirectCOAttaintmentTableData`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER' */ $$
CREATE  PROCEDURE `cudos_getTier2DirectIndirectCOAttaintmentTableData`(courseID int(11),qpid int(11),studentUSN varchar(50),qpType char(4),directPercentage int(11),indirectPercentage int(11),surveyID int(11),finalizeCO boolean)
BEGIN

DECLARE coAttaintmentType VARCHAR(10);
DECLARE coTaregetQuery VARCHAR(60000);
DECLARE crclmid INT;
DECLARE crclm_termid INT;

SELECT value FROM cudos_org_config o where config='CO_ATTAINMENT_TYPE' INTO coAttaintmentType ;

SELECT academic_batch_id,semester_id FROM cudos_course WHERE crs_id=courseID INTO crclmid,crclm_termid;

IF coAttaintmentType = 1 THEN
 SELECT clo.clo_id, clo.clo_code, clo.clo_statement,
        average_clo_da_attainment totalDirectAttaintment,
        cd.attainment_level AS "co_direct_attainment_level"
        , directPercentage
        , FORMAT((average_clo_da_attainment*directPercentage)/100,2)  directAttaintment
        , COALESCE(i.ia_percentage, 0.00) AttaintmentPercentage
        , COALESCE(FORMAT((cd.attainment_level*directPercentage)/100, 2), 0.00)  directAttaintment_level
        , COALESCE(i.ia_percentage, 0.00) indirectAttaintment
        , COALESCE(i.attainment_level, 0.00) AS "co_indirect_attainment_level"
        , indirectPercentage
        , FORMAT((COALESCE(i.ia_percentage, 0.00)*indirectPercentage)/100, 2)  indirectAttaintment
        , COALESCE(FORMAT((i.attainment_level*indirectPercentage)/100, 2), 0.00)  indirectAttaintment_level
        , i.average_score AS average_score
        , COALESCE(FORMAT((i.average_score*indirectPercentage)/100, 2), 0.00)  indirectAverage_score
        , (COALESCE(FORMAT((i.average_score*indirectPercentage)/100, 2), 0.00)+COALESCE(FORMAT((cd.attainment_level*directPercentage)/100, 2), 0.00))  average_attainment
        , Sum(FORMAT((average_clo_da_attainment*directPercentage)/100, 2) + FORMAT((COALESCE(i.ia_percentage, 0.00)*indirectPercentage)/100, 2)) Attaintment
        , Sum(COALESCE(FORMAT((cd.attainment_level*directPercentage)/100, 2), 0.00) + FORMAT((COALESCE(i.attainment_level, 0.00)*COALESCE(indirectPercentage, 0.00))/100, 2)) Attaintment_level
  FROM cudos_tier_ii_crs_clo_overall_attainment cd
  LEFT JOIN cudos_indirect_attainment i ON cd.clo_id=i.actual_id AND survey_id=surveyID
  LEFT JOIN cudos_clo ON cd.clo_id=clo.clo_id
  WHERE cd.crs_id = courseID
  GROUP BY cd.clo_id ;

ELSE

 SELECT clo.clo_id, clo.clo_code, clo.clo_statement,
        threshold_clo_da_attainment totalDirectAttaintment,
        cd.attainment_level AS "co_direct_attainment_level"
        , directPercentage
        , FORMAT((threshold_clo_da_attainment*directPercentage)/100, 2)  directAttaintment
        , COALESCE(i.ia_percentage, 0.00) AttaintmentPercentage
        , COALESCE(FORMAT((cd.attainment_level*directPercentage)/100, 2), 0.00)  directAttaintment_level
        , COALESCE(i.ia_percentage, 0.00) indirectAttaintment
        , COALESCE(i.attainment_level, 0.00) AS "co_indirect_attainment_level"
        , indirectPercentage
        , FORMAT((COALESCE(i.ia_percentage, 0.00)*indirectPercentage)/100, 2)  indirectAttaintment
        , COALESCE(FORMAT((i.attainment_level*indirectPercentage)/100, 2), 0.00)  indirectAttaintment_level
        , i.average_score AS average_score
        , COALESCE(FORMAT((i.average_score*indirectPercentage)/100, 2), 0.00)  indirectAverage_score
        , (COALESCE(FORMAT((i.average_score*indirectPercentage)/100, 2), 0.00)+COALESCE(FORMAT((cd.attainment_level*directPercentage)/100, 2), 0.00))  average_attainment
        , Sum(FORMAT((threshold_clo_da_attainment*directPercentage)/100, 2) + FORMAT((COALESCE(i.ia_percentage, 0.00)*indirectPercentage)/100, 2)) Attaintment
        , Sum(COALESCE(FORMAT((cd.attainment_level*directPercentage)/100, 2), 0.00) + FORMAT((COALESCE(i.attainment_level, 0.00)*COALESCE(indirectPercentage, 0.00))/100,2)) Attaintment_level
  FROM cudos_tier_ii_crs_clo_overall_attainment cd
  LEFT JOIN cudos_indirect_attainment i ON cd.clo_id=i.actual_id AND survey_id=surveyID
  LEFT JOIN cudos_clo ON cd.clo_id=clo.clo_id
  WHERE cd.crs_id = courseID
  GROUP BY cd.clo_id ;

END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getTierIIPOAttainmentLevelConsolidated`
--

DROP PROCEDURE IF EXISTS `cudos_getTierIIPOAttainmentLevelConsolidated`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getTierIIPOAttainmentLevelConsolidated`(crclmID int(11),termID varchar(50), onlyCoreCourses boolean, fyCrclmId INT(11))
BEGIN

  IF(fyCrclmId = 0) THEN

    SELECT t.po_id,ROUND(AVG(t.direct_attainment),2) as direct_attainment ,
    ROUND(AVG(t.attainment_level),2) as attainment_level,p.po_reference,p.po_statement,
    ROUND(AVG(t.average_po_direct_attainment),2) as average_po_direct_attainment,
    ROUND(AVG(t.average_po_attainment_level),2) as average_po_attainment_level,
    ROUND(AVG(t.threshold_po_direct_attainment),2) as threshold_po_direct_attainment,
    ROUND(AVG(t.threshold_po_attainment_level),2) as threshold_po_attainment_level,
    ROUND(AVG(t.hml_weighted_average_da),2) as hml_weighted_average_da,
    ROUND(AVG(t.hml_wtd_avg_attainment_level),2) as hml_wtd_avg_attainment_level,
    ROUND(AVG(t.hml_weighted_multiply_maplevel_da),2) as hml_weighted_multiply_maplevel_da,
    ROUND(AVG(t.hml_wtd_avg_mul_attainment_level),2) as hml_wtd_avg_mul_attainment_level,
    p.po_minthreshhold

    FROM cudos_tier_ii_po_direct_attainment t,cudos_po p,iems_courses c
    WHERE t.academic_batch_id=crclmID AND FIND_IN_SET(t.semester_id,COALESCE(termID,t.semester_id))
    AND t.po_id=p.po_id AND t.crs_id=c.crs_id
    AND CASE WHEN onlyCoreCourses=1 THEN c.crs_type_id=5 ELSE 1=1 END
    GROUP BY t.po_id;

  ELSE

    SELECT A.po_id,ROUND(AVG(A.direct_attainment),2) as direct_attainment ,
      ROUND(AVG(A.attainment_level),2) as attainment_level,A.po_reference,A.po_statement,
      ROUND(AVG(A.average_po_direct_attainment),2) as average_po_direct_attainment,
      ROUND(AVG(A.average_po_attainment_level),2) as average_po_attainment_level,
      ROUND(AVG(A.threshold_po_direct_attainment),2) as threshold_po_direct_attainment,
      ROUND(AVG(A.threshold_po_attainment_level),2) as threshold_po_attainment_level,
      ROUND(AVG(A.hml_weighted_average_da),2) as hml_weighted_average_da,
      ROUND(AVG(A.hml_wtd_avg_attainment_level),2) as hml_wtd_avg_attainment_level,
      ROUND(AVG(A.hml_weighted_multiply_maplevel_da),2) as hml_weighted_multiply_maplevel_da,
      ROUND(AVG(A.hml_wtd_avg_mul_attainment_level),2) as hml_wtd_avg_mul_attainment_level,
      A.po_minthreshhold
    FROM (
        SELECT t.po_id,ROUND(AVG(t.direct_attainment),2) as direct_attainment ,
        ROUND(AVG(t.attainment_level),2) as attainment_level,p.po_reference,p.po_statement,
        ROUND(AVG(t.average_po_direct_attainment),2) as average_po_direct_attainment,
        ROUND(AVG(t.average_po_attainment_level),2) as average_po_attainment_level,
        ROUND(AVG(t.threshold_po_direct_attainment),2) as threshold_po_direct_attainment,
        ROUND(AVG(t.threshold_po_attainment_level),2) as threshold_po_attainment_level,
        ROUND(AVG(t.hml_weighted_average_da),2) as hml_weighted_average_da,
        ROUND(AVG(t.hml_wtd_avg_attainment_level),2) as hml_wtd_avg_attainment_level,
        ROUND(AVG(t.hml_weighted_multiply_maplevel_da),2) as hml_weighted_multiply_maplevel_da,
        ROUND(AVG(t.hml_wtd_avg_mul_attainment_level),2) as hml_wtd_avg_mul_attainment_level,
        p.po_minthreshhold

        FROM cudos_tier_ii_po_direct_attainment t,cudos_po p,iems_courses c
        WHERE t.academic_batch_id=crclmID AND FIND_IN_SET(t.semester_id,COALESCE(termID,t.semester_id))
        AND t.po_id=p.po_id AND t.crs_id=c.crs_id
        AND CASE WHEN onlyCoreCourses=1 THEN c.crs_type_id=5 ELSE 1=1 END
        GROUP BY t.po_id

        UNION

        SELECT t.po_id,
        ROUND(AVG(t.threshold_po_direct_attainment),2) as direct_attainment ,
        ROUND(AVG(t.average_po_attainment_level),2) as attainment_level,p.po_reference,p.po_statement,
        ROUND(AVG(t.average_po_direct_attainment),2) as average_po_direct_attainment,
        ROUND(AVG(t.average_po_attainment_level),2) as average_po_attainment_level,
        ROUND(AVG(t.threshold_po_direct_attainment),2) as threshold_po_direct_attainment,
        ROUND(AVG(t.threshold_po_attainment_level),2) as threshold_po_attainment_level,
        ROUND(AVG(t.hml_weighted_average_da),2) as hml_weighted_average_da,
        ROUND(AVG(t.hml_wtd_avg_attainment_level),2) as hml_wtd_avg_attainment_level,
        ROUND(AVG(t.hml_weighted_multiply_maplevel_da),2) as hml_weighted_multiply_maplevel_da,
        ROUND(AVG(t.hml_wtd_avg_mul_attainment_level),2) as hml_wtd_avg_mul_attainment_level,
        p.po_minthreshhold

        FROM  cudos_po p
        LEFT JOIN iems_courses crs ON p.academic_batch_id = crs.academic_batch_id
        LEFT JOIN cudos_tier_ii_student_po_direct_attainment t ON (p.po_id = t.po_id AND t.crs_id = crs.crs_id)
        LEFT JOIN cudos_su_student_stakeholder_details s ON t.student_usn = s.student_usn
        WHERE t.academic_batch_id = fyCrclmId AND s.academic_batch_id = crclmID AND FIND_IN_SET(t.semester_id,COALESCE(termID,t.semester_id))
        AND CASE WHEN onlyCoreCourses=1 THEN crs.crs_type_id=5 ELSE 1=1 END
        GROUP BY p.po_id
    ) A
    GROUP BY A.po_reference;

  END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_getTopicCoverageDistribution`
--

DROP PROCEDURE IF EXISTS `cudos_getTopicCoverageDistribution`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getTopicCoverageDistribution`(courseID int(11),qpid int(11))
BEGIN



 DECLARE questionTotalSum int;

 DECLARE qpType  varchar(4);


 SELECT CASE WHEN q.qpd_type =4 THEN 'MDL'
             WHEN q.qpd_type=3 THEN 'CIA'
             WHEN q.qpd_type=5 THEN 'TEE'
        END
 FROM cudos_qp_definition q WHERE q.qpd_id=qpid INTO qpType;


 SELECT cudos_getQPTotalMarks(courseID,qpid,qpType,11) INTO  questionTotalSum;

 SELECT topic_id,topic_title,SUM(TotalMarks) TotalMarks, SUM(PercentageDistribution) PercentageDistribution FROM (

 SELECT t.topic_id,t.topic_title as topic_title,sum(qp_subq_marks) TotalMarks,round((sum(qp_subq_marks)*100)/questionTotalSum,2)  'PercentageDistribution'
 FROM cudos_topic t
 LEFT JOIN cudos_qp_mapping_definition q on t.topic_id=q.actual_mapped_id
 LEFT JOIN cudos_qp_mainquestion_definition qpm on q.qp_mq_id =qpm.qp_mq_id
 LEFT JOIN cudos_qp_unit_definition qpu  on qpm.qp_unitd_id=qpu.qpd_unitd_id
 LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
 WHERE entity_id=10 and qd.crs_id=courseID AND  qd.qpd_id =qpid GROUP BY t.topic_id

 UNION

 SELECT t.topic_id,t.topic_title as topic_title,0 TotalMarks,0  'PercentageDistribution'
 FROM cudos_topic t WHERE t.course_id=courseID
) A GROUP BY topic_title

 ORDER BY topic_title ASC;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_get_bloomsLevel_Attainment`
--

DROP PROCEDURE IF EXISTS `cudos_get_bloomsLevel_Attainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_get_bloomsLevel_Attainment`(crclmid int(11),courseID int(11),sectionid int(11),
assesstype int(11), aoid int(11),qpid int(11),qpType char(4),stdusn varchar(50),usrid int(11))
BEGIN


SELECT assesstype ,aoid,crclmid,courseID,sectionid,bloom_id,level,description,SUM(Attainment) Attainment,
if(SUM(Attainment) IS NULL || SUM(Attainment) = 0 || SUM(Attainment) = '0'," ", CONCAT(round(SUM(Attainment),2) ,"%")  ) as Attainment_display,
SUM(PercentStudentAboveThreshhold) PercentStudentAboveThreshhold,usrid,curdate()
, FORMAT(cia_bloomlevel_minthreshhold, 2) AS cia_bloomlevel_minthreshhold
, FORMAT(mte_bloomlevel_minthreshhold, 2) AS mte_bloomlevel_minthreshhold
, FORMAT(tee_bloomlevel_minthreshhold, 2) AS tee_bloomlevel_minthreshhold
, cia_bloomlevel_minthreshhold_display , mte_bloomlevel_minthreshhold_display, tee_bloomlevel_minthreshhold_display
FROM
(
SELECT assesstype ,aoid,crclmid,courseID,sectionid,b.bloom_id,level,description,0 Attainment,
0 PercentStudentAboveThreshhold,usrid,curdate() , cia_bloomlevel_minthreshhold , mte_bloomlevel_minthreshhold, tee_bloomlevel_minthreshhold,
if(cia_bloomlevel_minthreshhold IS NULL || cia_bloomlevel_minthreshhold = 00.00 || cia_bloomlevel_minthreshhold = '00.00'," ", CONCAT(FORMAT(cia_bloomlevel_minthreshhold,2) ,"%")  ) as cia_bloomlevel_minthreshhold_display,
if(mte_bloomlevel_minthreshhold IS NULL || mte_bloomlevel_minthreshhold = 00.00 || mte_bloomlevel_minthreshhold = '00.00'," ", CONCAT(FORMAT(mte_bloomlevel_minthreshhold,2) ,"%")  ) as mte_bloomlevel_minthreshhold_display,
if(tee_bloomlevel_minthreshhold IS NULL || tee_bloomlevel_minthreshhold = 00.00 || tee_bloomlevel_minthreshhold = '00.00'," ", CONCAT(FORMAT(tee_bloomlevel_minthreshhold,2) ,"%")  ) as tee_bloomlevel_minthreshhold_display
FROM cudos_map_course_bloomlevel bl
LEFT JOIN cudos_bloom_level b on b.bloom_id=bl.bloom_id
WHERE crs_id=courseID

Union ALL

SELECT assesstype ,aoid,crclmid,courseID,sectionid,bloom_id,level,description,AVG(Attain) Attainment, 0 cia_bloomlevel_minthreshhold_display, 0 mte_bloomlevel_minthreshhold_display , 0 tee_bloomlevel_minthreshhold_display ,
Round(AVG(StudentAboveT),2) PercentStudentAboveThreshhold,usrid,curdate() , 0 cia_bloomlevel_minthreshhold, 0 mte_bloomlevel_minthreshhold , 0 tee_bloomlevel_minthreshhold
FROM
(


SELECT bloom_id,level,description,qp_mq_id,bloom_minthreshhold,bloomlevel_studentthreshhold,
Round((sum(SecuredMarks)*100)/sum(MaxMarks),2) Attain,
Round((sum(StudentAboveThreshhold)*100)/sum(totalStudentCount),2) StudentAboveT
FROM
(

SELECT student_usn,bloom_id,level,description,qp_mq_id,bloom_minthreshhold,bloomlevel_studentthreshhold,MaxMarks,SecuredMarks,

CASE WHEN ROUND((SecuredMarks*100)/MaxMarks,2)>=bloom_minthreshhold THEN 1 ELSE 0 end StudentAboveThreshhold,
1 as totalStudentCount

FROM
(


SELECT student_usn,b.bloom_id,bl.level,bl.description,q.qp_mq_id,
CASE
    WHEN qpType = 'CIA' THEN b.cia_bloomlevel_minthreshhold
    WHEN qpType = 'MTE' THEN b.mte_bloomlevel_minthreshhold
    ELSE b.tee_bloomlevel_minthreshhold
END AS bloom_minthreshhold,
bloomlevel_studentthreshhold,
SUM(q.mapped_marks) MaxMarks,
SUM((secured_marks * q.mapped_percentage)/100) AS SecuredMarks
FROM cudos_student_assessment s
LEFT JOIN cudos_qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id
LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
LEFT JOIN cudos_qp_unit_definition qpu  ON qpm.qp_unitd_id=qpu.qpd_unitd_id
LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id=qd.qpd_id
JOIN cudos_map_course_bloomlevel b ON b.crs_id=qd.crs_id AND  q.actual_mapped_id=b.bloom_id
LEFT JOIN cudos_bloom_level bl ON bl.bloom_id=b.bloom_id
LEFT JOIN cudos_assessment_occasions ao ON ao.qpd_id=qd.qpd_id
WHERE entity_id=23 AND qd.crs_id=courseID AND  qd.qpd_id =COALESCE(qpid,qd.qpd_id)
AND secured_marks IS NOT NULL
AND student_usn=COALESCE(stdusn,s.student_usn)
AND CASE qpType  WHEN 'TEE' THEN  qd.qpd_type=5
                 WHEN 'MTE' THEN  qd.qpd_type=3 AND ao.section_id = 0
                 WHEN 'CIA' THEN  qd.qpd_type=3 AND ao.section_id=sectionid
                  ELSE qd.qpd_type in (5,3)
      END

GROUP BY student_usn,q.qp_mq_id,b.bloom_id

) A GROUP BY student_usn,bloom_id,qp_mq_id

) B GROUP BY bloom_id,qp_mq_id

) D GROUP BY bloom_id
)H GROUP BY bloom_id
;


END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_import_assessment_occassion`
--

DROP PROCEDURE IF EXISTS `cudos_import_assessment_occassion`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_import_assessment_occassion`(to_crs_id INT,to_ao_id INT,from_ao_method_id INT,logged_in_user_id INT)
BEGIN

DECLARE to_ao_method_id INT;
DECLARE from_pgm_id INT;
DECLARE to_pgm_id INT;
DECLARE ao_method_count INT;

SELECT ao_method_pgm_id INTO from_pgm_id
FROM cudos_ao_method
WHERE ao_method_id=from_ao_method_id;

SELECT pgm_id INTO to_pgm_id
FROM iems_academic_batch cu
JOIN iems_assessment_occasions ao ON ao.academic_batch_id=cu.academic_batch_id
WHERE ao.ao_id=to_ao_id;

CREATE TEMPORARY TABLE ao_method_tbl(ao_method_id INT,academic_batch_id INT,term_id INT,crs_id INT,section_id INT);

INSERT INTO ao_method_tbl(ao_method_id,academic_batch_id,term_id,crs_id,section_id)
SELECT a.ao_method_id,NULL,NULL,NULL,NULL
FROM cudos_ao_method AS a
LEFT JOIN cudos_ao_method AS b ON a.ao_method_name = b.ao_method_name AND b.ao_method_pgm_id=to_pgm_id
WHERE b.ao_method_name IS NULL AND a.crs_id IS NULL AND a.ao_method_id=from_ao_method_id AND a.ao_method_id!=0
GROUP BY a.ao_method_id
UNION
SELECT ao.ao_method_id,ao.academic_batch_id,ao.semester_id,ao.crs_id,a.section_id
FROM iems_assessment_occasions ao
LEFT JOIN cudos_ao_method AS a ON a.ao_method_id=ao.ao_method_id
WHERE ao.ao_id=to_ao_id AND ao_type_id=106
GROUP BY a.ao_method_id;

SELECT COUNT(ao_method_id) INTO ao_method_count FROM ao_method_tbl;

IF(ao_method_count!=0) THEN

  INSERT INTO cudos_ao_method(ao_method_pgm_id, academic_batch_id, semester_id, crs_id, section_id, ao_method_name, ao_method_description,
  created_by,created_date,import_ref_ao_method_id)
  SELECT to_pgm_id, amt.academic_batch_id, amt.term_id, amt.crs_id, amt.section_id, ao_method_name, ao_method_description,
  logged_in_user_id,date_format(now(),'%Y-%m-%d'),am.ao_method_id
  FROM cudos_ao_method am
  JOIN ao_method_tbl amt ON amt.ao_method_id=am.ao_method_id;
	
  SET to_ao_method_id = LAST_INSERT_ID();
  
  INSERT INTO cudos_ao_rubrics_criteria(ao_method_id, criteria, created_by,created_date,import_ref_rubrics_criteria_id)
  SELECT to_ao_method_id as new_ao_method_id,
       arc.criteria,logged_in_user_id,date_format(now(),'%Y-%m-%d'),
       arc.rubrics_criteria_id
  FROM cudos_ao_rubrics_criteria as arc
  LEFT JOIN cudos_ao_method as aom ON aom.ao_method_id = arc.ao_method_id
  WHERE aom.ao_method_id IN (SELECT ao_method_id FROM ao_method_tbl);

  INSERT INTO cudos_map_rubrics_criteria_clo(ao_method_id, rubrics_criteria_id, clo_id, created_by, created_date)
  SELECT to_ao_method_id as new_ao_method_id,
    (SELECT  rc.rubrics_criteria_id
         FROM cudos_ao_rubrics_criteria as rc
         WHERE rc.import_ref_rubrics_criteria_id = mapcl.rubrics_criteria_id
         AND rc.ao_method_id=am.ao_method_id) as new_rubrics_criteria_id,
    (SELECT clo_id
        FROM cudos_clo
        WHERE cudos_clo.clo_code = (SELECT clo_code FROM clo where clo_id = mapcl.clo_id)
        AND cudos_clo.crs_id = to_crs_id),
  logged_in_user_id,date_format(now(),'%Y-%m-%d')
  FROM cudos_map_rubrics_criteria_clo as mapcl
  JOIN cudos_ao_method as aom ON aom.ao_method_id = mapcl.ao_method_id
  JOIN cudos_ao_method as am ON am.import_ref_ao_method_id = aom.ao_method_id AND (am.crs_id iS NULL OR am.crs_id=to_crs_id)
  WHERE mapcl.ao_method_id IN(SELECT ao_method_id FROM ao_method_tbl);
  
  INSERT INTO cudos_ao_rubrics_range(ao_method_id, rubrics_criteria_id, criteria_range_name, criteria_range,
  created_by,created_date,import_ref_rubrics_range_id)
  SELECT to_ao_method_id as new_ao_method_id,
        (SELECT  rc.rubrics_criteria_id
         FROM cudos_ao_rubrics_criteria as rc
         WHERE rc.import_ref_rubrics_criteria_id = arr.rubrics_criteria_id ORDER BY rc.rubrics_criteria_id DESC LIMIT 1) as new_rubrics_criteria_id,
       arr.criteria_range_name, arr.criteria_range,
       logged_in_user_id,date_format(now(),'%Y-%m-%d'), arr.rubrics_range_id
  FROM cudos_ao_rubrics_range as arr
  LEFT JOIN cudos_ao_method as aom ON aom.ao_method_id = arr.ao_method_id
  WHERE aom.ao_method_id IN (SELECT ao_method_id FROM ao_method_tbl);

  INSERT INTO cudos_ao_rubrics_criteria_desc(rubrics_range_id, rubrics_criteria_id, criteria_description,
  created_by,created_date,import_ref_criteria_description_id)
  SELECT (SELECT rr.rubrics_range_id
        FROM cudos_ao_rubrics_range as rr
        WHERE rr.import_ref_rubrics_range_id = arcd.rubrics_range_id
        AND rr.ao_method_id=am.ao_method_id) as new_range_id,
       (SELECT  rc.rubrics_criteria_id
         FROM cudos_ao_rubrics_criteria as rc
         WHERE rc.import_ref_rubrics_criteria_id = arcd.rubrics_criteria_id
         AND rc.ao_method_id=am.ao_method_id) as new_rubrics_criteria_id,
       arcd.criteria_description,
       logged_in_user_id,date_format(now(),'%Y-%m-%d'), arcd.criteria_description_id
  FROM (SELECT * FROM cudos_ao_rubrics_criteria_desc WHERE rubrics_range_id IN(SELECT rubrics_range_id FROM cudos_ao_rubrics_range WHERE ao_method_id = from_ao_method_id)) as arcd
  LEFT JOIN cudos_ao_rubrics_criteria as rc ON rc.rubrics_criteria_id = arcd.rubrics_criteria_id
  LEFT JOIN cudos_ao_rubrics_range as arr ON arr.rubrics_range_id = arcd.rubrics_range_id
  JOIN cudos_ao_method as am ON am.ao_method_id = to_ao_method_id AND (am.crs_id iS NULL OR am.crs_id=to_crs_id)
  AND am.ao_method_pgm_id =to_pgm_id;

  UPDATE iems_assessment_occasions
  SET ao_method_id=to_ao_method_id
  WHERE ao_id=to_ao_id;
  
ELSE

  SELECT b.ao_method_id INTO to_ao_method_id
  FROM cudos_ao_method AS a
  LEFT JOIN cudos_ao_method AS b ON a.ao_method_name = b.ao_method_name AND b.ao_method_pgm_id=to_pgm_id
  WHERE a.ao_method_id=from_ao_method_id AND a.ao_method_id!=0
  GROUP BY a.ao_method_id;

  UPDATE iems_assessment_occasions
  SET ao_method_id=to_ao_method_id
  WHERE ao_id=to_ao_id;

END IF;

DROP TEMPORARY TABLE IF EXISTS ao_method_tbl;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_map_programs_to_org_data`
--

DROP PROCEDURE IF EXISTS `cudos_map_programs_to_org_data`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_map_programs_to_org_data`(pgm_id INT, created_by INT, created_date VARCHAR(10))
BEGIN

  INSERT INTO pgm_complex_problems(pgm_id, pcp_attr_code, pcp_attr_desc, pcp_attr_characteristics, created_by, created_date)
  SELECT p.pgm_id, ocp.ocp_attr_code, ocp.ocp_attr_desc, ocp.ocp_attr_characteristics, created_by, created_date
  FROM cudos_program p
  JOIN cudos_org_complex_problems ocp
  WHERE p.pgm_id = pgm_id;

  INSERT INTO pgm_complex_activities(pgm_id, pca_attr_code, pca_attr_desc, pca_attr_characteristics, created_by, created_date)
  SELECT p.pgm_id, oca.oca_attr_code, oca.oca_attr_desc, oca.oca_attr_characteristics, created_by, created_date
  FROM cudos_program p
  JOIN cudos_org_complex_activities oca
  WHERE p.pgm_id = pgm_id;

  INSERT INTO pgm_knowledge_profiles(pgm_id, pkp_attr_code, pkp_attr_description, created_by, created_date)
  SELECT p.pgm_id, okp.okp_attr_code, okp.okp_attr_description, created_by, created_date
  FROM cudos_program p
  JOIN cudos_org_knowledge_profiles okp
  WHERE p.pgm_id = pgm_id;


END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier1_BOTHPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_BOTHPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier1_BOTHPOAttainment`(crclmID int(11))
BEGIN

  DECLARE methodStmt VARCHAR(100);
  DECLARE levelStmt VARCHAR(100);
  DECLARE orgConfigValue VARCHAR(100);
  DECLARE methodID VARCHAR(15);



SELECT oc.value INTO orgConfigValue
  FROM cudos_org_config oc
  WHERE oc.org_config_id = 6;


IF  orgConfigValue = "1"
      THEN
        SET methodStmt = 'AVG(average_both_direct_attainment)';
        SET levelStmt = 'AVG(average_both_direct_attainment_level)';
    ELSEIF  orgConfigValue = "2"
      THEN
        SET methodStmt = 'AVG(threshold_both_direct_attainment)';
        SET levelStmt = 'AVG(threshold_both_direct_attainment_level)';
    ELSEIF  orgConfigValue = "3"
      THEN
        SET methodStmt = 'AVG(weighted_threshold_avg)';
        SET levelStmt = 'AVG(weighted_threshold_avg_level)';
    ELSEIF  orgConfigValue = "4"
      THEN
        SET methodStmt = '(AVG(weighted_threshold)/AVG(map_level))';
        SET levelStmt = '(AVG(weighted_threshold_level)/AVG(map_level))';
    ELSE
        SET methodStmt = 'AVG(threshold_both_direct_attainment)';
        SET levelStmt = 'AVG(threshold_both_direct_attainment_level)';
END IF;

SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "', IF(pso_flag = 1,CONCAT('<font color=blue>',po_reference,'</font>'),po_reference),'"') ORDER BY pso_flag ASC, LENGTH(po_reference), po_reference ASC)
INTO @sql
FROM
cudos_po where academic_batch_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") iems_courses,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br>(",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
(threshold_clo_overall_attainment) threshold_both_direct_attainment,
(threshold_clo_da_attainment_level) threshold_both_direct_attainment_level,
(average_clo_overall_attainment) average_both_direct_attainment,
(average_clo_da_attainment_level) average_both_direct_attainment_level,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_clo_overall_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
((threshold_clo_da_attainment_level*w.map_level_weightage)/100) weighted_threshold_avg_level,
(((threshold_clo_overall_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold,
(((threshold_clo_da_attainment_level*w.map_level_weightage)/100)*w.map_level) weighted_threshold_level

from cudos_tier1_crs_clo_overall_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier1_CIAPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_CIAPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier1_CIAPOAttainment`(crclmID int(11))
BEGIN

  DECLARE methodStmt VARCHAR(100);
  DECLARE levelStmt VARCHAR(100);
  DECLARE orgConfigValue VARCHAR(100);
  DECLARE methodID VARCHAR(15);

SELECT oc.value INTO orgConfigValue
  FROM cudos_org_config oc
  WHERE oc.org_config_id = 6;


IF  orgConfigValue = "1"
      THEN
        SET methodStmt = 'AVG(average_clo_overall_attainment)';
        SET levelStmt = 'AVG(average_clo_overall_attainment_level)';
    ELSEIF  orgConfigValue = "2"
      THEN
        SET methodStmt = 'AVG(threshold_clo_overall_attainment)';
        SET levelStmt = 'AVG(threshold_clo_overall_attainment_level)';
    ELSEIF  orgConfigValue = "3"
      THEN
        SET methodStmt = 'AVG(weighted_threshold_avg)';
        SET levelStmt = 'AVG(weighted_threshold_avg_level)';
    ELSEIF  orgConfigValue = "4"
      THEN
        SET methodStmt = '(AVG(weighted_threshold)/AVG(map_level))';
        SET levelStmt = '(AVG(weighted_threshold_level)/AVG(map_level))';

    ELSE
        SET methodStmt = 'AVG(threshold_clo_overall_attainment)';
        SET levelStmt = 'AVG(threshold_clo_overall_attainment_level)';
END IF;



SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "', IF(pso_flag = 1,CONCAT('<font color=blue>',po_reference,'</font>'),po_reference),'"') ORDER BY pso_flag ASC, LENGTH(po_reference), po_reference ASC)
INTO @sql
FROM
cudos_po where academic_batch_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") iems_courses,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br> (",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
(threshold_section_direct_attainment) threshold_clo_overall_attainment,
(threshold_section_direct_attainment_level) threshold_clo_overall_attainment_level,
(average_section_direct_attainment) average_clo_overall_attainment,
(average_section_direct_attainment_level) average_clo_overall_attainment_level,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_section_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
((threshold_section_direct_attainment_level*w.map_level_weightage)/100) weighted_threshold_avg_level,
(((threshold_section_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold,
(((threshold_section_direct_attainment_level*w.map_level_weightage)/100)*w.map_level) weighted_threshold_level

from cudos_tier1_section_clo_overall_cia_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier1_MTEPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_MTEPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier1_MTEPOAttainment`(crclmID int(11))
BEGIN

  DECLARE methodStmt VARCHAR(100);
  DECLARE levelStmt VARCHAR(100);
  DECLARE orgConfigValue VARCHAR(100);
  DECLARE methodID VARCHAR(15);

SELECT oc.value INTO orgConfigValue
  FROM cudos_org_config oc
  WHERE oc.org_config_id = 6;


IF  orgConfigValue = "1"
      THEN
        SET methodStmt = 'AVG(average_clo_overall_attainment)';
        SET levelStmt = 'AVG(average_clo_overall_attainment_level)';
    ELSEIF  orgConfigValue = "2"
      THEN
        SET methodStmt = 'AVG(threshold_clo_overall_attainment)';
        SET levelStmt = 'AVG(threshold_clo_overall_attainment_level)';
    ELSEIF  orgConfigValue = "3"
      THEN
        SET methodStmt = 'AVG(weighted_threshold_avg)';
        SET levelStmt = 'AVG(weighted_threshold_avg_level)';
    ELSEIF  orgConfigValue = "4"
      THEN
        SET methodStmt = '(AVG(weighted_threshold)/AVG(map_level))';
        SET levelStmt = '(AVG(weighted_threshold_level)/AVG(map_level))';

    ELSE
        SET methodStmt = 'AVG(threshold_clo_overall_attainment)';
        SET levelStmt = 'AVG(threshold_clo_overall_attainment_level)';
END IF;

SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "', IF(pso_flag = 1,CONCAT('<font color=blue>',po_reference,'</font>'),po_reference),'"') ORDER BY pso_flag ASC, LENGTH(po_reference), po_reference ASC)
INTO @sql
FROM
cudos_po where academic_batch_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") iems_courses,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br>(",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
(threshold_ao_direct_attainment) threshold_clo_overall_attainment,
(threshold_ao_direct_attainment_level) threshold_clo_overall_attainment_level,
(average_ao_direct_attainment) average_clo_overall_attainment,
(average_ao_direct_attainment_level) average_clo_overall_attainment_level,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_ao_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
((threshold_ao_direct_attainment_level*w.map_level_weightage)/100) weighted_threshold_avg_level,
(((threshold_ao_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold,
(((threshold_ao_direct_attainment_level*w.map_level_weightage)/100)*w.map_level) weighted_threshold_level

from cudos_tier1_section_clo_ao_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',crclmID,'" and c.section_id is null and c.assess_type = 3  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier1_TEEPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_TEEPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier1_TEEPOAttainment`(crclmID int(11))
BEGIN

  DECLARE methodStmt VARCHAR(100);
  DECLARE levelStmt VARCHAR(100);
  DECLARE orgConfigValue VARCHAR(100);
  DECLARE methodID VARCHAR(15);

SELECT oc.value INTO orgConfigValue
  FROM cudos_org_config oc
  WHERE oc.org_config_id = 6;


IF  orgConfigValue = "1"
      THEN
        SET methodStmt = 'AVG(average_clo_overall_attainment)';
        SET levelStmt = 'AVG(average_clo_overall_attainment_level)';
    ELSEIF  orgConfigValue = "2"
      THEN
        SET methodStmt = 'AVG(threshold_clo_overall_attainment)';
        SET levelStmt = 'AVG(threshold_clo_overall_attainment_level)';
    ELSEIF  orgConfigValue = "3"
      THEN
        SET methodStmt = 'AVG(weighted_threshold_avg)';
        SET levelStmt = 'AVG(weighted_threshold_avg_level)';
    ELSEIF  orgConfigValue = "4"
      THEN
        SET methodStmt = '(AVG(weighted_threshold)/AVG(map_level))';
        SET levelStmt = '(AVG(weighted_threshold_level)/AVG(map_level))';

    ELSE
        SET methodStmt = 'AVG(threshold_clo_overall_attainment)';
        SET levelStmt = 'AVG(threshold_clo_overall_attainment_level)';
END IF;

SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "', IF(pso_flag = 1,CONCAT('<font color=blue>',po_reference,'</font>'),po_reference),'"') ORDER BY pso_flag ASC, LENGTH(po_reference), po_reference ASC)
INTO @sql
FROM
cudos_po where academic_batch_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") iems_courses,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br>(",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
(threshold_ao_direct_attainment) threshold_clo_overall_attainment,
(threshold_ao_direct_attainment_level) threshold_clo_overall_attainment_level,
(average_ao_direct_attainment) average_clo_overall_attainment,
(average_ao_direct_attainment_level) average_clo_overall_attainment_level,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_ao_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
((threshold_ao_direct_attainment_level*w.map_level_weightage)/100) weighted_threshold_avg_level,
(((threshold_ao_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold,
(((threshold_ao_direct_attainment_level*w.map_level_weightage)/100)*w.map_level) weighted_threshold_level

from cudos_tier1_section_clo_ao_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier2_BOTHPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_BOTHPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier2_BOTHPOAttainment`(crclmID int(11))
BEGIN





SET SESSION group_concat_max_len = 50000;

SELECT

    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))

INTO @sql

FROM

cudos_po where academic_batch_id = crclmID ;





IF (@sql is not null) THEN



SET @sql1 = CONCAT('','



SELECT term_name,iems_courses,',@sql,'

 FROM (

SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,

CONCAT(round(AVG(wtd_avg_attainment_level),2),'' - </br>( '',round(wtd_avg ,2),'' )'') ATT

 FROM

(

select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,

(threshold_clo_da_attainment) threshold_both_direct_attainment,

(average_clo_da_attainment) average_both_direct_attainment,

(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,

((threshold_clo_da_attainment*w.map_level_weightage)/100) weighted_threshold_avg,

(((threshold_clo_da_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

, tt.hml_wtd_avg_attainment_level AS wtd_avg_attainment_level,

tt.hml_weighted_average_da AS wtd_avg



from cudos_tier_ii_crs_clo_overall_attainment c



left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl

 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id

left join cudos_map_level_weightage w ON w.map_level=cl.map_level

join cudos_po p on cl.po_id=p.po_id

LEFT JOIN cudos_tier_ii_po_direct_attainment tt ON (tt.crs_id = c.crs_id AND tt.po_id = cl.po_id)

where  c.academic_batch_id="',crclmID,'"  group by p.po_id,c.clo_id

) B

left join iems_courses c on B.crs_id=c.crs_id

left join iems_semester t on t.semester_id=B.semester_id

GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

) A  GROUP BY term_name,iems_courses;');





 PREPARE stmt FROM @sql1;

 EXECUTE stmt;

 DEALLOCATE PREPARE stmt;



END IF;



END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier2_CIAPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_CIAPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier2_CIAPOAttainment`(crclmID int(11))
BEGIN


SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))
INTO @sql
FROM
cudos_po where academic_batch_id = crclmID ;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('',round(SUM(weighted_threshold)/SUM(map_level),2),''% )'') ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
(threshold_clo_da_attainment) threshold_clo_overall_attainment,
(average_clo_da_attainment) average_clo_overall_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_clo_da_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_clo_da_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_section_clo_overall_cia_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier2_Consolidated_BOTHPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_Consolidated_BOTHPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier2_Consolidated_BOTHPOAttainment`(branch_crclmid INT(11), fy_crclmid INT(11))
BEGIN

  DECLARE methodID VARCHAR(15);
  DECLARE cudos_org_config VARCHAR(30);
  DECLARE methodStmt VARCHAR(100);


  SET cudos_org_config = (SELECT value  FROM cudos_org_config where org_config_id = 8);

  SET methodID = (SELECT SUBSTRING_INDEX(cudos_org_config,',', -1));

    IF  methodID = "1"
      THEN
        SET methodStmt = 'average_both_direct_attainment';
    ELSEIF  methodID = "2"
      THEN
        SET methodStmt = 'threshold_both_direct_attainment';
    ELSEIF  methodID = "3"
      THEN
        SET methodStmt = 'cudos_map_level_weightage';
    ELSEIF  methodID = "4"
      THEN
        SET methodStmt = 'weighted_threshold_avg';
    ELSEIF  methodID = "5"
      THEN
        SET methodStmt = 'weighted_threshold';
    ELSE
        SET methodStmt = 'average_both_direct_attainment';
    END IF;


SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))
INTO @sql
FROM
cudos_po where academic_batch_id = branch_crclmid ;


IF (@sql is not null) THEN

IF(fy_crclmid != 0) THEN

SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,'
 FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference
, CONCAT(round(AVG(map_level),2),'' - </br>( '',FORMAT(',methodStmt,', 2),'' )'') ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_clo_da_attainment) threshold_both_direct_attainment,
AVG(average_clo_da_attainment) average_both_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_clo_da_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_clo_da_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
, tt.hml_wtd_avg_attainment_level AS wtd_avg_attainment_level

from cudos_tier_ii_crs_clo_overall_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE academic_batch_id = "',branch_crclmid,'") cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
LEFT JOIN cudos_tier_ii_po_direct_attainment tt ON (tt.crs_id = c.crs_id AND tt.po_id = cl.po_id)
where  c.academic_batch_id="',branch_crclmid,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

UNION

SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference
, CONCAT(round(AVG(map_level),2),'' - </br>( '',FORMAT(',methodStmt,', 2),''% )'') ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_direct_attainment) threshold_both_direct_attainment,
AVG(average_direct_attainment) average_both_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_student_section_clo_ao_attainment c
LEFT JOIN cudos_su_student_stakeholder_details stud ON stud.student_usn = c.student_usn
left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE academic_batch_id = "',fy_crclmid,'") cl
on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id = "',fy_crclmid,'" AND stud.academic_batch_id = "',branch_crclmid,'" group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

) A  GROUP BY term_name,iems_courses;');

ELSE


SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,'
 FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference
, CONCAT(round(AVG(map_level),2),'' - </br>( '',FORMAT(',methodStmt,', 2),'' )'') ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_clo_da_attainment) threshold_both_direct_attainment,
AVG(average_clo_da_attainment) average_both_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_clo_da_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_clo_da_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
, tt.hml_wtd_avg_attainment_level AS wtd_avg_attainment_level

from cudos_tier_ii_crs_clo_overall_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
LEFT JOIN cudos_tier_ii_po_direct_attainment tt ON (tt.crs_id = c.crs_id AND tt.po_id = cl.po_id)
where  c.academic_batch_id="',branch_crclmid,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

) A  GROUP BY term_name,iems_courses;');

END IF;


 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;

END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_show_Tier2_Consolidated_CIAPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_show_Tier2_Consolidated_CIAPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_show_Tier2_Consolidated_CIAPOAttainment`(branch_crclmid INT(11), fy_crclmid INT(11))
BEGIN

  DECLARE methodID VARCHAR(15);
  DECLARE cudos_org_config VARCHAR(30);
  DECLARE methodStmt VARCHAR(100);

  SET cudos_org_config = (SELECT value  FROM cudos_org_config where org_config_id = 8);

  SET methodID = (SELECT SUBSTRING_INDEX(cudos_org_config,',', -1));

    IF  methodID = "1"
      THEN
        SET methodStmt = 'average_clo_overall_attainment';
    ELSEIF  methodID = "2"
      THEN
        SET methodStmt = 'threshold_clo_overall_attainment';
    ELSEIF  methodID = "3"
      THEN
        SET methodStmt = 'cudos_map_level_weightage';
    ELSEIF  methodID = "4"
      THEN
        SET methodStmt = 'weighted_threshold_avg';
    ELSEIF  methodID = "5"
      THEN
        SET methodStmt = 'weighted_threshold';
    ELSE
        SET methodStmt = 'average_clo_overall_attainment';
    END IF;

    SET SESSION group_concat_max_len = 50000;
    SELECT
      GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))
    INTO @sql
    FROM
    cudos_po where academic_batch_id = branch_crclmid ;


    IF (@sql is not null) THEN
    SET @sql1 = CONCAT('','

      SELECT term_name,iems_courses,',@sql,' FROM (
      SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,
      po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('', FORMAT(',methodStmt,', 2),''% )'') ATT
      FROM
      (
        select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
        SUM(threshold_direct_attainment) threshold_clo_overall_attainment,
        AVG(average_direct_attainment) average_clo_overall_attainment,
        (w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
        ((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
        (((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
        from cudos_tier_ii_section_clo_ao_attainment c
        left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE academic_batch_id = "',branch_crclmid,'" ) cl
       on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
        left join cudos_map_level_weightage w ON w.map_level=cl.map_level
        join cudos_po p on cl.po_id=p.po_id
        where  c.academic_batch_id="',branch_crclmid,'" AND c.assess_type = 3 AND (c.section_id IS NOT NULL AND c.section_id != 0) group by p.po_id,c.clo_id
      ) B
      left join iems_courses c on B.crs_id=c.crs_id
      left join iems_semester t on t.semester_id=B.semester_id
      GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

      UNION

      SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,
      po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('', FORMAT(',methodStmt,', 2),''% )'') ATT
      FROM
      (
        SELECT stud_att.academic_batch_id, stud_att.semester_id, stud_att.crs_id, p.po_reference, p.po_id, stud_att.clo_id,
        SUM(threshold_direct_attainment) threshold_clo_overall_attainment,
        AVG(average_direct_attainment) average_clo_overall_attainment,
        (w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
        ((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
        (((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
        FROM cudos_tier_ii_student_section_clo_ao_attainment stud_att
        LEFT JOIN cudos_su_student_stakeholder_details stud ON stud_att.student_usn = stud.student_usn
        LEFT JOIN (SELECT DISTINCT academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE academic_batch_id = "',fy_crclmid,'") cl ON stud_att.clo_id=cl.clo_id
        LEFT JOIN cudos_map_level_weightage w ON w.map_level = cl.map_level
        JOIN cudos_po p on cl.po_id=p.po_id
        WHERE stud_att.academic_batch_id = "',fy_crclmid,'" AND stud.academic_batch_id = "',branch_crclmid,'" AND stud_att.assess_type = 3 AND (stud_att.section_id IS NOT NULL AND stud_att.section_id != 0)
        GROUP BY p.po_id, stud_att.clo_id
      ) B
      left join iems_courses c on B.crs_id=c.crs_id
      left join iems_semester t on t.semester_id=B.semester_id
      GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
    ) A  GROUP BY term_name,iems_courses;');

 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;

END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier2_Consolidated_MTEPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_Consolidated_MTEPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier2_Consolidated_MTEPOAttainment`(branch_crclmid INT(11), fy_crclmid INT(11))
BEGIN

  DECLARE methodID VARCHAR(15);
  DECLARE cudos_org_config VARCHAR(30);
  DECLARE methodStmt VARCHAR(100);

  SET cudos_org_config = (SELECT value  FROM cudos_org_config where org_config_id = 8);

  SET methodID = (SELECT SUBSTRING_INDEX(cudos_org_config,',', -1));

    IF  methodID = "1"
      THEN
        SET methodStmt = 'average_clo_overall_attainment';
    ELSEIF  methodID = "2"
      THEN
        SET methodStmt = 'threshold_clo_overall_attainment';
    ELSEIF  methodID = "3"
      THEN
        SET methodStmt = 'cudos_map_level_weightage';
    ELSEIF  methodID = "4"
      THEN
        SET methodStmt = 'weighted_threshold_avg';
    ELSEIF  methodID = "5"
      THEN
        SET methodStmt = 'weighted_threshold';
    ELSE
        SET methodStmt = 'average_clo_overall_attainment';
    END IF;

    SET SESSION group_concat_max_len = 50000;
    SELECT
      GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))
    INTO @sql
    FROM cudos_po where academic_batch_id = branch_crclmid ;


    IF (@sql is not null) THEN
    SET @sql1 = CONCAT('','

      SELECT term_name,iems_courses,',@sql,' FROM (
      SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,
      po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('', FORMAT(',methodStmt,', 2),''% )'') ATT
      FROM
      (
        select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
        SUM(threshold_direct_attainment) threshold_clo_overall_attainment,
        AVG(average_direct_attainment) average_clo_overall_attainment,
        (w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
        ((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
        (((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
        from cudos_tier_ii_section_clo_ao_attainment c
        left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE academic_batch_id = "',branch_crclmid,'" ) cl
       on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
        left join cudos_map_level_weightage w ON w.map_level=cl.map_level
        join cudos_po p on cl.po_id=p.po_id
        where  c.academic_batch_id="',branch_crclmid,'" AND c.assess_type = 3 AND (c.section_id IS NULL OR c.section_id = 0) group by p.po_id,c.clo_id
      ) B
      left join iems_courses c on B.crs_id=c.crs_id
      left join iems_semester t on t.semester_id=B.semester_id
      GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

      UNION

      SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,
      po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('', FORMAT(',methodStmt,', 2),''% )'') ATT
      FROM
      (
        SELECT stud_att.academic_batch_id, stud_att.semester_id, stud_att.crs_id, p.po_reference, p.po_id, stud_att.clo_id,
        SUM(threshold_direct_attainment) threshold_clo_overall_attainment,
        AVG(average_direct_attainment) average_clo_overall_attainment,
        (w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
        ((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
        (((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
        FROM cudos_tier_ii_student_section_clo_ao_attainment stud_att
        LEFT JOIN cudos_su_student_stakeholder_details stud ON stud_att.student_usn = stud.student_usn
        LEFT JOIN (SELECT DISTINCT academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE academic_batch_id = "',fy_crclmid,'") cl ON stud_att.clo_id=cl.clo_id
        LEFT JOIN cudos_map_level_weightage w ON w.map_level = cl.map_level
        JOIN cudos_po p on cl.po_id=p.po_id
        WHERE stud_att.academic_batch_id = "',fy_crclmid,'" AND stud.academic_batch_id = "',branch_crclmid,'" AND stud_att.assess_type = 3 AND (stud_att.section_id IS NULL OR stud_att.section_id = 0)
        GROUP BY p.po_id, stud_att.clo_id
      ) B
      left join iems_courses c on B.crs_id=c.crs_id
      left join iems_semester t on t.semester_id=B.semester_id
      GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
    ) A  GROUP BY term_name,iems_courses;');

     PREPARE stmt FROM @sql1;
     EXECUTE stmt;
     DEALLOCATE PREPARE stmt;

  END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier2_Consolidated_TEEPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_Consolidated_TEEPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier2_Consolidated_TEEPOAttainment`(branch_crclmid INT(11), fy_crclmid INT(11))
BEGIN

  DECLARE methodID VARCHAR(15);
  DECLARE cudos_org_config VARCHAR(30);
  DECLARE methodStmt VARCHAR(100);

  SET cudos_org_config = (SELECT value  FROM cudos_org_config where org_config_id = 8);

  SET methodID = (SELECT SUBSTRING_INDEX(cudos_org_config,',', -1));

    IF  methodID = "1"
      THEN
        SET methodStmt = 'average_tee_direct_attainment';
    ELSEIF  methodID = "2"
      THEN
        SET methodStmt = 'threshold_tee_direct_attainment';
    ELSEIF  methodID = "3"
      THEN
        SET methodStmt = 'cudos_map_level_weightage';
    ELSEIF  methodID = "4"
      THEN
        SET methodStmt = 'weighted_threshold_avg';
    ELSEIF  methodID = "5"
      THEN
        SET methodStmt = 'weighted_threshold';
    ELSE
        SET methodStmt = 'average_tee_direct_attainment';
    END IF;



SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))
INTO @sql
FROM
cudos_po where academic_batch_id = branch_crclmid ;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,CONCAT(round(AVG(map_level),2),'' - </br>( '',FORMAT(',methodStmt,', 2),''% )'') ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_direct_attainment) threshold_tee_direct_attainment,
AVG(average_direct_attainment) average_tee_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_section_clo_ao_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE academic_batch_id = "',branch_crclmid,'") cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',branch_crclmid,'" and c.assess_type = 5 group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

UNION

SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,CONCAT(round(AVG(map_level),2),'' - </br>( '',FORMAT(',methodStmt,', 2),''% )'') ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_direct_attainment) threshold_tee_direct_attainment,
AVG(average_direct_attainment) average_tee_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_student_section_clo_ao_attainment c
LEFT JOIN cudos_su_student_stakeholder_details stud ON c.student_usn = stud.student_usn
left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE academic_batch_id = "',fy_crclmid,'") cl
 on c.clo_id=cl.clo_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id = "',fy_crclmid,'" AND stud.academic_batch_id = "',branch_crclmid,'"  and c.assess_type = 5 group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier2_MTEPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_MTEPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier2_MTEPOAttainment`(crclmID int(11))
BEGIN


SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))
INTO @sql
FROM
cudos_po where academic_batch_id = crclmID ;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,CONCAT(round(AVG(map_level),2),'' - </br>( '',round(SUM(weighted_threshold)/SUM(map_level),2),''% )'') ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_direct_attainment) threshold_tee_direct_attainment,
(average_direct_attainment) average_tee_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_section_clo_ao_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',crclmID,'" and c.assess_type = 3 and c.section_id is null group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_Show_Tier2_TEEPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_TEEPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier2_TEEPOAttainment`(crclmID int(11))
BEGIN


SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))
INTO @sql
FROM
cudos_po where academic_batch_id = crclmID ;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,CONCAT(round(AVG(map_level),2),'' - </br>( '',round(SUM(weighted_threshold)/SUM(map_level),2),''% )'') ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_direct_attainment) threshold_tee_direct_attainment,
(average_direct_attainment) average_tee_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_section_clo_ao_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id  AND c.assess_type = 5
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_tier_1_1_year_course_PO_Attainment_CO_PO_Mapping`
--

DROP PROCEDURE IF EXISTS `cudos_tier_1_1_year_course_PO_Attainment_CO_PO_Mapping`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_tier_1_1_year_course_PO_Attainment_CO_PO_Mapping`(crclmid int(11),courseid int(11),dept_acr text)
BEGIN
SET @sql = NULL;
SET @crclmid = NULL;
SET SESSION group_concat_max_len = 50000;

SELECT
GROUP_CONCAT(CONCAT('MAX(IF(map.po_id = "',p.po_id,'",t.threshold_clo_overall_attainment,0)) AS "',CONCAT('',p.po_reference),'"'))
INTO @sql FROM  cudos_po p where academic_batch_id=crclmid;

SELECT GROUP_CONCAT(CONCAT(' nullif(Round(avg(',concat('`',p.po_reference),'`),2),0) AS "',CONCAT('',p.po_reference),'"'))
INTO @sqlAgg FROM  cudos_po p where academic_batch_id=crclmid;

IF (@sql is not null) THEN
  SET @sql = CONCAT('SELECT cl.clo_id,clo_statement,cl.clo_code as CO, ',@sql,'
    FROM cudos_clo cl
    LEFT JOIN cudos_clo_po_map map ON map.clo_id=cl.clo_id
    LEFT JOIN (

    SELECT B.crs_id, clo_id, FORMAT(SUM(ao_da_average), 2) as ao_da_average,
    average_ao_direct_attainment_level, FORMAT(SUM(ao_da_threshold), 2) as threshold_clo_overall_attainment, 
    FORMAT(SUM(threshold_ao_direct_attainment_level), 2) as threshold_ao_direct_attainment_level
    FROM (
            SELECT crs_id, clo_id, FORMAT(AVG(ao_da_average), 2) as ao_da_average, average_ao_direct_attainment_level,
                FORMAT(AVG(ao_da_threshold)*total_cia_weightage/100, 2) as ao_da_threshold, FORMAT(AVG(threshold_ao_direct_attainment_level)*total_cia_weightage/100, 2) as
                threshold_ao_direct_attainment_level
                FROM (
                    SELECT t.crs_id, t.clo_id, FORMAT(AVG(t.average_ao_direct_attainment), 2) as ao_da_average, 
                        t.average_ao_direct_attainment_level, 
                        FORMAT(AVG(t.threshold_ao_direct_attainment), 2) as ao_da_threshold, 
                        (tier_i_getCrsAttainmentLevel(',courseid,', FORMAT(AVG(t.threshold_ao_direct_attainment), 2))) threshold_ao_direct_attainment_level, total_cia_weightage
                        FROM cudos_tier1_student_section_clo_ao_attainment as t
                        JOIN cudos_assessment_occasions ao ON ao.ao_id=t.ao_id
                        LEFT JOIN cudos_su_student_stakeholder_details sd ON sd.student_usn=t.student_usn 
                        LEFT JOIN cudos_clo as cl ON cl.clo_id = t.clo_id
                        JOIN cudos_course crs ON cl.crs_id = crs.crs_id
                        WHERE t.crs_id = ',courseid,'
                        AND t.section_id IS NOT NULL AND sd.department_acronym IN (',dept_acr,')
                        GROUP BY t.ao_id, t.clo_id) AS A
                        GROUP BY clo_id

                        UNION

                        SELECT t.crs_id, t.clo_id, FORMAT(AVG(t.average_ao_direct_attainment), 2) as ao_da_average, 
                        t.average_ao_direct_attainment_level,
                        FORMAT(AVG(t.threshold_ao_direct_attainment)*total_tee_weightage/100, 2) as ao_da_threshold, 
                        ((tier_i_getCrsAttainmentLevel(',courseid,', FORMAT(AVG(t.threshold_ao_direct_attainment), 2)))*total_tee_weightage/100) 
                        AS threshold_ao_direct_attainment_level
                        FROM cudos_tier1_student_section_clo_ao_attainment as t
                        LEFT JOIN cudos_su_student_stakeholder_details sd ON sd.student_usn=t.student_usn 
                        LEFT JOIN cudos_clo as cl ON cl.clo_id = t.clo_id
                        JOIN cudos_course crs ON t.crs_id = crs.crs_id
                        WHERE t.crs_id = ',courseid,'
                        AND t.assess_type = 5 AND sd.department_acronym IN (',dept_acr,')
                        GROUP BY t.clo_id
                                ) AS B
                                GROUP BY clo_id
    
    ) t ON t.clo_id=map.clo_id
    WHERE cl.crs_id=',courseid,'
    GROUP BY t.clo_id
    ORDER BY LENGTH(cl.clo_code), cl.clo_code');

  SET @sqlAgg = CONCAT('SELECT clo_id,clo_statement,CO,',@sqlAgg,'
   FROM  ( ', @sql , ' ) A GROUP BY clo_id ');

 PREPARE stmt FROM @sqlAgg;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;

END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_tier_2_1_year_course_PO_Attainment_CO_PO_Mapping`
--

DROP PROCEDURE IF EXISTS `cudos_tier_2_1_year_course_PO_Attainment_CO_PO_Mapping`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_tier_2_1_year_course_PO_Attainment_CO_PO_Mapping`(crclmid int(11),courseid int(11),dept_acr text)
BEGIN
SET @sql = NULL;
SET @crclmid = NULL;
SET SESSION group_concat_max_len = 50000;

SELECT
GROUP_CONCAT(CONCAT('MAX(IF(map.po_id = "',p.po_id,'",t.threshold_clo_overall_attainment,0)) AS "',CONCAT('',p.po_reference),'"'))
INTO @sql FROM  cudos_po p where academic_batch_id=crclmid;

SELECT GROUP_CONCAT(CONCAT(' nullif(Round(avg(',concat('`',p.po_reference),'`),2),0) AS "',CONCAT('',p.po_reference),'"'))
INTO @sqlAgg FROM  cudos_po p where academic_batch_id=crclmid;

IF (@sql is not null) THEN
  SET @sql = CONCAT('SELECT cl.clo_id,clo_statement,cl.clo_code as CO, ',@sql,'
    FROM cudos_clo cl
    LEFT JOIN cudos_clo_po_map map ON map.clo_id=cl.clo_id
    LEFT JOIN (

    SELECT B.crs_id, clo_id, FORMAT(SUM(ao_da_average), 2) as ao_da_average,
    FORMAT(SUM(ao_da_threshold), 2) as threshold_clo_overall_attainment, 
    FORMAT(SUM(attainment_level), 2) as attainment_level
    FROM (
            SELECT crs_id, clo_id, FORMAT(AVG(ao_da_average), 2) as ao_da_average,
                FORMAT(AVG(ao_da_threshold)*total_cia_weightage/100, 2) as ao_da_threshold, FORMAT(AVG(attainment_level)*total_cia_weightage/100, 2) as
                attainment_level
                FROM (
                    SELECT t.crs_id, t.clo_id, FORMAT(AVG(t.average_direct_attainment), 2) as ao_da_average, 
                        FORMAT(AVG(t.threshold_direct_attainment), 2) as ao_da_threshold, 
                        (cudos_tier_ii_getAttainmentLevel(',courseid,',"CIA",FORMAT(AVG(t.threshold_direct_attainment), 2))) attainment_level, total_cia_weightage
                        FROM cudos_tier_ii_student_section_clo_ao_attainment as t
                        JOIN cudos_assessment_occasions ao ON ao.ao_id=t.ao_id
                        LEFT JOIN cudos_su_student_stakeholder_details sd ON sd.student_usn=t.student_usn 
                        LEFT JOIN cudos_clo as cl ON cl.clo_id = t.clo_id
                        JOIN cudos_course crs ON cl.crs_id = crs.crs_id
                        WHERE t.crs_id = ',courseid,'
                        AND t.section_id IS NOT NULL AND sd.department_acronym IN (',dept_acr,')
                        GROUP BY t.ao_id, t.clo_id) AS A
                        GROUP BY clo_id

                        UNION

                        SELECT t.crs_id, t.clo_id, FORMAT(AVG(t.average_direct_attainment), 2) as ao_da_average, 
                        FORMAT(AVG(t.threshold_direct_attainment)*total_tee_weightage/100, 2) as ao_da_threshold, 
                        ((cudos_tier_ii_getAttainmentLevel(',courseid,',"TEE",FORMAT(AVG(t.threshold_direct_attainment), 2)))*total_tee_weightage/100) 
                        AS attainment_level
                        FROM cudos_tier_ii_student_section_clo_ao_attainment as t
                        LEFT JOIN cudos_su_student_stakeholder_details sd ON sd.student_usn=t.student_usn 
                        LEFT JOIN cudos_clo as cl ON cl.clo_id = t.clo_id
                        JOIN cudos_course crs ON t.crs_id = crs.crs_id
                        WHERE t.crs_id = ',courseid,'
                        AND t.assess_type = 5 AND sd.department_acronym IN (',dept_acr,')
                        GROUP BY t.clo_id
                    ) AS B
                    GROUP BY clo_id
    ) t ON t.clo_id=map.clo_id
    WHERE cl.crs_id=',courseid,'
    GROUP BY t.clo_id
    ORDER BY LENGTH(cl.clo_code), cl.clo_code');

    SET @sqlAgg = CONCAT('SELECT clo_id,clo_statement,CO,',@sqlAgg,'
        FROM  ( ', @sql , ' ) A GROUP BY clo_id ');        

    PREPARE stmt FROM @sqlAgg;
    EXECUTE stmt;
    DEALLOCATE PREPARE stmt;

END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_tier_2_POAttainment_COPOMapping`
--

DROP PROCEDURE IF EXISTS `cudos_tier_2_POAttainment_COPOMapping`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_tier_2_POAttainment_COPOMapping`(crclmID int(11),courseID int(11))
BEGIN
SET @sql = NULL;
SET @crclmid = NULL;

SET SESSION group_concat_max_len = 50000;
SELECT


GROUP_CONCAT(
  CONCAT(
    'MAX(IF(map.po_reference = ''', po_reference, ''', ',
      'CONCAT(',
        'map.map_level, ''<br/>('', ',
        'FORMAT(t.threshold_clo_da_attainment, 2), ''% - '', ',
        'FORMAT(t.attainment_level, 2), '')''',
      '), NULL)) AS ', po_reference, ''
  )
)

INTO @sql
FROM cudos_po where academic_batch_id = crclmID ;

IF (@sql is not null) THEN
  SET @sql = CONCAT('select map.clo_id,c.crs_code,map.clo_code as CO, ',@sql,'
                     from(
                        select cl.clo_id,cl.clo_code,cl.po_reference,cl.po_id,cl.clo_po,cl.crs_id,
                        map_level as map_level
                        from(
                       select cl.clo_id,p.po_id,cl.clo_code,p.po_reference,concat(cl.clo_id,"-",p.po_id) as clo_po,cl.crs_id
                       from cudos_clo cl
                       join cudos_po p on cl.academic_batch_id = "',crclmID,'" and p.academic_batch_id = "',crclmID,'"
                      )cl
                      left join
                        (
                          select w.map_level,w.map_level_short_form,concat(clo_id,"-",po_id) as clo_po from cudos_clo_po_map
                          left join cudos_map_level_weightage w on w.map_level=clo_po_map.map_level
                          where academic_batch_id = "',crclmID,'"
                        )clp_map
                      on trim(cl.clo_po) = trim(clp_map.clo_po)
                      group by cl.clo_id,cl.po_id,cl.clo_po
                    )map
                      join
                      cudos_course c on c.crs_id = map.crs_id and c.academic_batch_id = "',crclmID,'"
                      left join cudos_tier_ii_crs_clo_overall_attainment t on t.crs_id=c.crs_id and t.clo_id=map.clo_id
                      left join cudos_map_level_weightage w1 ON w1.map_level=map.map_level
                    where c.crs_id ="',courseID,'"
                    group by map.clo_id
                    order by map.clo_id');

PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;
END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_tier_ii_finalize_co_attainment`
--

DROP PROCEDURE IF EXISTS `cudos_tier_ii_finalize_co_attainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_tier_ii_finalize_co_attainment`(crclmid int(11),termid int(11),courseID int(11) , usrid int(11))
BEGIN

DECLARE ciaflag INT;
DECLARE mteflag INT;
DECLARE teeflag INT;
DECLARE ciawt DECIMAL(10,2);
DECLARE mtewt DECIMAL(10,2);
DECLARE teewt DECIMAL(10,2);
DECLARE query_cia VARCHAR(60000);
DECLARE query_mte VARCHAR(60000);
DECLARE query_tee VARCHAR(60000);
DECLARE query_att VARCHAR(60000);
DECLARE query_cia_stud VARCHAR(60000);
DECLARE query_mte_stud VARCHAR(60000);
DECLARE query_tee_stud VARCHAR(60000);
DECLARE query_att_stud VARCHAR(60000);

DECLARE crs_all_co_attainment_query VARCHAR(60000);
DECLARE crs_all_co_student_attainment_query VARCHAR(60000);
DECLARE cond_qpd_type VARCHAR(100);

SELECT value INTO @co_calculation_type FROM cudos_org_config WHERE config='C0_CALCULATION_TYPE';

  DELETE FROM cudos_tier_ii_crs_clo_overall_attainment WHERE academic_batch_id = crclmid AND semester_id = termid	AND crs_id = courseID;

  SET ciaflag = (SELECT cia_flag from cudos_course where crs_id = courseID);

  SET mteflag = (SELECT mte_flag from cudos_course where crs_id = courseID);

  SET teeflag = (SELECT tee_flag from cudos_course where crs_id = courseID);


  SET ciawt = (SELECT total_cia_weightage FROM cudos_course c where crs_id = courseID);

  SET mtewt = (SELECT total_mte_weightage FROM cudos_course c where crs_id = courseID);

  SET teewt = (SELECT total_tee_weightage FROM cudos_course c where crs_id = courseID);

  SET query_cia = CONCAT('SELECT tier2.crs_id, tier2.clo_id,
                          IF( (IF(clo_mte.mte_clo_flag IS NULL, 0, 1) + IF(clo_tee.tee_clo_flag IS NULL, 0, 1)) = 0 ,
                              CAST(AVG(tier2.threshold_clo_da_attainment) AS decimal(10,2)),
                              cast((cast(AVG(tier2.threshold_clo_da_attainment) as decimal(10,2)) * ', ciawt ,')/100 as decimal(10,2)) ) as co_threshold_average,
                          IF( (IF(clo_mte.mte_clo_flag IS NULL, 0, 1) + IF(clo_tee.tee_clo_flag IS NULL, 0, 1)) = 0 ,
                              CAST(AVG(tier2.average_clo_da_attainment) AS decimal(10,2)),
                              cast((cast(AVG(tier2.average_clo_da_attainment) as decimal(10,2)) * ', ciawt ,')/100 as decimal(10,2)) ) as ao_da_average,
                          IF( (IF(clo_mte.mte_clo_flag IS NULL, 0, 1) + IF(clo_tee.tee_clo_flag IS NULL, 0, 1)) = 0 , ROUND(AVG(tier2.attainment_level), 2)
                             ,cast((AVG(tier2.attainment_level)* ', ciawt ,' )/100 as decimal(10,2)) ) as attainment_level,
                          cl.clo_code, cl.clo_statement, CAST(cl.cia_clo_minthreshhold as decimal(10,2)) as cia_clo_minthreshhold ,
                          CAST(cl.mte_clo_minthreshhold as decimal(10,2)) as mte_clo_minthreshhold ,
                          cl.tee_clo_minthreshhold
                          FROM cudos_tier_ii_section_clo_overall_cia_attainment as tier2
                          LEFT JOIN cudos_clo as cl ON cl.clo_id = tier2.clo_id
                          LEFT JOIN ( SELECT tier_2_clo.clo_id, IF(tier_2_clo.clo_id IS NOT NULL, 1, 0) AS "mte_clo_flag"
						                          FROM cudos_tier_ii_section_clo_overall_cia_attainment AS tier_2_clo
						                          WHERE tier_2_clo.crs_id = ', courseID ,'
                                      AND tier_2_clo.semester_id = ', termid ,'
                                      AND tier_2_clo.academic_batch_id = ', crclmid ,'
						                          AND (tier_2_clo.section_id = 0 OR tier_2_clo.section_id IS NULL )
					                          ) clo_mte ON cl.clo_id = clo_mte.clo_id
                          LEFT JOIN ( SELECT tier_2_clo.clo_id, IF(tier_2_clo.clo_id IS NOT NULL, 1, 0) AS "tee_clo_flag"
						                          FROM cudos_tier_ii_section_clo_ao_attainment AS tier_2_clo
						                          WHERE tier_2_clo.crs_id = ', courseID ,'
                                      AND tier_2_clo.semester_id = ', termid ,'
                                      AND tier_2_clo.academic_batch_id = ', crclmid ,'
						                          AND tier_2_clo.assess_type = 5
					                          ) clo_tee ON cl.clo_id = clo_tee.clo_id
                          LEFT JOIN cudos_assessment_occasions as ao ON ao.crs_id = tier2.crs_id
                          WHERE tier2.crs_id = ', courseID ,'
                          AND tier2.semester_id = ', termid ,'
													AND tier2.academic_batch_id = ', crclmid ,'
                          AND ao.mte_flag = 0
                          AND (tier2.section_id != 0 AND tier2.section_id IS NOT NULL)
                          GROUP BY tier2.clo_id');

    SET query_mte = Concat('SELECT tier2.crs_id, tier2.clo_id,
                          IF( (IF(clo_cia.cia_clo_flag IS NULL, 0, 1) + IF(clo_tee.tee_clo_flag IS NULL, 0, 1)) = 0 , cast(AVG(tier2.threshold_clo_da_attainment) as decimal(10,2)), cast(AVG(tier2.threshold_clo_da_attainment)*', mtewt ,'/100 as decimal(10,2)) ) as co_threshold_average,
                          IF( (IF(clo_cia.cia_clo_flag IS NULL, 0, 1) + IF(clo_tee.tee_clo_flag IS NULL, 0, 1)) = 0 , cast(AVG(tier2.average_clo_da_attainment) as decimal(10,2)), cast(AVG(tier2.average_clo_da_attainment)*', mtewt ,'/100 as decimal(10,2)) ) as ao_da_average,
                          IF( (IF(clo_cia.cia_clo_flag IS NULL, 0, 1) + IF(clo_tee.tee_clo_flag IS NULL, 0, 1)) = 0 , ROUND(AVG(tier2.attainment_level), 2), cast(ROUND((AVG(tier2.attainment_level)* ', mtewt ,' )/100, 2) as decimal(10,2)) ) as attainment_level,
													cl.clo_code, cl.clo_statement, CAST(cl.cia_clo_minthreshhold as decimal(10,2)) as cia_clo_minthreshhold ,
													CAST(cl.mte_clo_minthreshhold as decimal(10,2)) as mte_clo_minthreshhold ,
													cl.tee_clo_minthreshhold
													FROM cudos_tier_ii_section_clo_overall_cia_attainment as tier2
													LEFT JOIN cudos_clo as cl ON cl.clo_id = tier2.clo_id
                          LEFT JOIN ( SELECT tier_1_clo.clo_id, IF(tier_1_clo.clo_id IS NOT NULL, 1, 0) AS "cia_clo_flag"
			                              	FROM cudos_tier_ii_section_clo_overall_cia_attainment AS tier_1_clo
				                              WHERE tier_1_clo.crs_id = ', courseID ,'
				                              AND tier_1_clo.semester_id = ', termid ,'
                                      AND tier_1_clo.academic_batch_id = ', crclmid ,'
				                              AND (tier_1_clo.section_id != 0 AND tier_1_clo.section_id IS NOT NULL )
			                              ) clo_cia ON cl.clo_id = clo_cia.clo_id
		                    	LEFT JOIN ( SELECT tier_1_clo.clo_id, IF(tier_1_clo.clo_id IS NOT NULL, 1, 0) AS "tee_clo_flag"
						                          FROM cudos_tier_ii_section_clo_ao_attainment AS tier_1_clo
					                          	WHERE tier_1_clo.crs_id = ', courseID ,'
				                              AND tier_1_clo.semester_id = ', termid ,'
                                      AND tier_1_clo.academic_batch_id = ', crclmid ,'
						                          AND tier_1_clo.assess_type = 5
					                          ) clo_tee ON cl.clo_id = clo_tee.clo_id
													LEFT JOIN cudos_assessment_occasions as ao ON ao.crs_id = tier2.crs_id
                          WHERE tier2.crs_id = ', courseID ,'
													AND tier2.semester_id = ', termid ,'
													AND tier2.academic_batch_id = ', crclmid ,'
													AND ao.mte_flag = 1
                          AND (tier2.section_id = 0 OR tier2.section_id IS NULL)
													group by tier2.clo_id ');

  SET query_tee = Concat('SELECT att.crs_id, att.clo_id,
                          IF( (IF(clo_cia.cia_clo_flag IS NULL, 0, 1) + IF(clo_mte.mte_clo_flag IS NULL, 0, 1)) = 0 , cast(AVG(att.threshold_direct_attainment) as decimal(10,2)), cast(AVG(att.threshold_direct_attainment)*', teewt ,'/100 as decimal(10,2)) ) as co_threshold_average,
                          IF( (IF(clo_cia.cia_clo_flag IS NULL, 0, 1) + IF(clo_mte.mte_clo_flag IS NULL, 0, 1)) = 0 , cast(AVG(att.average_direct_attainment) as decimal(10,2)), cast(AVG(att.average_direct_attainment)*', teewt ,'/100 as decimal(10,2)) ) as ao_da_average,
                          IF( (IF(clo_cia.cia_clo_flag IS NULL, 0, 1) + IF(clo_mte.mte_clo_flag IS NULL, 0, 1)) = 0 , ROUND(AVG(att.attainment_level), 2) , cast(ROUND((AVG(att.attainment_level)* ', teewt ,')/100 , 2) as decimal(10,2)) ) as attainment_level,
													cl.clo_code, cl.clo_statement,CAST(cl.cia_clo_minthreshhold as decimal(10,2)) as cia_clo_minthreshhold ,
													CAST(cl.mte_clo_minthreshhold as decimal(10,2)) as mte_clo_minthreshhold ,
													cl.tee_clo_minthreshhold
													FROM cudos_tier_ii_section_clo_ao_attainment as att
													LEFT JOIN cudos_clo as cl ON cl.clo_id = att.clo_id
                          LEFT JOIN ( SELECT tier_1_clo.clo_id, IF(tier_1_clo.clo_id IS NOT NULL, 1, 0) AS "cia_clo_flag"
                                      FROM cudos_tier_ii_section_clo_overall_cia_attainment AS tier_1_clo
						                          WHERE tier_1_clo.crs_id = ', courseID ,'
						                          AND tier_1_clo.semester_id = ', termid ,'
						                          AND tier_1_clo.academic_batch_id = ', crclmid ,'
						                          AND (tier_1_clo.section_id != 0 OR tier_1_clo.section_id IS NOT NULL )
					                          ) clo_cia ON cl.clo_id = clo_cia.clo_id
			                    LEFT JOIN ( SELECT tier_1_clo.clo_id, IF(tier_1_clo.clo_id IS NOT NULL, 1, 0) AS "mte_clo_flag"
						                          FROM cudos_tier_ii_section_clo_overall_cia_attainment AS tier_1_clo
					                          	WHERE tier_1_clo.crs_id = ', courseID ,'
						                          AND tier_1_clo.semester_id = ', termid ,'
                                      AND tier_1_clo.academic_batch_id = ', crclmid ,'
						                          AND (tier_1_clo.section_id = 0 OR tier_1_clo.section_id IS NULL )
					                          ) clo_mte ON cl.clo_id = clo_mte.clo_id
                          WHERE att.crs_id = ', courseID ,'
													AND att.semester_id = ', termid ,'
													AND att.academic_batch_id = ', crclmid ,'
													AND att.assess_type = 5
													group by att.clo_id ');

  IF(ciaflag = 1 and mteflag = 1 and teeflag = 1) THEN
      SET @cond_qpd_type = '3,5';
      SET query_att = Concat(query_cia ,' UNION ALL  ', query_mte ,'  UNION ALL  ', query_tee);
  ELSEIF(ciaflag = 1 and mteflag = 1 and teeflag = 0) THEN
      SET @cond_qpd_type = '3';
      SET query_att = Concat(query_cia ,' UNION ALL  ', query_mte);
  ELSEIF (ciaflag = 1 and teeflag = 1 and mteflag = 0) THEN
      SET @cond_qpd_type = '3,5';
      SET query_att = Concat(query_cia ,' UNION ALL  ', query_tee);
  ELSEIF( mteflag = 1 and teeflag = 1 and ciaflag = 0) THEN
      SET @cond_qpd_type = '3,5';
      SET query_att = Concat(query_mte ,' UNION ALL  ', query_tee);
  ELSEIF(ciaflag = 1 and mteflag = 0 and teeflag = 0) THEN
      SET @cond_qpd_type = '3';
      SET query_att = Concat(query_cia);
  ELSEIF(ciaflag = 0 and mteflag = 1 and teeflag = 0) THEN
      SET @cond_qpd_type = '3';
      SET query_att = Concat(query_mte);
  ELSEIF(ciaflag = 0 and mteflag = 0 and teeflag = 1) THEN
      SET @cond_qpd_type = '5';
      SET query_att = Concat(query_tee);
  END IF;

  IF(@co_calculation_type=3)THEN
    SET @crs_all_co_attainment_query = Concat('INSERT INTO cudos_tier_ii_crs_clo_overall_attainment( academic_batch_id , semester_id , crs_id , clo_id , ia_percentage , overall_attainment , threshold_clo_da_attainment , average_clo_da_attainment , attainment_level ,created_by , created_date , modified_by ,modified_date)
      SELECT academic_batch_id, semester_id, crs_id, clo_id,
        FORMAT((SUM(StudentAboveThreshhold)*100)/SUM(totalStudentCount),2),
        FORMAT(AVG(Average_Attainment), 2),
        FORMAT((SUM(StudentAboveThreshhold)*100)/SUM(totalStudentCount),2),
        FORMAT(AVG(Average_Attainment), 2),
        cudos_tier_ii_getAttainmentLevel(', courseID ,', "CIA", FORMAT((SUM(StudentAboveThreshhold)*100)/SUM(totalStudentCount),2)) as attainment_level,
        ', usrid ,' , "', curdate() ,'" , ', usrid,'  ,"', curdate() ,'"
      FROM
      (
      SELECT student_usn, qd.academic_batch_id, qd.semester_id, qd.crs_id, clo_id,
        ((SUM(secured_marks)*100)/SUM(q.mapped_marks)) Average_Attainment,
        CASE WHEN FORMAT((SUM(secured_marks)*100)/SUM(q.mapped_marks),2)>=cia_target_percentage THEN 1 ELSE 0 end StudentAboveThreshhold,
        1 as totalStudentCount
      FROM cudos_student_assessment s
      LEFT JOIN cudos_qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id
      LEFT JOIN cudos_clo c ON c.clo_id=q.actual_mapped_id
      LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
      LEFT JOIN cudos_qp_unit_definition qpu ON qpm.qp_unitd_id=qpu.qpd_unitd_id
      LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id=qd.qpd_id
      LEFT JOIN (SELECT cia_target_percentage FROM cudos_attainment_level_course WHERE crs_id = ', courseID ,') alc ON 1
      WHERE entity_id = 11 AND qd.crs_id = ', courseID ,'
      AND secured_marks IS NOT NULL
      AND student_usn=s.student_usn
      AND qd.qpd_type in (', @cond_qpd_type ,')
      GROUP BY student_usn, c.clo_id
      ) A GROUP BY clo_id');
      ELSEIF(@co_calculation_type=4)THEN
  SET @crs_all_co_attainment_query = Concat('
      INSERT INTO cudos_tier_ii_crs_clo_overall_attainment( academic_batch_id , semester_id ,
    crs_id , clo_id , ia_percentage , overall_attainment , threshold_clo_da_attainment , average_clo_da_attainment , attainment_level ,created_by , created_date , modified_by ,modified_date)
        SELECT academic_batch_id,semester_id,crs_id, clo_id,co_average_da,co_average_da,
        ROUND(SUM(
        CASE
                WHEN qpd_type = 3 THEN co_threshold_average * (total_cia_weightage/100)
                WHEN qpd_type = 5 THEN co_threshold_average * (total_tee_weightage/100) ELSE 0 END ), 2)  AS co_threshold_average,
        ROUND(SUM(
        CASE
                WHEN qpd_type = 3 THEN co_threshold_average * (total_cia_weightage/100)
                WHEN qpd_type = 5 THEN co_threshold_average * (total_tee_weightage/100)
                ELSE 0
        END
        ), 2) AS co_threshold_average,

         ROUND(SUM(
        CASE
                WHEN qpd_type = 3 THEN attainment_level * (total_cia_weightage/100)
                WHEN qpd_type = 5 THEN attainment_level * (total_tee_weightage/100) ELSE 0 END ), 2) AS attainment_level ,
          ', usrid ,' , "', curdate() ,'" , ', usrid,'  ,"', curdate() ,'"
         FROM( SELECT academic_batch_id,semester_id,crs_id, clo_id, clo_code,clo_statement, cia_clo_minthreshhold,tee_clo_minthreshhold,qpd_type,
         FORMAT(AVG(Average_Attainment), 2) co_average_da, FORMAT((SUM(StudentAboveThreshhold)*100)/SUM(totalStudentCount),2)
         co_threshold_average,
         FORMAT(FORMAT((SUM(StudentAboveThreshhold)*100)/SUM(totalStudentCount),2) * (cia_clo_minthreshhold/100),2) cia_after_weightage, cudos_tier_ii_getAttainmentLevel(', courseID ,', "CIA", FORMAT((SUM(StudentAboveThreshhold)*100)/SUM(totalStudentCount),2)) attainment_level,
          total_cia_weightage,total_tee_weightage
         FROM (
          SELECT student_usn, qd.academic_batch_id, qd.semester_id, qd.crs_id,qd.qpd_type, clo_id, clo_code, clo_statement, cia_target_percentage, cia_clo_minthreshhold,tee_clo_minthreshhold,
          ((SUM(secured_marks)*100)/SUM(q.mapped_marks)) Average_Attainment,
          CASE WHEN FORMAT((SUM(secured_marks)*100)/SUM(q.mapped_marks),2)>=cia_clo_minthreshhold THEN 1 ELSE 0 end StudentAboveThreshhold, 1 as totalStudentCount,total_cia_weightage,total_tee_weightage
          FROM cudos_student_assessment s
          LEFT JOIN cudos_qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id
          LEFT JOIN cudos_clo c ON c.clo_id=q.actual_mapped_id
          LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
          LEFT JOIN cudos_qp_unit_definition qpu ON qpm.qp_unitd_id=qpu.qpd_unitd_id
          LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id=qd.qpd_id
          LEFT JOIN cudos_attainment_level_course alc ON alc.crs_id=c.crs_id
          LEFT JOIN cudos_course crs ON crs.crs_id=c.crs_id
          WHERE entity_id = 11 AND qd.crs_id = ', courseID ,'
          AND secured_marks IS NOT NULL AND student_usn=s.student_usn
          AND qd.qpd_type in (', @cond_qpd_type ,') GROUP BY student_usn, c.clo_id,qd.qpd_type )
           A GROUP BY clo_id,qpd_type ORDER BY qpd_type,clo_code )
           B GROUP BY clo_id');

  ELSE
  SET @crs_all_co_attainment_query = Concat('INSERT INTO cudos_tier_ii_crs_clo_overall_attainment( academic_batch_id , semester_id , crs_id , clo_id , ia_percentage , overall_attainment , threshold_clo_da_attainment , average_clo_da_attainment , attainment_level ,created_by , created_date , modified_by ,modified_date)
      SELECT ', crclmid ,', ', termid ,' , crs_id, clo_id  ,cast(SUM(co_threshold_average) as decimal(10,2)) as co_threshold_average,
      cast(SUM(ao_da_average) as decimal(10,2)) as ao_da_average , cast(SUM(co_threshold_average) as decimal(10,2)) as co_threshold_average,
      cast(SUM(ao_da_average) as decimal(10,2)) as ao_da_average , cast(SUM(attainment_level) as decimal(10,2)) as attainment_level, ', usrid ,' , "', curdate() ,'" , ', usrid,'  ,"', curdate() ,'"
      FROM( ', query_att ,' 	)s  GROUP BY s.clo_id');
  END IF;

   PREPARE stmt1 FROM @crs_all_co_attainment_query;

   EXECUTE stmt1;

   DELETE FROM cudos_tier_ii_student_crs_clo_overall_attainment where crs_id = courseID;

   SET query_cia_stud  = Concat('SELECT tier1.academic_batch_id , tier1.semester_id ,tier1.crs_id,  student_name ,student_usn ,tier1.clo_id,
    cast((AVG(tier1.threshold_ao_direct_attainment)) as decimal(10,2)) as co_threshold_average,
    cast((AVG(tier1.average_ao_direct_attainment)) as decimal(10,2)) ao_da_average,
    cast((AVG(tier1.threshold_ao_direct_attainment)*  ', ciawt ,'  /100)as decimal(10,2)) as co_threshold_average_weightage,
    cast((AVG(tier1.average_ao_direct_attainment)* ', ciawt ,'  /100)as decimal(10,2)) ao_da_average_weightage,
    cast((AVG(tier1.attainment_level)* ', ciawt ,'  /100) as decimal(10,2)) as attainment_level
													FROM cudos_tier_ii_student_section_clo_overall_cia_attainment as tier1
													LEFT JOIN cudos_clo as cl ON cl.clo_id = tier1.clo_id
													LEFT JOIN cudos_assessment_occasions as ao ON ao.crs_id = tier1.crs_id
                                                    WHERE tier1.crs_id = ', courseID ,'
													AND tier1.semester_id = ', termid ,'
													AND tier1.academic_batch_id = ', crclmid ,'
                                                    AND tier1.section_id IS NOT NULL
													AND ao.mte_flag = 0
													group by  tier1.student_usn  , tier1.clo_id');

  SET query_mte_stud  = Concat('SELECT tier1.academic_batch_id , tier1.semester_id ,tier1.crs_id,  student_name ,student_usn ,tier1.clo_id,
    cast((AVG(tier1.threshold_ao_direct_attainment)) as decimal(10,2)) as co_threshold_average,
    cast((AVG(tier1.average_ao_direct_attainment)) as decimal(10,2)) ao_da_average,
    cast((AVG(tier1.threshold_ao_direct_attainment)*  ', mtewt ,'  /100)as decimal(10,2)) as co_threshold_average_weightage,
    cast((AVG(tier1.average_ao_direct_attainment)* ', mtewt ,'  /100)as decimal(10,2)) ao_da_average_weightage,
    cast((AVG(tier1.attainment_level)* ', mtewt ,'  /100) as decimal(10,2)) as attainment_level
													FROM cudos_tier_ii_student_section_clo_overall_cia_attainment as tier1
													LEFT JOIN cudos_clo as cl ON cl.clo_id = tier1.clo_id
													LEFT JOIN cudos_assessment_occasions as ao ON ao.crs_id = tier1.crs_id
                                                    WHERE tier1.crs_id = ', courseID ,'
													AND tier1.semester_id = ', termid ,'
													AND tier1.academic_batch_id = ', crclmid ,'
                                                    AND tier1.section_id IS NULL
													AND ao.mte_flag = 1
													group by  tier1.student_usn  , tier1.clo_id');

  SET query_tee_stud = Concat('SELECT att.academic_batch_id , att.semester_id , att.crs_id,  student_name ,student_usn  ,att.clo_id,
    cast((AVG(att.threshold_direct_attainment))as decimal(10,2)) as co_threshold_average,
    cast((AVG(att.average_direct_attainment))as decimal(10,2)) as ao_da_average,
    cast((AVG(att.threshold_direct_attainment)* ', teewt ,' /100)as decimal(10,2)) as co_threshold_average_weightage,
    cast((AVG(att.average_direct_attainment)* ', teewt ,' /100)as decimal(10,2)) as ao_da_average_weightage,
    cast((AVG(att.attainment_level)* ', teewt ,'  /100) as decimal(10,2)) as attainment_level
													FROM cudos_tier_ii_student_section_clo_ao_attainment as att
													LEFT JOIN cudos_clo as cl ON cl.clo_id = att.clo_id
                                                    WHERE att.crs_id = ', courseID ,'
													AND att.semester_id = ', termid ,'
													AND att.academic_batch_id = ', crclmid ,'
													AND att.assess_type = 5
													group by att.student_usn ,att.clo_id');

  IF(ciaflag = 1 and mteflag = 1 and teeflag = 1) THEN
      SET query_att_stud = Concat(query_cia_stud ,' UNION ALL  ', query_mte_stud ,'  UNION ALL  ', query_tee_stud);
  ELSEIF(ciaflag = 1 and mteflag = 1 and teeflag = 0) THEN
      SET query_att_stud = Concat(query_cia_stud ,' UNION ALL  ', query_mte_stud);
  ELSEIF (ciaflag = 1 and teeflag = 1 and mteflag = 0) THEN
      SET query_att_stud = Concat(query_cia_stud ,' UNION ALL  ', query_tee_stud);
  ELSEIF( mteflag = 1 and teeflag = 1 and ciaflag = 0) THEN
      SET query_att_stud = Concat(query_mte_stud ,' UNION ALL  ', query_tee_stud);
  ELSEIF(ciaflag = 1 and mteflag = 0 and teeflag = 0) THEN
      SET query_att_stud = Concat(query_cia_stud);
  ELSEIF(ciaflag = 0 and mteflag = 1 and teeflag = 0) THEN
      SET query_att_stud = Concat(query_mte_stud);
  ELSEIF(ciaflag = 0 and mteflag = 0 and teeflag = 1) THEN
      SET query_att_stud = Concat(query_tee_stud);
  END IF;

  IF(@co_calculation_type=3)THEN
    SET @crs_all_co_student_attainment_query = Concat('INSERT INTO cudos_tier_ii_student_crs_clo_overall_attainment( academic_batch_id , semester_id , crs_id , student_name ,student_usn ,clo_id,
        threshold_clo_da_attainment , average_clo_da_attainment ,  crs_da_weightage , crs_ia_weightage , attainment_level
        ,created_by , created_date , modified_by , modified_date)
        SELECT qd.academic_batch_id, qd.semester_id, qd.crs_id, student_name, student_usn, clo_id,
          IF((SUM(secured_marks)/SUM(q.mapped_marks))*100>=cia_target_percentage,100,0),
          FORMAT((SUM(secured_marks)/SUM(q.mapped_marks))*100, 2),
          IF((SUM(secured_marks)/SUM(q.mapped_marks))*100>=cia_target_percentage,100,0),
          FORMAT((SUM(secured_marks)/SUM(q.mapped_marks))*100, 2),
          cudos_tier_ii_getAttainmentLevel(', courseID ,', "CIA", FORMAT((SUM(secured_marks)/SUM(q.mapped_marks))*100, 2)) as attainment_level,
          ', usrid ,' , "', curdate() ,'" , ', usrid,'  ,"', curdate() ,'"
        FROM cudos_student_assessment s
        LEFT JOIN cudos_qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id
        LEFT JOIN cudos_clo c ON c.clo_id=q.actual_mapped_id
        LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
        LEFT JOIN cudos_qp_unit_definition qpu ON qpm.qp_unitd_id=qpu.qpd_unitd_id
        LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id=qd.qpd_id
        LEFT JOIN (SELECT cia_target_percentage FROM cudos_attainment_level_course WHERE crs_id = ', courseID ,') alc ON 1
        WHERE entity_id=11 AND qd.crs_id=', courseID ,'
        AND secured_marks IS NOT NULL
        AND student_usn=s.student_usn
        AND qd.qpd_type IN (', @cond_qpd_type ,')
        GROUP BY student_usn,c.clo_id');
  ELSE
    SET @crs_all_co_student_attainment_query = Concat('INSERT INTO cudos_tier_ii_student_crs_clo_overall_attainment( academic_batch_id , semester_id , crs_id , student_name ,student_usn ,clo_id,
      threshold_clo_da_attainment , average_clo_da_attainment ,  crs_da_weightage , crs_ia_weightage , attainment_level
      ,created_by , created_date , modified_by , modified_date)
      SELECT ', crclmid ,', ', termid ,' , crs_id, student_name ,student_usn , clo_id  ,
      cast((AVG(co_threshold_average)) as decimal(10,2)) as co_threshold_average,
      cast((AVG(ao_da_average)) as decimal(10,2)) as ao_da_average ,
      cast((SUM(co_threshold_average_weightage)) as decimal(10,2)) as co_threshold_average
      ,cast((SUM(ao_da_average_weightage)) as decimal(10,2)) as ao_da_average ,
      cast((SUM(attainment_level)) as decimal(10,2)) as attainment_level, ', usrid ,' , "', curdate() ,'" , ', usrid,'  ,"', curdate() ,'"
      FROM( ', query_att_stud ,' 	)s  GROUP BY s.student_usn , s.clo_id');
  END IF;

   PREPARE stmt2 FROM @crs_all_co_student_attainment_query;

   EXECUTE stmt2;

  UPDATE cudos_course SET crs_attainment_finalize_flag = 1 WHERE crs_id = courseID;

  CALL Save_Tier2_POAttainment(crclmid , termid , courseID , NULL);


  CALL Save_Tier_ii_StudentPOAttainment(crclmid , termid , courseID , NULL);


END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_tier_ii_getDirectIndirectPOAttaintmentDataFromCO`
--

DROP PROCEDURE IF EXISTS `cudos_tier_ii_getDirectIndirectPOAttaintmentDataFromCO`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_tier_ii_getDirectIndirectPOAttaintmentDataFromCO`(crclmID int(11),termID varchar(100), onlyCoreCourses boolean,directPercentage int(11),indirectPercentage int(11),surveyList varchar(100),surveyPercentage varchar(100),finializePO boolean, activityType varchar(100))
BEGIN

DECLARE survey_ID int;
DECLARE survey_percent int;
DECLARE su_act_type int;

CREATE TABLE poInDirectSurvey (surveyID int,surveyPercentage int, activityType int);


        SET @Occurrences = LENGTH(surveyList) - LENGTH(REPLACE(surveyList, ',', ''));
        myloop: WHILE (@Occurrences > 0)
        DO 
            SET survey_ID = SUBSTRING_INDEX(surveyList, ',', 1);
            SET survey_percent = SUBSTRING_INDEX(surveyPercentage, ',', 1);
            SET su_act_type = SUBSTRING_INDEX(activityType, ',', 1);
            IF (survey_ID != '') THEN
                  
                INSERT INTO poInDirectSurvey
                SELECT survey_ID,survey_percent, su_act_type;
            ELSE
                LEAVE myloop;
            END IF;
            SET @Occurrences = LENGTH(surveyList) - LENGTH(REPLACE(surveyList, ',', ''));
            IF (@occurrences = 0) THEN
                LEAVE myloop;
            END IF;
            SET surveyList = SUBSTRING(surveyList,LENGTH(SUBSTRING_INDEX(surveyList, ',', 1))+2);
            SET surveyPercentage = SUBSTRING(surveyPercentage,LENGTH(SUBSTRING_INDEX(surveyPercentage, ',', 1))+2);
            SET activityType = SUBSTRING(activityType,LENGTH(SUBSTRING_INDEX(activityType, ',', 1))+2);

        END WHILE;

  

IF(finializePO=0) THEN


SELECT p.po_id,p.po_reference, FORMAT(poDirect, 2) totalDirectAttaintment
, FORMAT(COALESCE(poDirect_level, 0.00), 2) AS po_direct_attainment_level, directPercentage ,
COALESCE(FORMAT((poDirect*directPercentage)/100, 2), 0.00)  directAttaintment,
COALESCE(FORMAT((poDirect_level*directPercentage)/100, 2), 0.00)  directAttaintment_level,
FORMAT(COALESCE(indirectPo, 0.00), 2) totalIndirectAttaintment,indirectPercentage,
COALESCE(FORMAT((indirectPo*indirectPercentage)/100, 2), 0.00)  indirectAttaintment,
COALESCE(FORMAT((indirectPo_level*indirectPercentage)/100, 2), 0.00)  indirectAttaintment_level,
FORMAT(COALESCE(indirectPo_level, 0.00), 2) AS po_indirect_attainment_level,
COALESCE(FORMAT((average_score*indirectPercentage)/100, 2), 0.00) average_score,
FORMAT(COALESCE(average_score, 0.00), 2) AS po_average_score,
Sum(COALESCE(FORMAT((poDirect*directPercentage)/100, 2), 0.00) + FORMAT((COALESCE(indirectPo, 0.00)*COALESCE(indirectPercentage, 0.00))/100, 2)) Attaintment,
Sum(COALESCE(FORMAT((poDirect_level*directPercentage)/100, 2), 0.00) + FORMAT((COALESCE(indirectPo_level, 0.00)*COALESCE(indirectPercentage, 0.00))/100, 2)) Attaintment_level,
Sum(COALESCE(FORMAT((poDirect_level*directPercentage)/100, 2), 0.00) + FORMAT((COALESCE(average_score, 0.00)*COALESCE(indirectPercentage, 0.00))/100, 2)) Attaintment_average_score


FROM (

SELECT po_id,SUM(poDirect) poDirect,SUM(poDirect_level) poDirect_level,SUM(indirectPo) indirectPo,SUM(indirectPo_level) indirectPo_level, SUM(average_score) average_score
FROM
(
SELECT po_id,0 poDirect,0 poDirect_level, 0 indirectPo,0 indirectPo_level, 0 average_score FROM cudos_po WHERE academic_batch_id=crclmID

UNION ALL

SELECT actual_id,0 poDirect,0 poDirect_level,SUM((ia_percentage*pid.surveyPercentage)/100) indirectPo,
SUM((attainment_level*pid.surveyPercentage)/100) indirectPo_level, SUM((average_score*pid.surveyPercentage)/100) average_score from cudos_indirect_attainment id
 JOIN poInDirectSurvey pid ON id.survey_id=pid.surveyID WHERE id.academic_batch_id=crclmID AND pid.activityType=0 group by actual_id

UNION ALL

SELECT po_id,0 poDirect,0 poDirect_level,SUM((po_rubrics_attainment*pid.surveyPercentage)/100) indirectPo,0 indirectPo_level, 0 average_score from cudos_po_rubrics_direct_attainment id
 JOIN poInDirectSurvey pid ON id.po_extca_id=pid.surveyID WHERE id.academic_batch_id=crclmID AND 
 FIND_IN_SET(semester_id,COALESCE(termID,semester_id)) AND pid.activityType=1 group by po_id

UNION ALL

SELECT po_id,AVG(poDirect) poDirect,AVG(poDirect_level) poDirect_level,indirectPo,indirectPo_level, average_score
FROM
(
SELECT crs_id, po_id,AVG(threshold_po_direct_attainment) poDirect,AVG(threshold_po_attainment_level) poDirect_level,0 indirectPo,0 indirectPo_level, 0 average_score
FROM cudos_tier_ii_po_direct_attainment
WHERE academic_batch_id=crclmID AND FIND_IN_SET(semester_id,COALESCE(termID,semester_id))
GROUP BY po_id,crs_id
) B GROUP BY po_id


) A GROUP BY po_id

 ) R LEFT JOIN cudos_po p on R.po_id=p.po_id Group by R.po_id;
END IF;



IF(finializePO=1) THEN

    DELETE FROM cudos_tier_ii_po_overall_attainment WHERE academic_batch_id=crclmID;

    INSERT INTO cudos_tier_ii_po_overall_attainment( academic_batch_id, po_id, da_weightage, ia_weightage, da_percentage,
     ia_percentage, overall_attainment, attainment_level,  created_date)

	SELECT crclmID,p.po_id,directPercentage,indirectPercentage,
    COALESCE(FORMAT((poDirect*directPercentage)/100, 2), 0.00)  directAttaintment,
  	COALESCE(FORMAT((indirectPo*indirectPercentage)/100, 2), 0.00)  indirectAttaintment,
		Sum(COALESCE(FORMAT((poDirect*directPercentage)/100, 2), 0.00) + FORMAT((COALESCE(indirectPo, 0.00)*COALESCE(indirectPercentage, 0.00))/100, 2)) Attaintment,
		Sum(COALESCE(FORMAT((poDirect_level*directPercentage)/100, 2), 0.00) + FORMAT((COALESCE(indirectPo_level, 0.00)*COALESCE(indirectPercentage, 0.00))/100, 2)) Attaintment_level,
    curdate()

		FROM (

		SELECT po_id,SUM(poDirect) poDirect,SUM(poDirect_level) poDirect_level,SUM(indirectPo) indirectPo,SUM(indirectPo_level) indirectPo_level
		FROM
		(
		SELECT po_id,0 poDirect,0 poDirect_level, 0 indirectPo,0 indirectPo_level FROM cudos_po WHERE academic_batch_id=crclmID

		UNION ALL

		SELECT actual_id,0 poDirect,0 poDirect_level,SUM((ia_percentage*surveyPercentage)/100) indirectPo,
		SUM((attainment_level*surveyPercentage)/100) indirectPo_level from cudos_indirect_attainment id
		 JOIN poInDirectSurvey pid ON id.survey_id=pid.surveyID WHERE id.academic_batch_id=crclmID group by actual_id

    UNION ALL

    SELECT po_id,0 poDirect,0 poDirect_level,SUM((po_rubrics_attainment*surveyPercentage)/100) indirectPo,
    0 indirectPo_level from cudos_po_rubrics_direct_attainment id
    JOIN poInDirectSurvey pid ON id.po_extca_id=pid.surveyID WHERE id.academic_batch_id=crclmID AND 
    FIND_IN_SET(semester_id,COALESCE(termID,semester_id)) AND pid.activityType=1 group by po_id

		UNION ALL


		SELECT po_id,AVG(poDirect) poDirect,AVG(poDirect_level) poDirect,indirectPo,indirectPo_level
		FROM
		(
		SELECT crs_id, po_id,AVG(threshold_po_direct_attainment) poDirect,AVG(threshold_po_attainment_level) poDirect_level,0 indirectPo,0 indirectPo_level
		FROM cudos_tier_ii_po_direct_attainment
		WHERE academic_batch_id=crclmID AND FIND_IN_SET(semester_id,COALESCE(termID,semester_id))
		GROUP BY po_id,crs_id
		) B GROUP BY po_id


		) A GROUP BY po_id

		) R LEFT JOIN cudos_po p on R.po_id=p.po_id Group by R.po_id;

END IF;

  DROP TABLE poInDirectSurvey;


END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

-- Definition of procedure `cudos_updateQPWeightageDistribution`
--

DROP PROCEDURE IF EXISTS `cudos_updateQPWeightageDistribution`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_updateQPWeightageDistribution`(main_qp_id int(11))
BEGIN

DECLARE weightage_type varchar(20);
SELECT value FROM org_config o where config='QP_WEIGHTAGE_TYPE' INTO weightage_type;


IF weightage_type='HUNDRED%' THEN

      UPDATE cudos_qp_mapping_definition q
      LEFT JOIN cudos_qp_mainquestion_definition qm on q.qp_mq_id=qm.qp_mq_id
      LEFT JOIN cudos_qp_unit_definition qpu  on qpu.qpd_unitd_id=qm.qp_unitd_id
      LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
      SET q.mapped_marks=qm.qp_subq_marks,
      q.mapped_percentage=100  WHERE q.qp_mq_id=main_qp_id;

ELSE
    
    Update cudos_qp_mapping_definition q
       JOIN (

               SELECT qm.qp_mq_id,qp_subq_marks/count(actual_mapped_id) marks,100/count(actual_mapped_id) mappedperc FROM cudos_qp_mapping_definition q
               LEFT JOIN cudos_qp_mainquestion_definition qm on q.qp_mq_id=qm.qp_mq_id
               LEFT JOIN cudos_qp_unit_definition qpu  on qpu.qpd_unitd_id=qm.qp_unitd_id
               LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
                WHERE q.qp_mq_id=main_qp_id and entity_id=11 group by qm.qp_mq_id  ) A On A.qp_mq_id=q.qp_mq_id and q.entity_id=11

    SET mapped_percentage=A.mappedperc,mapped_marks=A.marks;

    IF weightage_type='EQUAL%' THEN
             
           Update cudos_qp_mapping_definition q
           JOIN (

               SELECT qm.qp_mq_id,qp_subq_marks/count(actual_mapped_id) marks,100/count(actual_mapped_id) mappedperc FROM cudos_qp_mapping_definition q
               LEFT JOIN cudos_qp_mainquestion_definition qm on q.qp_mq_id=qm.qp_mq_id
               LEFT JOIN cudos_qp_unit_definition qpu  on qpu.qpd_unitd_id=qm.qp_unitd_id
               LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
                WHERE q.qp_mq_id=main_qp_id and entity_id=6 group by qm.qp_mq_id  ) A On A.qp_mq_id=q.qp_mq_id and q.entity_id=6

            SET mapped_percentage=A.mappedperc,mapped_marks=A.marks;

    END IF;

    IF weightage_type='CUSTOM%' THEN

        CREATE TEMPORARY TABLE podistMarks

        SELECT qp_mq_id,qp_subq_marks/SUM(map_level) marksdist,100/SUM(map_level) perc FROM (

        SELECT  qp_mq_id,poid,qp_subq_marks,max(map_level) map_level FROM
        (

            SELECT q.qp_mq_id,q.actual_mapped_id 'poid',A.actual_mapped_id 'coid',c.map_level,qm.qp_subq_marks FROM cudos_qp_mapping_definition q
            LEFT JOIN cudos_qp_mainquestion_definition qm on q.qp_mq_id=qm.qp_mq_id
            LEFT JOIN cudos_qp_unit_definition qpu  on qpu.qpd_unitd_id=qm.qp_unitd_id
            LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
        JOIN (

            SELECT q.qp_mq_id,actual_mapped_id FROM cudos_qp_mapping_definition q
            LEFT JOIN cudos_qp_mainquestion_definition qm on q.qp_mq_id=qm.qp_mq_id
           JOIN cudos_qp_unit_definition qpu  on qpu.qpd_unitd_id=qm.qp_unitd_id
           LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
           WHERE q.qp_mq_id=main_qp_id and entity_id=11
        )A on q.qp_mq_id=A.qp_mq_id
          JOIN clo_po_map c where clo_id=A.actual_mapped_id and po_id=q.actual_mapped_id

        ) B
       GROUP BY qp_mq_id,poid
       )C GROUP BY qp_mq_id ;

      CREATE TEMPORARY TABLE poMarks
      SELECT  B.qp_mq_id,poid,qp_subq_marks,max(map_level) map_level,p.marksdist,max(map_level)*p.marksdist mappedmarks,
      (max(map_level)*p.marksdist*100)/qp_subq_marks  percentage FROM
      (

      SELECT q.qp_mq_id,q.actual_mapped_id 'poid',A.actual_mapped_id 'coid',c.map_level,qm.qp_subq_marks FROM cudos_qp_mapping_definition q
      LEFT JOIN cudos_qp_mainquestion_definition qm on q.qp_mq_id=qm.qp_mq_id
      LEFT JOIN cudos_qp_unit_definition qpu  on qpu.qpd_unitd_id=qm.qp_unitd_id
      LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
      JOIN (

          SELECT q.qp_mq_id,actual_mapped_id FROM cudos_qp_mapping_definition q
          LEFT JOIN cudos_qp_mainquestion_definition qm on q.qp_mq_id=qm.qp_mq_id
          LEFT JOIN cudos_qp_unit_definition qpu  on qpu.qpd_unitd_id=qm.qp_unitd_id
          LEFT JOIN cudos_qp_definition qd on qpu.qpd_id=qd.qpd_id
       WHERE q.qp_mq_id=main_qp_id and entity_id=11
      )A on q.qp_mq_id=A.qp_mq_id
      JOIN clo_po_map c where clo_id=A.actual_mapped_id and po_id=q.actual_mapped_id

      ) B JOIN podistMarks p on p.qp_mq_id=B.qp_mq_id
     GROUP BY B.qp_mq_id,poid;


    UPDATE cudos_qp_mapping_definition q JOIN poMarks p ON p.qp_mq_id=q.qp_mq_id
    AND q.actual_mapped_id=p.poid AND q.entity_id=6
    SET q.mapped_marks=p.mappedmarks, q.mapped_percentage=p.percentage
    ;

    DROP TABLE podistMarks;
    DROP TABLE poMarks;


    END IF;



END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

--
-- Definition of procedure `cudos_getSurveyResponse_std_st`
--

DROP PROCEDURE IF EXISTS `cudos_getSurveyResponse_std_st`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getSurveyResponse_std_st`(questionID int(11),sectionID int(11),crsID int(11))
BEGIN

Declare maxOption  int;
Declare surveyAttType varchar(10);

SELECT value FROM cudos_org_config o WHERE config='SURVEY_ATTAINMENT_TYPE' INTO surveyAttType;

SELECT max(option_val) from cudos_su_survey_qstn_options where survey_question_id=questionID  INTO maxOption;

IF surveyAttType='TARGET' THEN

  /*SELECT A.survey_qstn_option_id, opt,option_val, Response, (Response *100)/responsecount AS PercentageResponse FROM (
    SELECT s.survey_qstn_option_id, s.option AS opt, option_val,(SELECT COUNT(survey_question_id) FROM su_survey_resp_options WHERE survey_question_id=questionID) responsecount,
    (SELECT count(1) FROM su_survey_resp_options o  WHERE o.survey_qstn_option_id=s.survey_qstn_option_id) Response
  FROM su_survey_qstn_options s
  WHERE s.Survey_question_id=questionID)A GROUP BY opt
  ORDER BY survey_qstn_option_id;*/
 SELECT
    A.survey_qstn_option_id,
    opt,
    option_val,
    Response,
    IFNULL((Response * 100) / NULLIF(responsecount,0),0) AS PercentageResponse
FROM (
    SELECT
        s.survey_qstn_option_id,
        s.option AS opt,
        option_val,

        (SELECT COUNT(survey_question_id)
         FROM cudos_su_survey_resp_options
         WHERE survey_question_id = questionID
        ) AS responsecount,

        IFNULL((
            SELECT COUNT(1)
            FROM cudos_su_survey_resp_options o
            LEFT JOIN cudos_su_survey_qstn_options q ON q.survey_qstn_option_id=o.survey_qstn_option_id
            LEFT JOIN cudos_su_survey_response r ON r.survey_response_id=o.survey_response_id
            LEFT JOIN cudos_su_survey_users u ON u.survey_user_id=r.survey_user_id
            LEFT JOIN cudos_map_courseto_student sd ON sd.student_id=u.stakeholder_detail_id
            LEFT JOIN cudos_su_survey su ON su.survey_id=r.survey_id AND su.crs_id=sd.crs_id
            WHERE o.survey_qstn_option_id = s.survey_qstn_option_id
              AND sd.section_id = sectionID
              AND sd.crs_id = crsID
            GROUP BY o.survey_question_id, su.survey_id, sd.section_id
        ), 0) AS Response

    FROM cudos_su_survey_qstn_options s
    WHERE s.Survey_question_id = questionID
) A
GROUP BY opt
ORDER BY survey_qstn_option_id;

ELSE

 /*SELECT A.survey_qstn_option_id, opt,option_val, Response, (Response*option_val) AS weighted_Response ,(Response *100)/responsecount  AS PercentageResponse FROM (
    SELECT s.survey_qstn_option_id, s.option AS opt, option_val,(SELECT COUNT(survey_question_id) FROM su_survey_resp_options WHERE survey_question_id=questionID) responsecount,
    (SELECT count(1) FROM su_survey_resp_options o  WHERE o.survey_qstn_option_id=s.survey_qstn_option_id) Response
  FROM su_survey_qstn_options s
  WHERE s.Survey_question_id=questionID)A GROUP BY opt
 UNION
 SELECT 'SUM', '','', SUM(Response), SUM((Response*option_val)) AS weighted_Response ,(SUM(Response*option_val)/(SUM(Response)*maxOption))*100 FROM (
    SELECT s.survey_qstn_option_id, s.option AS opt, option_val,(SELECT COUNT(survey_question_id) FROM su_survey_resp_options WHERE survey_question_id=questionID) responsecount,
    (SELECT count(1) FROM su_survey_resp_options o  WHERE o.survey_qstn_option_id=s.survey_qstn_option_id) Response
  FROM su_survey_qstn_options s
  WHERE s.Survey_question_id=questionID)B
 ORDER BY survey_qstn_option_id;*/

SELECT
    A.survey_qstn_option_id,
    A.opt,
    A.option_val,
    A.Response,
    (A.Response * A.option_val) AS weighted_Response,
    (A.Response * 100) / A.responsecount AS PercentageResponse
FROM
(
    SELECT
        s.survey_qstn_option_id,
        s.option AS opt,
        s.option_val,

        (
            SELECT COUNT(o.survey_question_id)
            FROM cudos_su_survey_resp_options o
                LEFT JOIN cudos_su_survey_response r ON r.survey_response_id=o.survey_response_id
                                LEFT JOIN cudos_su_survey_users u ON u.survey_user_id=r.survey_user_id
                                LEFT JOIN cudos_map_courseto_student sd ON sd.student_id=u.stakeholder_detail_id
                                LEFT JOIN cudos_su_survey su ON su.survey_id=r.survey_id AND su.crs_id=sd.crs_id
            WHERE o.survey_question_id=questionID and sd.section_id = sectionID and sd.crs_id = crsID
        ) AS responsecount,

        IFNULL(
        (
            SELECT COUNT(DISTINCT o.survey_response_id)
            FROM cudos_su_survey_resp_options o
            LEFT JOIN cudos_su_survey_response r
                ON r.survey_response_id = o.survey_response_id
            LEFT JOIN cudos_su_survey_users u
                ON u.survey_user_id = r.survey_user_id
            LEFT JOIN cudos_map_courseto_student sd
                ON sd.student_id = u.stakeholder_detail_id
            WHERE o.survey_qstn_option_id = s.survey_qstn_option_id
              AND sd.section_id = sectionID
              AND sd.crs_id = crsID
        ),0) AS Response

    FROM cudos_su_survey_qstn_options s
    WHERE s.survey_question_id = questionID
) A

GROUP BY A.opt

UNION

SELECT
    'SUM',
    '',
    '',
    SUM(B.Response),
    SUM(B.Response * B.option_val) AS weighted_Response,
    (SUM(B.Response * B.option_val) / (SUM(B.Response) * maxOption)) * 100

FROM
(
    SELECT
        s.survey_qstn_option_id,
        s.option,
        s.option_val,

        IFNULL(
        (
            SELECT COUNT(DISTINCT o.survey_response_id)
            FROM cudos_su_survey_resp_options o
            LEFT JOIN cudos_su_survey_response r
                ON r.survey_response_id = o.survey_response_id
            LEFT JOIN cudos_su_survey_users u
                ON u.survey_user_id = r.survey_user_id
            LEFT JOIN cudos_map_courseto_student sd
                ON sd.student_id = u.stakeholder_detail_id
            WHERE o.survey_qstn_option_id = s.survey_qstn_option_id
              AND sd.section_id = sectionID
              AND sd.crs_id = crsID
        ),0) AS Response

    FROM cudos_su_survey_qstn_options s
    WHERE s.survey_question_id = questionID
) B

ORDER BY survey_qstn_option_id;

END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

--
-- Definition of procedure `cudos_getSurveySummary_std_sts`
--

DROP PROCEDURE IF EXISTS `cudos_getSurveySummary_std_sts`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_getSurveySummary_std_sts`(surveyID int(11),sectionId int(11),crsId int(11))
BEGIN

Declare maxOption  int;
Declare surveyAttType varchar(10);

SELECT max(option_val) from su_survey_qstn_options where survey_id=surveyID  INTO maxOption;


 SELECT question, SUM(response) Response , ROUND((SUM(response)/SUM(weighted))*100,2) Percent FROM(
   SELECT question,`option`,s.survey_question_id,  (COUNT(1)*option_val) AS response, (COUNT(1)*3) AS weighted
   FROM cudos_su_survey_questions s
   JOIN cudos_su_survey_qstn_options o ON o.survey_question_id=s.survey_question_id
   JOIN cudos_su_survey_resp_options r ON r.survey_qstn_option_id=o.survey_qstn_option_id
  LEFT JOIN cudos_su_survey_response sr ON sr.survey_response_id=r.survey_response_id
  LEFT JOIN cudos_su_survey_users u ON u.survey_user_id=sr.survey_user_id
  LEFT JOIN cudos_map_courseto_student sd ON sd.student_id=u.stakeholder_detail_id
  LEFT JOIN cudos_su_survey su ON su.survey_id= sr.survey_id AND su.crs_id=sd.crs_id
   WHERE s.survey_id= surveyID and sd.section_id = sectionId and su.crs_id = crsId
   GROUP BY r.survey_qstn_option_id, s.survey_question_id)A
 GROUP BY survey_question_id
UNION
SELECT 'Total Feedback', SUM(response) Response, ROUND((SUM(response)/SUM(weighted))*100,2) Percent FROM(
   SELECT question,s.survey_id,`option`,s.survey_question_id,  (COUNT(1)*option_val) AS response, (COUNT(1)*maxOption) AS weighted
   FROM cudos_su_survey_questions s
   JOIN cudos_su_survey_qstn_options o ON o.survey_question_id=s.survey_question_id
   JOIN cudos_su_survey_resp_options r ON r.survey_qstn_option_id=o.survey_qstn_option_id
   LEFT JOIN cudos_su_survey_response sr ON sr.survey_response_id=r.survey_response_id
  LEFT JOIN cudos_su_survey_users u ON u.survey_user_id=sr.survey_user_id
  LEFT JOIN cudos_map_courseto_student sd ON sd.student_id=u.stakeholder_detail_id
  LEFT JOIN cudos_su_survey su ON su.survey_id= sr.survey_id AND su.crs_id=sd.crs_id
   WHERE s.survey_id= surveyID and sd.section_id = sectionId and su.crs_id = crsId
   GROUP BY r.survey_qstn_option_id, s.survey_question_id)A
 GROUP BY survey_id;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

--
-- Definition of procedure `cudos_Show_Tier1_BOTHPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_BOTHPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier1_BOTHPOAttainment`(crclmID int(11))
BEGIN

  DECLARE methodStmt VARCHAR(100);
  DECLARE levelStmt VARCHAR(100);
  DECLARE orgConfigValue VARCHAR(100);
  DECLARE methodID VARCHAR(15);



SELECT oc.value INTO orgConfigValue
  FROM org_config oc
  WHERE oc.org_config_id = 6;


IF  orgConfigValue = "1"
      THEN
        SET methodStmt = 'AVG(average_both_direct_attainment)';
        SET levelStmt = 'AVG(average_both_direct_attainment_level)';
    ELSEIF  orgConfigValue = "2"
      THEN
        SET methodStmt = 'AVG(threshold_both_direct_attainment)';
        SET levelStmt = 'AVG(threshold_both_direct_attainment_level)';
    ELSEIF  orgConfigValue = "3"
      THEN
        SET methodStmt = 'AVG(weighted_threshold_avg)';
        SET levelStmt = 'AVG(weighted_threshold_avg_level)';
    ELSEIF  orgConfigValue = "4"
      THEN
        SET methodStmt = '(AVG(weighted_threshold)/AVG(map_level))';
        SET levelStmt = '(AVG(weighted_threshold_level)/AVG(map_level))';
    ELSE
        SET methodStmt = 'AVG(threshold_both_direct_attainment)';
        SET levelStmt = 'AVG(threshold_both_direct_attainment_level)';
END IF;

SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "', IF(pso_flag = 1,CONCAT('<font color=blue>',po_reference,'</font>'),po_reference),'"') ORDER BY pso_flag ASC, LENGTH(po_reference), po_reference ASC)
INTO @sql
FROM
cudos_po where academic_batch_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,COURSE,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") COURSE,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br>(",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
(threshold_clo_overall_attainment) threshold_both_direct_attainment,
(threshold_clo_da_attainment_level) threshold_both_direct_attainment_level,
(average_clo_overall_attainment) average_both_direct_attainment,
(average_clo_da_attainment_level) average_both_direct_attainment_level,
(w.map_level) map_level ,(w.map_level_weightage) map_level_weightage,
((threshold_clo_overall_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
((threshold_clo_da_attainment_level*w.map_level_weightage)/100) weighted_threshold_avg_level,
(((threshold_clo_overall_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold,
(((threshold_clo_da_attainment_level*w.map_level_weightage)/100)*w.map_level) weighted_threshold_level

from cudos_tier1_crs_clo_overall_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,COURSE;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

--
-- Definition of procedure `cudos_Show_Tier1_CIAPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_CIAPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier1_CIAPOAttainment`(crclmID int(11))
BEGIN

  DECLARE methodStmt VARCHAR(100);
  DECLARE levelStmt VARCHAR(100);
  DECLARE orgConfigValue VARCHAR(100);
  DECLARE methodID VARCHAR(15);

SELECT oc.value INTO orgConfigValue
  FROM org_config oc
  WHERE oc.org_config_id = 6;


IF  orgConfigValue = "1"
      THEN
        SET methodStmt = 'AVG(average_clo_overall_attainment)';
        SET levelStmt = 'AVG(average_clo_overall_attainment_level)';
    ELSEIF  orgConfigValue = "2"
      THEN
        SET methodStmt = 'AVG(threshold_clo_overall_attainment)';
        SET levelStmt = 'AVG(threshold_clo_overall_attainment_level)';
    ELSEIF  orgConfigValue = "3"
      THEN
        SET methodStmt = 'AVG(weighted_threshold_avg)';
        SET levelStmt = 'AVG(weighted_threshold_avg_level)';
    ELSEIF  orgConfigValue = "4"
      THEN
        SET methodStmt = '(AVG(weighted_threshold)/AVG(map_level))';
        SET levelStmt = '(AVG(weighted_threshold_level)/AVG(map_level))';

    ELSE
        SET methodStmt = 'AVG(threshold_clo_overall_attainment)';
        SET levelStmt = 'AVG(threshold_clo_overall_attainment_level)';
END IF;



SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "', IF(pso_flag = 1,CONCAT('<font color=blue>',po_reference,'</font>'),po_reference),'"') ORDER BY pso_flag ASC, LENGTH(po_reference), po_reference ASC)
INTO @sql
FROM
cudos_po where academic_batch_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,COURSE,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") COURSE,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br> (",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
(threshold_section_direct_attainment) threshold_clo_overall_attainment,
(threshold_section_direct_attainment_level) threshold_clo_overall_attainment_level,
(average_section_direct_attainment) average_clo_overall_attainment,
(average_section_direct_attainment_level) average_clo_overall_attainment_level,
(w.map_level) map_level ,(w.map_level_weightage) map_level_weightage,
((threshold_section_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
((threshold_section_direct_attainment_level*w.map_level_weightage)/100) weighted_threshold_avg_level,
(((threshold_section_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold,
(((threshold_section_direct_attainment_level*w.map_level_weightage)/100)*w.map_level) weighted_threshold_level

from cudos_tier1_section_clo_overall_cia_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,COURSE;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;

--
-- Definition of procedure `cudos_Show_Tier1_MTEPOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_MTEPOAttainment`;

DELIMITER $$

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $$
CREATE  PROCEDURE `cudos_Show_Tier1_MTEPOAttainment`(crclmID int(11))
BEGIN

  DECLARE methodStmt VARCHAR(100);
  DECLARE levelStmt VARCHAR(100);
  DECLARE orgConfigValue VARCHAR(100);
  DECLARE methodID VARCHAR(15);

SELECT oc.value INTO orgConfigValue
  FROM org_config oc
  WHERE oc.org_config_id = 6;


IF  orgConfigValue = "1"
      THEN
        SET methodStmt = 'AVG(average_clo_overall_attainment)';
        SET levelStmt = 'AVG(average_clo_overall_attainment_level)';
    ELSEIF  orgConfigValue = "2"
      THEN
        SET methodStmt = 'AVG(threshold_clo_overall_attainment)';
        SET levelStmt = 'AVG(threshold_clo_overall_attainment_level)';
    ELSEIF  orgConfigValue = "3"
      THEN
        SET methodStmt = 'AVG(weighted_threshold_avg)';
        SET levelStmt = 'AVG(weighted_threshold_avg_level)';
    ELSEIF  orgConfigValue = "4"
      THEN
        SET methodStmt = '(AVG(weighted_threshold)/AVG(map_level))';
        SET levelStmt = '(AVG(weighted_threshold_level)/AVG(map_level))';

    ELSE
        SET methodStmt = 'AVG(threshold_clo_overall_attainment)';
        SET levelStmt = 'AVG(threshold_clo_overall_attainment_level)';
END IF;

SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "', IF(pso_flag = 1,CONCAT('<font color=blue>',po_reference,'</font>'),po_reference),'"') ORDER BY pso_flag ASC, LENGTH(po_reference), po_reference ASC)
INTO @sql
FROM
cudos_po where academic_batch_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,COURSE,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") COURSE,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br>(",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.academic_batch_id,c.semester_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
(threshold_ao_direct_attainment) threshold_clo_overall_attainment,
(threshold_ao_direct_attainment_level) threshold_clo_overall_attainment_level,
(average_ao_direct_attainment) average_clo_overall_attainment,
(average_ao_direct_attainment_level) average_clo_overall_attainment_level,
(w.map_level) map_level ,(w.map_level_weightage) map_level_weightage,
((threshold_ao_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
((threshold_ao_direct_attainment_level*w.map_level_weightage)/100) weighted_threshold_avg_level,
(((threshold_ao_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold,
(((threshold_ao_direct_attainment_level*w.map_level_weightage)/100)*w.map_level) weighted_threshold_level

from cudos_tier1_section_clo_ao_attainment c

left join (Select distinct academic_batch_id,clo_id,po_id,map_level From clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.academic_batch_id=cl.academic_batch_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.academic_batch_id="',crclmID,'" and c.section_id is null and c.assess_type = 3  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.semester_id=B.semester_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,COURSE;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $$

DELIMITER ;


--
-- Dumping data for table `cudos_master_type`
--

DELETE FROM `cudos_master_type`;
INSERT INTO `cudos_master_type` (`master_type_id`,`master_type_name`,`master_type_alias_name`) VALUES 
 (1,'ocassion_method','Assessment Type'),
 (2,'assessment_type','Not used'),
 (3,'question_paper_type','Question Paper Type'),
 (4,'survey_for','Survey For'),
 (5,'template_type','Survey Template Type'),
 (6,'option_choice','Survey Questions/Responses Type'),
 (7,'option_type','Survey Option Type'),
 (8,'survey_type','Survey Type'),
 (9,'lab category','Lab Category Type'),
 (10,'qualification','Qualification Type'),
 (11,'publication','Publication Type'),
 (12,'training & development','Training & Development Type'),
 (13,'program workload','Program Workload For'),
 (14,'res_guid','Research Guide Type'),
 (15,'research','Research Type'),
 (16,'program_categery','Program Category'),
 (17,'faculty_serving','Faculty Serving'),
 (18,'status','Ph.D Status'),
 (19,'faculty_status','Faculty Status'),
 (20,'type_scholar_fellowship','Faculty Scholar Type'),
 (21,'level_of_presentation','Presentation Category'),
 (22,'presentation_type','Presentation Type'),
 (23,'presentation_role','Role in Presentation'),
 (24,'book','Book Type'),
 (25,'training','Event Category'),
 (26,'caste','Caste Type'),
 (27,'gender','Gender'),
 (28,'ug_entrance_exams','UG Entrance Type'),
 (29,'Company Type','Company Type'),
 (30,'research_journal','Research Publication Type'),
 (31,'sector_type','Company Sector Type'),
 (32,'Nationality','Nationality'),
 (33,'Internship','Internship'),
 (34,'section','Division/Section Type'),
 (35,'pg_entrance_exams','PG Entrance Type'),
 (36,'work_type','Workload Type'),
 (37,'consultant_role','Company Consultant Type'),
 (38,'attendee_user_role','Attendee Type'),
 (39,'delegates','Delegates Status'),
 (40,'Investigator','Investigator Type'),
 (41,'qn_type','Question Type Category'),
 (42,'Undergraduate','Undergraduate Engineering'),
 (43,'Postgraduate','Postgraduate Engineering'),
 (44,'Diploma','Diploma / Polytechnic'),
 (45,'Undergraduate Pharmacy','Undergraduate Pharmacy'),
 (46,'Difficulty Level','Question Difficulty Level Type'),
 (47,'license_type','Application License Type'),
 (48,'MBA','Postgraduate - MBA'),
 (49,'stud_admission_type','Student Admission Type'),
 (50,'user_title','User Title'),
 (51,'membership_types','Membership Types'),
 (52,'pwd_recovery_qtn','Password Recovery Questions'),
 (53,'research_publication_status','Research Publication Status'),
 (54,'threshold_filter','Threshold Filter'),
 (55,'patent_status','Patent & Innovation Status'),
 (56,'phd_status','Ph.D Status'),
 (57,'MCA','Postgraduate - MCA'),
 (58,'student_registration_status','Student Registration Status'),
 (59,'co_code','CO Code'),
 (60,'po_code','PO Code'),
 (61,'Editor','nan'),
 (62,'Member','nan'),
 (66,'Econtent Type','Econtent Type'),
 (71,'Patent Type','Patent Type'),
 (75,'Project Type','Project Type'),
 (76,'batch_cycle_type','Batch/Cycle Type'),
 (77,'crs_order','Course Order'),
 (78,'no_of_cia','No. of CIA');


--

--
-- Dumping data for table `cudos_master_type_details`
--

DELETE FROM `cudos_master_type_details`;
INSERT INTO `cudos_master_type_details` (`mt_details_id`,`master_type_id`,`mt_details_name`,`org_type`,`parent_id`,`master_type_details_alias_name`,`mt_details_name_desc`,`mtd_status`,`created_by`,`created_date`,`modified_by`,`modified_date`) VALUES(1,1,'QP',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (2,1,'Individual',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (3,3,'CIA',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (4,3,'MODEL ',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (5,3,'TEE',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (6,4,'PEO',NULL,0,'PEO',NULL,0,NULL,NULL,NULL,NULL),
 (7,4,'PO',NULL,0,'PO',NULL,0,NULL,NULL,NULL,NULL),
 (8,4,'CO',NULL,0,'CO',NULL,0,NULL,NULL,NULL,NULL),
 (9,5,'Fresh Template',NULL,0,'Improvement Template',NULL,0,NULL,NULL,NULL,NULL),
 (10,5,'Feedback Template',NULL,0,'Outcome Attainment Template',NULL,0,NULL,NULL,NULL,NULL),
 (11,6,'Single type',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (12,6,'Multiple type',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (13,7,'Standard',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (14,7,'Custom',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (15,8,'Fresh Survey',NULL,0,'Improvement Surveys',NULL,0,NULL,NULL,NULL,NULL),
 (16,8,'Feedback Survey',NULL,0,'Outcome Attainment Surveys',NULL,0,NULL,NULL,NULL,NULL),
 (17,9,'Demonstration',NULL,0,NULL,'Demonstration',0,NULL,NULL,1,'2026-04-29'),
 (18,9,'Exercise',NULL,0,NULL,'Exercise',0,NULL,NULL,1,'2026-04-29'),
 (19,9,'Structured Enquiry',NULL,0,NULL,'Structured Enquiry',0,NULL,NULL,1,'2026-04-29'),
 (20,9,'Open Ended',NULL,0,NULL,'Open Ended',0,NULL,NULL,1,'2026-04-29'),
 (21,11,'Journal',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (22,11,'Conference',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (23,11,'IPRS',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (24,11,'Patent',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (25,11,'Design',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (26,11,'R&D',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (27,11,'Consultancy',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (28,11,'Testing Work',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (29,11,'Product Development',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (30,11,'Ph.D(Pursuing)',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (31,11,'Ph.D',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (32,12,'Training & Development',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (33,12,'Workshop',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (34,12,'Conference',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (35,13,'1st Year',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (36,13,'2nd Year',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (37,13,'3rd Year',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (38,13,'UG',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (39,13,'PG',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (40,13,'MCA',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (41,13,'Pharmacy',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (42,13,'Diploma',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (43,16,'In Program',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (44,16,'Other Program',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (45,10,'B.E / B.Tech',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (46,10,'B.Sc',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (47,10,'M.E. / M.Tech.',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (48,10,'M.Sc',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (49,14,'Research Paper Publication',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (50,14,'Ph.D Guidance',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (51,14,'Receiving Ph.D',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (52,15,'Sponsored Research',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (53,15,'Consultancy & product development',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (54,17,'Permanent',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (55,17,'Part-Time',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (56,17,'Contract Basis',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (57,18,'On Going',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (58,18,'Completed',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (59,14,'Sponsored Research',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (60,12,'Consultancy & Research',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (61,19,'Teaching',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (62,19,'Lab',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (63,19,'Administration',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (64,19,'Supporting',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (65,20,'Fellowship',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (66,20,'Scholarship',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (67,21,'State',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (68,21,'National',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (69,21,'International',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (70,22,'Paper with Respondent',NULL,0,NULL,'In this type of presentation, a speaker gives a thirty-minute paper. A respondent then gives a fifteen-minute response to the paper. The speaker subsequently gives a fifteen-minute reply to the response. ',0,NULL,NULL,NULL,NULL),
 (71,22,'Panel Presentation',NULL,0,NULL,'Panel sessions include 3-4 speakers, each of whom talks for 15-20 minutes. Panels may also have a discussant who comments on the papers/presentations individually and as a group.',0,NULL,NULL,NULL,NULL),
 (72,22,'Roundtable',NULL,0,NULL,'A roundtable features five or more speakers, each of whom talks for 5-10 minutes. ',0,NULL,NULL,NULL,NULL),
 (73,22,'Workshop',NULL,0,NULL,'These sessions can vary in length from 90 minutes to one full day. Workshop presenters give short statements before involving the audience in some type of activity.',0,NULL,NULL,NULL,NULL),
 (74,23,'Attended',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (75,23,'Conducted',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (76,24,'Text Book',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (77,24,'Reference Book',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (78,25,'Workshop',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (79,25,'Training & Workshop',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (80,25,'Conference',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (81,25,'Training',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (82,25,'Seminar',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (83,26,'General Merit',NULL,0,NULL,'General Merit',0,NULL,NULL,NULL,NULL),
 (84,26,'Scheduled Caste',NULL,0,NULL,'Scheduled Caste',0,NULL,NULL,NULL,NULL),
 (85,26,'Scheduled Tribe',NULL,0,NULL,'Scheduled Tribe',0,NULL,NULL,NULL,NULL),
 (86,26,'Category - I',NULL,0,NULL,'Category - I',0,NULL,NULL,NULL,NULL),
 (87,26,'Category - IIA',NULL,0,NULL,'Category - IIA',0,NULL,NULL,NULL,NULL),
 (88,26,'Category - IIB',NULL,0,NULL,'Category - IIB',0,NULL,NULL,NULL,NULL),
 (89,26,'Category - IIIA',NULL,0,NULL,'Category - IIIA',0,NULL,NULL,NULL,NULL),
 (90,26,'Category - IIIB',NULL,0,NULL,'Category - IIIB',0,NULL,NULL,NULL,NULL),
 (91,27,'Male',NULL,0,NULL,'Male',0,NULL,NULL,NULL,NULL),
 (92,27,'Female',NULL,0,NULL,'Female',0,NULL,NULL,NULL,NULL),
 (93,28,'CET',NULL,0,NULL,'Common Entrance Test',0,NULL,NULL,NULL,NULL),
 (94,28,'ComedK',NULL,0,NULL,'Consortium of Medical, Engineering and Dental Colleges of Karnataka',0,NULL,NULL,NULL,NULL),
 (95,28,'Management Quota ',NULL,0,NULL,'Management Quota ',0,NULL,NULL,NULL,NULL),
 (96,28,'SNQ',NULL,0,NULL,'Super Numerary Quota',0,NULL,NULL,NULL,NULL),
 (97,28,'JEE',NULL,0,NULL,'Joint Entrance Examination',0,NULL,NULL,NULL,NULL),
 (98,28,'PGCET',NULL,0,NULL,'Post Graduate Common Entrance Test',0,NULL,NULL,NULL,NULL),
 (99,28,'GATE',NULL,0,NULL,'Graduate Aptitude Test in Engineering',0,NULL,NULL,NULL,NULL),
 (100,28,'NET',NULL,0,NULL,'National Eligibility Test',0,NULL,NULL,NULL,NULL),
 (101,28,'GRE',NULL,0,NULL,'Graduate Record Examination',0,NULL,NULL,NULL,NULL),
 (102,28,'Public Sector Undertaking (PSU)',NULL,0,NULL,'Graduate Record Examination',0,NULL,NULL,NULL,NULL),
 (103,28,'Multinational Corporation (MNC)',NULL,0,NULL,'Graduate Record Examination',0,NULL,NULL,NULL,NULL),
 (104,29,'Product',NULL,0,NULL,NULL,0,1,'2016-05-25',NULL,NULL),
 (105,29,'Journal Publication',NULL,0,NULL,NULL,0,1,'2016-05-25',NULL,NULL),
 (106,1,'Rubrics',NULL,0,NULL,'Rubrics based assessment using QP',0,NULL,NULL,NULL,NULL),
 (107,30,'Research',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (108,30,'Journal_publication',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (109,10,'SSLC',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (110,10,'PUC',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (111,29,'Government',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (112,29,'Private',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (113,28,'TOEFL',NULL,0,NULL,'Test Of English as a Foreign Language',0,NULL,NULL,NULL,NULL),
 (114,28,'RET',NULL,0,NULL,'Research Entrance Test ',0,NULL,NULL,NULL,NULL),
 (115,28,'Any other',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (116,32,'Indian',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (117,32,'Any other',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (118,33,'Internship',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (119,33,'Summer Training',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (120,31,'Aerospace and Defence',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (121,31,'Architecture and Urban Planning',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (122,31,'Automotive and Transportation',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (123,31,'Business Services (Advertising, Real Estate, Retail)',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (124,31,'Chemicals and Materials',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (125,31,'Communications, Arts, Entertainment (Sports, Leisure, Media, Film)',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (126,31,'Computer Hardware / Electrical Engineering',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (127,31,'Computer Software (Gaming and Software Development)',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (128,31,'Consulting',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (129,31,'Education',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (130,31,'Energy and Utilities',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (131,31,'Engineering',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (132,31,'Financial Services (Commercial Banking, Insurance)',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (133,31,'Health / Medicine',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (134,31,'Industrial and Consumer Manufacturing (Construction, Product Manufacturing, Consumer Products)',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (135,31,'Investment Banking (Mutual Funds and Money Management)',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (136,31,'Law',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (137,31,'Military',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (138,29,'Non-Profit Agency or NGO',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (139,31,'Pharmaceutical (Biotech, Medical Device)',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (140,29,'Other',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (141,10,'Ph.D',NULL,0,NULL,'Ph.D',0,NULL,NULL,NULL,NULL),
 (142,22,'Poster/Poster Talk/Poster Presentation/Poster Discussion',NULL,0,NULL,'All of these involve a visual presentation of ideas. Some presenters choose to display a 3- to 8-page paper that explains their project; others may post their hypothesis and an outline of their findings. The most eye-catching posters exhibit charts, graphs, photographs, or artwork. ',0,NULL,NULL,NULL,NULL),
 (143,34,'A','SECTION',0,NULL,'Section A / Division A',1,NULL,NULL,NULL,NULL),
 (144,34,'B','SECTION',0,NULL,'Section B / Division B',1,NULL,NULL,NULL,NULL),
 (145,34,'C','SECTION',0,NULL,'Section C / Division C',1,NULL,NULL,NULL,NULL),
 (146,34,'D','SECTION',0,NULL,'Section D / Division D',1,NULL,NULL,NULL,NULL),
 (147,34,'E','SECTION',0,NULL,'Section E / Division E',1,NULL,NULL,NULL,NULL),
 (148,34,'F','SECTION',0,NULL,'Section F / Division F',1,NULL,NULL,NULL,NULL),
 (149,34,'G','SECTION',0,NULL,'Section G / Division G',1,NULL,NULL,NULL,NULL),
 (150,34,'H','SECTION',0,NULL,'Section H / Division H',1,NULL,NULL,NULL,NULL),
 (151,34,'I','SECTION',0,NULL,'Section I / Division I',1,NULL,NULL,NULL,NULL),
 (152,34,'J','SECTION',0,NULL,'Section J / Division J',1,NULL,NULL,NULL,NULL),
 (153,34,'K','SECTION',0,NULL,'Section K / Division K',1,NULL,NULL,NULL,NULL),
 (154,34,'L','SECTION',0,NULL,'Section L / Division L',1,NULL,NULL,NULL,NULL),
 (155,34,'M','SECTION',0,NULL,'Section M / Division M',1,NULL,NULL,NULL,NULL),
 (156,34,'N','SECTION',0,NULL,'Section N / Division N',1,NULL,NULL,NULL,NULL),
 (157,34,'O','SECTION',0,NULL,'Section O / Division O',1,NULL,NULL,NULL,NULL),
 (158,34,'P','SECTION',0,NULL,'Section P / Division P',1,NULL,NULL,NULL,NULL),
 (159,34,'Q','SECTION',0,NULL,'Section Q / Division Q',1,NULL,NULL,NULL,NULL),
 (160,34,'R','SECTION',0,NULL,'Section R / Division R',1,NULL,NULL,NULL,NULL),
 (161,34,'S','SECTION',0,NULL,'Section S / Division S',1,NULL,NULL,NULL,NULL),
 (162,34,'T','SECTION',0,NULL,'Section T / Division T',1,NULL,NULL,NULL,NULL),
 (163,34,'U','SECTION',0,NULL,'Section U / Division U',1,NULL,NULL,NULL,NULL),
 (164,34,'V','SECTION',0,NULL,'Section V / Division V',1,NULL,NULL,NULL,NULL),
 (165,34,'W','SECTION',0,NULL,'Section W / Division W',1,NULL,NULL,NULL,NULL),
 (166,34,'X','SECTION',0,NULL,'Section X / Division X',1,NULL,NULL,NULL,NULL),
 (167,34,'Y','SECTION',0,NULL,'Section Y / Division Y',1,NULL,NULL,NULL,NULL),
 (168,34,'Z','SECTION',0,NULL,'Section Z / Division Z',1,NULL,NULL,NULL,NULL),
 (169,35,'Management Quota ',NULL,0,NULL,'Management Quota ',0,NULL,NULL,NULL,NULL),
 (170,35,'PGCET',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (171,35,'GATE',NULL,0,NULL,'Graduate Aptitude Test in Engineering',0,NULL,NULL,NULL,NULL),
 (172,35,'RET',NULL,0,NULL,'Research Entrance Test ',0,NULL,NULL,NULL,NULL),
 (173,35,'Any other',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (174,36,'Theory teaching',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (175,36,'Laboratory work',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (176,36,'Project Mentoring',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (177,36,'Others (specify)',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (178,24,'Other',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (179,37,'Consultant ',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (180,37,'Co-consultant',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (181,37,'Others',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (182,21,'Institute',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (183,38,'Resource Person',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (184,38,'Participant',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (185,38,'Author',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (186,38,'Other',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (187,39,'Invited',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (188,39,'Deputed',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (189,40,'Principal Investigator',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (190,40,'Co-Investigator',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (191,11,'Technical Magazine',NULL,0,NULL,NULL,0,1,'2016-12-06',NULL,NULL),
 (192,11,'Newsletter',NULL,0,NULL,NULL,0,1,'2016-12-06',NULL,NULL),
 (193,11,'Others',NULL,0,NULL,NULL,0,1,'2016-12-06',NULL,NULL),
 (195,19,'Visiting',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (196,41,'Descriptive',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (197,41,'Analytical',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (198,41,'Design',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (199,41,'Programming',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (200,41,'Drawing',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (201,41,'Professional',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (202,41,'Ethical',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (203,41,'Bussiness Management',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (204,41,'Problem-Solving',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (205,41,'Logical-Reasoning',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (206,46,'DL-1',NULL,0,NULL,'Difficulty Level 1',0,NULL,NULL,NULL,NULL),
 (207,46,'DL-2',NULL,0,NULL,'Difficulty Level 2',0,NULL,NULL,NULL,NULL),
 (208,46,'DL-3',NULL,0,NULL,'Difficulty Level 3',0,NULL,NULL,NULL,NULL),
 (209,47,'Perpetual - Full Payment',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (210,47,'Perpetual - Partial Payment',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (211,47,'Term - Full Payment',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (212,47,'Term - Partial Payment',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (213,47,'Not Paid',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (214,47,'Not Applicable',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (215,47,'Pilot',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (216,10,'M.Pharm',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (217,49,'Regular',NULL,0,'Regular','Regular Student',0,NULL,NULL,NULL,NULL),
 (218,49,'Backlog',NULL,0,'Backlog','Backlog',0,NULL,NULL,NULL,NULL),
 (219,49,'Lateral Entry',NULL,0,'Lateral Entry','Lateral Entry',0,NULL,NULL,NULL,NULL),
 (220,50,'Mr.',NULL,0,'Mr.','Mister',0,NULL,NULL,NULL,NULL),
 (221,50,'Mrs.',NULL,0,'Mrs.','Misteress',0,NULL,NULL,NULL,NULL),
 (222,50,'Ms.',NULL,0,'Ms.','Misses.',0,NULL,NULL,NULL,NULL),
 (223,50,'Miss',NULL,0,'Miss','Miss',0,NULL,NULL,NULL,NULL),
 (224,50,'Prof.',NULL,0,'Prof.','Professor',0,NULL,NULL,NULL,NULL),
 (225,50,'Dr.',NULL,0,'Dr.','Doctor',0,NULL,NULL,NULL,NULL),
 (226,34,'AE-A','FIRSTYEAR_SECTION',0,'First Year AE-A Division',NULL,1,NULL,NULL,NULL,NULL),
 (227,34,'AE-B','FIRSTYEAR_SECTION',0,'First Year AE-B Division',NULL,1,NULL,NULL,NULL,NULL),
 (228,34,'AE-C','FIRSTYEAR_SECTION',0,'First Year AE-C Division',NULL,1,NULL,NULL,NULL,NULL),
 (229,34,'AE-D','FIRSTYEAR_SECTION',0,'First Year AE-D Division',NULL,1,NULL,NULL,NULL,NULL),
 (230,34,'AE-E','FIRSTYEAR_SECTION',0,'First Year AE-E Division',NULL,1,NULL,NULL,NULL,NULL),
 (231,34,'CSE-A','FIRSTYEAR_SECTION',0,'First Year CSE-A Division',NULL,1,NULL,NULL,NULL,NULL),
 (232,34,'CSE-B','FIRSTYEAR_SECTION',0,'First Year CSE-B Division',NULL,1,NULL,NULL,NULL,NULL),
 (233,34,'CSE-C','FIRSTYEAR_SECTION',0,'First Year CSE-C Division',NULL,1,NULL,NULL,NULL,NULL),
 (234,34,'CSE-D','FIRSTYEAR_SECTION',0,'First Year CSE-D Division',NULL,1,NULL,NULL,NULL,NULL),
 (235,34,'CSE-E','FIRSTYEAR_SECTION',0,'First Year CSE-E Division',NULL,1,NULL,NULL,NULL,NULL),
 (236,34,'EC-A','FIRSTYEAR_SECTION',0,'First Year EC-A Division',NULL,1,NULL,NULL,NULL,NULL),
 (237,34,'EC-B','FIRSTYEAR_SECTION',0,'First Year EC-B Division',NULL,1,NULL,NULL,NULL,NULL),
 (238,34,'EC-C','FIRSTYEAR_SECTION',0,'First Year EC-C Division',NULL,1,NULL,NULL,NULL,NULL),
 (239,34,'EC-D','FIRSTYEAR_SECTION',0,'First Year EC-D Division',NULL,1,NULL,NULL,NULL,NULL),
 (240,34,'EC-E','FIRSTYEAR_SECTION',0,'First Year EC-E Division',NULL,1,NULL,NULL,NULL,NULL),
 (241,34,'IT-A','FIRSTYEAR_SECTION',0,'First Year IT-A Division',NULL,1,NULL,NULL,NULL,NULL),
 (242,34,'IT-B','FIRSTYEAR_SECTION',0,'First Year IT-B Division',NULL,1,NULL,NULL,NULL,NULL),
 (243,34,'IT-C','FIRSTYEAR_SECTION',0,'First Year IT-C Division',NULL,1,NULL,NULL,NULL,NULL),
 (244,34,'IT-D','FIRSTYEAR_SECTION',0,'First Year IT-D Division',NULL,1,NULL,NULL,NULL,NULL),
 (245,34,'IT-E','FIRSTYEAR_SECTION',0,'First Year IT-E Division',NULL,1,NULL,NULL,NULL,NULL),
 (246,34,'ME-A','FIRSTYEAR_SECTION',0,'First Year ME-A Division',NULL,1,NULL,NULL,NULL,NULL),
 (247,34,'ME-B','FIRSTYEAR_SECTION',0,'First Year ME-B Division',NULL,1,NULL,NULL,NULL,NULL),
 (248,34,'ME-C','FIRSTYEAR_SECTION',0,'First Year ME-C Division',NULL,1,NULL,NULL,NULL,NULL),
 (249,34,'ME-D','FIRSTYEAR_SECTION',0,'First Year ME-D Division',NULL,1,NULL,NULL,NULL,NULL),
 (250,34,'ME-E','FIRSTYEAR_SECTION',0,'First Year ME-E Division',NULL,1,NULL,NULL,NULL,NULL),
 (251,10,'B.Pharm',NULL,0,NULL,'B.Pharm',0,NULL,NULL,NULL,NULL),
 (252,10,'M.Pharm',NULL,0,NULL,'M.Pharm',0,NULL,NULL,NULL,NULL),
 (253,10,'B.Com',NULL,0,'B.Com',NULL,0,NULL,NULL,NULL,NULL),
 (254,10,'BCA',NULL,0,'BCA',NULL,0,NULL,NULL,NULL,NULL),
 (255,10,'BA',NULL,0,'BA',NULL,0,NULL,NULL,NULL,NULL),
 (256,10,'M.Phil',NULL,0,'M.Phil',NULL,0,NULL,NULL,NULL,NULL),
 (257,10,'MBA',NULL,0,'MBA',NULL,0,NULL,NULL,NULL,NULL),
 (258,10,'MCA',NULL,0,'MCA',NULL,0,NULL,NULL,NULL,NULL),
 (259,10,'M.Com',NULL,0,'M.Com',NULL,0,NULL,NULL,NULL,NULL),
 (260,10,'MA',NULL,0,'MA',NULL,0,NULL,NULL,NULL,NULL),
 (261,34,'A - Batch A',NULL,0,'Batch A',NULL,0,NULL,NULL,NULL,NULL),
 (262,34,'A - Batch A1','BATCHWISE_SECTION',143,'A - Batch A1',NULL,1,NULL,NULL,NULL,NULL),
 (263,34,'A - Batch A2','BATCHWISE_SECTION',143,'A - Batch A2',NULL,1,NULL,NULL,NULL,NULL),
 (264,34,'A - Batch A3','BATCHWISE_SECTION',143,'A - Batch A3',NULL,1,NULL,NULL,NULL,NULL),
 (265,34,'A - Batch A4','BATCHWISE_SECTION',143,'A - Batch A4',NULL,1,NULL,NULL,NULL,NULL),
 (266,34,'A - Batch A5','BATCHWISE_SECTION',143,'A - Batch A5',NULL,1,NULL,NULL,NULL,NULL),
 (267,34,'A - Batch A6','BATCHWISE_SECTION',143,'A - Batch A6',NULL,1,NULL,NULL,NULL,NULL),
 (268,34,'A - Batch A7','BATCHWISE_SECTION',143,'A - Batch A7',NULL,1,NULL,NULL,NULL,NULL),
 (269,34,'A - Batch A8','BATCHWISE_SECTION',143,'A - Batch A8',NULL,1,NULL,NULL,NULL,NULL),
 (270,34,'B - Batch B1','BATCHWISE_SECTION',144,'B - Batch B1',NULL,1,NULL,NULL,NULL,NULL),
 (271,34,'B - Batch B2','BATCHWISE_SECTION',144,'B - Batch B2',NULL,1,NULL,NULL,NULL,NULL),
 (272,34,'B - Batch B3','BATCHWISE_SECTION',144,'B - Batch B3',NULL,1,NULL,NULL,NULL,NULL),
 (273,34,'B - Batch B4','BATCHWISE_SECTION',144,'B - Batch B4',NULL,1,NULL,NULL,NULL,NULL),
 (274,34,'B - Batch B5','BATCHWISE_SECTION',144,'B - Batch B5',NULL,1,NULL,NULL,NULL,NULL),
 (275,34,'B - Batch B6','BATCHWISE_SECTION',144,'B - Batch B6',NULL,1,NULL,NULL,NULL,NULL),
 (276,34,'B - Batch B7','BATCHWISE_SECTION',144,'B - Batch B7',NULL,1,NULL,NULL,NULL,NULL),
 (277,34,'B - Batch B8','BATCHWISE_SECTION',144,'B - Batch B8',NULL,1,NULL,NULL,NULL,NULL),
 (278,34,'C - Batch C1','BATCHWISE_SECTION',145,'C - Batch C1',NULL,1,NULL,NULL,NULL,NULL),
 (279,34,'C - Batch C2','BATCHWISE_SECTION',145,'C - Batch C2',NULL,1,NULL,NULL,NULL,NULL),
 (280,34,'C - Batch C3','BATCHWISE_SECTION',145,'C - Batch C3',NULL,1,NULL,NULL,NULL,NULL),
 (281,34,'C - Batch C4','BATCHWISE_SECTION',145,'C - Batch C4',NULL,1,NULL,NULL,NULL,NULL),
 (282,34,'C - Batch C5','BATCHWISE_SECTION',145,'C - Batch C5',NULL,1,NULL,NULL,NULL,NULL),
 (283,34,'C - Batch C6','BATCHWISE_SECTION',145,'C - Batch C6',NULL,1,NULL,NULL,NULL,NULL),
 (284,34,'C - Batch C7','BATCHWISE_SECTION',145,'C - Batch C7',NULL,1,NULL,NULL,NULL,NULL),
 (285,34,'C - Batch C8','BATCHWISE_SECTION',145,'C - Batch C8',NULL,1,NULL,NULL,NULL,NULL),
 (286,34,'D - Batch D1','BATCHWISE_SECTION',146,'D - Batch D1',NULL,1,NULL,NULL,NULL,NULL),
 (287,34,'D - Batch D2','BATCHWISE_SECTION',146,'D - Batch D2',NULL,1,NULL,NULL,NULL,NULL),
 (288,34,'D - Batch D3','BATCHWISE_SECTION',146,'D - Batch D3',NULL,1,NULL,NULL,NULL,NULL),
 (289,34,'D - Batch D4','BATCHWISE_SECTION',146,'D - Batch D4',NULL,1,NULL,NULL,NULL,NULL),
 (290,34,'D - Batch D5','BATCHWISE_SECTION',146,'D - Batch D5',NULL,1,NULL,NULL,NULL,NULL),
 (291,34,'D - Batch D6','BATCHWISE_SECTION',146,'D - Batch D6',NULL,1,NULL,NULL,NULL,NULL),
 (292,34,'D - Batch D7','BATCHWISE_SECTION',146,'D - Batch D7',NULL,1,NULL,NULL,NULL,NULL),
 (293,34,'D - Batch D8','BATCHWISE_SECTION',146,'D - Batch D8',NULL,1,NULL,NULL,NULL,NULL),
 (294,34,'E - Batch E1','BATCHWISE_SECTION',147,'E - Batch E1',NULL,1,NULL,NULL,NULL,NULL),
 (295,34,'E - Batch E2','BATCHWISE_SECTION',147,'E - Batch E2',NULL,1,NULL,NULL,NULL,NULL),
 (296,34,'E - Batch E3','BATCHWISE_SECTION',147,'E - Batch E3',NULL,1,NULL,NULL,NULL,NULL),
 (297,34,'E - Batch E4','BATCHWISE_SECTION',147,'E - Batch E4',NULL,1,NULL,NULL,NULL,NULL),
 (298,34,'E - Batch E5','BATCHWISE_SECTION',147,'E - Batch E5',NULL,1,NULL,NULL,NULL,NULL),
 (299,34,'E - Batch E6','BATCHWISE_SECTION',147,'E - Batch E6',NULL,1,NULL,NULL,NULL,NULL),
 (300,34,'E - Batch E7','BATCHWISE_SECTION',147,'E - Batch E7',NULL,1,NULL,NULL,NULL,NULL),
 (301,34,'E - Batch E8','BATCHWISE_SECTION',147,'E - Batch E8',NULL,1,NULL,NULL,NULL,NULL),
 (302,34,'F - Batch F1','BATCHWISE_SECTION',148,'F - Batch F1',NULL,1,NULL,NULL,NULL,NULL),
 (303,34,'F - Batch F2','BATCHWISE_SECTION',148,'F - Batch F2',NULL,1,NULL,NULL,NULL,NULL),
 (304,34,'F - Batch F3','BATCHWISE_SECTION',148,'F - Batch F3',NULL,1,NULL,NULL,NULL,NULL),
 (305,34,'F - Batch F4','BATCHWISE_SECTION',148,'F - Batch F4',NULL,1,NULL,NULL,NULL,NULL),
 (306,34,'F - Batch F5','BATCHWISE_SECTION',148,'F - Batch F5',NULL,1,NULL,NULL,NULL,NULL),
 (307,34,'F - Batch F6','BATCHWISE_SECTION',148,'F - Batch F6',NULL,1,NULL,NULL,NULL,NULL),
 (308,34,'F - Batch F7','BATCHWISE_SECTION',148,'F - Batch F7',NULL,1,NULL,NULL,NULL,NULL),
 (309,34,'F - Batch F8','BATCHWISE_SECTION',148,'F - Batch F8',NULL,1,NULL,NULL,NULL,NULL),
 (310,34,'G - Batch G1','BATCHWISE_SECTION',149,'G - Batch G1',NULL,1,NULL,NULL,NULL,NULL),
 (311,34,'G - Batch G2','BATCHWISE_SECTION',149,'G - Batch G2',NULL,1,NULL,NULL,NULL,NULL),
 (312,34,'G - Batch G3','BATCHWISE_SECTION',149,'G - Batch G3',NULL,1,NULL,NULL,NULL,NULL),
 (313,34,'G - Batch G4','BATCHWISE_SECTION',149,'G - Batch G4',NULL,1,NULL,NULL,NULL,NULL),
 (314,34,'G - Batch G5','BATCHWISE_SECTION',149,'G - Batch G5',NULL,1,NULL,NULL,NULL,NULL),
 (315,34,'G - Batch G6','BATCHWISE_SECTION',149,'G - Batch G6',NULL,1,NULL,NULL,NULL,NULL),
 (316,34,'G - Batch G7','BATCHWISE_SECTION',149,'G - Batch G7',NULL,1,NULL,NULL,NULL,NULL),
 (317,34,'G - Batch G8','BATCHWISE_SECTION',149,'G - Batch G8',NULL,1,NULL,NULL,NULL,NULL),
 (318,34,'H - Batch H1','BATCHWISE_SECTION',150,'H - Batch H1',NULL,1,NULL,NULL,NULL,NULL),
 (319,34,'H - Batch H2','BATCHWISE_SECTION',150,'H - Batch H2',NULL,1,NULL,NULL,NULL,NULL),
 (320,34,'H - Batch H3','BATCHWISE_SECTION',150,'H - Batch H3',NULL,1,NULL,NULL,NULL,NULL),
 (321,34,'H - Batch H4','BATCHWISE_SECTION',150,'H - Batch H4',NULL,1,NULL,NULL,NULL,NULL),
 (322,34,'H - Batch H5','BATCHWISE_SECTION',150,'H - Batch H5',NULL,1,NULL,NULL,NULL,NULL),
 (323,34,'H - Batch H6','BATCHWISE_SECTION',150,'H - Batch H6',NULL,1,NULL,NULL,NULL,NULL),
 (324,34,'H - Batch H7','BATCHWISE_SECTION',150,'H - Batch H7',NULL,1,NULL,NULL,NULL,NULL),
 (325,34,'H - Batch H8','BATCHWISE_SECTION',150,'H - Batch H8',NULL,1,NULL,NULL,NULL,NULL),
 (326,34,'I - Batch I1','BATCHWISE_SECTION',151,'I - Batch I1',NULL,1,NULL,NULL,NULL,NULL),
 (327,34,'I - Batch I2','BATCHWISE_SECTION',151,'I - Batch I2',NULL,1,NULL,NULL,NULL,NULL),
 (328,34,'I - Batch I3','BATCHWISE_SECTION',151,'I - Batch I3',NULL,1,NULL,NULL,NULL,NULL),
 (329,34,'I - Batch I4','BATCHWISE_SECTION',151,'I - Batch I4',NULL,1,NULL,NULL,NULL,NULL),
 (330,34,'I - Batch I5','BATCHWISE_SECTION',151,'I - Batch I5',NULL,1,NULL,NULL,NULL,NULL),
 (331,34,'I - Batch I6','BATCHWISE_SECTION',151,'I - Batch I6',NULL,1,NULL,NULL,NULL,NULL),
 (332,34,'I - Batch I7','BATCHWISE_SECTION',151,'I - Batch I7',NULL,1,NULL,NULL,NULL,NULL),
 (333,34,'I - Batch I8','BATCHWISE_SECTION',151,'I - Batch I8',NULL,1,NULL,NULL,NULL,NULL),
 (334,34,'J - Batch J1','BATCHWISE_SECTION',152,'J - Batch J1',NULL,1,NULL,NULL,NULL,NULL),
 (335,34,'J - Batch J2','BATCHWISE_SECTION',152,'J - Batch J2',NULL,1,NULL,NULL,NULL,NULL),
 (336,34,'J - Batch J3','BATCHWISE_SECTION',152,'J - Batch J3',NULL,1,NULL,NULL,NULL,NULL),
 (337,34,'J - Batch J4','BATCHWISE_SECTION',152,'J - Batch J4',NULL,1,NULL,NULL,NULL,NULL),
 (338,34,'J - Batch J5','BATCHWISE_SECTION',152,'J - Batch J5',NULL,1,NULL,NULL,NULL,NULL),
 (339,34,'J - Batch J6','BATCHWISE_SECTION',152,'J - Batch J6',NULL,1,NULL,NULL,NULL,NULL),
 (340,34,'J - Batch J7','BATCHWISE_SECTION',152,'J - Batch J7',NULL,1,NULL,NULL,NULL,NULL),
 (341,34,'J - Batch J8','BATCHWISE_SECTION',152,'J - Batch J8',NULL,1,NULL,NULL,NULL,NULL),
 (342,34,'K - Batch K1','BATCHWISE_SECTION',153,'K - Batch k1',NULL,1,NULL,NULL,NULL,NULL),
 (343,34,'K - Batch K2','BATCHWISE_SECTION',153,'K - Batch k2',NULL,1,NULL,NULL,NULL,NULL),
 (344,34,'K - Batch K3','BATCHWISE_SECTION',153,'K - Batch k3',NULL,1,NULL,NULL,NULL,NULL),
 (345,34,'K - Batch K4','BATCHWISE_SECTION',153,'K - Batch k4',NULL,1,NULL,NULL,NULL,NULL),
 (346,34,'K - Batch K5','BATCHWISE_SECTION',153,'K - Batch k5',NULL,1,NULL,NULL,NULL,NULL),
 (347,34,'K - Batch K6','BATCHWISE_SECTION',153,'K - Batch k6',NULL,1,NULL,NULL,NULL,NULL),
 (348,34,'K - Batch K7','BATCHWISE_SECTION',153,'K - Batch k7',NULL,1,NULL,NULL,NULL,NULL),
 (349,34,'K - Batch K8','BATCHWISE_SECTION',153,'K - Batch k8',NULL,1,NULL,NULL,NULL,NULL),
 (350,34,'L - Batch L1','BATCHWISE_SECTION',154,'L - Batch L1',NULL,1,NULL,NULL,NULL,NULL),
 (351,34,'L - Batch L2','BATCHWISE_SECTION',154,'L - Batch L2',NULL,1,NULL,NULL,NULL,NULL),
 (352,34,'L - Batch L3','BATCHWISE_SECTION',154,'L - Batch L3',NULL,1,NULL,NULL,NULL,NULL),
 (353,34,'L - Batch L4','BATCHWISE_SECTION',154,'L - Batch L4',NULL,1,NULL,NULL,NULL,NULL),
 (354,34,'L - Batch L5','BATCHWISE_SECTION',154,'L - Batch L5',NULL,1,NULL,NULL,NULL,NULL),
 (355,34,'L - Batch L6','BATCHWISE_SECTION',154,'L - Batch L6',NULL,1,NULL,NULL,NULL,NULL),
 (356,34,'L - Batch L7','BATCHWISE_SECTION',154,'L - Batch L7',NULL,1,NULL,NULL,NULL,NULL),
 (357,34,'L - Batch L8','BATCHWISE_SECTION',154,'L - Batch L8',NULL,1,NULL,NULL,NULL,NULL),
 (358,34,'AE-A - Batch A1','FIRSTYEAR_BATCHWISE_SECTION',226,'AE-A - Batch A1',NULL,1,NULL,NULL,NULL,NULL),
 (359,34,'AE-A - Batch A2','FIRSTYEAR_BATCHWISE_SECTION',226,'AE-A - Batch A2',NULL,1,NULL,NULL,NULL,NULL),
 (360,34,'AE-A - Batch A3','FIRSTYEAR_BATCHWISE_SECTION',226,'AE-A - Batch A3',NULL,1,NULL,NULL,NULL,NULL),
 (361,34,'AE-A - Batch A4','FIRSTYEAR_BATCHWISE_SECTION',226,'AE-A - Batch A4',NULL,1,NULL,NULL,NULL,NULL),
 (362,34,'AE-A - Batch A5','FIRSTYEAR_BATCHWISE_SECTION',226,'AE-A - Batch A5',NULL,1,NULL,NULL,NULL,NULL),
 (363,34,'AE-A - Batch A6','FIRSTYEAR_BATCHWISE_SECTION',226,'AE-A - Batch A6',NULL,1,NULL,NULL,NULL,NULL),
 (364,34,'AE-A - Batch A7','FIRSTYEAR_BATCHWISE_SECTION',226,'AE-A - Batch A7',NULL,1,NULL,NULL,NULL,NULL),
 (365,34,'AE-A - Batch A8','FIRSTYEAR_BATCHWISE_SECTION',226,'AE-A - Batch A8',NULL,1,NULL,NULL,NULL,NULL),
 (366,34,'AE-B - Batch B1','FIRSTYEAR_BATCHWISE_SECTION',227,'AE-B - Batch B1',NULL,1,NULL,NULL,NULL,NULL),
 (367,34,'AE-B - Batch B2','FIRSTYEAR_BATCHWISE_SECTION',227,'AE-B - Batch B2',NULL,1,NULL,NULL,NULL,NULL),
 (368,34,'AE-B - Batch B3','FIRSTYEAR_BATCHWISE_SECTION',227,'AE-B - Batch B3',NULL,1,NULL,NULL,NULL,NULL),
 (369,34,'AE-B - Batch B4','FIRSTYEAR_BATCHWISE_SECTION',227,'AE-B - Batch B4',NULL,1,NULL,NULL,NULL,NULL),
 (370,34,'AE-B - Batch B5','FIRSTYEAR_BATCHWISE_SECTION',227,'AE-B - Batch B5',NULL,1,NULL,NULL,NULL,NULL),
 (371,34,'AE-B - Batch B6','FIRSTYEAR_BATCHWISE_SECTION',227,'AE-B - Batch B6',NULL,1,NULL,NULL,NULL,NULL),
 (372,34,'AE-B - Batch B7','FIRSTYEAR_BATCHWISE_SECTION',227,'AE-B - Batch B7',NULL,1,NULL,NULL,NULL,NULL),
 (373,34,'AE-B - Batch B8','FIRSTYEAR_BATCHWISE_SECTION',227,'AE-B - Batch B8',NULL,1,NULL,NULL,NULL,NULL),
 (374,34,'AE-C - Batch C1','FIRSTYEAR_BATCHWISE_SECTION',228,'AE-C - Batch C1',NULL,1,NULL,NULL,NULL,NULL),
 (375,34,'AE-C - Batch C2','FIRSTYEAR_BATCHWISE_SECTION',228,'AE-C - Batch C2',NULL,1,NULL,NULL,NULL,NULL),
 (376,34,'AE-C - Batch C3','FIRSTYEAR_BATCHWISE_SECTION',228,'AE-C - Batch C3',NULL,1,NULL,NULL,NULL,NULL),
 (377,34,'AE-C - Batch C4','FIRSTYEAR_BATCHWISE_SECTION',228,'AE-C - Batch C4',NULL,1,NULL,NULL,NULL,NULL),
 (378,34,'AE-C - Batch C5','FIRSTYEAR_BATCHWISE_SECTION',228,'AE-C - Batch C5',NULL,1,NULL,NULL,NULL,NULL),
 (379,34,'AE-C - Batch C6','FIRSTYEAR_BATCHWISE_SECTION',228,'AE-C - Batch C6',NULL,1,NULL,NULL,NULL,NULL),
 (380,34,'AE-C - Batch C7','FIRSTYEAR_BATCHWISE_SECTION',228,'AE-C - Batch C7',NULL,1,NULL,NULL,NULL,NULL),
 (381,34,'AE-C - Batch C8','FIRSTYEAR_BATCHWISE_SECTION',228,'AE-C - Batch C8',NULL,1,NULL,NULL,NULL,NULL),
 (382,34,'AE-D - Batch D1','FIRSTYEAR_BATCHWISE_SECTION',229,'AE-D - Batch D1',NULL,1,NULL,NULL,NULL,NULL),
 (383,34,'AE-D - Batch D2','FIRSTYEAR_BATCHWISE_SECTION',229,'AE-D - Batch D2',NULL,1,NULL,NULL,NULL,NULL),
 (384,34,'AE-D - Batch D3','FIRSTYEAR_BATCHWISE_SECTION',229,'AE-D - Batch D3',NULL,1,NULL,NULL,NULL,NULL),
 (385,34,'AE-D - Batch D4','FIRSTYEAR_BATCHWISE_SECTION',229,'AE-D - Batch D4',NULL,1,NULL,NULL,NULL,NULL),
 (386,34,'AE-D - Batch D5','FIRSTYEAR_BATCHWISE_SECTION',229,'AE-D - Batch D5',NULL,1,NULL,NULL,NULL,NULL),
 (387,34,'AE-D - Batch D6','FIRSTYEAR_BATCHWISE_SECTION',229,'AE-D - Batch D6',NULL,1,NULL,NULL,NULL,NULL),
 (388,34,'AE-D - Batch D7','FIRSTYEAR_BATCHWISE_SECTION',229,'AE-D - Batch D7',NULL,1,NULL,NULL,NULL,NULL),
 (389,34,'AE-D - Batch D8','FIRSTYEAR_BATCHWISE_SECTION',229,'AE-D - Batch D8',NULL,1,NULL,NULL,NULL,NULL),
 (390,34,'AE-E - Batch E1','FIRSTYEAR_BATCHWISE_SECTION',230,'AE-E - Batch E1',NULL,1,NULL,NULL,NULL,NULL),
 (391,34,'AE-E - Batch E2','FIRSTYEAR_BATCHWISE_SECTION',230,'AE-E - Batch E2',NULL,1,NULL,NULL,NULL,NULL),
 (392,34,'AE-E - Batch E3','FIRSTYEAR_BATCHWISE_SECTION',230,'AE-E - Batch E3',NULL,1,NULL,NULL,NULL,NULL),
 (393,34,'AE-E - Batch E4','FIRSTYEAR_BATCHWISE_SECTION',230,'AE-E - Batch E4',NULL,1,NULL,NULL,NULL,NULL),
 (394,34,'AE-E - Batch E5','FIRSTYEAR_BATCHWISE_SECTION',230,'AE-E - Batch E5',NULL,1,NULL,NULL,NULL,NULL),
 (395,34,'AE-E - Batch E6','FIRSTYEAR_BATCHWISE_SECTION',230,'AE-E - Batch E6',NULL,1,NULL,NULL,NULL,NULL),
 (396,34,'AE-E - Batch E7','FIRSTYEAR_BATCHWISE_SECTION',230,'AE-E - Batch E7',NULL,1,NULL,NULL,NULL,NULL),
 (397,34,'AE-E - Batch E8','FIRSTYEAR_BATCHWISE_SECTION',230,'AE-E - Batch E8',NULL,1,NULL,NULL,NULL,NULL),
 (398,34,'CSE-A - Batch A1','FIRSTYEAR_BATCHWISE_SECTION',231,'CSE-A - Batch A1',NULL,1,NULL,NULL,NULL,NULL),
 (399,34,'CSE-A - Batch A2','FIRSTYEAR_BATCHWISE_SECTION',231,'CSE-A - Batch A2',NULL,1,NULL,NULL,NULL,NULL),
 (400,34,'CSE-A - Batch A3','FIRSTYEAR_BATCHWISE_SECTION',231,'CSE-A - Batch A3',NULL,1,NULL,NULL,NULL,NULL),
 (401,34,'CSE-A - Batch A4','FIRSTYEAR_BATCHWISE_SECTION',231,'CSE-A - Batch A4',NULL,1,NULL,NULL,NULL,NULL),
 (402,34,'CSE-A - Batch A5','FIRSTYEAR_BATCHWISE_SECTION',231,'CSE-A - Batch A5',NULL,1,NULL,NULL,NULL,NULL),
 (403,34,'CSE-A - Batch A6','FIRSTYEAR_BATCHWISE_SECTION',231,'CSE-A - Batch A6',NULL,1,NULL,NULL,NULL,NULL),
 (404,34,'CSE-A - Batch A7','FIRSTYEAR_BATCHWISE_SECTION',231,'CSE-A - Batch A7',NULL,1,NULL,NULL,NULL,NULL),
 (405,34,'CSE-A - Batch A8','FIRSTYEAR_BATCHWISE_SECTION',231,'CSE-A - Batch A8',NULL,1,NULL,NULL,NULL,NULL),
 (406,34,'CSE-B - Batch B1','FIRSTYEAR_BATCHWISE_SECTION',232,'CSE-B - Batch B1',NULL,1,NULL,NULL,NULL,NULL),
 (407,34,'CSE-B - Batch B2','FIRSTYEAR_BATCHWISE_SECTION',232,'CSE-B - Batch B2',NULL,1,NULL,NULL,NULL,NULL),
 (408,34,'CSE-B - Batch B3','FIRSTYEAR_BATCHWISE_SECTION',232,'CSE-B - Batch B3',NULL,1,NULL,NULL,NULL,NULL),
 (409,34,'CSE-B - Batch B4','FIRSTYEAR_BATCHWISE_SECTION',232,'CSE-B - Batch B4',NULL,1,NULL,NULL,NULL,NULL),
 (410,34,'CSE-B - Batch B5','FIRSTYEAR_BATCHWISE_SECTION',232,'CSE-B - Batch B5',NULL,1,NULL,NULL,NULL,NULL),
 (411,34,'CSE-B - Batch B6','FIRSTYEAR_BATCHWISE_SECTION',232,'CSE-B - Batch B6',NULL,1,NULL,NULL,NULL,NULL),
 (412,34,'CSE-B - Batch B7','FIRSTYEAR_BATCHWISE_SECTION',232,'CSE-B - Batch B7',NULL,1,NULL,NULL,NULL,NULL),
 (413,34,'CSE-B - Batch B8','FIRSTYEAR_BATCHWISE_SECTION',232,'CSE-B - Batch B8',NULL,1,NULL,NULL,NULL,NULL),
 (414,34,'CSE-C - Batch C1','FIRSTYEAR_BATCHWISE_SECTION',233,'CSE-C - Batch C1',NULL,1,NULL,NULL,NULL,NULL),
 (415,34,'CSE-C - Batch C2','FIRSTYEAR_BATCHWISE_SECTION',233,'CSE-C - Batch C2',NULL,1,NULL,NULL,NULL,NULL),
 (416,34,'CSE-C - Batch C3','FIRSTYEAR_BATCHWISE_SECTION',233,'CSE-C - Batch C3',NULL,1,NULL,NULL,NULL,NULL),
 (417,34,'CSE-C - Batch C4','FIRSTYEAR_BATCHWISE_SECTION',233,'CSE-C - Batch C4',NULL,1,NULL,NULL,NULL,NULL),
 (418,34,'CSE-C - Batch C5','FIRSTYEAR_BATCHWISE_SECTION',233,'CSE-C - Batch C5',NULL,1,NULL,NULL,NULL,NULL),
 (419,34,'CSE-C - Batch C6','FIRSTYEAR_BATCHWISE_SECTION',233,'CSE-C - Batch C6',NULL,1,NULL,NULL,NULL,NULL),
 (420,34,'CSE-C - Batch C7','FIRSTYEAR_BATCHWISE_SECTION',233,'CSE-C - Batch C7',NULL,1,NULL,NULL,NULL,NULL),
 (421,34,'CSE-C - Batch C8','FIRSTYEAR_BATCHWISE_SECTION',233,'CSE-C - Batch C8',NULL,1,NULL,NULL,NULL,NULL),
 (422,34,'CSE-D - Batch D1','FIRSTYEAR_BATCHWISE_SECTION',234,'CSE-D - Batch D1',NULL,1,NULL,NULL,NULL,NULL),
 (423,34,'CSE-D - Batch D2','FIRSTYEAR_BATCHWISE_SECTION',234,'CSE-D - Batch D2',NULL,1,NULL,NULL,NULL,NULL),
 (424,34,'CSE-D - Batch D3','FIRSTYEAR_BATCHWISE_SECTION',234,'CSE-D - Batch D3',NULL,1,NULL,NULL,NULL,NULL),
 (425,34,'CSE-D - Batch D4','FIRSTYEAR_BATCHWISE_SECTION',234,'CSE-D - Batch D4',NULL,1,NULL,NULL,NULL,NULL),
 (426,34,'CSE-D - Batch D5','FIRSTYEAR_BATCHWISE_SECTION',234,'CSE-D - Batch D5',NULL,1,NULL,NULL,NULL,NULL),
 (427,34,'CSE-D - Batch D6','FIRSTYEAR_BATCHWISE_SECTION',234,'CSE-D - Batch D6',NULL,1,NULL,NULL,NULL,NULL),
 (428,34,'CSE-D - Batch D7','FIRSTYEAR_BATCHWISE_SECTION',234,'CSE-D - Batch D7',NULL,1,NULL,NULL,NULL,NULL),
 (429,34,'CSE-D - Batch D8','FIRSTYEAR_BATCHWISE_SECTION',234,'CSE-D - Batch D8',NULL,1,NULL,NULL,NULL,NULL),
 (430,34,'CSE-E - Batch E1','FIRSTYEAR_BATCHWISE_SECTION',235,'CSE-E - Batch E1',NULL,1,NULL,NULL,NULL,NULL),
 (431,34,'CSE-E - Batch E2','FIRSTYEAR_BATCHWISE_SECTION',235,'CSE-E - Batch E2',NULL,1,NULL,NULL,NULL,NULL),
 (432,34,'CSE-E - Batch E3','FIRSTYEAR_BATCHWISE_SECTION',235,'CSE-E - Batch E3',NULL,1,NULL,NULL,NULL,NULL),
 (433,34,'CSE-E - Batch E4','FIRSTYEAR_BATCHWISE_SECTION',235,'CSE-E - Batch E4',NULL,1,NULL,NULL,NULL,NULL),
 (434,34,'CSE-E - Batch E5','FIRSTYEAR_BATCHWISE_SECTION',235,'CSE-E - Batch E5',NULL,1,NULL,NULL,NULL,NULL),
 (435,34,'CSE-E - Batch E6','FIRSTYEAR_BATCHWISE_SECTION',235,'CSE-E - Batch E6',NULL,1,NULL,NULL,NULL,NULL),
 (436,34,'CSE-E - Batch E7','FIRSTYEAR_BATCHWISE_SECTION',235,'CSE-E - Batch E7',NULL,1,NULL,NULL,NULL,NULL),
 (437,34,'CSE-E - Batch E8','FIRSTYEAR_BATCHWISE_SECTION',235,'CSE-E - Batch E8',NULL,1,NULL,NULL,NULL,NULL),
 (438,34,'EC-A - Batch A1','FIRSTYEAR_BATCHWISE_SECTION',236,'EC-A - Batch A1',NULL,1,NULL,NULL,NULL,NULL),
 (439,34,'EC-A - Batch A2','FIRSTYEAR_BATCHWISE_SECTION',236,'EC-A - Batch A2',NULL,1,NULL,NULL,NULL,NULL),
 (440,34,'EC-A - Batch A3','FIRSTYEAR_BATCHWISE_SECTION',236,'EC-A - Batch A3',NULL,1,NULL,NULL,NULL,NULL),
 (441,34,'EC-A - Batch A4','FIRSTYEAR_BATCHWISE_SECTION',236,'EC-A - Batch A4',NULL,1,NULL,NULL,NULL,NULL),
 (442,34,'EC-A - Batch A5','FIRSTYEAR_BATCHWISE_SECTION',236,'EC-A - Batch A5',NULL,1,NULL,NULL,NULL,NULL),
 (443,34,'EC-A - Batch A6','FIRSTYEAR_BATCHWISE_SECTION',236,'EC-A - Batch A6',NULL,1,NULL,NULL,NULL,NULL),
 (444,34,'EC-A - Batch A7','FIRSTYEAR_BATCHWISE_SECTION',236,'EC-A - Batch A7',NULL,1,NULL,NULL,NULL,NULL),
 (445,34,'EC-A - Batch A8','FIRSTYEAR_BATCHWISE_SECTION',236,'EC-A - Batch A8',NULL,1,NULL,NULL,NULL,NULL),
 (446,34,'EC-B - Batch B1','FIRSTYEAR_BATCHWISE_SECTION',237,'EC-B - Batch B1',NULL,1,NULL,NULL,NULL,NULL),
 (447,34,'EC-B - Batch B2','FIRSTYEAR_BATCHWISE_SECTION',237,'EC-B - Batch B2',NULL,1,NULL,NULL,NULL,NULL),
 (448,34,'EC-B - Batch B3','FIRSTYEAR_BATCHWISE_SECTION',237,'EC-B - Batch B3',NULL,1,NULL,NULL,NULL,NULL),
 (449,34,'EC-B - Batch B4','FIRSTYEAR_BATCHWISE_SECTION',237,'EC-B - Batch B4',NULL,1,NULL,NULL,NULL,NULL),
 (450,34,'EC-B - Batch B5','FIRSTYEAR_BATCHWISE_SECTION',237,'EC-B - Batch B5',NULL,1,NULL,NULL,NULL,NULL),
 (451,34,'EC-B - Batch B6','FIRSTYEAR_BATCHWISE_SECTION',237,'EC-B - Batch B6',NULL,1,NULL,NULL,NULL,NULL),
 (452,34,'EC-B - Batch B7','FIRSTYEAR_BATCHWISE_SECTION',237,'EC-B - Batch B7',NULL,1,NULL,NULL,NULL,NULL),
 (453,34,'EC-B - Batch B8','FIRSTYEAR_BATCHWISE_SECTION',237,'EC-B - Batch B8',NULL,1,NULL,NULL,NULL,NULL),
 (454,34,'EC-C - Batch C1','FIRSTYEAR_BATCHWISE_SECTION',238,'EC-C - Batch C1',NULL,1,NULL,NULL,NULL,NULL),
 (455,34,'EC-C - Batch C2','FIRSTYEAR_BATCHWISE_SECTION',238,'EC-C - Batch C2',NULL,1,NULL,NULL,NULL,NULL),
 (456,34,'EC-C - Batch C3','FIRSTYEAR_BATCHWISE_SECTION',238,'EC-C - Batch C3',NULL,1,NULL,NULL,NULL,NULL),
 (457,34,'EC-C - Batch C4','FIRSTYEAR_BATCHWISE_SECTION',238,'EC-C - Batch C4',NULL,1,NULL,NULL,NULL,NULL),
 (458,34,'EC-C - Batch C5','FIRSTYEAR_BATCHWISE_SECTION',238,'EC-C - Batch C5',NULL,1,NULL,NULL,NULL,NULL),
 (459,34,'EC-C - Batch C6','FIRSTYEAR_BATCHWISE_SECTION',238,'EC-C - Batch C6',NULL,1,NULL,NULL,NULL,NULL),
 (460,34,'EC-C - Batch C7','FIRSTYEAR_BATCHWISE_SECTION',238,'EC-C - Batch C7',NULL,1,NULL,NULL,NULL,NULL),
 (461,34,'EC-C - Batch C8','FIRSTYEAR_BATCHWISE_SECTION',238,'EC-C - Batch C8',NULL,1,NULL,NULL,NULL,NULL),
 (462,34,'EC-D - Batch D1','FIRSTYEAR_BATCHWISE_SECTION',239,'EC-D - Batch D1',NULL,1,NULL,NULL,NULL,NULL),
 (463,34,'EC-D - Batch D2','FIRSTYEAR_BATCHWISE_SECTION',239,'EC-D - Batch D2',NULL,1,NULL,NULL,NULL,NULL),
 (464,34,'EC-D - Batch D3','FIRSTYEAR_BATCHWISE_SECTION',239,'EC-D - Batch D3',NULL,1,NULL,NULL,NULL,NULL),
 (465,34,'EC-D - Batch D4','FIRSTYEAR_BATCHWISE_SECTION',239,'EC-D - Batch D4',NULL,1,NULL,NULL,NULL,NULL),
 (466,34,'EC-D - Batch D5','FIRSTYEAR_BATCHWISE_SECTION',239,'EC-D - Batch D5',NULL,1,NULL,NULL,NULL,NULL),
 (467,34,'EC-D - Batch D6','FIRSTYEAR_BATCHWISE_SECTION',239,'EC-D - Batch D6',NULL,1,NULL,NULL,NULL,NULL),
 (468,34,'EC-D - Batch D7','FIRSTYEAR_BATCHWISE_SECTION',239,'EC-D - Batch D7',NULL,1,NULL,NULL,NULL,NULL),
 (469,34,'EC-D - Batch D8','FIRSTYEAR_BATCHWISE_SECTION',239,'EC-D - Batch D8',NULL,1,NULL,NULL,NULL,NULL),
 (470,34,'EC-E - Batch E1','FIRSTYEAR_BATCHWISE_SECTION',240,'EC-E - Batch E1',NULL,1,NULL,NULL,NULL,NULL),
 (471,34,'EC-E - Batch E2','FIRSTYEAR_BATCHWISE_SECTION',240,'EC-E - Batch E2',NULL,1,NULL,NULL,NULL,NULL),
 (472,34,'EC-E - Batch E3','FIRSTYEAR_BATCHWISE_SECTION',240,'EC-E - Batch E3',NULL,1,NULL,NULL,NULL,NULL),
 (473,34,'EC-E - Batch E4','FIRSTYEAR_BATCHWISE_SECTION',240,'EC-E - Batch E4',NULL,1,NULL,NULL,NULL,NULL),
 (474,34,'EC-E - Batch E5','FIRSTYEAR_BATCHWISE_SECTION',240,'EC-E - Batch E5',NULL,1,NULL,NULL,NULL,NULL),
 (475,34,'EC-E - Batch E6','FIRSTYEAR_BATCHWISE_SECTION',240,'EC-E - Batch E6',NULL,1,NULL,NULL,NULL,NULL),
 (476,34,'EC-E - Batch E7','FIRSTYEAR_BATCHWISE_SECTION',240,'EC-E - Batch E7',NULL,1,NULL,NULL,NULL,NULL),
 (477,34,'EC-E - Batch E8','FIRSTYEAR_BATCHWISE_SECTION',240,'EC-E - Batch E8',NULL,1,NULL,NULL,NULL,NULL),
 (478,34,'IT-A - Batch A1','FIRSTYEAR_BATCHWISE_SECTION',241,'IT-A - Batch A1',NULL,1,NULL,NULL,NULL,NULL),
 (479,34,'IT-A - Batch A2','FIRSTYEAR_BATCHWISE_SECTION',241,'IT-A - Batch A2',NULL,1,NULL,NULL,NULL,NULL),
 (480,34,'IT-A - Batch A3','FIRSTYEAR_BATCHWISE_SECTION',241,'IT-A - Batch A3',NULL,1,NULL,NULL,NULL,NULL),
 (481,34,'IT-A - Batch A4','FIRSTYEAR_BATCHWISE_SECTION',241,'IT-A - Batch A4',NULL,1,NULL,NULL,NULL,NULL),
 (482,34,'IT-A - Batch A5','FIRSTYEAR_BATCHWISE_SECTION',241,'IT-A - Batch A5',NULL,1,NULL,NULL,NULL,NULL),
 (483,34,'IT-A - Batch A6','FIRSTYEAR_BATCHWISE_SECTION',241,'IT-A - Batch A6',NULL,1,NULL,NULL,NULL,NULL),
 (484,34,'IT-A - Batch A7','FIRSTYEAR_BATCHWISE_SECTION',241,'IT-A - Batch A7',NULL,1,NULL,NULL,NULL,NULL),
 (485,34,'IT-A - Batch A8','FIRSTYEAR_BATCHWISE_SECTION',241,'IT-A - Batch A8',NULL,1,NULL,NULL,NULL,NULL),
 (486,34,'IT-B - Batch B1','FIRSTYEAR_BATCHWISE_SECTION',242,'IT-B - Batch B1',NULL,1,NULL,NULL,NULL,NULL),
 (487,34,'IT-B - Batch B2','FIRSTYEAR_BATCHWISE_SECTION',242,'IT-B - Batch B2',NULL,1,NULL,NULL,NULL,NULL),
 (488,34,'IT-B - Batch B3','FIRSTYEAR_BATCHWISE_SECTION',242,'IT-B - Batch B3',NULL,1,NULL,NULL,NULL,NULL),
 (489,34,'IT-B - Batch B4','FIRSTYEAR_BATCHWISE_SECTION',242,'IT-B - Batch B4',NULL,1,NULL,NULL,NULL,NULL),
 (490,34,'IT-B - Batch B5','FIRSTYEAR_BATCHWISE_SECTION',242,'IT-B - Batch B5',NULL,1,NULL,NULL,NULL,NULL),
 (491,34,'IT-B - Batch B6','FIRSTYEAR_BATCHWISE_SECTION',242,'IT-B - Batch B6',NULL,1,NULL,NULL,NULL,NULL),
 (492,34,'IT-B - Batch B7','FIRSTYEAR_BATCHWISE_SECTION',242,'IT-B - Batch B7',NULL,1,NULL,NULL,NULL,NULL),
 (493,34,'IT-B - Batch B8','FIRSTYEAR_BATCHWISE_SECTION',242,'IT-B - Batch B8',NULL,1,NULL,NULL,NULL,NULL),
 (494,34,'IT-C - Batch C1','FIRSTYEAR_BATCHWISE_SECTION',243,'IT-C - Batch C1',NULL,1,NULL,NULL,NULL,NULL),
 (495,34,'IT-C - Batch C2','FIRSTYEAR_BATCHWISE_SECTION',243,'IT-C - Batch C2',NULL,1,NULL,NULL,NULL,NULL),
 (496,34,'IT-C - Batch C3','FIRSTYEAR_BATCHWISE_SECTION',243,'IT-C - Batch C3',NULL,1,NULL,NULL,NULL,NULL),
 (497,34,'IT-C - Batch C4','FIRSTYEAR_BATCHWISE_SECTION',243,'IT-C - Batch C4',NULL,1,NULL,NULL,NULL,NULL),
 (498,34,'IT-C - Batch C5','FIRSTYEAR_BATCHWISE_SECTION',243,'IT-C - Batch C5',NULL,1,NULL,NULL,NULL,NULL),
 (499,34,'IT-C - Batch C6','FIRSTYEAR_BATCHWISE_SECTION',243,'IT-C - Batch C6',NULL,1,NULL,NULL,NULL,NULL),
 (500,34,'IT-C - Batch C7','FIRSTYEAR_BATCHWISE_SECTION',243,'IT-C - Batch C7',NULL,1,NULL,NULL,NULL,NULL),
 (501,34,'IT-C - Batch C8','FIRSTYEAR_BATCHWISE_SECTION',243,'IT-C - Batch C8',NULL,1,NULL,NULL,NULL,NULL),
 (502,34,'IT-D - Batch D1','FIRSTYEAR_BATCHWISE_SECTION',244,'IT-D - Batch D1',NULL,1,NULL,NULL,NULL,NULL),
 (503,34,'IT-D - Batch D2','FIRSTYEAR_BATCHWISE_SECTION',244,'IT-D - Batch D2',NULL,1,NULL,NULL,NULL,NULL),
 (504,34,'IT-D - Batch D3','FIRSTYEAR_BATCHWISE_SECTION',244,'IT-D - Batch D3',NULL,1,NULL,NULL,NULL,NULL),
 (505,34,'IT-D - Batch D4','FIRSTYEAR_BATCHWISE_SECTION',244,'IT-D - Batch D4',NULL,1,NULL,NULL,NULL,NULL),
 (506,34,'IT-D - Batch D5','FIRSTYEAR_BATCHWISE_SECTION',244,'IT-D - Batch D5',NULL,1,NULL,NULL,NULL,NULL),
 (507,34,'IT-D - Batch D6','FIRSTYEAR_BATCHWISE_SECTION',244,'IT-D - Batch D6',NULL,1,NULL,NULL,NULL,NULL),
 (508,34,'IT-D - Batch D7','FIRSTYEAR_BATCHWISE_SECTION',244,'IT-D - Batch D7',NULL,1,NULL,NULL,NULL,NULL),
 (509,34,'IT-D - Batch D8','FIRSTYEAR_BATCHWISE_SECTION',244,'IT-D - Batch D8',NULL,1,NULL,NULL,NULL,NULL),
 (510,34,'IT-E - Batch E1','FIRSTYEAR_BATCHWISE_SECTION',245,'IT-E - Batch E1',NULL,1,NULL,NULL,NULL,NULL),
 (511,34,'IT-E - Batch E2','FIRSTYEAR_BATCHWISE_SECTION',245,'IT-E - Batch E2',NULL,1,NULL,NULL,NULL,NULL),
 (512,34,'IT-E - Batch E3','FIRSTYEAR_BATCHWISE_SECTION',245,'IT-E - Batch E3',NULL,1,NULL,NULL,NULL,NULL),
 (513,34,'IT-E - Batch E4','FIRSTYEAR_BATCHWISE_SECTION',245,'IT-E - Batch E4',NULL,1,NULL,NULL,NULL,NULL),
 (514,34,'IT-E - Batch E5','FIRSTYEAR_BATCHWISE_SECTION',245,'IT-E - Batch E5',NULL,1,NULL,NULL,NULL,NULL),
 (515,34,'IT-E - Batch E6','FIRSTYEAR_BATCHWISE_SECTION',245,'IT-E - Batch E6',NULL,1,NULL,NULL,NULL,NULL),
 (516,34,'IT-E - Batch E7','FIRSTYEAR_BATCHWISE_SECTION',245,'IT-E - Batch E7',NULL,1,NULL,NULL,NULL,NULL),
 (517,34,'IT-E - Batch E8','FIRSTYEAR_BATCHWISE_SECTION',245,'IT-E - Batch E8',NULL,1,NULL,NULL,NULL,NULL),
 (518,34,'ME-A - Batch A1','FIRSTYEAR_BATCHWISE_SECTION',246,'ME-A - Batch A1',NULL,1,NULL,NULL,NULL,NULL),
 (519,34,'ME-A - Batch A2','FIRSTYEAR_BATCHWISE_SECTION',246,'ME-A - Batch A2',NULL,1,NULL,NULL,NULL,NULL),
 (520,34,'ME-A - Batch A3','FIRSTYEAR_BATCHWISE_SECTION',246,'ME-A - Batch A3',NULL,1,NULL,NULL,NULL,NULL),
 (521,34,'ME-A - Batch A4','FIRSTYEAR_BATCHWISE_SECTION',246,'ME-A - Batch A4',NULL,1,NULL,NULL,NULL,NULL),
 (522,34,'ME-A - Batch A5','FIRSTYEAR_BATCHWISE_SECTION',246,'ME-A - Batch A5',NULL,1,NULL,NULL,NULL,NULL),
 (523,34,'ME-A - Batch A6','FIRSTYEAR_BATCHWISE_SECTION',246,'ME-A - Batch A6',NULL,1,NULL,NULL,NULL,NULL),
 (524,34,'ME-A - Batch A7','FIRSTYEAR_BATCHWISE_SECTION',246,'ME-A - Batch A7',NULL,1,NULL,NULL,NULL,NULL),
 (525,34,'ME-A - Batch A8','FIRSTYEAR_BATCHWISE_SECTION',246,'ME-A - Batch A8',NULL,1,NULL,NULL,NULL,NULL),
 (526,34,'ME-B - Batch B1','FIRSTYEAR_BATCHWISE_SECTION',247,'ME-B - Batch B1',NULL,1,NULL,NULL,NULL,NULL),
 (527,34,'ME-B - Batch B2','FIRSTYEAR_BATCHWISE_SECTION',247,'ME-B - Batch B2',NULL,1,NULL,NULL,NULL,NULL),
 (528,34,'ME-B - Batch B3','FIRSTYEAR_BATCHWISE_SECTION',247,'ME-B - Batch B3',NULL,1,NULL,NULL,NULL,NULL),
 (529,34,'ME-B - Batch B4','FIRSTYEAR_BATCHWISE_SECTION',247,'ME-B - Batch B4',NULL,1,NULL,NULL,NULL,NULL),
 (530,34,'ME-B - Batch B5','FIRSTYEAR_BATCHWISE_SECTION',247,'ME-B - Batch B5',NULL,1,NULL,NULL,NULL,NULL),
 (531,34,'ME-B - Batch B6','FIRSTYEAR_BATCHWISE_SECTION',247,'ME-B - Batch B6',NULL,1,NULL,NULL,NULL,NULL),
 (532,34,'ME-B - Batch B7','FIRSTYEAR_BATCHWISE_SECTION',247,'ME-B - Batch B7',NULL,1,NULL,NULL,NULL,NULL),
 (533,34,'ME-B - Batch B8','FIRSTYEAR_BATCHWISE_SECTION',247,'ME-B - Batch B8',NULL,1,NULL,NULL,NULL,NULL),
 (534,34,'ME-C - Batch C1','FIRSTYEAR_BATCHWISE_SECTION',248,'ME-C - Batch C1',NULL,1,NULL,NULL,NULL,NULL),
 (535,34,'ME-C - Batch C2','FIRSTYEAR_BATCHWISE_SECTION',248,'ME-C - Batch C2',NULL,1,NULL,NULL,NULL,NULL),
 (536,34,'ME-C - Batch C3','FIRSTYEAR_BATCHWISE_SECTION',248,'ME-C - Batch C3',NULL,1,NULL,NULL,NULL,NULL),
 (537,34,'ME-C - Batch C4','FIRSTYEAR_BATCHWISE_SECTION',248,'ME-C - Batch C4',NULL,1,NULL,NULL,NULL,NULL),
 (538,34,'ME-C - Batch C5','FIRSTYEAR_BATCHWISE_SECTION',248,'ME-C - Batch C5',NULL,1,NULL,NULL,NULL,NULL),
 (539,34,'ME-C - Batch C6','FIRSTYEAR_BATCHWISE_SECTION',248,'ME-C - Batch C6',NULL,1,NULL,NULL,NULL,NULL),
 (540,34,'ME-C - Batch C7','FIRSTYEAR_BATCHWISE_SECTION',248,'ME-C - Batch C7',NULL,1,NULL,NULL,NULL,NULL),
 (541,34,'ME-C - Batch C8','FIRSTYEAR_BATCHWISE_SECTION',248,'ME-C - Batch C8',NULL,1,NULL,NULL,NULL,NULL),
 (542,34,'ME-D - Batch D1','FIRSTYEAR_BATCHWISE_SECTION',249,'ME-D - Batch D1',NULL,1,NULL,NULL,NULL,NULL),
 (543,34,'ME-D - Batch D2','FIRSTYEAR_BATCHWISE_SECTION',249,'ME-D - Batch D2',NULL,1,NULL,NULL,NULL,NULL),
 (544,34,'ME-D - Batch D3','FIRSTYEAR_BATCHWISE_SECTION',249,'ME-D - Batch D3',NULL,1,NULL,NULL,NULL,NULL),
 (545,34,'ME-D - Batch D4','FIRSTYEAR_BATCHWISE_SECTION',249,'ME-D - Batch D4',NULL,1,NULL,NULL,NULL,NULL),
 (546,34,'ME-D - Batch D5','FIRSTYEAR_BATCHWISE_SECTION',249,'ME-D - Batch D5',NULL,1,NULL,NULL,NULL,NULL),
 (547,34,'ME-D - Batch D6','FIRSTYEAR_BATCHWISE_SECTION',249,'ME-D - Batch D6',NULL,1,NULL,NULL,NULL,NULL),
 (548,34,'ME-D - Batch D7','FIRSTYEAR_BATCHWISE_SECTION',249,'ME-D - Batch D7',NULL,1,NULL,NULL,NULL,NULL),
 (549,34,'ME-D - Batch D8','FIRSTYEAR_BATCHWISE_SECTION',249,'ME-D - Batch D8',NULL,1,NULL,NULL,NULL,NULL),
 (550,34,'ME-E - Batch E1','FIRSTYEAR_BATCHWISE_SECTION',250,'ME-E - Batch E1',NULL,1,NULL,NULL,NULL,NULL),
 (551,34,'ME-E - Batch E2','FIRSTYEAR_BATCHWISE_SECTION',250,'ME-E - Batch E2',NULL,1,NULL,NULL,NULL,NULL),
 (552,34,'ME-E - Batch E3','FIRSTYEAR_BATCHWISE_SECTION',250,'ME-E - Batch E3',NULL,1,NULL,NULL,NULL,NULL),
 (553,34,'ME-E - Batch E4','FIRSTYEAR_BATCHWISE_SECTION',250,'ME-E - Batch E4',NULL,1,NULL,NULL,NULL,NULL),
 (554,34,'ME-E - Batch E5','FIRSTYEAR_BATCHWISE_SECTION',250,'ME-E - Batch E5',NULL,1,NULL,NULL,NULL,NULL),
 (555,34,'ME-E - Batch E6','FIRSTYEAR_BATCHWISE_SECTION',250,'ME-E - Batch E6',NULL,1,NULL,NULL,NULL,NULL),
 (556,34,'ME-E - Batch E7','FIRSTYEAR_BATCHWISE_SECTION',250,'ME-E - Batch E7',NULL,1,NULL,NULL,NULL,NULL),
 (557,34,'ME-E - Batch E8','FIRSTYEAR_BATCHWISE_SECTION',250,'ME-E - Batch E8',NULL,1,NULL,NULL,NULL,NULL),
 (558,51,'Life Time',NULL,0,'life_time',NULL,0,0,'2019-05-08',0,NULL),
 (559,51,'Annual',NULL,0,'annual',NULL,0,0,'2019-05-08',0,NULL),
 (560,4,'Faculty Feedback',NULL,0,'faculty_feedback','Faculty Feedback',0,NULL,'2019-02-27',NULL,NULL),
 (561,4,'Facility Feedback',NULL,0,'facility_feedback','Facility Feedback',0,NULL,'2019-02-27',NULL,NULL),
 (562,52,'fav_teacher',NULL,0,'What is the first thing you like about your profession?',NULL,1,0,'2019-02-08',NULL,NULL),
 (563,52,'biggest_strength',NULL,0,'What is your biggest strength?',NULL,1,1,'2019-05-10',NULL,NULL),
 (564,52,'favourite_sports_team',NULL,0,'What is your favourite sports team?',NULL,1,1,'2019-05-10',NULL,NULL),
 (565,52,'new_skill',NULL,0,'What new skill would you like to master?',NULL,1,1,'2019-05-10',NULL,NULL),
 (566,52,'favorite_place',NULL,0,'What was your favorite place to visit as a child?',NULL,1,1,'2019-05-10',NULL,NULL),
 (567,52,'motivate_you',NULL,0,'What would motivate you for a change?',NULL,1,1,'2019-05-10',NULL,NULL),
 (568,52,'achieve_most',NULL,0,'What would you want to achieve the most in life?',NULL,1,1,'2019-05-10',NULL,NULL),
 (569,52,'travel_first_time',NULL,0,'Where did you travel for the first time?',NULL,1,1,'2019-05-10',NULL,NULL),
 (570,52,'book_author',NULL,0,'Which book author do you always prefer over others?',NULL,1,1,'2019-05-10',NULL,NULL),
 (571,52,'memorable_place',NULL,0,'Which is the memorable place that you want to revisit?',NULL,1,1,'2019-05-10',NULL,NULL),
 (572,52,'describes_you',NULL,0,'Which is the one word that describes you best?',NULL,1,1,'2019-05-10',NULL,NULL),
 (573,52,'phone_number_childhood',NULL,0,'Which phone number do you remember most from your childhood?',NULL,1,1,'2019-05-10',NULL,NULL),
 (574,52,'expect_from_students',NULL,0,'Which skill/quality would you expect to see / like in your students?',NULL,1,1,'2019-05-10',NULL,NULL),
 (575,52,'role_model',NULL,0,'Who do you look up to as your role model?',NULL,1,1,'2019-05-10',NULL,NULL),
 (576,53,'Communicated',NULL,0,'Communicated','Communicated',0,NULL,NULL,NULL,NULL),
 (577,53,'Published',NULL,0,'Published','Published',0,NULL,NULL,NULL,NULL),
 (578,10,'M.Arch',NULL,0,'M.Arch',NULL,0,NULL,NULL,NULL,NULL),
 (579,10,'B.Arch',NULL,0,'B.Arch',NULL,0,NULL,NULL,NULL,NULL),
 (580,54,'above_threshold',NULL,0,'Above Threshold',NULL,0,NULL,NULL,NULL,NULL),
 (581,54,'below_threshold',NULL,0,'Below Threshold',NULL,0,NULL,NULL,NULL,NULL),
 (582,4,'Student Satisfactory',NULL,0,'student_satisfactory','Student Satisfactory Survey',0,NULL,NULL,NULL,NULL),
 (583,18,'Submitted',NULL,0,'Submitted','Submitted',0,NULL,NULL,NULL,NULL),
 (584,53,'Accepted',NULL,0,'Accepted',NULL,0,NULL,NULL,NULL,NULL),
 (585,55,'Submitted',NULL,0,'Submitted',NULL,0,NULL,NULL,NULL,NULL),
 (586,55,'Published',NULL,0,'Published',NULL,0,NULL,NULL,NULL,NULL),
 (587,55,'Granted',NULL,0,'Granted',NULL,0,NULL,NULL,NULL,NULL),
 (588,56,'On Going',NULL,0,'On Going',NULL,0,NULL,NULL,NULL,NULL),
 (590,56,'Completed',NULL,0,'Completed',NULL,0,NULL,NULL,NULL,NULL),
 (591,33,'Hospital',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (592,58,'Registered',NULL,0,'Registered',NULL,0,NULL,NULL,NULL,NULL),
 (593,58,'Unregistered',NULL,0,'Unregistered',NULL,0,NULL,NULL,NULL,NULL),
 (594,58,'Repeater',NULL,0,'Repeater',NULL,0,NULL,NULL,NULL,NULL),
 (595,6,'Descriptive type',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (596,59,'CO1',NULL,0,'CO1',NULL,0,NULL,NULL,NULL,NULL),
 (597,59,'CO2',NULL,0,'CO2',NULL,0,NULL,NULL,NULL,NULL),
 (598,59,'CO3',NULL,0,'CO3',NULL,0,NULL,NULL,NULL,NULL),
 (599,59,'CO4',NULL,0,'CO4',NULL,0,NULL,NULL,NULL,NULL),
 (600,59,'CO5',NULL,0,'CO5',NULL,0,NULL,NULL,NULL,NULL),
 (601,59,'CO6',NULL,0,'CO6',NULL,0,NULL,NULL,NULL,NULL),
 (602,59,'CO7',NULL,0,'CO7',NULL,0,NULL,NULL,NULL,NULL),
 (603,59,'CO8',NULL,0,'CO8',NULL,0,NULL,NULL,NULL,NULL),
 (604,59,'CO9',NULL,0,'CO9',NULL,0,NULL,NULL,NULL,NULL),
 (605,59,'CO10',NULL,0,'CO10',NULL,0,NULL,NULL,NULL,NULL),
 (606,60,'PO1',NULL,0,'PO1',NULL,0,NULL,NULL,NULL,NULL),
 (607,60,'PO2',NULL,0,'PO2',NULL,0,NULL,NULL,NULL,NULL),
 (608,60,'PO3',NULL,0,'PO3',NULL,0,NULL,NULL,NULL,NULL),
 (609,60,'PO4',NULL,0,'PO4',NULL,0,NULL,NULL,NULL,NULL),
 (610,60,'PO5',NULL,0,'PO5',NULL,0,NULL,NULL,NULL,NULL),
 (611,60,'PO6',NULL,0,'PO6',NULL,0,NULL,NULL,NULL,NULL),
 (612,60,'PO7',NULL,0,'PO7',NULL,0,NULL,NULL,NULL,NULL),
 (613,60,'PO8',NULL,0,'PO8',NULL,0,NULL,NULL,NULL,NULL),
 (614,60,'PO9',NULL,0,'PO9',NULL,0,NULL,NULL,NULL,NULL),
 (615,60,'PO10',NULL,0,'PO10',NULL,0,NULL,NULL,NULL,NULL),
 (616,60,'PO11',NULL,0,'PO11',NULL,0,NULL,NULL,NULL,NULL),
 (617,60,'PO12',NULL,0,'PO12',NULL,0,NULL,NULL,NULL,NULL),
 (618,60,'PO13',NULL,0,'PO13',NULL,0,NULL,NULL,NULL,NULL),
 (619,60,'PO14',NULL,0,'PO14',NULL,0,NULL,NULL,NULL,NULL),
 (620,60,'PO15',NULL,0,'PO15',NULL,0,NULL,NULL,NULL,NULL),
 (621,60,'PSO1',NULL,0,'PSO1',NULL,0,NULL,NULL,NULL,NULL),
 (622,60,'PSO2',NULL,0,'PSO2',NULL,0,NULL,NULL,NULL,NULL),
 (623,60,'PSO3',NULL,0,'PSO3',NULL,0,NULL,NULL,NULL,NULL),
 (624,60,'PSO4',NULL,0,'PSO4',NULL,0,NULL,NULL,NULL,NULL),
 (625,60,'PSO5',NULL,0,'PSO5',NULL,0,NULL,NULL,NULL,NULL),
 (626,4,'Bulk Student Satisfactory',NULL,0,'bulk_survey','Bulk Student Satisfactory',0,NULL,NULL,NULL,NULL),
 (627,4,'CAY Student Satisfactory',NULL,0,'cay_student_satisfactory','CAY Student Satisfactory',0,NULL,NULL,NULL,NULL),
 (628,60,'PO16',NULL,0,'PO16',NULL,0,NULL,NULL,NULL,NULL),
 (629,60,'PO17',NULL,0,'PO17',NULL,0,NULL,NULL,NULL,NULL),
 (630,60,'PO18',NULL,0,'PO18',NULL,0,NULL,NULL,NULL,NULL),
 (631,60,'PO19',NULL,0,'PO19',NULL,0,NULL,NULL,NULL,NULL),
 (632,60,'PO20',NULL,0,'PO20',NULL,0,NULL,NULL,NULL,NULL),
 (633,60,'PO21',NULL,0,'PO21',NULL,0,NULL,NULL,NULL,NULL),
 (634,60,'PO22',NULL,0,'PO22',NULL,0,NULL,NULL,NULL,NULL),
 (635,60,'PO23',NULL,0,'PO23',NULL,0,NULL,NULL,NULL,NULL),
 (636,60,'PO24',NULL,0,'PO24',NULL,0,NULL,NULL,NULL,NULL),
 (637,60,'PO25',NULL,0,'PO25',NULL,0,NULL,NULL,NULL,NULL),
 (638,60,'PO26',NULL,0,'PO26',NULL,0,NULL,NULL,NULL,NULL),
 (639,61,'Editor',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (640,62,'Member',NULL,0,NULL,NULL,0,NULL,NULL,NULL,NULL),
 (641,71,'Patent granted',NULL,0,'Patent granted','Patent granted',0,NULL,NULL,NULL,NULL),
 (642,71,'Patent published',NULL,0,'Patent published','Patent published',0,NULL,NULL,NULL,NULL),
 (643,71,'working models',NULL,0,'working models','working models',0,NULL,NULL,NULL,NULL),
 (644,71,'prototypes developed',NULL,0,'prototypes developed','prototypes developed',0,NULL,NULL,NULL,NULL),
 (645,75,'Sponsored Project',NULL,0,'Sponsored Project','Sponsored Project',0,NULL,NULL,NULL,NULL),
 (646,75,'Consultancy Work',NULL,0,'Consultancy Work','Consultancy Work',0,NULL,NULL,NULL,NULL),
 (647,66,'SWAYAM MOOCs',NULL,0,'SWAYAM MOOCs','SWAYAM MOOCs',0,NULL,NULL,NULL,NULL),
 (648,66,'SWAYAM PLUS/NPTEL',NULL,0,'SWAYAM PLUS/NPTEL','SWAYAM PLUS/NPTEL',0,NULL,NULL,NULL,NULL),
 (649,66,'e-PG Pathshala',NULL,0,'e-PG Pathshala','e-PG Pathshala',0,NULL,NULL,NULL,NULL),
 (650,66,'Other',NULL,0,'Other','Other',0,NULL,NULL,NULL,NULL),
 (651,76,'Physics Cycle',NULL,1,'Physics Group','Physics Group',0,NULL,NULL,NULL,NULL),
 (652,76,'Chemistry Cycle',NULL,2,'Chemistry Group','Chemistry Group',0,NULL,NULL,NULL,NULL),
 (653,76,'Branch',NULL,3,'Branch','Branch',0,NULL,NULL,NULL,NULL),
 (654,76,'Both',NULL,4,'Both','Both',0,NULL,NULL,NULL,NULL),
 (658,77,'1','0',0,'1',NULL,1,1,'2025-12-03',NULL,NULL),
 (659,77,'2','0',0,'2',NULL,1,1,'2025-12-03',NULL,NULL),
 (660,77,'3','0',0,'3',NULL,1,1,'2025-12-03',NULL,NULL),
 (661,77,'4','0',0,'4',NULL,1,1,'2025-12-03',NULL,NULL),
 (662,77,'5','0',0,'5',NULL,1,1,'2025-12-03',NULL,NULL),
 (663,77,'6','0',0,'6',NULL,1,1,'2025-12-03',NULL,NULL),
 (664,77,'7','0',0,'7',NULL,1,1,'2025-12-03',NULL,NULL),
 (665,77,'8','0',0,'8',NULL,1,1,'2025-12-03',NULL,NULL),
 (666,77,'9','0',0,'9',NULL,1,1,'2025-12-03',NULL,NULL),
 (667,77,'10','0',0,'10',NULL,1,1,'2025-12-03',NULL,NULL),
 (668,77,'11','0',0,'11',NULL,1,1,'2025-12-03',NULL,NULL),
 (669,77,'12','0',0,'12',NULL,1,1,'2025-12-03',NULL,NULL),
 (670,77,'13','0',0,'13',NULL,1,1,'2025-12-03',NULL,NULL),
 (671,77,'14','0',0,'14',NULL,1,1,'2025-12-03',NULL,NULL),
 (672,77,'15','0',0,'15',NULL,1,1,'2025-12-03',NULL,NULL),
 (673,77,'16','0',0,'16',NULL,1,1,'2025-12-03',NULL,NULL),
 (674,77,'17','0',0,'17',NULL,1,1,'2025-12-03',NULL,NULL),
 (675,77,'18','0',0,'18',NULL,1,1,'2025-12-03',NULL,NULL),
 (676,77,'19','0',0,'19',NULL,1,1,'2025-12-03',NULL,NULL),
 (677,77,'20','0',0,'20',NULL,1,1,'2025-12-03',NULL,NULL),
 (689,78,'1','0',0,'1',NULL,1,1,'2025-12-03',NULL,NULL),
 (690,78,'2','0',0,'2',NULL,1,1,'2025-12-03',NULL,NULL),
 (691,78,'3','0',0,'3',NULL,1,1,'2025-12-03',NULL,NULL),
 (692,78,'4','0',0,'4',NULL,1,1,'2025-12-03',NULL,NULL),
 (693,78,'5','0',0,'5',NULL,1,1,'2025-12-03',NULL,NULL),
 (694,78,'6','0',0,'6',NULL,1,1,'2025-12-03',NULL,NULL),
 (695,78,'7','0',0,'7',NULL,1,1,'2026-01-10',NULL,NULL),
 (696,78,'8','0',0,'8',NULL,1,1,'2026-01-10',NULL,NULL),
 (697,78,'9','0',0,'9',NULL,1,1,'2026-01-10',NULL,NULL),
 (698,78,'10','0',0,'10',NULL,1,1,'2026-01-10',NULL,NULL);