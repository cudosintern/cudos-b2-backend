from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date

from app.core.database import get_db
from app.db.models import CudosMapCrclmDeliveryMethod, CudosMapCrclmDmBloomlevel
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException

from ..schema.curriculum_delivery_schema import DeliveryMethodCreate, DeliveryMethodUpdate, DeliveryMethodResponse

router = APIRouter()

@router.post("")
@router.post("/")
def create_delivery_method(
    request: DeliveryMethodCreate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        existing_method = db.query(CudosMapCrclmDeliveryMethod).filter(
            CudosMapCrclmDeliveryMethod.delivery_mtd_name.ilike(request.delivery_mtd_name),
            CudosMapCrclmDeliveryMethod.academic_batch_id == request.academic_batch_id
        ).first()
        
        if existing_method:
            return returnException("This Delivery Method Name already exists in this Curriculum.")
            
        user_id = current_user.get("user_id")
        
        req_data = request.dict(exclude={'bloom_levels'})
        
        new_method = CudosMapCrclmDeliveryMethod(
            **req_data,
            created_by=user_id,
            created_date=date.today()
        )
        db.add(new_method)
        db.flush()
        
        # 2. Insert into the bridging table
        if request.bloom_levels:
            for b_id in request.bloom_levels:
                new_mapping = CudosMapCrclmDmBloomlevel(
                    crclm_dm_id=new_method.crclm_dm_id,
                    bloom_id=b_id,
                    created_by=user_id,
                    created_date=date.today()
                )
                db.add(new_mapping)
                
        db.commit()
        db.refresh(new_method)
        
        response_data = DeliveryMethodResponse.model_validate(new_method).model_dump()
        response_data['bloom_levels'] = request.bloom_levels
        return returnSuccess(response_data, message="Delivery Method created successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error creating Delivery Method: {str(e)}")

@router.get("")
@router.get("/")
def get_all_delivery_methods(db: Session = Depends(get_db)):
    try:
        methods = db.query(CudosMapCrclmDeliveryMethod).all()
        data = []
        for m in methods:
            m_dict = DeliveryMethodResponse.model_validate(m).model_dump()
            
            blooms = db.query(CudosMapCrclmDmBloomlevel.bloom_id).filter(
                CudosMapCrclmDmBloomlevel.crclm_dm_id == m.crclm_dm_id
            ).all()
            
            m_dict['bloom_levels'] = [b[0] for b in blooms]
            data.append(m_dict)
            
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching Delivery Methods: {str(e)}")

@router.put("/{crclm_dm_id}")
def update_delivery_method(
    crclm_dm_id: int, 
    request: DeliveryMethodUpdate, 
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        user_id = current_user.get("user_id")
        method = db.query(CudosMapCrclmDeliveryMethod).filter(CudosMapCrclmDeliveryMethod.crclm_dm_id == crclm_dm_id).first()
        
        if not method:
            return returnException("Delivery Method not found")
            
        duplicate_method = db.query(CudosMapCrclmDeliveryMethod).filter(
            CudosMapCrclmDeliveryMethod.delivery_mtd_name.ilike(request.delivery_mtd_name),
            CudosMapCrclmDeliveryMethod.academic_batch_id == request.academic_batch_id,
            CudosMapCrclmDeliveryMethod.crclm_dm_id != crclm_dm_id
        ).first()
        
        if duplicate_method:
            return returnException("This Delivery Method Name already exists in this Curriculum.")

        update_data = request.dict(exclude_unset=True, exclude={'bloom_levels'})
        for key, value in update_data.items():
            setattr(method, key, value)
            
        method.modified_by = user_id
        method.modified_date = date.today()

        db.query(CudosMapCrclmDmBloomlevel).filter(CudosMapCrclmDmBloomlevel.crclm_dm_id == crclm_dm_id).delete()
        
        if request.bloom_levels:
            for b_id in request.bloom_levels:
                new_mapping = CudosMapCrclmDmBloomlevel(
                    crclm_dm_id=crclm_dm_id,
                    bloom_id=b_id,
                    created_by=method.created_by,
                    modified_by=user_id,
                    modified_date=date.today()
                )
                db.add(new_mapping)

        db.commit()
        db.refresh(method)
        
        response_data = DeliveryMethodResponse.model_validate(method).model_dump()
        response_data['bloom_levels'] = request.bloom_levels
        return returnSuccess(response_data, message="Delivery Method updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating Delivery Method: {str(e)}")

@router.delete("/{crclm_dm_id}")
def delete_delivery_method(crclm_dm_id: int, db: Session = Depends(get_db)):
    try:
        method = db.query(CudosMapCrclmDeliveryMethod).filter(CudosMapCrclmDeliveryMethod.crclm_dm_id == crclm_dm_id).first()
        if not method:
            return returnException("Delivery Method not found")
            
        db.delete(method)
        db.commit()
        return returnSuccess(None, message="Delivery Method deleted successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error deleting Delivery Method: {str(e)}")
