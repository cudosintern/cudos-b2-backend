from sqlalchemy import Column, Integer, String, Date
from app.db.models import Base

class CudosDeliveryMethod(Base):
    __tablename__ = 'cudos_delivery_method'

    delivery_mtd_id = Column(Integer, primary_key=True, autoincrement=True)
    delivery_mtd_name = Column(String(800), nullable=False)
    delivery_mtd_desc = Column(String(2000))
    status = Column(Integer, nullable=False, default=1)
    created_by = Column(Integer)
    created_date = Column(Date)
    modified_by = Column(Integer)
    modified_date = Column(Date)
