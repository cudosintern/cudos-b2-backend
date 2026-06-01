from sqlalchemy import Column, Integer, String, Date
from app.core.database import Base

class CudosMapCrclmDeliveryMethod(Base):
    __tablename__ = "cudos_map_crclm_deliverymethod"
    __table_args__ = {'extend_existing': True}

    crclm_dm_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    academic_batch_id = Column(Integer, nullable=True)
    crs_id = Column(Integer, nullable=True)
    delivery_mtd_name = Column(String(100), nullable=True)
    delivery_mtd_desc = Column(String(800), nullable=True)
    created_by = Column(Integer, nullable=True)
    modified_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_date = Column(Date, nullable=True)
    import_ref_crclm_dm_id = Column(Integer, nullable=True)

class CudosMapCrclmDmBloomlevel(Base):
    __tablename__ = "cudos_map_crclm_dm_bloomlevel"
    __table_args__ = {'extend_existing': True}

    map_crclm_dm_bloomlevel_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    crclm_dm_id = Column(Integer, nullable=True)
    bloom_id = Column(Integer, nullable=True)
    created_by = Column(Integer, nullable=True)
    modified_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_date = Column(Date, nullable=True)