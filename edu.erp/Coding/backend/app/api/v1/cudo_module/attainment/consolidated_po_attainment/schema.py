from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# Dropdown item schemas
class ProgramDropdownItem(BaseModel):
    pgm_id: int
    pgm_title: str

    class Config:
        from_attributes = True

class CurriculumGroupItem(BaseModel):
    academic_batch_id: int
    academic_batch_code: str

    class Config:
        from_attributes = True

class CurriculumGroupedResponse(BaseModel):
    pgm_id: int
    pgm_title: str
    curriculums: List[CurriculumGroupItem]

class BootstrapResponseSchema(BaseModel):
    programs: List[ProgramDropdownItem]
    curriculumsGrouped: List[CurriculumGroupedResponse]
    poAttainmentType: Optional[str] = None
    labels: Dict[str, str]

# First Year Dependency schemas
class FirstYearCurriculumItem(BaseModel):
    academic_batch_id: int
    academic_batch_code: str

    class Config:
        from_attributes = True

class FirstYearDependencyResponse(BaseModel):
    hasFirstYearCurriculum: bool
    firstYearCurriculums: List[FirstYearCurriculumItem]

# Term Loading schemas
class TermResponseItem(BaseModel):
    crclm_term_id: int
    term_name: str

    class Config:
        from_attributes = True

# Performance Level schemas
class PerformanceLevelItemSchema(BaseModel):
    performance_level_name_alias: Optional[str] = None
    performance_level_value: Optional[float] = None
    start_range: Optional[float] = None
    conditional_opr: Optional[str] = None
    end_range: Optional[float] = None
    description: Optional[str] = None

    class Config:
        from_attributes = True

# Direct Attainment response schemas
class DirectAttainmentResponseSchema(BaseModel):
    orgConfigValue: Optional[str] = None
    enabledMethods: List[Dict[str, Any]]
    rows: List[Dict[str, Any]]
    chartSeries: List[Dict[str, Any]]
    notes: List[Dict[str, Any]]

# Drill Down response schemas
class DrillDownResponseSchema(BaseModel):
    po: Dict[str, Any]
    rows: List[Dict[str, Any]]
    chartSeries: List[Dict[str, Any]]

# Export Request schema
class ExportRequestSchema(BaseModel):
    crclm_id: int
    first_year_crclm: Optional[int] = 0
    term_ids: List[int]
    core_crs_id: Optional[int] = 0
    chart_image: Optional[str] = None
    export_type: Optional[str] = "pdf"
    active_tab: Optional[str] = None
