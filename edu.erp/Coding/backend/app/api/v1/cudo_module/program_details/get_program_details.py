from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.db.models import IEMProgram
from .schema import ProgramDetailsResponse, ProgramListResponse

router = APIRouter()


@router.get("/program/{pgm_id}/details", response_model=ProgramDetailsResponse)
def get_program_details(
    pgm_id: int,
    db: Session = Depends(get_db)
):
    """
    Get program details by program ID.
    
    Args:
        pgm_id: Program ID
        
        db: Database session
        
    Returns:
        ProgramDetailsResponse with program details
        
    Raises:
        HTTPException: 404 if program not found
    """
    program = db.query(IEMProgram).filter(IEMProgram.pgm_id == pgm_id).first()
    
    if not program:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Program with ID {pgm_id} not found"
        )
    
    return program


@router.get("/programs", response_model=ProgramListResponse)
def get_all_programs(
    db: Session = Depends(get_db)
):
    """
    Get complete list of all programs.
    
    Args:
        db: Database session
        
    Returns:
        ProgramListResponse with list of all programs
    """
    programs = db.query(IEMProgram).all()
    
    return {"programs": programs}
