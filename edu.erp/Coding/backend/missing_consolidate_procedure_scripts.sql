
DROP TABLE IF EXISTS cudos_su_student_stakeholder_details;
CREATE TABLE cudos_su_student_stakeholder_details (
  ssd_id mediumint(8) unsigned NOT NULL AUTO_INCREMENT,
  stakeholder_group_id int(11) DEFAULT NULL,
  dept_id int(10) unsigned DEFAULT NULL,
  pgm_id int(10) unsigned DEFAULT NULL,
  academic_batch_id int(10) unsigned DEFAULT NULL,
  section_id mediumint(8) unsigned DEFAULT NULL,
  user_id int(10) unsigned DEFAULT NULL,
  roll_number varchar(10) DEFAULT NULL,
  prev_student_usn varchar(50) DEFAULT NULL,
  student_usn varchar(50) DEFAULT NULL,
  admmission_type mediumint(8) unsigned DEFAULT NULL,
  title varchar(10) DEFAULT NULL,
  first_name varchar(100) DEFAULT NULL,
  middle_name varchar(100) DEFAULT NULL,
  last_name varchar(100) DEFAULT NULL,
  email varchar(100) DEFAULT NULL,
  contact_number bigint(20) unsigned DEFAULT NULL,
  aadhar_number varchar(20) DEFAULT NULL,
  dob date DEFAULT NULL,
  personal_email varchar(50) DEFAULT NULL,
  parent_name varchar(200) DEFAULT NULL,
  parent_gender mediumint(8) unsigned DEFAULT NULL,
  parent_email varchar(200) DEFAULT NULL,
  parent_contact bigint(20) unsigned DEFAULT NULL,
  parent2_name varchar(200) DEFAULT NULL,
  parent2_gender mediumint(8) unsigned DEFAULT NULL,
  parent2_email varchar(200) DEFAULT NULL,
  parent2_contact bigint(20) unsigned DEFAULT NULL,
  student_category mediumint(8) unsigned DEFAULT NULL,
  student_gender mediumint(8) unsigned DEFAULT NULL,
  student_nationality mediumint(8) unsigned DEFAULT NULL,
  any_other_nationality varchar(200) DEFAULT NULL,
  student_state varchar(200) DEFAULT NULL,
  entrance_exam mediumint(8) unsigned DEFAULT NULL,
  any_other_entrance_exam varchar(200) DEFAULT NULL,
  student_rank mediumint(8) unsigned DEFAULT NULL,
  created_on datetime DEFAULT NULL,
  created_by int(10) unsigned DEFAULT NULL,
  modified_on datetime DEFAULT NULL,
  modified_by int(10) unsigned DEFAULT NULL,
  status_active int(1) unsigned DEFAULT '1',
  department_acronym varchar(45) DEFAULT NULL,
  import_crclm_id int(10) unsigned DEFAULT NULL,
  profile_image varchar(45) DEFAULT NULL,
  application_no varchar(45) DEFAULT NULL,
  sslc_percentage decimal(5,2) DEFAULT NULL,
  puc_percentage decimal(5,2) DEFAULT NULL,
  present_address varchar(500) DEFAULT NULL,
  permanent_address varchar(500) DEFAULT NULL,
  fathers_name varchar(45) DEFAULT NULL,
  mothers_name varchar(45) DEFAULT NULL,
  fathers_occupation varchar(65) DEFAULT NULL,
  mothers_occupation varchar(65) DEFAULT NULL,
  guardian_name varchar(120) DEFAULT NULL,
  guardian_gender mediumint(8) unsigned DEFAULT NULL,
  guardian_phone varchar(20) DEFAULT NULL,
  guardian_email varchar(80) DEFAULT NULL,
  guardian_contact bigint(20) unsigned DEFAULT NULL,
  user_pic varchar(255) DEFAULT NULL,
  mother_tongue varchar(60) DEFAULT NULL,
  semester int(10) unsigned DEFAULT '1',
  branch_cycle int(10) unsigned DEFAULT '1',
  doj date DEFAULT NULL,
  ems_std_usno varchar(45) DEFAULT NULL,
  ems_std_regno varchar(45) DEFAULT NULL,
  ems_section varchar(45) DEFAULT NULL,
  stud_admission_dept_id int(11) DEFAULT NULL,
  stud_admission_pgm_id int(11) DEFAULT NULL,
  active_semester int(1) DEFAULT NULL,
  student_intake_dept int(10) unsigned DEFAULT NULL,
  student_intake_pgm int(10) unsigned DEFAULT NULL,
  crclm_id mediumint(8) unsigned DEFAULT NULL,
  PRIMARY KEY (ssd_id),
  KEY stakeholder_group_id (stakeholder_group_id),
  KEY dept_id (dept_id),
  KEY pgm_id (pgm_id),
  KEY academic_batch_id (academic_batch_id),
  KEY FK_su_student_stakeholder_details_5 (user_id),
  KEY section_id (section_id),
  KEY student_category (student_category),
  KEY student_gender (student_gender),
  KEY student_nationality (student_nationality),
  KEY entrance_exam (entrance_exam),
  KEY admmission_type (admmission_type),
  KEY email (email),
  KEY import_crclm_id (import_crclm_id),
  KEY idx_student_usn (student_usn),
  KEY fk_su_student_intake_dept (student_intake_dept),
  KEY fk_su_student_intake_pgm (student_intake_pgm),
  KEY crclm_id (crclm_id),
  CONSTRAINT fk_su_student_intake_dept FOREIGN KEY (student_intake_dept) REFERENCES iems_department (dept_id) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT fk_su_student_intake_pgm FOREIGN KEY (student_intake_pgm) REFERENCES iems_program (pgm_id) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_1 FOREIGN KEY (dept_id) REFERENCES iems_department (dept_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_10 FOREIGN KEY (admmission_type) REFERENCES cudos_master_type_details (mt_details_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_11 FOREIGN KEY (import_crclm_id) REFERENCES iems_academic_batch (academic_batch_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_2 FOREIGN KEY (pgm_id) REFERENCES iems_program (pgm_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_3 FOREIGN KEY (academic_batch_id) REFERENCES iems_academic_batch (academic_batch_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_4 FOREIGN KEY (stakeholder_group_id) REFERENCES cudos_su_stakeholder_groups (stakeholder_group_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_5 FOREIGN KEY (section_id) REFERENCES cudos_master_type_details (mt_details_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_6 FOREIGN KEY (student_category) REFERENCES cudos_master_type_details (mt_details_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_7 FOREIGN KEY (student_gender) REFERENCES cudos_master_type_details (mt_details_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_8 FOREIGN KEY (student_nationality) REFERENCES cudos_master_type_details (mt_details_id) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT su_student_stakeholder_details_ibfk_9 FOREIGN KEY (entrance_exam) REFERENCES cudos_master_type_details (mt_details_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_getDirectIndirectPOAttaintmentTableData` $$
CREATE PROCEDURE `cudos_getDirectIndirectPOAttaintmentTableData`(crclmID int(11),termID varchar(100),onlyCoreCourses boolean, courseID int(11),qpid int(11),studentUSN varchar(50),qpType char(4),directPercentage int(11),indirectPercentage int(11), activityPercentage int(11), surveyList varchar(100),surveyPercentage varchar(100), actList varchar(100),actPercentage varchar(100), suType varchar(100), activityType varchar(100), avgPoAttntFlag int(1))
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
                  WHERE pda.crclm_id = crclmID
                  AND FIND_IN_SET(pda.crclm_term_id,termID)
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
                  WHERE entity_id=6 AND qd.crclm_id = crclmID
                  AND FIND_IN_SET(qd.crclm_term_id,COALESCE(termID,qd.crclm_term_id))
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
                SELECT po_id,0 poDirect,0 poDirectLevel, 0 indirectPo, 0 indirectPoLevel, 0 actPo, 0 actPoLevel,direct_attainment,indirect_attainment,extra_curricular FROM cudos_po WHERE crclm_id=crclmID

                UNION ALL

                SELECT actual_id,0 poDirect,0 poDirectLevel,
                AVG(ia_percentage) indirectPo,
                AVG(attainment_level) indirectPoLevel,
                0 actPo, 0 actPoLevel,0 as direct_attainment,0 as indirect_attainment, 0 as extra_curricular
                from indirect_attainment id
                JOIN poInDirectSurveyAvg pid ON id.survey_id=pid.surveyID
                LEFT JOIN iems_courses on course.crs_id=id.crs_id
                WHERE id.crclm_id=crclmID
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
                WHERE id.crclm_id=crclmID
                AND FIND_IN_SET(id.crclm_term_id,COALESCE(termID,id.crclm_term_id))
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
    SELECT po_id,0 poDirect,0 poDirectLevel, 0 indirectPo, 0 indirectPoLevel, 0 actPo, 0 actPoLevel,direct_attainment,indirect_attainment,extra_curricular FROM cudos_po WHERE crclm_id=crclmID

    UNION ALL

    SELECT actual_id,0 poDirect,0 poDirectLevel,
    SUM((ia_percentage*pid.surveyPercentageTbl)/100) indirectPo,
    SUM((attainment_level*pid.surveyPercentageTbl)/100) indirectPoLevel,
    0 actPo, 0 actPoLevel,0 as direct_attainment,0 as indirect_attainment, 0 as extra_curricular
    from indirect_attainment id
    JOIN poInDirectSurveyAvg pid ON id.survey_id=pid.surveyID
    LEFT JOIN course on course.crs_id=id.crs_id
    WHERE id.crclm_id=crclmID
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
    WHERE id.crclm_id=crclmID
    AND FIND_IN_SET(id.crclm_term_id,COALESCE(termID,id.crclm_term_id))
    group by po_id) AS A GROUP BY po_id

    UNION ALL

    SELECT po_id,(Attainment) poDirect,(AttainmentLevel) poDirectLevel,0 indirectPo,0 indirectPoLevel, 0 actPo, 0 actPoLevel,0 as direct_attainment,0 as indirect_attainment,0 as extra_curricular FROM poDirectAttainment d

                ) A GROUP BY po_id
            ) R JOIN cudos_po p on R.po_id=p.po_id
            Group by R.po_id ;

    END IF;


END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_BOTHPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier1_BOTHPOAttainment`(crclmID int(11))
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
cudos_po where crclm_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") iems_courses,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br>(",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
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

left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.crclm_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_CIAPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier1_CIAPOAttainment`(crclmID int(11))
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
cudos_po where crclm_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") iems_courses,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br> (",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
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

left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.crclm_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_MTEPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier1_MTEPOAttainment`(crclmID int(11))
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
cudos_po where crclm_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") iems_courses,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br>(",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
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

left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.crclm_id="',crclmID,'" and c.section_id is null and c.assess_type = 3  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier1_TEEPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier1_TEEPOAttainment`(crclmID int(11))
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
cudos_po where crclm_id = crclmID;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title," (",c.crs_code,")") iems_courses,po_reference,CONCAT(FORMAT(',levelStmt,', 2)," - </br>(",FORMAT(',methodStmt,', 2),"%)") ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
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

left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.crclm_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,"-",c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_BOTHPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier2_BOTHPOAttainment`(crclmID int(11))
BEGIN





SET SESSION group_concat_max_len = 50000;

SELECT

    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))

INTO @sql

FROM

cudos_po where crclm_id = crclmID ;





IF (@sql is not null) THEN



SET @sql1 = CONCAT('','



SELECT term_name,iems_courses,',@sql,'

 FROM (

SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,

CONCAT(round(AVG(wtd_avg_attainment_level),2),'' - </br>( '',round(wtd_avg ,2),'' )'') ATT

 FROM

(

select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,

(threshold_clo_da_attainment) threshold_both_direct_attainment,

(average_clo_da_attainment) average_both_direct_attainment,

(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,

((threshold_clo_da_attainment*w.map_level_weightage)/100) weighted_threshold_avg,

(((threshold_clo_da_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

, tt.hml_wtd_avg_attainment_level AS wtd_avg_attainment_level,

tt.hml_weighted_average_da AS wtd_avg



from cudos_tier_ii_crs_clo_overall_attainment c



left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl

 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id

left join cudos_map_level_weightage w ON w.map_level=cl.map_level

join cudos_po p on cl.po_id=p.po_id

LEFT JOIN cudos_tier_ii_po_direct_attainment tt ON (tt.crs_id = c.crs_id AND tt.po_id = cl.po_id)

where  c.crclm_id="',crclmID,'"  group by p.po_id,c.clo_id

) B

left join iems_courses c on B.crs_id=c.crs_id

left join iems_semester t on t.crclm_term_id=B.crclm_term_id

GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

) A  GROUP BY term_name,iems_courses;');





 PREPARE stmt FROM @sql1;

 EXECUTE stmt;

 DEALLOCATE PREPARE stmt;



END IF;



END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_CIAPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier2_CIAPOAttainment`(crclmID int(11))
BEGIN


SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))
INTO @sql
FROM
cudos_po where crclm_id = crclmID ;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('',round(SUM(weighted_threshold)/SUM(map_level),2),''% )'') ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
(threshold_clo_da_attainment) threshold_clo_overall_attainment,
(average_clo_da_attainment) average_clo_overall_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_clo_da_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_clo_da_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_section_clo_overall_cia_attainment c

left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.crclm_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_Consolidated_BOTHPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier2_Consolidated_BOTHPOAttainment`(branch_crclmid INT(11), fy_crclmid INT(11))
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
cudos_po where crclm_id = branch_crclmid ;


IF (@sql is not null) THEN

IF(fy_crclmid != 0) THEN

SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,'
 FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference
, CONCAT(round(AVG(map_level),2),'' - </br>( '',FORMAT(',methodStmt,', 2),'' )'') ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_clo_da_attainment) threshold_both_direct_attainment,
AVG(average_clo_da_attainment) average_both_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_clo_da_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_clo_da_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
, tt.hml_wtd_avg_attainment_level AS wtd_avg_attainment_level

from cudos_tier_ii_crs_clo_overall_attainment c

left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE crclm_id = "',branch_crclmid,'") cl
 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
LEFT JOIN cudos_tier_ii_po_direct_attainment tt ON (tt.crs_id = c.crs_id AND tt.po_id = cl.po_id)
where  c.crclm_id="',branch_crclmid,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

UNION

SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference
, CONCAT(round(AVG(map_level),2),'' - </br>( '',FORMAT(',methodStmt,', 2),''% )'') ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_direct_attainment) threshold_both_direct_attainment,
AVG(average_direct_attainment) average_both_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_student_section_clo_ao_attainment c
LEFT JOIN cudos_su_student_stakeholder_details stud ON stud.student_usn = c.student_usn
left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE crclm_id = "',fy_crclmid,'") cl
on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.crclm_id = "',fy_crclmid,'" AND stud.crclm_id = "',branch_crclmid,'" group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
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
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_clo_da_attainment) threshold_both_direct_attainment,
AVG(average_clo_da_attainment) average_both_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_clo_da_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_clo_da_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
, tt.hml_wtd_avg_attainment_level AS wtd_avg_attainment_level

from cudos_tier_ii_crs_clo_overall_attainment c

left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
LEFT JOIN cudos_tier_ii_po_direct_attainment tt ON (tt.crs_id = c.crs_id AND tt.po_id = cl.po_id)
where  c.crclm_id="',branch_crclmid,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

) A  GROUP BY term_name,iems_courses;');

END IF;


 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;

END IF;

END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_show_Tier2_Consolidated_CIAPOAttainment` $$
CREATE PROCEDURE `cudos_show_Tier2_Consolidated_CIAPOAttainment`(branch_crclmid INT(11), fy_crclmid INT(11))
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
    cudos_po where crclm_id = branch_crclmid ;


    IF (@sql is not null) THEN
    SET @sql1 = CONCAT('','

      SELECT term_name,iems_courses,',@sql,' FROM (
      SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,
      po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('', FORMAT(',methodStmt,', 2),''% )'') ATT
      FROM
      (
        select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
        SUM(threshold_direct_attainment) threshold_clo_overall_attainment,
        AVG(average_direct_attainment) average_clo_overall_attainment,
        (w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
        ((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
        (((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
        from cudos_tier_ii_section_clo_ao_attainment c
        left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE crclm_id = "',branch_crclmid,'" ) cl
       on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
        left join cudos_map_level_weightage w ON w.map_level=cl.map_level
        join cudos_po p on cl.po_id=p.po_id
        where  c.crclm_id="',branch_crclmid,'" AND c.assess_type = 3 AND (c.section_id IS NOT NULL AND c.section_id != 0) group by p.po_id,c.clo_id
      ) B
      left join iems_courses c on B.crs_id=c.crs_id
      left join iems_semester t on t.crclm_term_id=B.crclm_term_id
      GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

      UNION

      SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,
      po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('', FORMAT(',methodStmt,', 2),''% )'') ATT
      FROM
      (
        SELECT stud_att.crclm_id, stud_att.crclm_term_id, stud_att.crs_id, p.po_reference, p.po_id, stud_att.clo_id,
        SUM(threshold_direct_attainment) threshold_clo_overall_attainment,
        AVG(average_direct_attainment) average_clo_overall_attainment,
        (w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
        ((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
        (((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
        FROM cudos_tier_ii_student_section_clo_ao_attainment stud_att
        LEFT JOIN cudos_su_student_stakeholder_details stud ON stud_att.student_usn = stud.student_usn
        LEFT JOIN (SELECT DISTINCT crclm_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE crclm_id = "',fy_crclmid,'") cl ON stud_att.clo_id=cl.clo_id
        LEFT JOIN cudos_map_level_weightage w ON w.map_level = cl.map_level
        JOIN cudos_po p on cl.po_id=p.po_id
        WHERE stud_att.crclm_id = "',fy_crclmid,'" AND stud.crclm_id = "',branch_crclmid,'" AND stud_att.assess_type = 3 AND (stud_att.section_id IS NOT NULL AND stud_att.section_id != 0)
        GROUP BY p.po_id, stud_att.clo_id
      ) B
      left join iems_courses c on B.crs_id=c.crs_id
      left join iems_semester t on t.crclm_term_id=B.crclm_term_id
      GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
    ) A  GROUP BY term_name,iems_courses;');

 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;

END IF;

END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_Consolidated_MTEPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier2_Consolidated_MTEPOAttainment`(branch_crclmid INT(11), fy_crclmid INT(11))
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
    FROM cudos_po where crclm_id = branch_crclmid ;


    IF (@sql is not null) THEN
    SET @sql1 = CONCAT('','

      SELECT term_name,iems_courses,',@sql,' FROM (
      SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,
      po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('', FORMAT(',methodStmt,', 2),''% )'') ATT
      FROM
      (
        select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
        SUM(threshold_direct_attainment) threshold_clo_overall_attainment,
        AVG(average_direct_attainment) average_clo_overall_attainment,
        (w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
        ((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
        (((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
        from cudos_tier_ii_section_clo_ao_attainment c
        left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE crclm_id = "',branch_crclmid,'" ) cl
       on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
        left join cudos_map_level_weightage w ON w.map_level=cl.map_level
        join cudos_po p on cl.po_id=p.po_id
        where  c.crclm_id="',branch_crclmid,'" AND c.assess_type = 3 AND (c.section_id IS NULL OR c.section_id = 0) group by p.po_id,c.clo_id
      ) B
      left join iems_courses c on B.crs_id=c.crs_id
      left join iems_semester t on t.crclm_term_id=B.crclm_term_id
      GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

      UNION

      SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,
      po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('', FORMAT(',methodStmt,', 2),''% )'') ATT
      FROM
      (
        SELECT stud_att.crclm_id, stud_att.crclm_term_id, stud_att.crs_id, p.po_reference, p.po_id, stud_att.clo_id,
        SUM(threshold_direct_attainment) threshold_clo_overall_attainment,
        AVG(average_direct_attainment) average_clo_overall_attainment,
        (w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
        ((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
        (((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
        FROM cudos_tier_ii_student_section_clo_ao_attainment stud_att
        LEFT JOIN cudos_su_student_stakeholder_details stud ON stud_att.student_usn = stud.student_usn
        LEFT JOIN (SELECT DISTINCT crclm_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE crclm_id = "',fy_crclmid,'") cl ON stud_att.clo_id=cl.clo_id
        LEFT JOIN cudos_map_level_weightage w ON w.map_level = cl.map_level
        JOIN cudos_po p on cl.po_id=p.po_id
        WHERE stud_att.crclm_id = "',fy_crclmid,'" AND stud.crclm_id = "',branch_crclmid,'" AND stud_att.assess_type = 3 AND (stud_att.section_id IS NULL OR stud_att.section_id = 0)
        GROUP BY p.po_id, stud_att.clo_id
      ) B
      left join iems_courses c on B.crs_id=c.crs_id
      left join iems_semester t on t.crclm_term_id=B.crclm_term_id
      GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
    ) A  GROUP BY term_name,iems_courses;');

     PREPARE stmt FROM @sql1;
     EXECUTE stmt;
     DEALLOCATE PREPARE stmt;

  END IF;

END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_Consolidated_TEEPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier2_Consolidated_TEEPOAttainment`(branch_crclmid INT(11), fy_crclmid INT(11))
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
cudos_po where crclm_id = branch_crclmid ;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,CONCAT(round(AVG(map_level),2),'' - </br>( '',FORMAT(',methodStmt,', 2),''% )'') ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_direct_attainment) threshold_tee_direct_attainment,
AVG(average_direct_attainment) average_tee_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_section_clo_ao_attainment c

left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE crclm_id = "',branch_crclmid,'") cl
 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.crclm_id="',branch_crclmid,'" and c.assess_type = 5 group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

UNION

SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,CONCAT(round(AVG(map_level),2),'' - </br>( '',FORMAT(',methodStmt,', 2),''% )'') ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_direct_attainment) threshold_tee_direct_attainment,
AVG(average_direct_attainment) average_tee_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_student_section_clo_ao_attainment c
LEFT JOIN cudos_su_student_stakeholder_details stud ON c.student_usn = stud.student_usn
left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE crclm_id = "',fy_crclmid,'") cl
 on c.clo_id=cl.clo_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.crclm_id = "',fy_crclmid,'" AND stud.crclm_id = "',branch_crclmid,'"  and c.assess_type = 5 group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_MTEPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier2_MTEPOAttainment`(crclmID int(11))
BEGIN


SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))
INTO @sql
FROM
cudos_po where crclm_id = crclmID ;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,CONCAT(round(AVG(map_level),2),'' - </br>( '',round(SUM(weighted_threshold)/SUM(map_level),2),''% )'') ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_direct_attainment) threshold_tee_direct_attainment,
(average_direct_attainment) average_tee_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_section_clo_ao_attainment c

left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.crclm_id="',crclmID,'" and c.assess_type = 3 and c.section_id is null group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$

DELIMITER ;

-- 

DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_Show_Tier2_TEEPOAttainment` $$
CREATE PROCEDURE `cudos_Show_Tier2_TEEPOAttainment`(crclmID int(11))
BEGIN


SET SESSION group_concat_max_len = 50000;
SELECT
    GROUP_CONCAT(CONCAT('MAX(IF(A.po_reference = "',po_reference,'",ATT,NULL)) AS "',po_reference,'"'))
INTO @sql
FROM
cudos_po where crclm_id = crclmID ;


IF (@sql is not null) THEN
  SET @sql1 = CONCAT('','

SELECT term_name,iems_courses,',@sql,' FROM (
SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,po_reference,CONCAT(round(AVG(map_level),2),'' - </br>( '',round(SUM(weighted_threshold)/SUM(map_level),2),''% )'') ATT
 FROM
(
select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
SUM(threshold_direct_attainment) threshold_tee_direct_attainment,
(average_direct_attainment) average_tee_direct_attainment,
(w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
(((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold

from cudos_tier_ii_section_clo_ao_attainment c

left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map ) cl
 on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id  AND c.assess_type = 5
left join cudos_map_level_weightage w ON w.map_level=cl.map_level
join cudos_po p on cl.po_id=p.po_id
where  c.crclm_id="',crclmID,'"  group by p.po_id,c.clo_id
) B
left join iems_courses c on B.crs_id=c.crs_id
left join iems_semester t on t.crclm_term_id=B.crclm_term_id
GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
) A  GROUP BY term_name,iems_courses;');



 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;


END IF;

END $$

DELIMITER ;

-- 
DELIMITER $$

DROP PROCEDURE IF EXISTS `cudos_show_Tier2_Consolidated_CIAPOAttainment` $$
CREATE PROCEDURE `cudos_show_Tier2_Consolidated_CIAPOAttainment`(branch_crclmid INT(11), fy_crclmid INT(11))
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
    cudos_po where crclm_id = branch_crclmid ;


    IF (@sql is not null) THEN
    SET @sql1 = CONCAT('','

      SELECT term_name,iems_courses,',@sql,' FROM (
      SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,
      po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('', FORMAT(',methodStmt,', 2),''% )'') ATT
      FROM
      (
        select c.crclm_id,c.crclm_term_id,c.crs_id,p.po_reference, p.po_id,c.clo_id,
        SUM(threshold_direct_attainment) threshold_clo_overall_attainment,
        AVG(average_direct_attainment) average_clo_overall_attainment,
        (w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
        ((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
        (((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
        from cudos_tier_ii_section_clo_ao_attainment c
        left join (Select distinct crclm_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE crclm_id = "',branch_crclmid,'" ) cl
       on c.clo_id=cl.clo_id and c.crclm_id=cl.crclm_id
        left join cudos_map_level_weightage w ON w.map_level=cl.map_level
        join cudos_po p on cl.po_id=p.po_id
        where  c.crclm_id="',branch_crclmid,'" AND c.assess_type = 3 AND (c.section_id IS NOT NULL AND c.section_id != 0) group by p.po_id,c.clo_id
      ) B
      left join iems_courses c on B.crs_id=c.crs_id
      left join iems_semester t on t.crclm_term_id=B.crclm_term_id
      GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference

      UNION

      SELECT t.term_name,concat(c.crs_title,'' ('',c.crs_code,'')'') iems_courses,
      po_reference,CONCAT(round(AVG(map_level),2),'' - </br> ('', FORMAT(',methodStmt,', 2),''% )'') ATT
      FROM
      (
        SELECT stud_att.crclm_id, stud_att.crclm_term_id, stud_att.crs_id, p.po_reference, p.po_id, stud_att.clo_id,
        SUM(threshold_direct_attainment) threshold_clo_overall_attainment,
        AVG(average_direct_attainment) average_clo_overall_attainment,
        (w.map_level) map_level ,(w.map_level_weightage) cudos_map_level_weightage,
        ((threshold_direct_attainment*w.map_level_weightage)/100) weighted_threshold_avg,
        (((threshold_direct_attainment*w.map_level_weightage)/100)*w.map_level) weighted_threshold
        FROM cudos_tier_ii_student_section_clo_ao_attainment stud_att
        LEFT JOIN cudos_su_student_stakeholder_details stud ON stud_att.student_usn = stud.student_usn
        LEFT JOIN (SELECT DISTINCT crclm_id,clo_id,po_id,map_level From cudos_clo_po_map WHERE crclm_id = "',fy_crclmid,'") cl ON stud_att.clo_id=cl.clo_id
        LEFT JOIN cudos_map_level_weightage w ON w.map_level = cl.map_level
        JOIN cudos_po p on cl.po_id=p.po_id
        WHERE stud_att.crclm_id = "',fy_crclmid,'" AND stud.crclm_id = "',branch_crclmid,'" AND stud_att.assess_type = 3 AND (stud_att.section_id IS NOT NULL AND stud_att.section_id != 0)
        GROUP BY p.po_id, stud_att.clo_id
      ) B
      left join iems_courses c on B.crs_id=c.crs_id
      left join iems_semester t on t.crclm_term_id=B.crclm_term_id
      GROUP BY t.term_name,concat(c.crs_title,''-'',c.crs_code),CHAR_LENGTH(po_reference),po_reference
    ) A  GROUP BY term_name,iems_courses;');

 PREPARE stmt FROM @sql1;
 EXECUTE stmt;
 DEALLOCATE PREPARE stmt;

END IF;

END $$

DELIMITER ;
