"""
schema.py — re-exports all Pydantic schemas for the Manage CIA QP & Rubrics module.

Import from here for convenience:
    from app.api.v1.cudo_module.manage_cia_qp_and_rubrics.schema import (
        AOCreateUpdateRequest,
        QPCreateRequest,
        QPUpdateRequest,
        ImportQPRequest,
        ...
    )
"""

from app.api.v1.cudo_module.manage_cia_qp_and_rubrics.manage_cia_schema import (
    AOCreateUpdateRequest,
    QPCreateRequest,
    QPUpdateRequest,
    QPUnitItem,
    QPMainQuestionItem,
    QPMappingItem,
)

from app.api.v1.cudo_module.manage_cia_qp_and_rubrics.import_qp_schema import (
    ImportQPRequest,
    ImportQPUnitItem,
    ImportQPQuestionItem,
    ImportQPMappingItem,
)

__all__ = [
    "AOCreateUpdateRequest",
    "QPCreateRequest",
    "QPUpdateRequest",
    "QPUnitItem",
    "QPMainQuestionItem",
    "QPMappingItem",
    "ImportQPRequest",
    "ImportQPUnitItem",
    "ImportQPQuestionItem",
    "ImportQPMappingItem",
]
