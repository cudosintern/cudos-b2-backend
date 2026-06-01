-- Faculty Contribution ->Faculty Profile
DROP TABLE IF EXISTS `cudos_my_qualification`;

CREATE TABLE `cudos_my_qualification` (
  `my_qua_id` INT(10) UNSIGNED NOT NULL AUTO_INCREMENT,

  `user_id` INT(10) UNSIGNED DEFAULT NULL,
  `degree` MEDIUMINT(8) UNSIGNED DEFAULT NULL,
  `university` VARCHAR(500) DEFAULT NULL,
  `yog` DATE DEFAULT NULL,

  `specialization` INT(10) UNSIGNED DEFAULT NULL,
  `specialization_detl` VARCHAR(500) DEFAULT NULL,

  `created_by` INT(10) UNSIGNED DEFAULT NULL,
  `created_date` DATE DEFAULT NULL,
  `modified_by` INT(10) UNSIGNED DEFAULT NULL,
  `modified_date` DATE DEFAULT NULL,

  PRIMARY KEY (`my_qua_id`),

  KEY `idx_user_id` (`user_id`),
  KEY `idx_degree` (`degree`),
  KEY `idx_specialization` (`specialization`),

  CONSTRAINT `fk_myqual_user`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,

  CONSTRAINT `fk_myqual_degree`
    FOREIGN KEY (`degree`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE ON UPDATE CASCADE,

  CONSTRAINT `fk_myqual_specialization`
    FOREIGN KEY (`specialization`)
    REFERENCES `iems_department` (`dept_id`)
    ON DELETE CASCADE ON UPDATE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8;

DROP TABLE IF EXISTS `cudos_faculty_phd_guidance`;

CREATE TABLE `cudos_faculty_phd_guidance` (
  `g_id` INT(10) NOT NULL AUTO_INCREMENT,

  `guided_faculty` INT(10) UNSIGNED NOT NULL,
  `year` DATE DEFAULT NULL,
  `candidate_name` VARCHAR(500) NOT NULL,
  `university_name` VARCHAR(1000) NOT NULL,
  `phd_topic` VARCHAR(1000) NOT NULL,

  `status` MEDIUMINT(8) UNSIGNED NOT NULL DEFAULT '583',

  PRIMARY KEY (`g_id`),

  KEY `idx_guided_faculty` (`guided_faculty`),
  KEY `idx_status` (`status`),

  CONSTRAINT `fk_phd_guidance_faculty`
    FOREIGN KEY (`guided_faculty`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,

  CONSTRAINT `fk_phd_guidance_status`
    FOREIGN KEY (`status`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE ON UPDATE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8;

DROP TABLE IF EXISTS `cudos_upload_user_data_files`;

CREATE TABLE `cudos_upload_user_data_files` (
  `uload_id` INT(10) UNSIGNED NOT NULL AUTO_INCREMENT,

  `user_id` INT(10) UNSIGNED DEFAULT NULL,
  `table_ref_id` MEDIUMINT(8) UNSIGNED DEFAULT NULL,
  `tab_ref_id` VARCHAR(5000) DEFAULT NULL,
  `table_name` VARCHAR(5000) DEFAULT NULL,
  `file_name` VARCHAR(5000) DEFAULT NULL,
  `actual_date` DATE DEFAULT NULL,
  `description` VARCHAR(5000) DEFAULT NULL,
  `approved_file` MEDIUMINT(8) UNSIGNED NOT NULL,

  `created_by` INT(10) UNSIGNED DEFAULT NULL,
  `created_date` DATE DEFAULT NULL,
  `modified_by` INT(10) UNSIGNED DEFAULT NULL,
  `modified_date` DATE DEFAULT NULL,

  PRIMARY KEY (`uload_id`),

  KEY `idx_user_id` (`user_id`),

  CONSTRAINT `fk_upload_user`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8;

DROP TABLE IF EXISTS `cudos_user_designation_list`;

CREATE TABLE `cudos_user_designation_list` (
  `user_designation_id` INT(10) UNSIGNED NOT NULL AUTO_INCREMENT,

  `user_id` INT(10) UNSIGNED NOT NULL,
  `dept_id` INT(10) UNSIGNED NOT NULL,
  `designation` MEDIUMINT(8) UNSIGNED NOT NULL,
  `year` YEAR(4) NOT NULL,

  `created_by` INT(10) UNSIGNED DEFAULT NULL,
  `modified_by` INT(10) UNSIGNED DEFAULT NULL,
  `created_date` DATETIME DEFAULT NULL,
  `modified_date` DATETIME DEFAULT NULL,

  PRIMARY KEY (`user_designation_id`),

  KEY `idx_user_id` (`user_id`),
  KEY `idx_dept_id` (`dept_id`),

  CONSTRAINT `fk_user_designation_user`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,

  CONSTRAINT `fk_user_designation_dept`
    FOREIGN KEY (`dept_id`)
    REFERENCES `iems_department` (`dept_id`)
    ON DELETE CASCADE ON UPDATE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=utf8;

DROP TABLE IF EXISTS `cudos_user_designation_list`;

CREATE TABLE `cudos_user_designation_list` (
  `user_designation_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `dept_id` int(10) unsigned NOT NULL,
  `designation` mediumint(8) unsigned NOT NULL,
  `year` year(4) NOT NULL,
  `created_by` int(10) unsigned DEFAULT NULL,
  `modified_by` int(10) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`user_designation_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_dept_id` (`dept_id`),
  KEY `idx_designation` (`designation`),
  KEY `idx_created_by` (`created_by`),
  KEY `idx_modified_by` (`modified_by`),

  CONSTRAINT `fk_user_designation_list_user`
    FOREIGN KEY (`user_id`) REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,

  CONSTRAINT `fk_user_designation_list_dept`
    FOREIGN KEY (`dept_id`) REFERENCES `iems_department` (`dept_id`)
    ON DELETE CASCADE ON UPDATE CASCADE,

  CONSTRAINT `fk_user_designation_list_designation`
    FOREIGN KEY (`designation`) REFERENCES `cudos_user_designation` (`designation_id`)
    ON DELETE CASCADE ON UPDATE CASCADE,

  CONSTRAINT `fk_user_designation_list_created_by`
    FOREIGN KEY (`created_by`) REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE,

  CONSTRAINT `fk_user_designation_list_modified_by`
    FOREIGN KEY (`modified_by`) REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE ON UPDATE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=latin1;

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
  KEY `cudos_user_designation_list_ibfk_1` (`user_id`),
  KEY `cudos_user_designation_list_ibfk_2` (`dept_id`),
  CONSTRAINT `cudos_user_designation_list_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `iems_users` (`id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `cudos_user_designation_list_ibfk_2` FOREIGN KEY (`dept_id`) REFERENCES `iems_department` (`dept_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=latin1;


-- Faculty Contribution ->Faculty Workload
DROP TABLE IF EXISTS cudos_my_workload;

CREATE TABLE cudos_my_workload (

    my_wid INT(10) UNSIGNED NOT NULL AUTO_INCREMENT,

    user_id INT(10) UNSIGNED DEFAULT NULL,
    program_type INT(10) UNSIGNED DEFAULT NULL,
    program INT(10) UNSIGNED DEFAULT NULL,
    dept_id INT(10) UNSIGNED DEFAULT NULL,

    program_category VARCHAR(500) DEFAULT NULL,
    year MEDIUMINT(8) UNSIGNED DEFAULT NULL,
    accademic_year DATE DEFAULT NULL,

    workload_percent FLOAT(8,2) UNSIGNED DEFAULT NULL,
    workload_hours FLOAT DEFAULT NULL,

    work_type MEDIUMINT(8) UNSIGNED NOT NULL,
    type_of_work VARCHAR(500) NOT NULL,

    created_by INT(10) UNSIGNED DEFAULT NULL,
    created_date DATE DEFAULT NULL,

    modified_by INT(10) UNSIGNED DEFAULT NULL,
    modified_date DATE DEFAULT NULL,

    PRIMARY KEY (my_wid),

    KEY idx_user_id (user_id),
    KEY idx_program_type (program_type),
    KEY idx_program (program),
    KEY idx_dept_id (dept_id),
    KEY idx_work_type (work_type),

    CONSTRAINT fk_my_workload_user
        FOREIGN KEY (user_id)
        REFERENCES iems_users(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_my_workload_program_type
        FOREIGN KEY (program_type)
        REFERENCES iems_program_type(pgmtype_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_my_workload_program
        FOREIGN KEY (program)
        REFERENCES iems_program(pgm_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_my_workload_department
        FOREIGN KEY (dept_id)
        REFERENCES iems_department(dept_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    CONSTRAINT fk_my_workload_work_type
        FOREIGN KEY (work_type)
        REFERENCES cudos_master_type_details(mt_details_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE

) ENGINE=InnoDB
DEFAULT CHARSET=latin1;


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
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_user_research_journal_publications`;

CREATE TABLE `cudos_user_research_journal_publications` (
  `id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,

  -- MUST MATCH iems_users.id datatype
  `user_id` int(10) unsigned DEFAULT NULL,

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

  -- matches cudos_master_type_details.mt_details_id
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
  KEY `status` (`status`),

  CONSTRAINT `user_research_journal_publications_ibfk_1`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,

  CONSTRAINT `user_research_journal_publications_ibfk_2`
    FOREIGN KEY (`status`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE

) ENGINE=InnoDB DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_sponsored_projects`;

CREATE TABLE `cudos_sponsored_projects` (
  `s_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `project_code` varchar(5000) NOT NULL,
  `project_title` varchar(5000) NOT NULL,
  `spo_oganization` varchar(5000) NOT NULL,
  `collaborating_organization` varchar(5000) NOT NULL,
  `investigator` varchar(5000) CHARACTER SET latin1 COLLATE latin1_bin NOT NULL,
  `co_investigator` varchar(5000) NOT NULL,
  `amount` decimal(19,2) unsigned NOT NULL,
  `sanc_dept` varchar(255) DEFAULT NULL,
  `project_type` varchar(255) DEFAULT NULL,
  `year` year(4) NOT NULL,
  `duration` mediumint(8) unsigned NOT NULL,
  `abstract` varchar(5000) NOT NULL,
  `status` mediumint(8) unsigned NOT NULL,
  `spo_status` varchar(255) DEFAULT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`s_id`),
  KEY `user_id` (`user_id`,`status`),
  KEY `status` (`status`),
  CONSTRAINT `sponsored_projects_ibfk_1`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,

  CONSTRAINT `sponsored_projects_ibfk_2`
    FOREIGN KEY (`status`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

DROP TABLE IF EXISTS `cudos_user_patent`;

CREATE TABLE `cudos_user_patent` (
  `patent_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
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
  KEY `user_id` (`user_id`),
  KEY `status` (`status`),
  CONSTRAINT `user_patent_ibfk_1`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `user_patent_ibfk_2`
    FOREIGN KEY (`status`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;


-- Table script used to save counsultancy tab form data
DROP TABLE IF EXISTS `cudos_consultancy_projects`;

CREATE TABLE `cudos_consultancy_projects` (
  `c_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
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
  KEY `user_role` (`user_role`),
  CONSTRAINT `consultancy_projects_ibfk_1`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `consultancy_projects_ibfk_2`
    FOREIGN KEY (`status`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `consultancy_projects_ibfk_3`
    FOREIGN KEY (`user_role`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB
DEFAULT CHARSET=latin1;

-- Table script used to save Innovative tab form data 
DROP TABLE IF EXISTS `cudos_fc_stud_innovative_projects`;

CREATE TABLE `cudos_fc_stud_innovative_projects` (
  `fcsip_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `event_name` varchar(5000) NOT NULL,
  `date_of_event` date NOT NULL,
  `place_of_event` varchar(5000) NOT NULL,
  `website` varchar(5000) NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`fcsip_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `fc_stud_innovative_projects_ibfk_1`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB
DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_user_awards_honours`;

CREATE TABLE `cudos_user_awards_honours` (
  `award_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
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
  KEY `user_id` (`user_id`),
  CONSTRAINT `user_awards_honours_ibfk_1`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE

) ENGINE=InnoDB
DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_user_text_reference_book`;

CREATE TABLE `cudos_user_text_reference_book` (
  `text_ref_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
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
  KEY `book_type` (`book_type`),
  CONSTRAINT `user_text_reference_book_ibfk_1`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `user_text_reference_book_ibfk_2`
    FOREIGN KEY (`book_type`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB
DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_book_chapter`;

CREATE TABLE `cudos_book_chapter` (
  `bc_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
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
  KEY `book_chapter_ibfk_1` (`user_id`),
  CONSTRAINT `book_chapter_ibfk_1`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB
DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_user_fellowship_scholar`;

CREATE TABLE `cudos_user_fellowship_scholar` (
  `scholar_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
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
  KEY `type` (`type`),
  CONSTRAINT `user_fellowship_scholar_ibfk_1`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `user_fellowship_scholar_ibfk_2`
    FOREIGN KEY (`type`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB
DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_user_training_workshop_conference`;

CREATE TABLE `cudos_user_training_workshop_conference` (
  `twc_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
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
  KEY `level` (`level`),
  CONSTRAINT `user_training_workshop_conference_ibfk_2`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `user_training_workshop_conference_ibfk_3`
    FOREIGN KEY (`level`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB
DEFAULT CHARSET=latin1;




DROP TABLE IF EXISTS `cudos_user_training_type_role`;

CREATE TABLE `cudos_user_training_type_role` (
  `ttr` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
  `twc_id` mediumint(8) unsigned NOT NULL,
  `training_type` mediumint(8) unsigned NOT NULL,
  `role` mediumint(8) unsigned NOT NULL,
  `created_by` mediumint(8) unsigned DEFAULT NULL,
  `modified_by` mediumint(8) unsigned DEFAULT NULL,
  `created_date` datetime DEFAULT NULL,
  `modified_date` datetime DEFAULT NULL,
  PRIMARY KEY (`ttr`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_twc_id` (`twc_id`),
  KEY `idx_training_type` (`training_type`),
  KEY `idx_role` (`role`),
  CONSTRAINT `fk_ttr_user`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_ttr_twc`
    FOREIGN KEY (`twc_id`)
    REFERENCES `cudos_user_training_workshop_conference` (`twc_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_ttr_training_type`
    FOREIGN KEY (`training_type`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_ttr_role`
    FOREIGN KEY (`role`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB
DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_su_question_types`;
CREATE TABLE `cudos_su_question_types` (
  `question_type_id` int NOT NULL AUTO_INCREMENT,
  `question_type_name` varchar(250) NOT NULL,
  `description` varchar(2000) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '1',
  `modify_date` date DEFAULT NULL,
  `modified_by` mediumint DEFAULT NULL,
  PRIMARY KEY (`question_type_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_su_stakeholder_groups`;
CREATE TABLE `cudos_su_stakeholder_groups` (
  `stakeholder_group_id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(256) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `description` varchar(2000) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci DEFAULT NULL,
  `status` tinyint(1) NOT NULL DEFAULT '1',
  `created_on` datetime NOT NULL,
  `created_by` int NOT NULL,
  `modified_on` datetime DEFAULT NULL,
  `modified_by` int DEFAULT NULL,
  `student_group` tinyint DEFAULT '0',
  PRIMARY KEY (`stakeholder_group_id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_user_training_workshop_conference_attended`;

CREATE TABLE `cudos_user_training_workshop_conference_attended` (
  `twca_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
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
  KEY `idx_twca_user_id` (`user_id`),
  KEY `idx_twca_user_role` (`user_role`),
  KEY `idx_twca_level` (`level`),
  KEY `idx_twca_training_type` (`training_type`),
  KEY `idx_twca_attended_type` (`attended_conducted_type`),
  KEY `idx_twca_invited` (`invited`),
  CONSTRAINT `fk_twca_user`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_twca_user_role`
    FOREIGN KEY (`user_role`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_twca_level`
    FOREIGN KEY (`level`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_twca_training_type`
    FOREIGN KEY (`training_type`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_twca_attended_type`
    FOREIGN KEY (`attended_conducted_type`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_twca_invited`
    FOREIGN KEY (`invited`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB
DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_tech_delivery`;
CREATE TABLE  `cudos_tech_delivery` (
  `topic_id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `topic_of_lecture` varchar(45) NOT NULL,
  `nationality` varchar(45) NOT NULL,
  `date` date NOT NULL,
  `institution` varchar(45) NOT NULL,
  `created_by` varchar(45) NOT NULL,
  `created_date` varchar(45) NOT NULL,
  PRIMARY KEY (`topic_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_su_answer_templates`;
CREATE TABLE `cudos_su_answer_templates` (
  `answer_template_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(45) NOT NULL,
  `status` tinyint unsigned NOT NULL DEFAULT '1',
  `feedbk_flag` tinyint DEFAULT '0',
  `modify_date` date DEFAULT NULL,
  `modified_by` mediumint DEFAULT NULL,
  PRIMARY KEY (`answer_template_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=latin1;

DROP TABLE IF EXISTS `cudos_su_answer_options`;
CREATE TABLE `cudos_su_answer_options` (
  `answer_options_id` int NOT NULL AUTO_INCREMENT,
  `answer_template_id` int NOT NULL,
  `options` varchar(200) NOT NULL,
  `option_val` tinyint DEFAULT '1',
  PRIMARY KEY (`answer_options_id`),
  KEY `fk_su_answer_options_1_idx` (`answer_template_id`),
  CONSTRAINT `su_answer_options_ibfk_1` FOREIGN KEY (`answer_template_id`) REFERENCES `cudos_su_answer_templates` (`answer_template_id`)
) ENGINE=InnoDB AUTO_INCREMENT=43 DEFAULT CHARSET=latin1;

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
  `academic_batch_id` int(10) DEFAULT 0,
  `student_usn` varchar(45) DEFAULT 'null',
  `dept_id` mediumint(8) unsigned DEFAULT 0,
  `pgm_id` mediumint(9) DEFAULT 0,
  PRIMARY KEY (`stakeholder_detail_id`),
  KEY `stakeholder_group_id` (`stakeholder_group_id`),
  CONSTRAINT `su_stakeholder_details_ibfk_1` FOREIGN KEY (`stakeholder_group_id`) REFERENCES `cudos_su_stakeholder_groups` (`stakeholder_group_id`)
) ENGINE=InnoDB AUTO_INCREMENT=338 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

DROP TABLE IF EXISTS `cudos_research_projects`;

CREATE TABLE `cudos_research_projects` (
  `research_id` mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  `user_id` int(10) unsigned NOT NULL,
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
  KEY `idx_research_user_id` (`user_id`),
  KEY `idx_research_user_role` (`user_role`),
  KEY `idx_research_status` (`status`),
  CONSTRAINT `fk_research_user`
    FOREIGN KEY (`user_id`)
    REFERENCES `iems_users` (`id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_research_user_role`
    FOREIGN KEY (`user_role`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  CONSTRAINT `fk_research_status`
    FOREIGN KEY (`status`)
    REFERENCES `cudos_master_type_details` (`mt_details_id`)
    ON DELETE CASCADE
    ON UPDATE CASCADE
) ENGINE=InnoDB
DEFAULT CHARSET=latin1;