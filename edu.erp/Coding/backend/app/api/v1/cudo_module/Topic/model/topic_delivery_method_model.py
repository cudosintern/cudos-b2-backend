from sqlalchemy import Column, Date, Integer
from sqlalchemy.dialects.mysql import MEDIUMINT

from app.db.models import Base


class CudosTopicDeliveryMethod(Base):
    __tablename__ = "cudos_topic_delivery_method"

    topic_dm_id = Column(MEDIUMINT(unsigned=True), primary_key=True, autoincrement=True)
    topic_id = Column(MEDIUMINT(unsigned=True), nullable=False)
    delivery_mtd_id = Column(MEDIUMINT(unsigned=True), nullable=True)
    created_by = Column(Integer, nullable=True)
    modified_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_date = Column(Date, nullable=True)
