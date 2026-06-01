from sqlalchemy import Column, Date, Integer, String, Text
from sqlalchemy.dialects.mysql import MEDIUMINT

from app.db.models import Base


class CudosTopicQuestion(Base):
    __tablename__ = "cudos_topic_question"

    question_id = Column(MEDIUMINT(unsigned=True), primary_key=True, autoincrement=True)
    review_question = Column(Text, nullable=True)
    assignment_question = Column(Text, nullable=True)
    academic_batch_id = Column(Integer, nullable=False)
    semester_id = Column(Integer, nullable=False)
    crs_id = Column(Integer, nullable=False)
    topic_id = Column(MEDIUMINT(unsigned=True), nullable=False)
    tlo_id = Column(MEDIUMINT(unsigned=True), nullable=True)
    bloom_id = Column(MEDIUMINT(unsigned=True), nullable=True)
    pi_codes = Column(String(10), nullable=True)
    created_by = Column(Integer, nullable=True)
    modified_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_date = Column(Date, nullable=True)
    que_id = Column(String(20), nullable=True)
