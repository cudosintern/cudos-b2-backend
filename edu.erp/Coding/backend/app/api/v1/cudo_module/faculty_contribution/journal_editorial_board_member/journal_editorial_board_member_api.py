from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.db.models import (
    CudosBoardMember,
    MasterTypeDetails
)

from .schema import (
    BoardMemberCreate
)

journal_editorial_board_member_router = APIRouter()


# =====================================================
# DROPDOWNS
# =====================================================
@journal_editorial_board_member_router.get("/dropdowns")
def get_dropdowns(db: Session = Depends(get_db)):

    positions = (
        db.query(MasterTypeDetails)
        .filter(
            MasterTypeDetails.master_type_id.in_([61, 62]),
        )
        .all()
    )

    return {
        "positions": [
            {
                "id": item.mt_details_id,
                "name": item.mt_details_name
            }
            for item in positions
        ]
    }


# =====================================================
# LIST
# =====================================================
@journal_editorial_board_member_router.get("/list")
def get_board_members(db: Session = Depends(get_db)):

    data = (
        db.query(CudosBoardMember)
        .order_by(CudosBoardMember.members_id.desc())
        .all()
    )

    return {
        "success": True,
        "data": data
    }


# =====================================================
# CREATE
# =====================================================
@journal_editorial_board_member_router.post("/create")
def create_board_member(
    payload: BoardMemberCreate,
    db: Session = Depends(get_db)
):

    new_record = CudosBoardMember(
        member_position=payload.member_position,
        journal_name=payload.journal_name,
        created_by="1"
    )

    db.add(new_record)
    db.commit()
    db.refresh(new_record)

    return {
        "success": True,
        "message": "Board member created successfully"
    }


# =====================================================
# UPDATE
# =====================================================
@journal_editorial_board_member_router.put("/update/{members_id}")
def update_board_member(
    members_id: int,
    payload: BoardMemberCreate,
    db: Session = Depends(get_db)
):

    record = (
        db.query(CudosBoardMember)
        .filter(CudosBoardMember.members_id == members_id)
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    record.member_position = payload.member_position
    record.journal_name = payload.journal_name

    db.commit()

    return {
        "success": True,
        "message": "Board member updated successfully"
    }


# =====================================================
# DELETE
# =====================================================
@journal_editorial_board_member_router.delete("/delete/{members_id}")
def delete_board_member(
    members_id: int,
    db: Session = Depends(get_db)
):

    record = (
        db.query(CudosBoardMember)
        .filter(CudosBoardMember.members_id == members_id)
        .first()
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Record not found"
        )

    db.delete(record)
    db.commit()

    return {
        "success": True,
        "message": "Board member deleted successfully"
    }