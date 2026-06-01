from sqlalchemy import Column, Date, Integer, String
from sqlalchemy.dialects.mysql import MEDIUMINT

from app.db.models import Base


class CudosTopicLessonSchedule(Base):
    __tablename__ = "cudos_topic_lesson_schedule"

    lesson_schedule_id = Column(MEDIUMINT(unsigned=True), primary_key=True, autoincrement=True)
    portion_ref = Column(String(8), nullable=True)
    portion_per_hour = Column(String(2000), nullable=False)
    academic_batch_id = Column(Integer, nullable=False)
    semester_id = Column(Integer, nullable=True)
    crs_id = Column(Integer, nullable=False)
    topic_id = Column(MEDIUMINT(unsigned=True), nullable=False)
    created_by = Column(Integer, nullable=True)
    modified_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_date = Column(Date, nullable=True)
    conduction_date = Column(Date, nullable=True)
    actual_delivery_date = Column(Date, nullable=True)
