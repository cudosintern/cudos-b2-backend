from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy import func,text, and_
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel,Field

from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException
from app.db.models import CudosPerformanceLevelPO, PO, CudosIndirectAttainmentLevelCrclmPo,CudosAttainmentLevelCourse,BloomLevel, CudosClo, IEMSCourses, QPDefinition, IEMSUsers, CudosAttainmentLevelCrclm, IEMSemester,IEMSAcademicBatch, CudosMapCourseBloomlevel, CudosMapCoursetoCourseInstructor

router = APIRouter()


class PerformanceLevelCreate(BaseModel):
    academic_batch_id: Optional[int] = None
    po_id: Optional[int] = None
    performance_level_name: Optional[str] = None
    performance_level_name_alias: Optional[str] = None
    performance_level_value: Optional[int] = None
    description: Optional[str] = None
    start_range: Optional[float] = None
    conditional_opr: Optional[str] = None
    end_range: Optional[float] = None
    created_by: int

class PerformanceLevelUpdate(BaseModel):
    performance_level_name: Optional[str] = None
    performance_level_name_alias: Optional[str] = None
    performance_level_value: Optional[int] = None
    description: Optional[str] = None
    start_range: Optional[float] = None
    conditional_opr: Optional[str] = None
    end_range: Optional[float] = None
    modified_by: int


class PerformanceLevelResponse(BaseModel):
    plp_id: int
    academic_batch_id: Optional[int]
    po_id: Optional[int]
    performance_level_name: Optional[str]
    performance_level_name_alias: Optional[str]
    performance_level_value: Optional[int]
    description: Optional[str]
    start_range: Optional[float]
    conditional_opr: Optional[str]
    end_range: Optional[float]
    created_by: Optional[int]
    created_date: Optional[str]
    modified_by: Optional[int]
    modified_date: Optional[str]


class POResponse(BaseModel):
    po_id: int
    po_code: Optional[str]
    po_statement: Optional[str]
    academic_batch_id: int


def _to_response(obj: CudosPerformanceLevelPO) -> dict:
    return {
        "plp_id": int(obj.plp_id) if obj.plp_id is not None else None,
        "academic_batch_id": obj.academic_batch_id,
        "po_id": obj.po_id,
        "performance_level_name": obj.performance_level_name,
        "performance_level_name_alias": obj.performance_level_name_alias,
        "performance_level_value": obj.performance_level_value,
        "description": obj.description,
        "start_range": obj.start_range,
        "conditional_opr": obj.conditional_opr,
        "end_range": obj.end_range,
        "created_by": obj.created_by,
        "created_date": obj.created_date.isoformat() if obj.created_date else None,
        "modified_by": obj.modified_by,
        "modified_date": obj.modified_date.isoformat() if obj.modified_date else None,
    }



# PERFORMANCE LEVEL - PO RELATED ENDPOINTS
def _po_to_response(obj: PO) -> dict:
    return {
        "po_id": int(obj.po_id) if obj.po_id is not None else None,
        "po_code": obj.po_code,
        "po_statement": obj.po_statement,
        "academic_batch_id": obj.academic_batch_id,
    }


@router.get("/po_lvl")
def list_all_performance_levels(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    academic_batch_id: Optional[int] = None,
    po_id: Optional[int] = None,
    search: Optional[str] = None,
    org_id: Optional[int] = Header(None),
):
    try:
        query = db.query(CudosPerformanceLevelPO)

        if academic_batch_id is not None:
            query = query.filter(CudosPerformanceLevelPO.academic_batch_id == academic_batch_id)

        if po_id is not None:
            query = query.filter(CudosPerformanceLevelPO.po_id == po_id)

        if search:
            term = f"%{search.strip()}%"
            query = query.filter(func.lower(CudosPerformanceLevelPO.performance_level_name).like(func.lower(term)) |
                                 func.lower(CudosPerformanceLevelPO.performance_level_name_alias).like(func.lower(term)) )

        total = query.count()
        items = query.offset(skip).limit(limit).all()

        response = [_to_response(i) for i in items]

        return returnSuccess({"total": total, "items": response})
    except Exception as e:
        return returnException(str(e))


@router.get("/po/by_academic_batch/{academic_batch_id}")
def list_pos_by_academic_batch(academic_batch_id: int,
                              db: Session = Depends(get_db),
                              org_id: Optional[int] = Header(None)):
    try:
        items = db.query(PO).filter(PO.academic_batch_id == academic_batch_id).all()
        response = [_po_to_response(i) for i in items]
        return returnSuccess({"total": len(response), "items": response})
    except Exception as e:
        return returnException(str(e))


@router.get("/po_lvl/po/{po_id}/performance_levels")
def list_performance_levels_by_po(
                        academic_batch_id: int,
                        po_id: int,
                        db: Session = Depends(get_db),
                        org_id: Optional[int] = Header(None)):
    try:
        po = db.query(PO).filter(PO.po_id == po_id, PO.academic_batch_id == academic_batch_id).first()
        if not po:
            raise HTTPException(status_code=404, detail="PO not found for the given academic batch")
        if po.academic_batch_id != academic_batch_id:
            raise HTTPException(status_code=400, detail="PO does not belong to the specified academic batch")
        items = db.query(CudosPerformanceLevelPO).filter(CudosPerformanceLevelPO.po_id == po_id).all()
        response = [_to_response(i) for i in items]
        return returnSuccess({"total": len(response), "items": response})
    except Exception as e:
        return returnException(str(e))


@router.get("/po_lvl/{plp_id}")
def get_performance_level(academic_batch_id: int, po_id: int, plp_id: int, db: Session = Depends(get_db), org_id: Optional[int] = Header(None)):
    try:
        po = db.query(PO).filter(PO.po_id == po_id, PO.academic_batch_id == academic_batch_id).first()
        if not po:
            raise HTTPException(status_code=404, detail="PO not found for the given academic batch")
        if po.academic_batch_id != academic_batch_id:
            raise HTTPException(status_code=400, detail="PO does not belong to the specified academic batch")
        obj = db.query(CudosPerformanceLevelPO).filter(CudosPerformanceLevelPO.plp_id == plp_id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Performance level not found")

        return returnSuccess(_to_response(obj))
    except HTTPException:
        raise
    except Exception as e:
        return returnException(str(e))


@router.post("/po_lvl")
def create_performance_level(request: PerformanceLevelCreate,
                             current_user: dict = Depends(get_current_user),
                             db: Session = Depends(get_db),
                             org_id: Optional[int] = Header(None)):
    try:
        user_id = current_user.get('user_id') if current_user else None

        new = CudosPerformanceLevelPO(
            academic_batch_id=request.academic_batch_id,
            po_id=request.po_id,
            performance_level_name=request.performance_level_name.strip() if request.performance_level_name else None,
            # performance_level_name_alias will use the same value as performance_level_name if not provided
            performance_level_name_alias=request.performance_level_name_alias.strip() if request.performance_level_name_alias else request.performance_level_name.strip() if request.performance_level_name else None,
            performance_level_value=request.performance_level_value,
            description=request.description,
            start_range=request.start_range,
            conditional_opr=request.conditional_opr,
            end_range=request.end_range,
            created_by=request.created_by if request.created_by is not None else user_id,
            created_date=datetime.now().date()
        )

        db.add(new)
        db.commit()
        db.refresh(new)

        return returnSuccess(_to_response(new), message="Performance level created successfully")
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.put("/po_lvl/{plp_id}")
def update_performance_level(academic_batch_id: int, po_id: int, plp_id: int, request: PerformanceLevelUpdate, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db), org_id: Optional[int] = Header(None)):
    try:
        user_id = request.modified_by if request.modified_by is not None else (current_user.get('user_id') if current_user else None)
        po = db.query(PO).filter(PO.po_id == po_id, PO.academic_batch_id == academic_batch_id).first()
        if not po:
            raise HTTPException(status_code=404, detail="PO not found for the given academic batch")
        if po.academic_batch_id != academic_batch_id:
            raise HTTPException(status_code=400, detail="PO does not belong to the specified academic batch")
        obj = db.query(CudosPerformanceLevelPO).filter(CudosPerformanceLevelPO.plp_id == plp_id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Performance level not found")

        # Update fields if present
        data = request.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(obj, field, value)

        # If performance_level_name was updated and performance_level_name_alias not provided,
        # update alias to have the same value as performance_level_name so alias defaults to name
        if 'performance_level_name' in data and 'performance_level_name_alias' not in data:
            obj.performance_level_name_alias = obj.performance_level_name.strip() if obj.performance_level_name else None

        obj.modified_by = user_id
        obj.modified_date = datetime.now().date()

        db.commit()
        db.refresh(obj)

        return returnSuccess(_to_response(obj), message="Performance level updated successfully")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.delete("/po_lvl/{plp_id}")
def delete_performance_level(plp_id: int,
                             current_user: dict = Depends(get_current_user),
                             db: Session = Depends(get_db),
                             org_id: Optional[int] = Header(None)):
    try:
        affected = db.query(CudosPerformanceLevelPO).filter(CudosPerformanceLevelPO.plp_id == plp_id).delete()
        if affected == 0:
            raise HTTPException(status_code=404, detail="Performance level not found")

        db.commit()
        return returnSuccess(None, message="Performance level deleted successfully")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(str(e))


# INDIRECT ATTAINMENT LEVELS - ENDPOINTS 
class IndirectLevelCreate(BaseModel):
    attainment_level_name: Optional[str] = None
    attainment_level_name_alias: Optional[str] = None
    attainment_level_value: Optional[int] = None
    conditional_opr: Optional[str] = None
    indirect_percentage: Optional[int] = None
    justify: Optional[str] = None
    created_by: int


class IndirectLevelUpdate(BaseModel):
    attainment_level_name: Optional[str] = None
    attainment_level_name_alias: Optional[str] = None
    attainment_level_value: Optional[int] = None
    conditional_opr: Optional[str] = None
    indirect_percentage: Optional[int] = None
    justify: Optional[str] = None
    modified_by: int


class IndirectLevelResponse(BaseModel):
    indirect_level_id: int
    academic_batch_id: Optional[int]
    po_id: Optional[int]
    attainment_level_name: Optional[str]
    attainment_level_name_alias: Optional[str]
    attainment_level_value: Optional[int]
    conditional_opr: Optional[str]
    indirect_percentage: Optional[int]
    justify: Optional[str]
    created_by: Optional[int]
    created_date: Optional[str]
    modified_by: Optional[int]
    modified_date: Optional[str]


def _indirect_to_response(obj: CudosIndirectAttainmentLevelCrclmPo) -> dict:
    return {
        "indirect_level_id": int(obj.indirect_level_id) if obj.indirect_level_id is not None else None,
        "academic_batch_id": obj.academic_batch_id,
        "po_id": obj.po_id,
        "attainment_level_name": obj.attainment_level_name,
        "attainment_level_name_alias": obj.attainment_level_name_alias,
        "attainment_level_value": obj.attainment_level_value,
        "conditional_opr": obj.conditional_opr,
        "indirect_percentage": obj.indirect_percentage,
        "justify": obj.justify,
        "created_by": obj.created_by,
        "created_date": obj.created_date.isoformat() if obj.created_date else None,
        "modified_by": obj.modified_by,
        "modified_date": obj.modified_date.isoformat() if obj.modified_date else None,
    }



@router.get('/indirectt')
def list_all_indirect_levels(db: Session = Depends(get_db), org_id: Optional[int] = Header(None)):
    try:
        items = db.query(CudosIndirectAttainmentLevelCrclmPo).all()
        response = [_indirect_to_response(i) for i in items]
        return returnSuccess({"total": len(response), "items": response})
    except Exception as e:
        return returnException(str(e))



@router.get("/indirect/{academic_batch_id}/{po_id}")
def list_indirect_levels(academic_batch_id: int, po_id: int, db: Session = Depends(get_db), org_id: Optional[int] = Header(None)):
    try:
        # validate PO belongs to batch
        po = db.query(PO).filter(PO.po_id == po_id, PO.academic_batch_id == academic_batch_id).first()
        if not po:
            raise HTTPException(status_code=404, detail="PO not found for the given academic batch")

        items = db.query(CudosIndirectAttainmentLevelCrclmPo).filter(CudosIndirectAttainmentLevelCrclmPo.po_id == po_id, CudosIndirectAttainmentLevelCrclmPo.academic_batch_id == academic_batch_id).all()
        response = [_indirect_to_response(i) for i in items]
        return returnSuccess({"total": len(response), "items": response})
    except Exception as e:
        return returnException(str(e))


@router.get("/indirect/{academic_batch_id}/{po_id}/{indirect_level_id}")
def get_indirect_level(academic_batch_id: int, po_id: int, indirect_level_id: int, db: Session = Depends(get_db), org_id: Optional[int] = Header(None)):
    try:
        po = db.query(PO).filter(PO.po_id == po_id, PO.academic_batch_id == academic_batch_id).first()
        if not po:
            raise HTTPException(status_code=404, detail="PO not found for the given academic batch")

        obj = db.query(CudosIndirectAttainmentLevelCrclmPo).filter(CudosIndirectAttainmentLevelCrclmPo.indirect_level_id == indirect_level_id, CudosIndirectAttainmentLevelCrclmPo.po_id == po_id, CudosIndirectAttainmentLevelCrclmPo.academic_batch_id == academic_batch_id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Indirect attainment level not found")
        return returnSuccess(_indirect_to_response(obj))
    except HTTPException:
        raise
    except Exception as e:
        return returnException(str(e))


@router.post("/indirect/{academic_batch_id}/{po_id}")
def create_indirect_level(academic_batch_id: int, po_id: int, request: IndirectLevelCreate, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db), org_id: Optional[int] = Header(None)):
    try:
        user_id = current_user.get('user_id') if current_user else None

        # validate PO
        po = db.query(PO).filter(PO.po_id == po_id, PO.academic_batch_id == academic_batch_id).first()
        if not po:
            raise HTTPException(status_code=404, detail="PO not found for the given academic batch")

        new = CudosIndirectAttainmentLevelCrclmPo(
            academic_batch_id=academic_batch_id,
            po_id=po_id,
            attainment_level_name=request.attainment_level_name.strip() if request.attainment_level_name else None,
            attainment_level_name_alias=request.attainment_level_name.strip() if request.attainment_level_name else None,
            attainment_level_value=request.attainment_level_value,
            conditional_opr=request.conditional_opr,
            indirect_percentage=request.indirect_percentage,
            justify=request.justify,
            created_by=request.created_by if request.created_by is not None else user_id,
            created_date=datetime.now().date()
        )

        db.add(new)
        db.commit()
        db.refresh(new)

        return returnSuccess(_indirect_to_response(new), message="Indirect attainment level created successfully")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.put("/indirect/{academic_batch_id}/{po_id}/{indirect_level_id}")
def update_indirect_level(academic_batch_id: int, po_id: int, indirect_level_id: int, request: IndirectLevelUpdate, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db), org_id: Optional[int] = Header(None)):
    try:
        user_id = request.modified_by if request.modified_by is not None else (current_user.get('user_id') if current_user else None)

        po = db.query(PO).filter(PO.po_id == po_id, PO.academic_batch_id == academic_batch_id).first()
        if not po:
            raise HTTPException(status_code=404, detail="PO not found for the given academic batch")

        obj = db.query(CudosIndirectAttainmentLevelCrclmPo).filter(CudosIndirectAttainmentLevelCrclmPo.indirect_level_id == indirect_level_id, CudosIndirectAttainmentLevelCrclmPo.po_id == po_id, CudosIndirectAttainmentLevelCrclmPo.academic_batch_id == academic_batch_id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Indirect attainment level not found")

        for field, value in request.model_dump(exclude_unset=True).items():
            setattr(obj, field, value)

        obj.attainment_level_name_alias = obj.attainment_level_name
        obj.modified_by = user_id
        obj.modified_date = datetime.now().date()

        db.commit()
        db.refresh(obj)

        return returnSuccess(_indirect_to_response(obj), message="Indirect attainment level updated successfully")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(str(e))


@router.delete("/indirect/{academic_batch_id}/{po_id}/{indirect_level_id}")
def delete_indirect_level(academic_batch_id: int, po_id: int, indirect_level_id: int, current_user: dict = Depends(get_current_user), db: Session = Depends(get_db), org_id: Optional[int] = Header(None)):
    try:
        po = db.query(PO).filter(PO.po_id == po_id, PO.academic_batch_id == academic_batch_id).first()
        if not po:
            raise HTTPException(status_code=404, detail="PO not found for the given academic batch")

        affected = db.query(CudosIndirectAttainmentLevelCrclmPo).filter(CudosIndirectAttainmentLevelCrclmPo.indirect_level_id == indirect_level_id, CudosIndirectAttainmentLevelCrclmPo.po_id == po_id, CudosIndirectAttainmentLevelCrclmPo.academic_batch_id == academic_batch_id).delete()
        if affected == 0:
            raise HTTPException(status_code=404, detail="Indirect attainment level not found")

        db.commit()
        return returnSuccess(None, message="Indirect attainment level deleted successfully")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(str(e))





# DIRECT ATTAINMENT LEVELS - ENDPOINTS

class DirectAttainmentLevelResponse(BaseModel):
    alp_id: int
    academic_batch_id: int
    semester_id: int
    crs_id: int
    attainment_level_name: str
    attainment_level_name_alias: str
    attainment_level_value: int
    cia_direct_percentage: int
    mte_direct_percentage: int
    tee_direct_percentage: int
    indirect_percentage: int
    conditional_opr: Optional[str] = None
    cia_target_percentage: Optional[int] = None
    mte_target_percentage: Optional[int] = None
    tee_target_percentage: Optional[int] = None
    justify: Optional[str] = None
    created_by: int
    created_date: str
    modified_by: Optional[int] = None
    modified_date: Optional[str] = None



@router.get("/direct/{academic_batch_id}/{semester_id}/{crs_id}")
def get_direct_attainment_levels(academic_batch_id: int, semester_id: int, crs_id: int, db: Session = Depends(get_db), search: Optional[str] = None, org_id: Optional[int] = Header(None)):
    try:
        query = db.query(CudosAttainmentLevelCourse).filter(
            CudosAttainmentLevelCourse.academic_batch_id == academic_batch_id,
            CudosAttainmentLevelCourse.semester_id == semester_id,
            CudosAttainmentLevelCourse.crs_id == crs_id
        )

        if search:
            term = f"%{search.strip()}%"
            query = query.filter(
                func.lower(CudosAttainmentLevelCourse.attainment_level_name).like(func.lower(term)) |
                func.lower(CudosAttainmentLevelCourse.attainment_level_name_alias).like(func.lower(term)) |
                func.lower(CudosAttainmentLevelCourse.justify).like(func.lower(term))
            )

        items = query.all()
        response = []
        for i in items: 
            response.append({
                "alp_id": int(i.alp_id) if i.alp_id is not None else None,
                "academic_batch_id": i.academic_batch_id,
                "semester_id": i.semester_id,
                "crs_id": i.crs_id,
                "attainment_level_name": i.attainment_level_name,
                "attainment_level_name_alias": i.attainment_level_name_alias,               
                "attainment_level_value": i.attainment_level_value,
                "cia_direct_percentage": i.cia_direct_percentage,
                "mte_direct_percentage": i.mte_direct_percentage,
                "tee_direct_percentage": i.tee_direct_percentage,
                "indirect_percentage": i.indirect_percentage,
                "conditional_opr": i.conditional_opr,
                "cia_target_percentage": i.cia_target_percentage,
                "mte_target_percentage": i.mte_target_percentage,
                "tee_target_percentage": i.tee_target_percentage,
                "justify": i.justify,
                "created_by": i.created_by,
                "created_date": i.created_date.isoformat() if i.created_date else None,
                "modified_by": i.modified_by,   
                "modified_date": i.modified_date.isoformat() if i.modified_date else None,
            })
        return returnSuccess({"total": len(response), "items": response})
    except Exception as e:
        return returnException(str(e))
    
    
    
    
# INDIRECT ATTAINMENT / TARGET LEVELS FOR COURSE - ENDPOINTS

class IndirectAttainmentTargetLevelResponse(BaseModel):
    si_no: int
    attainment_level_name: Optional[str]
    attainment_level_value: Optional[int]
    indirect_attainment_percentage: Optional[int]
    target_percentage: Optional[int]


@router.get("/indirect-target/{academic_batch_id}/{semester_id}/{crs_id}")
def get_indirect_attainment_target_levels(
    academic_batch_id: int, 
    semester_id: int, 
    crs_id: int, 
    db: Session = Depends(get_db), 
    org_id: Optional[int] = Header(None)
):
    """
    Fetch indirect attainment and target levels for a course.
    
    Parameters:
    - academic_batch_id: Academic batch/year ID
    - semester_id: Semester ID
    - crs_id: Course ID
    
    Returns: List of indirect attainment levels with their target percentages
    """
    try:
        # Query attainment level course data
        items = db.query(CudosAttainmentLevelCourse).filter(
            CudosAttainmentLevelCourse.academic_batch_id == academic_batch_id,
            CudosAttainmentLevelCourse.semester_id == semester_id,
            CudosAttainmentLevelCourse.crs_id == crs_id
        ).all()

        if not items:
            return returnSuccess({"total": 0, "items": []})

        response = []
        for index, item in enumerate(items, start=1):
            # For target percentage, using tee_target_percentage as the general target
            # You can modify this logic based on your requirement
            target_pct = item.tee_target_percentage if item.tee_target_percentage else item.mte_target_percentage
            
            response.append({
                "si_no": index,
                "attainment_level_name": item.attainment_level_name,
                "attainment_level_value": item.attainment_level_value,
                "indirect_attainment_percentage": item.indirect_percentage,
                "target_percentage": target_pct,
            })

        return returnSuccess({"total": len(response), "items": response})
    
    except Exception as e:
        return returnException(str(e))



    
    # MANAGE CO-WISE THRESHOLD LEVELS - ENDPOINTS
class CloThresholdResponse(BaseModel):
    clo_id: int
    clo_code: Optional[str]
    clo_statement: Optional[str]

    CEE: Optional[int]
    MTE: Optional[int]
    SEE: Optional[int]

    justify: Optional[str]

    class Config:
        orm_mode = True


class CloThresholdUpdate(BaseModel):
    clo_id: int
    CEE: Optional[int] = None
    MTE: Optional[int] = None
    SEE: Optional[int] = None
    justify: Optional[str] = None
    modified_by: int



@router.get("/co-wise-threshold", response_model=List[CloThresholdResponse])
def get_clo_thresholds(academic_batch_id: int, semester_id: int, crs_id: int, db: Session = Depends(get_db)):
    data = db.query(CudosClo).filter(
        CudosClo.academic_batch_id == academic_batch_id,
        CudosClo.semester_id == semester_id,
        CudosClo.crs_id == crs_id
    ).all()

    result = []
    for clo in data:
        result.append({
            "clo_id": clo.clo_id,
            "clo_code": clo.clo_code,
            "clo_statement": clo.clo_statement,
            "CEE": clo.cia_clo_minthreshhold,
            "MTE": clo.mte_clo_minthreshhold,
            "SEE": clo.tee_clo_minthreshhold,
            "justify": clo.justify
        })

    return result


@router.put("/co-wise-threshold")
def update_clo_thresholds(
    requests: List[CloThresholdUpdate],
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        for req in requests:

            # decide user_id
            user_id = req.modified_by if req.modified_by is not None else (
                current_user.get('user_id') if current_user else None
            )

            # ✅ Validate user_id exists
            if user_id is not None:
                user = db.query(IEMSUsers.id).filter(IEMSUsers.id == user_id).first()
                if not user:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Invalid modified_by: user {user_id} does not exist"
                    )

            clo = db.query(CudosClo).filter(CudosClo.clo_id == req.clo_id).first()
            if not clo:
                raise HTTPException(
                    status_code=404,
                    detail=f"CLO with id {req.clo_id} not found"
                )

            # update fields
            if req.CEE is not None:
                clo.cia_clo_minthreshhold = req.CEE
            if req.MTE is not None:
                clo.mte_clo_minthreshhold = req.MTE
            if req.SEE is not None:
                clo.tee_clo_minthreshhold = req.SEE
            if req.justify is not None:
                clo.justify = req.justify

            # ✅ store validated user_id
            clo.modified_by = user_id

        db.commit()
        return returnSuccess(None, message="CLO thresholds updated successfully")

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(str(e))
    
    
    
    
    
    
    
# MANAGE BLOOM'S LEVEL THRESHOLD

@router.get("/bloom-thresholds/{academic_batch_id}/{term_id}/{crs_id}")
def get_bloom_level_thresholds(
    academic_batch_id: int, 
    term_id: int, 
    crs_id: int, 
    db: Session = Depends(get_db)
):
    try:
        # 1. Fetch Metadata using the exact field names from your ORM models
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == crs_id).first()
        batch = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == academic_batch_id).first()
        term = db.query(IEMSemester).filter(IEMSemester.semester_id == term_id).first()

        if not course or not batch or not term:
            return returnException("Required metadata (Course, Batch, or Term) not found.")

        # 2. Determine Active Bloom Domains based on your IEMSCourses flag fields
        active_domain_ids = []
        if getattr(course, 'cognitive_domain_flag', 0) == 1: 
            active_domain_ids.append(1)
        if getattr(course, 'affective_domain_flag', 0) == 1: 
            active_domain_ids.append(2)
        if getattr(course, 'psychomotor_domain_flag', 0) == 1: 
            active_domain_ids.append(3)

        # Build UI header using specific model fields
        header_info = {
            "academic_batch_name": batch.academic_batch_code, # From IEMSAcademicBatch
            "term_name": term.term_name,                    # From IEMSemester
            "course_title": course.crs_title                 # From IEMSCourses
        }

        if not active_domain_ids:
            return returnSuccess({**header_info, "items": []})

        # 3. Main Query: Join Master BloomLevel with your Mapping table
        # We use an outer join to ensure we show levels even if they haven't been saved yet
        query = db.query(
            BloomLevel, 
            CudosMapCourseBloomlevel
        ).outerjoin(
            CudosMapCourseBloomlevel, 
            and_(
                BloomLevel.bloom_id == CudosMapCourseBloomlevel.bloom_id,
                CudosMapCourseBloomlevel.academic_batch_id == academic_batch_id,
                CudosMapCourseBloomlevel.crs_id == crs_id,
                CudosMapCourseBloomlevel.term_id == term_id
            )
        ).filter(BloomLevel.bld_id.in_(active_domain_ids)).order_by(BloomLevel.bloom_id.asc())

        results = query.all()
        response_items = []

        for master, mapping in results:
            response_items.append({
                "bloom_id": master.bloom_id,
                "level": master.level,
                "description": master.description,
                "bloom_actionverbs": master.bloom_actionverbs,
                # Fields below match your CudosMapCourseBloomlevel SQL structure
                "cia_bloomlevel_minthreshhold": mapping.cia_bloomlevel_minthreshhold if mapping else 50,
                "mte_bloomlevel_minthreshhold": mapping.mte_bloomlevel_minthreshhold if mapping else 50,
                "tee_bloomlevel_minthreshhold": mapping.tee_bloomlevel_minthreshhold if mapping else 50,
                "bloomlevel_studentthreshhold": mapping.bloomlevel_studentthreshhold if mapping else 70,
                "justify": mapping.justify if mapping else ""
            })

        return returnSuccess({
            **header_info,
            "items": response_items
        })

    except Exception as e:
        return returnException(str(e))
    
    
    
#UPDATE Manage Bloom's Level Threshold


class BloomThresholdUpdate(BaseModel):
    bloom_id: int
    CEE: Optional[int] = None
    MTE: Optional[int] = None
    SEE: Optional[int] = None
    student_threshold: Optional[int] = None
    justify: Optional[str] = None
    modified_by: int


@router.put("/bloom-thresholds/{academic_batch_id}/{term_id}/{crs_id}")
def update_bloom_level_thresholds(
    academic_batch_id: int,
    term_id: int,
    crs_id: int,
    requests: List[BloomThresholdUpdate],
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    org_id: Optional[int] = Header(None),
):
    try:
        course = db.query(IEMSCourses).filter(IEMSCourses.crs_id == crs_id).first()
        batch = db.query(IEMSAcademicBatch).filter(IEMSAcademicBatch.academic_batch_id == academic_batch_id).first()
        term = db.query(IEMSemester).filter(IEMSemester.semester_id == term_id).first()

        if not course or not batch or not term:
            raise HTTPException(status_code=404, detail="Course, batch, or term not found")

        for req in requests:
            user_id = req.modified_by if req.modified_by is not None else (current_user.get('user_id') if current_user else None)
            if user_id is not None:
                user = db.query(IEMSUsers.id).filter(IEMSUsers.id == user_id).first()
                if not user:
                    raise HTTPException(status_code=400, detail=f"Invalid modified_by: user {user_id} does not exist")

            mapping = db.query(CudosMapCourseBloomlevel).filter(
                CudosMapCourseBloomlevel.academic_batch_id == academic_batch_id,
                CudosMapCourseBloomlevel.term_id == term_id,
                CudosMapCourseBloomlevel.crs_id == crs_id,
                CudosMapCourseBloomlevel.bloom_id == req.bloom_id
            ).first()

            if not mapping:
                mapping = CudosMapCourseBloomlevel(
                    academic_batch_id=academic_batch_id,
                    term_id=term_id,
                    crs_id=crs_id,
                    bloom_id=req.bloom_id,
                    created_by=user_id,
                    created_date=datetime.now().date()
                )
                db.add(mapping)
                db.flush()

            if req.CEE is not None:
                mapping.cia_bloomlevel_minthreshhold = req.CEE
            if req.MTE is not None:
                mapping.mte_bloomlevel_minthreshhold = req.MTE
            if req.SEE is not None:
                mapping.tee_bloomlevel_minthreshhold = req.SEE
            if req.student_threshold is not None:
                mapping.bloomlevel_studentthreshhold = req.student_threshold
            if req.justify is not None:
                mapping.justify = req.justify

            mapping.modified_by = user_id
            mapping.modified_date = datetime.now().date()

        db.commit()
        return returnSuccess(None, message="Bloom level thresholds updated successfully")
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(str(e))
    
    
    
    
@router.post("/indirect-target/recalculate/{academic_batch_id}/{semester_id}/{crs_id}")
def recalculate_indirect_target_attainment(
    academic_batch_id: int,
    semester_id: int,
    crs_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    org_id: Optional[int] = Header(None)
):
    """
    Recalculate attainment for sub task 3.
    This runs the relevant stored procedures for CIA / MTE / TEE based on course flags,
    clears the course attainment finalisation state, resets section CIA finalise flags,
    and removes old calculated attainment rows.
    """
    try:
        course = db.query(IEMSCourses).filter(
            IEMSCourses.crs_id == crs_id,
            IEMSCourses.academic_batch_id == academic_batch_id,
            IEMSCourses.semester == semester_id
        ).first()

        if not course:
            raise HTTPException(status_code=404, detail="Course not found for the given academic batch and semester")

        if course.target_status != 7:
            return returnException("Recalculate is allowed only for approved courses (target_status = 7).")

        qp_count = db.query(QPDefinition).filter(
            QPDefinition.crs_id == crs_id,
            QPDefinition.academic_batch_id == academic_batch_id,
            QPDefinition.semester_id == semester_id,
            QPDefinition.qp_rollout == 1
        ).count()

        if qp_count == 0:
            return returnException("No finalized QP data found for this course. Upload/finalize marks before recalculation.")

        procedures_called = []
        if course.cia_flag:
            db.execute(text("CALL cudos_tier2_editTarget_recalculateCIA_Attainment(:crs_id)"), {"crs_id": crs_id})
            procedures_called.append("CIA")
        if course.mte_flag:
            db.execute(text("CALL cudos_tier2_editTarget_recalculateMTE_Attainment(:crs_id)"), {"crs_id": crs_id})
            procedures_called.append("MTE")
        if course.tee_flag:
            db.execute(text("CALL cudos_tier2_editTarget_recalculateTEE_Attainment(:crs_id)"), {"crs_id": crs_id})
            procedures_called.append("TEE")

        if not procedures_called:
            return returnException("Course is not configured for CIA/MTE/TEE attainment recalculation.")

        db.query(CudosMapCoursetoCourseInstructor).filter(
            CudosMapCoursetoCourseInstructor.crs_id == crs_id,
            CudosMapCoursetoCourseInstructor.semester_id == semester_id
        ).update({"cia_finalise_flag": 0}, synchronize_session=False)

        course.crs_attainment_finalize_flag = 0

        db.execute(text("DELETE FROM cudos_tier_ii_section_clo_overall_cia_attainment WHERE crs_id = :crs_id"), {"crs_id": crs_id})
        db.execute(text("DELETE FROM cudos_tier_ii_crs_clo_overall_attainment WHERE crs_id = :crs_id"), {"crs_id": crs_id})

        db.commit()

        return returnSuccess({
            "message": "Attainment recalculated successfully.",
            "course_id": crs_id,
            "procedures_called": procedures_called
        })

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        return returnException(str(e))
