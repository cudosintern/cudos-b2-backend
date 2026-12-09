BOOTSTRAP_CONFIG_KEY = "PO_ATTAINMENT_TYPE"

ORG_TABLE_CANDIDATES = ["iems_organisation"]
ORG_CONFIG_TABLE_CANDIDATES = ["iems_org_configs"]
CURRICULUM_TABLE_CANDIDATES = ["curriculum", "iems_academic_batch"]
SURVEY_TABLE_CANDIDATES = ["su_survey", "cudos_su_survey"]
ACTIVITY_TABLE_CANDIDATES = [
    "po_extra_cocurricular_activity",
    "cudos_po_extra_cocurricular_activity",
]
PO_TABLE_CANDIDATES = ["cudos_po"]
DIRECT_ATTAINMENT_TABLE_CANDIDATES = [
    "tier1_po_direct_attainment",
    "cudos_tier1_po_direct_attainment",
    "cudos_tier_ii_po_direct_attainment",
]
DIRECT_DRILLDOWN_PROCEDURE_CANDIDATES = ["getTier_1_DrillDownForPO"]
ACTIVITY_ATTAINMENT_TABLE_CANDIDATES = [
    "po_rubrics_direct_attainment",
    "cudos_po_rubrics_direct_attainment",
]
ACTIVITY_CRITERIA_TABLE_CANDIDATES = [
    "po_rubrics_criteria",
    "cudos_po_rubrics_criteria",
]
INDIRECT_ATTAINMENT_TABLE_CANDIDATES = [
    "indirect_attainment",
    "cudos_indirect_attainment",
]

ALLOWED_ROLE_NAMES = {
    "administrator",
    "chairman",
    "program owner",
    "course owner",
    "course instructor",
}
