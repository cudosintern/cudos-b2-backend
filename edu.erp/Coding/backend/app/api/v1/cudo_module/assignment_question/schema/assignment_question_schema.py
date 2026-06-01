from typing import List, Optional

from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class AssignmentQuestionBase(BaseModel):
    assess_name: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "assess_name",
            "assignment_question",
            "question",
            "question_text",
            "review_question",
        ),
    )
    bloom_id: Optional[int] = Field(
        default=None,
        validation_alias=AliasChoices(
            "bloom_id",
            "bloom_level_id",
            "bloomLevelId",
        ),
    )
    bloom_level: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "bloom_level",
            "bloomLevel",
            "bloom",
        ),
    )
    topic_id: Optional[int] = None
    academic_batch_id: Optional[int] = None
    semester_id: Optional[int] = None
    crs_id: Optional[int] = None
    tlo_id: Optional[int] = None
    pi_code: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "pi_code",
            "pi_codes",
            "piCode",
            "piCodes",
        ),
    )
    type: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "type",
            "question_type",
            "assessment_type",
        ),
    )

    model_config = ConfigDict(populate_by_name=True)


class AssignmentQuestionCreate(AssignmentQuestionBase):
    pass


class AssignmentQuestionUpdate(BaseModel):
    assess_name: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "assess_name",
            "assignment_question",
            "question",
            "question_text",
            "review_question",
        ),
    )
    bloom_id: Optional[int] = Field(
        default=None,
        validation_alias=AliasChoices(
            "bloom_id",
            "bloom_level_id",
            "bloomLevelId",
        ),
    )
    bloom_level: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "bloom_level",
            "bloomLevel",
            "bloom",
        ),
    )
    topic_id: Optional[int] = None
    academic_batch_id: Optional[int] = None
    semester_id: Optional[int] = None
    crs_id: Optional[int] = None
    tlo_id: Optional[int] = None
    pi_code: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "pi_code",
            "pi_codes",
            "piCode",
            "piCodes",
        ),
    )
    type: Optional[str] = Field(
        default=None,
        validation_alias=AliasChoices(
            "type",
            "question_type",
            "assessment_type",
        ),
    )

    model_config = ConfigDict(populate_by_name=True)


class AssignmentQuestionInDB(AssignmentQuestionBase):
    assess_id: int

    model_config = ConfigDict(from_attributes=True)


class TopicQuestionImportRequest(BaseModel):
    question_ids: List[int]
    target_topic_id: int
    target_academic_batch_id: int
    target_semester_id: int
    target_crs_id: int
    target_tlo_id: Optional[int] = None


class TopicQuestionImportResult(BaseModel):
    imported_ids: List[int]
    skipped_ids: List[int]
    imported_count: int
    skipped_count: int


class TopicQuestionQueryParams(BaseModel):
    academic_batch_id: Optional[int] = None
    semester_id: Optional[int] = None
    crs_id: Optional[int] = None
    topic_id: Optional[int] = None
    tlo_id: Optional[int] = None
    type: Optional[str] = None
    search: Optional[str] = None
