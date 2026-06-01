from pydantic import BaseModel
from typing import List, Optional


class SaveCourseOutcomeSchema(BaseModel):
    clo_id: Optional[int] = None  # If provided, update existing record
    academic_batch_id: int
    semester_id: int
    crs_id: int
    co_code: str
    co_statement: str
    bloom_levels: List[int]
    delivery_methods: List[str]


class ImportCourseDataSchema(BaseModel):
    school_id: Optional[int] = None
    program_id: Optional[int] = None
    academic_batch_id: Optional[int] = None
    semester_id: Optional[int] = None
    target_course_id: int
    source_course_id: int
    import_cos: Optional[bool] = False
    import_co_po_mapping: Optional[bool] = False
    import_topics: Optional[bool] = False
    import_tlos: Optional[bool] = False
    import_tlo_co_mapping: Optional[bool] = False
