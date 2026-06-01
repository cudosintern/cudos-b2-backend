from sqlalchemy import Column, Date, Float, Integer, Numeric, Text, String

from app.core.database import Base


class CudosQpDefinition(Base):
    __tablename__ = "cudos_qp_definition"

    qpd_id = Column(Integer, primary_key=True, autoincrement=True)
    qpf_id = Column(Integer, nullable=True)
    qpd_type = Column(Integer, nullable=True)
    cia_model_qp = Column(Integer, nullable=True)
    qp_rollout = Column(Integer, nullable=True)
    academic_batch_id = Column(Integer, nullable=True)
    semester_id = Column(Integer, nullable=True)
    crs_id = Column(Integer, nullable=True)
    qpd_title = Column(String(100), nullable=True)
    qpd_timing = Column(String(8), nullable=True)
    qpd_gt_marks = Column(Float, nullable=True)
    qpd_max_marks = Column(Float, nullable=True)
    qpd_notes = Column(Text, nullable=True)
    qpd_num_units = Column(Integer, nullable=True)
    ao_method_id = Column(Integer, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_by = Column(Integer, nullable=True)
    modified_date = Column(Date, nullable=True)
    import_ref_qpd_id = Column(Integer, nullable=True)


class CudosQpUnitDefinition(Base):
    __tablename__ = "cudos_qp_unit_definition"

    qpd_unitd_id = Column(Integer, primary_key=True, autoincrement=True)
    qpd_id = Column(Integer, nullable=True)
    qp_unit_code = Column(String(50), nullable=True)
    qp_total_unitquestion = Column(Integer, nullable=True)
    qp_attempt_unitquestion = Column(Integer, nullable=True)
    qp_utotal_marks = Column(Float, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_by = Column(Integer, nullable=True)
    modified_date = Column(Date, nullable=True)
    FM = Column(Integer, nullable=False)
    import_ref_qpd_unitd_id = Column(Integer, nullable=True)


class CudosQpMainQuestionDefinition(Base):
    __tablename__ = "cudos_qp_mainquestion_definition"

    qp_mq_id = Column(Integer, primary_key=True, autoincrement=True)
    qp_unitd_id = Column(Integer, nullable=True)
    qp_mq_flag = Column(Integer, nullable=True)
    qp_mq_code = Column(String(50), nullable=True)
    qp_subq_code = Column(String(50), nullable=True)
    qp_content = Column(Text, nullable=True)
    qp_subq_marks = Column(Numeric(19, 2), nullable=True)
    created_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_by = Column(Integer, nullable=True)
    modified_date = Column(Date, nullable=True)
    import_ref_qp_mq_id = Column(Integer, nullable=True)


class CudosQpMappingDefinition(Base):
    __tablename__ = "cudos_qp_mapping_definition"

    qp_map_id = Column(Integer, primary_key=True, autoincrement=True)
    qp_mq_id = Column(Integer, nullable=True)
    entity_id = Column(Integer, nullable=True)
    actual_mapped_id = Column(Integer, nullable=True)
    created_by = Column(Integer, nullable=True)
    created_date = Column(Date, nullable=True)
    modified_by = Column(Integer, nullable=True)
    modified_date = Column(Date, nullable=True)
    mapped_marks = Column(Float, nullable=False)
    mapped_percentage = Column(Integer, nullable=False)
    import_ref_qp_map_id = Column(Integer, nullable=True)


class CudosQpUpload(Base):
    __tablename__ = "cudos_qp_upload"

    doc_id = Column(Integer, primary_key=True, autoincrement=True)
    academic_batch_id = Column(Integer, nullable=True)
    semester_id = Column(Integer, nullable=True)
    crs_id = Column(Integer, nullable=True)
    qpd_type = Column(Integer, nullable=True)
    section_id = Column(Integer, nullable=True)
    ao_id = Column(Integer, nullable=True)
    qpd_id = Column(Integer, nullable=True)
    file_name = Column(String(300), nullable=True)
    upload_by = Column(Integer, nullable=True)
    uplaod_date = Column(Date, nullable=True)
