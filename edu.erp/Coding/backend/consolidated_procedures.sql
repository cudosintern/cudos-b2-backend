-- Requested stored function and procedure DDL
--
-- Definition of function `cudos_tier_ii_getAttainmentLevel`
--

DROP FUNCTION IF EXISTS `cudos_tier_ii_getAttainmentLevel`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
CREATE  FUNCTION `cudos_tier_ii_getAttainmentLevel`(courseID int(11),qpType char(4),avgAttainment int(11)) RETURNS int(11)
    DETERMINISTIC
BEGIN



  Declare attainmentLevel int;
  Declare count_value int;

  Select COUNT(assess_level_value) INTO count_value
  FROM cudos_attainment_level_course  WHERE crs_id=courseID
  AND  avgAttainment>=IF(qpType ='CIA',cia_direct_percentage,tee_direct_percentage)
  ORDER BY IF(qpType ='CIA',cia_direct_percentage,tee_direct_percentage) DESC LIMIT 1;

  IF(count_value!=0)THEN

  Select assess_level_value
  FROM cudos_attainment_level_course  WHERE crs_id=courseID
  AND  avgAttainment>=IF(qpType ='CIA',cia_direct_percentage,tee_direct_percentage)
  ORDER BY IF(qpType ='CIA',cia_direct_percentage,tee_direct_percentage) DESC LIMIT 1

  INTO  attainmentLevel;

    RETURN attainmentLevel;
  ELSE
    RETURN NULL;
  END IF;

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_distribute_crs_data`
--

DROP PROCEDURE IF EXISTS `cudos_distribute_crs_data`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION' */ $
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
END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_get_bloomsLevel_Attainment`
--

DROP PROCEDURE IF EXISTS `cudos_get_bloomsLevel_Attainment`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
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


END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getBloomsLevelMarksDistribution`
--

DROP PROCEDURE IF EXISTS `cudos_getBloomsLevelMarksDistribution`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
CREATE  PROCEDURE `cudos_getBloomsLevelMarksDistribution`(courseID int(11),qpid int(11),qpType char(4))
BEGIN


 
 DECLARE questionTotalSum, qpGrandTotalMarks int;

 

 SELECT getQPGrandTotalMarks(courseID,qpid,qpType,23) INTO  qpGrandTotalMarks;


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


END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getBloomsLevelPlannedCoverageDistribution`
--

DROP PROCEDURE IF EXISTS `cudos_getBloomsLevelPlannedCoverageDistribution`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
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

    SELECT b.bloom_id, b.description, b.level as BloomsLevel,COUNT(q.actual_mapped_id) levelcount FROM cudos_bloom_level b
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


END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getCOSurveyReportData`
--

DROP PROCEDURE IF EXISTS `cudos_getCOSurveyReportData`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION' */ $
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

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getCourseBLThreshholdAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getCourseBLThreshholdAttainment`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
CREATE  PROCEDURE `cudos_getCourseBLThreshholdAttainment`(courseID int(11),qpid int(11),studentUSN varchar(50),qpType char(4),sectionId int(11))
BEGIN




DECLARE grand_Total int;
DECLARE max_Marks int;




SELECT SUM(qpd_gt_marks), SUM(qpd_max_marks)  FROM cudos_qp_definition q
LEFT JOIN cudos_assessment_occasions as ao  on ao.qpd_id = q.qpd_id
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
 LEFT JOIN cudos_assessment_occasions as ao on ao.qpd_id = qd.qpd_id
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
 LEFT JOIN cudos_assessment_occasions as ao on ao.qpd_id = qd.qpd_id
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
LEFT JOIN cudos_assessment_occasions as ao on ao.qpd_id = qd.qpd_id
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
FROM cudos_student_assessment s
LEFT JOIN cudos_qp_mapping_definition q ON s.qp_mq_id=q.qp_mq_id
LEFT JOIN cudos_bloom_level b ON b.Bloom_id=q.actual_mapped_id
LEFT JOIN cudos_qp_mainquestion_definition qpm ON q.qp_mq_id =qpm.qp_mq_id
LEFT JOIN cudos_qp_unit_definition qpu  ON qpm.qp_unitd_id=qpu.qpd_unitd_id
LEFT JOIN cudos_qp_definition qd ON qpu.qpd_id=qd.qpd_id
LEFT JOIN cudos_map_course_bloomlevel mbl ON mbl.crs_id=qd.crs_id  and mbl.bloom_id=b.bloom_id
 LEFT JOIN cudos_assessment_occasions as ao on ao.qpd_id = qd.qpd_id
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

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getCourseBloomsLevelAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getCourseBloomsLevelAttainment`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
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



END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getCourseCOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getCourseCOAttainment`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
CREATE  PROCEDURE `cudos_getCourseCOAttainment`(courseID int(11),qpid int(11),studentUSN varchar(50),qpType char(4))
BEGIN


DECLARE coAttaintment_query VARCHAR(60000);

Select buildCourseCOAttainmentQuery(courseID,qpid,studentUSN,qpType)  INTO coAttaintment_query;

SET @s = CONCAT( coAttaintment_query,' ');


 PREPARE stmt1 FROM @s;
 EXECUTE stmt1;
 DEALLOCATE PREPARE stmt1;

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getCourseCOThreshholdAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getCourseCOThreshholdAttainment`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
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

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getCoursePOCOAttainment`
--

DROP PROCEDURE IF EXISTS `cudos_getCoursePOCOAttainment`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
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

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getDirectIndirectCOAttaintmentData`
--

DROP PROCEDURE IF EXISTS `cudos_getDirectIndirectCOAttaintmentData`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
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


END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getStudentAttainmentAnalysis`
--

DROP PROCEDURE IF EXISTS `cudos_getStudentAttainmentAnalysis`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER' */ $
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

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_getTier2DirectIndirectCOAttaintmentTableData`
--

DROP PROCEDURE IF EXISTS `cudos_getTier2DirectIndirectCOAttaintmentTableData`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER' */ $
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

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_tier_1_1_year_course_PO_Attainment_CO_PO_Mapping`
--

DROP PROCEDURE IF EXISTS `cudos_tier_1_1_year_course_PO_Attainment_CO_PO_Mapping`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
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

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_tier_2_1_year_course_PO_Attainment_CO_PO_Mapping`
--

DROP PROCEDURE IF EXISTS `cudos_tier_2_1_year_course_PO_Attainment_CO_PO_Mapping`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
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

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_tier_2_POAttainment_COPOMapping`
--

DROP PROCEDURE IF EXISTS `cudos_tier_2_POAttainment_COPOMapping`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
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

END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

--
-- Definition of procedure `cudos_tier_ii_finalize_co_attainment`
--

DROP PROCEDURE IF EXISTS `cudos_tier_ii_finalize_co_attainment`;

DELIMITER $

/*!50003 SET @TEMP_SQL_MODE=@@SQL_MODE, SQL_MODE='' */ $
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


END $
/*!50003 SET SESSION SQL_MODE=@TEMP_SQL_MODE */  $

DELIMITER ;

-- END CUDOS ATTAINMENT PROCEDURE AND TABLE SCRIPTS - GENERATED BY CODEX
