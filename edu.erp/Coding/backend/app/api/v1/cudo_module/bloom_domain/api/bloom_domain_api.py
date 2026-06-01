from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from ......core.database import get_db
from ......utils.auth_helper import get_current_user
from ......utils.http_return_helper import returnSuccess, returnException

from ......db.models import BloomDomain
from ..schema.bloom_domain_schema import BloomDomainSaveRequest, BloomDomainStatusRequest

router = APIRouter()

@router.post("/save_bloom_domain")
def save_bloom_domain(
    request: BloomDomainSaveRequest,
    current_user: str = Depends(get_current_user),
    org_id: int = Header(...),
    db: Session = Depends(get_db)
):
    try:
        user_id = current_user.get("user_id")
        status = request.status if request.status is not None else 1

        if request.bld_id:
            bloom_domain = db.query(BloomDomain).filter(
                BloomDomain.bld_id == request.bld_id
            ).first()

            if not bloom_domain:
                return returnException("Bloom Domain not found")

            bloom_domain.bld_name = request.bld_name
            bloom_domain.bld_acronym = request.bld_acronym
            bloom_domain.bld_description = request.bld_description
            bloom_domain.status = status
            bloom_domain.modified_by = user_id

            db.commit()
            db.refresh(bloom_domain)

        else:

            count = db.query(BloomDomain).filter(
                BloomDomain.bld_code == org_id
            ).count()

            if count >= 3:
                return returnException("Maximum 3 Bloom's Domains allowed.")

            bloom_domain = BloomDomain(
                bld_name=request.bld_name,
                bld_acronym=request.bld_acronym,
                bld_description=request.bld_description,
                status=status,
                bld_code=org_id,
                created_by=user_id,
                modified_by=user_id
            )

            db.add(bloom_domain)
            db.commit()
            db.refresh(bloom_domain)

        return returnSuccess({
            "bld_id": bloom_domain.bld_id,
            "bld_name": bloom_domain.bld_name,
            "bld_acronym": bloom_domain.bld_acronym,
            "bld_description": bloom_domain.bld_description,
            "status": bloom_domain.status,
            "bld_code": bloom_domain.bld_code,
            "create_date": bloom_domain.create_date.strftime("%Y-%m-%d %H:%M:%S") if bloom_domain.create_date else None,
            "created_by": bloom_domain.created_by,
            "modify_date": bloom_domain.modify_date.strftime("%Y-%m-%d %H:%M:%S") if bloom_domain.modify_date else None,
            "modified_by": bloom_domain.modified_by
        })

    except Exception as e:
        db.rollback()
        raise e

@router.post("/bloom_domain_list")
def bloom_domain_list(
    request: dict,
    current_user: str = Depends(get_current_user),
    org_id: int = Header(...),
    db: Session = Depends(get_db)
):
    try:
        show_delete = request.get("show_delete", 1)
        equal_or_not_equal = request.get("equal_or_not_equal", 0)

        query = db.query(BloomDomain).filter(
            BloomDomain.bld_code == org_id
        )

        if equal_or_not_equal == 0:
            if show_delete == 0:
                query = query.filter(BloomDomain.status == 1)
            elif show_delete == 1:
                query = query.filter(BloomDomain.status.in_([0, 1]))
        else:
            if show_delete == 0:
                query = query.filter(BloomDomain.status != 1)
            elif show_delete == 1:
                query = query.filter(BloomDomain.status.notin_([0, 1]))

        bloom_domains = query.all()

        result = []
        for bd in bloom_domains:
            result.append({
                "bld_id": bd.bld_id,
                "bld_code": bd.bld_code,
                "bld_name": bd.bld_name,
                "bld_acronym": bd.bld_acronym,
                "bld_description": bd.bld_description,
                "status": bd.status,
                "created_by": bd.created_by,
                "modified_by": bd.modified_by,
                "create_date": bd.create_date.strftime("%Y-%m-%d %H:%M:%S") if bd.create_date else None,
                "modify_date": bd.modify_date.strftime("%Y-%m-%d %H:%M:%S") if bd.modify_date else None,
            })

        return returnSuccess(result)

    except Exception as e:
        raise e

@router.post("/update_bloom_domain_status")
def update_bloom_domain_status(
    request: BloomDomainStatusRequest,
    current_user: str = Depends(get_current_user),
    org_id: int = Header(...),
    db: Session = Depends(get_db)
):
    try:
        if request.status not in [0, 1, 2]:
            return returnException("Invalid status")

        user_id = current_user.get("user_id")

        bloom_domain = db.query(BloomDomain).filter(
            BloomDomain.bld_id == request.bld_id,
            BloomDomain.bld_code == org_id
        ).first()

        if not bloom_domain:
            return returnException("Bloom Domain not found")

        #  PREVENT DEACTIVATE IF ASSIGNED
        if request.status == 0:

            assigned = None

            all_domains = db.query(BloomDomain).filter(
                BloomDomain.bld_code == org_id
            ).order_by(BloomDomain.bld_id.asc()).all()

            if len(all_domains) >= 1 and bloom_domain.bld_id == all_domains[0].bld_id:
                assigned = db.execute(
                    text("SELECT 1 FROM iems_courses WHERE cognitive_domain_flag = 1 LIMIT 1")
                ).first()

            elif len(all_domains) >= 2 and bloom_domain.bld_id == all_domains[1].bld_id:
                assigned = db.execute(
                    text("SELECT 1 FROM iems_courses WHERE affective_domain_flag = 1 LIMIT 1")
                ).first()

            elif len(all_domains) >= 3 and bloom_domain.bld_id == all_domains[2].bld_id:
                assigned = db.execute(
                    text("SELECT 1 FROM iems_courses WHERE psychomotor_domain_flag = 1 LIMIT 1")
                ).first()

            if assigned:
                return returnException(
                    "You can't disable this Bloom's Domain as it is assigned to a Course."
                )

        # PREVENT MORE THAN 3 ACTIVE
        if request.status == 1 and bloom_domain.status != 1:
            active_count = db.query(BloomDomain).filter(
                BloomDomain.bld_code == org_id,
                BloomDomain.status == 1,
                BloomDomain.bld_id != request.bld_id
            ).count()

            if active_count >= 3:
                return returnException("Maximum 3 Bloom's Domains allowed.")

        #  UPDATE STATUS
        bloom_domain.status = request.status
        bloom_domain.modified_by = user_id

        db.commit()
        db.refresh(bloom_domain)

        return returnSuccess({
            "bld_id": bloom_domain.bld_id,
            "status": bloom_domain.status
        })

    except Exception as e:
        db.rollback()
        raise e

@router.delete("/delete_bloom_domain/{bld_id}")
def delete_bloom_domain(
    bld_id: int,
    current_user: str = Depends(get_current_user),
    org_id: int = Header(...),
    db: Session = Depends(get_db)
):
    try:
        bloom_domain = db.query(BloomDomain).filter(
            BloomDomain.bld_id == bld_id,
            BloomDomain.bld_code == org_id
        ).first()

        if not bloom_domain:
            return returnException("Bloom Domain not found")

        assigned = None
        all_domains = db.query(BloomDomain).filter(
            BloomDomain.bld_code == org_id
        ).order_by(BloomDomain.bld_id.asc()).all()

        if len(all_domains) >= 1 and bloom_domain.bld_id == all_domains[0].bld_id:
            assigned = db.execute(
                text("SELECT 1 FROM iems_courses WHERE cognitive_domain_flag = 1 LIMIT 1")
            ).first()
        elif len(all_domains) >= 2 and bloom_domain.bld_id == all_domains[1].bld_id:
            assigned = db.execute(
                text("SELECT 1 FROM iems_courses WHERE affective_domain_flag = 1 LIMIT 1")
            ).first()
        elif len(all_domains) >= 3 and bloom_domain.bld_id == all_domains[2].bld_id:
            assigned = db.execute(
                text("SELECT 1 FROM iems_courses WHERE psychomotor_domain_flag = 1 LIMIT 1")
            ).first()

        if assigned:
             return returnException(
                 "You can't delete this Bloom's Domain as it is assigned to a Course."
             )

        db.delete(bloom_domain)
        db.commit()

        return returnSuccess(None, message="Bloom Domain deleted successfully.")

    except Exception as e:
        db.rollback()
        return returnException(str(e))