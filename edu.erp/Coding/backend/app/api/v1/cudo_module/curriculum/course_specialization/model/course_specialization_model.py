from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.db.models import Base

class CudosCourseDomain(Base):
    __tablename__ = "cudos_course_domain"
    __table_args__ = {'extend_existing': True}
    
    crs_domain_id = Column(Integer, primary_key=True, autoincrement=True)
    dept_id = Column(Integer, nullable=False)
    crs_domain_name = Column(String(50), nullable=False)
    crs_domain_description = Column(Text, nullable=False)
    
    created_by = Column(Integer, nullable=True)
    modified_by = Column(Integer, nullable=True)
    create_date = Column(Date, nullable=True)
    modify_date = Column(Date, nullable=True)