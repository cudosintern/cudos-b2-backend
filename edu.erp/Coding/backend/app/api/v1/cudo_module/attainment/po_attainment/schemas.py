from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel


DIRECT_ATTAINMENT_METHODS: dict[int, dict[str, Any]] = {
    1: {
        "method": 1,
        "label": "Actual secured marks based attainment",
        "dataKey": "avg_po_attainment",
        "levelKey": "average_po_direct_attainment_level",
    },
    2: {
        "method": 2,
        "label": "Threshold method attainment",
        "dataKey": "po_threshold_attainment",
        "levelKey": "average_da_level",
    },
    3: {
        "method": 3,
        "label": "Weighted average method attainment",
        "dataKey": "hml_weighted_average_da_avg",
        "levelKey": "hml_weighted_average_da_level",
    },
    4: {
        "method": 4,
        "label": "Relative weighted average method attainment",
        "dataKey": "hml_weighted_multiply_maplevel_da_avg",
        "levelKey": "hml_weighted_multiply_maplevel_da_level",
    },
}


class BootstrapResponse(BaseModel):
    poDirectIndirectFlag: int
    initialAvgPoAttainmentFlag: int
    supportedDirectAttainmentMethods: list[dict[str, Any]]


class SurveyRow(BaseModel):
    survey_id: int
    name: str


class ActivityRow(BaseModel):
    po_extca_id: int
    activity_name: str
    crclm_id: Optional[int] = None
    term_id: Optional[int] = None


class PoWeightageRow(BaseModel):
    po_id: int
    po_code: Optional[str] = None
    po_reference: Optional[str] = None
    po_statement: Optional[str] = None
    direct_attainment: Optional[int] = None
    indirect_attainment: Optional[int] = None
    extra_curricular: Optional[int] = None
    crclm_id: Optional[int] = None


class InitializePoWeightagesRequest(BaseModel):
    crclm_id: Optional[int] = None
    direct_attainment: Optional[float] = None
    indirect_attainment: Optional[float] = None
    extra_activity: float = 0


class UpdatePoWeightageRequest(BaseModel):
    crclm_id: Optional[int] = None
    direct_attainment: Optional[float] = None
    indirect_attainment: Optional[float] = None
    extra_curricular: float = 0


class FinalWeightedPoAttainmentRequest(BaseModel):
    crclm_id: Optional[int] = None
    term_ids: Optional[Any] = None
    core_crs_id: int = 0
    direct_attainment: Optional[float] = None
    indirect_attainment: Optional[float] = None
    act_attainment: float = 0
    survey_ids: Optional[Any] = None
    survey_weightages: Optional[Any] = None
    survey_type_flags: Optional[Any] = None
    activity_ids: Optional[Any] = None
    activity_weightages: Optional[Any] = None
    activity_type_flags: Optional[Any] = None
    avg_po_attnt_flag: int = 0
    weightage_mode: str = "overall"


class ExportPoAttainmentRequest(FinalWeightedPoAttainmentRequest):
    active_tab: str
    export_type: str
    latest_chart_image: Optional[str] = None
    latest_survey_activity_weightage_selections: Optional[Any] = None
    latest_generated_report: Optional[Any] = None
    export_metadata: Optional[dict[str, Any]] = None
    export_status: Optional[int] = None
    activity_id: Optional[int] = None
    survey_id: Optional[int] = None
