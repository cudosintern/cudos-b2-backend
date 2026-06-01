from sqlalchemy import Column, Date, Integer, String, Text
from sqlalchemy.dialects.mysql import MEDIUMINT

from app.db.models import Base


class CudosTlo(Base):
    __tablename__ = "cudos_tlo"

    tlo_id = Column(MEDIUMINT(unsigned=True), primary_key=True, autoincrement=True)
    tlo_code = Column(String(20), nullable=True)
    tlo_statement = Column(Text, nullable=True)
    academic_batch_id = Column(Integer, nullable=False)
    semester_id = Column(Integer, nullable=False)
    crs_id = Column(Integer, nullable=False)
    topic_id = Column(MEDIUMINT(unsigned=True), nullable=False)
    bloom_level = Column(String(100), nullable=True)
    delivery_method = Column(String(255), nullable=True)
    delivery_approach = Column(Text, nullable=True)
    created_by = Column(Integer, nullable=True)
    modified_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_date = Column(Date, nullable=True)
    state_id = Column(Integer, nullable=True, default=1)
