from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.mysql import MEDIUMINT

from app.db.models import Base


class CudosAssessmentMethod(Base):
    __tablename__ = "cudos_assessment_methods"

    assess_id = Column(MEDIUMINT(unsigned=True), primary_key=True, autoincrement=True)
    assess_name = Column(String(500), nullable=True)
    bloom_id = Column(MEDIUMINT(unsigned=True), nullable=False)
