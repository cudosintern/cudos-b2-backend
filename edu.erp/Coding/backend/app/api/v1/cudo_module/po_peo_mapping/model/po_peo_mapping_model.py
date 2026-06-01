from sqlalchemy import Column, Integer, String, Date, Text
from sqlalchemy.sql import func
from app.core.database import Base

class CudosPoPeoMap(Base):
    __tablename__ = "cudos_po_peo_map"

    pp_id = Column(Integer, primary_key=True, autoincrement=True)
    peo_id = Column(Integer, nullable=False)
    po_id = Column(Integer, nullable=False)
    academic_batch_id = Column(Integer, nullable=False)
    map_level = Column(String(15), nullable=True)
    justification = Column(Text, nullable=True)
    modified_by = Column(Integer, nullable=True)
    modified_date = Column(Date, nullable=True, default=func.current_date(), onupdate=func.current_date())
    created_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True, default=func.current_date())
