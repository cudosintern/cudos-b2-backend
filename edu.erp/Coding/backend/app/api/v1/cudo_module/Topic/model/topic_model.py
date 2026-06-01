from sqlalchemy import Column, Date, Float, Integer, String, Text
from sqlalchemy.dialects.mysql import MEDIUMINT

from app.db.models import Base


class CudosTopic(Base):
    __tablename__ = "cudos_topic"
    __table_args__ = {"extend_existing": True}

    topic_id = Column(MEDIUMINT(unsigned=True), primary_key=True, autoincrement=True)
    topic_code = Column(String(10), nullable=True)
    topic_title = Column(String(500), nullable=False)
    t_unit_id = Column(MEDIUMINT(unsigned=True), nullable=True)
    topic_content = Column(Text, nullable=True)
    topic_hrs = Column(String(8), nullable=True)
    num_of_sessions = Column(Float, nullable=True)
    marks_expt = Column(Float, nullable=True)
    correlation_with_theory = Column(String(200), nullable=True)
    conduction_date = Column(Date, nullable=True)
    actual_delivery_date = Column(Date, nullable=True)
    category_id = Column(MEDIUMINT(unsigned=True), nullable=True)
    academic_batch_id = Column(Integer, nullable=False)
    semester_id = Column(Integer, nullable=False)
    crs_id = Column(Integer, nullable=False)
    state_id = Column(Integer, nullable=True, default=1)
    created_by = Column(Integer, nullable=False)
    modified_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=False)
    modified_date = Column(Date, nullable=True)
    import_ref_topic_id = Column(MEDIUMINT(unsigned=True), nullable=True)
