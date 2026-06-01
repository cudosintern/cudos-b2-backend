from fastapi import APIRouter, Depends
from sqlalchemy import bindparam, text
from sqlalchemy.orm import Session
from datetime import date

from app.db.models import CudosDeliveryMethod
from app.api.v1.cudo_module.delivery_method.schema.delivery_method_schema import CreateDeliveryMethod, \
    UpdateDeliveryMethod, DeliveryMethodInDB
from app.core.database import get_db
from app.utils.auth_helper import get_current_user
from app.utils.http_return_helper import returnSuccess, returnException

router = APIRouter(
    tags=["Delivery Method"],
    dependencies=[Depends(get_current_user)]
)


def _get_delivery_method_bloom_levels(db: Session, delivery_mtd_ids: list[int]) -> dict[int, list[int]]:
    if not delivery_mtd_ids:
        return {}

    rows = db.execute(
        text(
            """
            SELECT delivery_mtd_id, bloom_id
            FROM cudos_map_dm_bloomlevel
            WHERE delivery_mtd_id IN :delivery_mtd_ids
            """
        ).bindparams(bindparam("delivery_mtd_ids", expanding=True)),
        {"delivery_mtd_ids": delivery_mtd_ids},
    ).fetchall()

    result: dict[int, list[int]] = {delivery_mtd_id: [] for delivery_mtd_id in delivery_mtd_ids}
    for delivery_mtd_id, bloom_id in rows:
        result.setdefault(int(delivery_mtd_id), []).append(int(bloom_id))
    return result


def _replace_delivery_method_bloom_levels(
    db: Session,
    delivery_mtd_id: int,
    bloom_levels: list[int],
    user_id: int | None,
):
    db.execute(
        text("DELETE FROM cudos_map_dm_bloomlevel WHERE delivery_mtd_id = :delivery_mtd_id"),
        {"delivery_mtd_id": delivery_mtd_id},
    )

    for bloom_id in bloom_levels:
        db.execute(
            text(
                """
                INSERT INTO cudos_map_dm_bloomlevel
                (delivery_mtd_id, bloom_id, created_by, created_date, modified_by, modified_date)
                VALUES (:delivery_mtd_id, :bloom_id, :user_id, :today, :user_id, :today)
                """
            ),
            {
                "delivery_mtd_id": delivery_mtd_id,
                "bloom_id": bloom_id,
                "user_id": user_id,
                "today": date.today(),
            },
        )


def _prepare_delivery_method_response(db_delivery_method):
    return {
        "delivery_mtd_id": db_delivery_method.delivery_mtd_id,
        "delivery_mtd_name": db_delivery_method.delivery_mtd_name,
        "delivery_mtd_desc": db_delivery_method.delivery_mtd_desc,
        "bloom_levels": [],
        "status": db_delivery_method.status,
        "created_by": db_delivery_method.created_by,
        "created_date": db_delivery_method.created_date,
        "modified_by": db_delivery_method.modified_by,
        "modified_date": db_delivery_method.modified_date,
    }


@router.post("/")
def create_delivery_method(delivery_method: CreateDeliveryMethod, db: Session = Depends(get_db),
                           current_user: dict = Depends(get_current_user)):
    try:
        user_id = current_user.get("user_id")
        data = delivery_method.dict(exclude={"bloom_levels"})

        db_delivery_method = CudosDeliveryMethod(
            **data,
            status=1,
            created_by=user_id,
            created_date=date.today()
        )

        db.add(db_delivery_method)
        db.flush()
        _replace_delivery_method_bloom_levels(
            db,
            db_delivery_method.delivery_mtd_id,
            delivery_method.bloom_levels or [],
            user_id,
        )
        db.commit()
        db.refresh(db_delivery_method)
        response_data = _prepare_delivery_method_response(db_delivery_method)
        response_data["bloom_levels"] = delivery_method.bloom_levels or []
        return returnSuccess(response_data, message="Delivery Method created successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error creating Delivery Method: {str(e)}")


@router.get("/")
def get_all_delivery_methods(db: Session = Depends(get_db)):
    try:
        delivery_methods = (
            db.query(CudosDeliveryMethod)
            .filter(CudosDeliveryMethod.status != 2)
            .all()
        )
        bloom_levels_map = _get_delivery_method_bloom_levels(
            db,
            [dm.delivery_mtd_id for dm in delivery_methods],
        )
        data = []
        for dm in delivery_methods:
            item = _prepare_delivery_method_response(dm)
            item["bloom_levels"] = bloom_levels_map.get(dm.delivery_mtd_id, [])
            data.append(item)
        return returnSuccess(data)
    except Exception as e:
        return returnException(f"Error fetching Delivery Methods: {str(e)}")


@router.get("/{delivery_mtd_id}")
def get_delivery_method_by_id(delivery_mtd_id: int, db: Session = Depends(get_db)):
    try:
        db_delivery_method = db.query(CudosDeliveryMethod).filter(
            CudosDeliveryMethod.delivery_mtd_id == delivery_mtd_id).first()
        if db_delivery_method is None:
            return returnException("Delivery Method not found")
        response_data = _prepare_delivery_method_response(db_delivery_method)
        response_data["bloom_levels"] = _get_delivery_method_bloom_levels(db, [delivery_mtd_id]).get(delivery_mtd_id, [])
        return returnSuccess(response_data)
    except Exception as e:
        return returnException(f"Error fetching Delivery Method: {str(e)}")


@router.put("/{delivery_mtd_id}")
def update_delivery_method(delivery_mtd_id: int, delivery_method: UpdateDeliveryMethod, db: Session = Depends(get_db),
                           current_user: dict = Depends(get_current_user)):
    try:
        user_id = current_user.get("user_id")
        db_delivery_method = db.query(CudosDeliveryMethod).filter(
            CudosDeliveryMethod.delivery_mtd_id == delivery_mtd_id).first()
        if db_delivery_method is None:
            return returnException("Delivery Method not found")

        update_data = delivery_method.model_dump(exclude_unset=True)
        bloom_levels = update_data.pop("bloom_levels", None)

        for key, value in update_data.items():
            setattr(db_delivery_method, key, value)

        db_delivery_method.modified_by = user_id
        db_delivery_method.modified_date = date.today()

        if bloom_levels is not None:
            _replace_delivery_method_bloom_levels(
                db,
                delivery_mtd_id,
                bloom_levels,
                user_id,
            )

        db.commit()
        db.refresh(db_delivery_method)
        response_data = _prepare_delivery_method_response(db_delivery_method)
        response_data["bloom_levels"] = _get_delivery_method_bloom_levels(db, [delivery_mtd_id]).get(delivery_mtd_id, [])
        return returnSuccess(response_data, message="Delivery Method updated successfully")
    except Exception as e:
        db.rollback()
        return returnException(f"Error updating Delivery Method: {str(e)}")


@router.delete("/{delivery_mtd_id}")
def delete_delivery_method(delivery_mtd_id: int, db: Session = Depends(get_db),
                           current_user: dict = Depends(get_current_user)):
    try:
        user_id = current_user.get("user_id")
        db_delivery_method = db.query(CudosDeliveryMethod).filter(
            CudosDeliveryMethod.delivery_mtd_id == delivery_mtd_id).first()
        if db_delivery_method is None:
            return returnException("Delivery Method not found")

        db_delivery_method.status = 2
        db_delivery_method.modified_by = user_id
        db_delivery_method.modified_date = date.today()

        db.commit()
        response_data = _prepare_delivery_method_response(db_delivery_method)
        return returnSuccess(response_data, message="Delivery Method deleted successfully")
    except Exception as e:
        db.rollback()
        from fastapi.responses import JSONResponse
        return JSONResponse(
            status_code=400,
            content={"status": False, "message": f"Error deactivating Delivery Method: {str(e)}", "data": None}
        )
