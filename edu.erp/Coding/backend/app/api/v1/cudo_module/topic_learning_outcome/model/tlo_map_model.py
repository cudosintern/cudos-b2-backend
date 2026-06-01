from sqlalchemy import Column, Date, Integer, String, Text
from sqlalchemy.dialects.mysql import MEDIUMINT

from app.db.models import Base


class CudosTloCloMap(Base):
    __tablename__ = "cudos_tlo_clo_map"

    tlo_map_id = Column(MEDIUMINT(unsigned=True), primary_key=True, autoincrement=True)
    tlo_id = Column(MEDIUMINT(unsigned=True), nullable=False)
    clo_id = Column(MEDIUMINT(unsigned=True), nullable=False)
    outcome_element = Column(MEDIUMINT(unsigned=True), nullable=True)
    pi = Column(MEDIUMINT(unsigned=True), nullable=True)
    pi_codes = Column(String(10), nullable=True)
    justification = Column(Text, nullable=True)
    academic_batch_id = Column(Integer, nullable=False)
    semester_id = Column(Integer, nullable=True)
    crs_id = Column(Integer, nullable=False)
    topic_id = Column(MEDIUMINT(unsigned=True), nullable=False)
    created_by = Column(Integer, nullable=True)
    modified_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_date = Column(Date, nullable=True)
