from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories import db as crud
from app.schemas.loan import LoanCreate, LoanRead

router = APIRouter(prefix="/loans", tags=["Loans"])

@router.post("/", response_model=LoanRead, status_code=status.HTTP_201_CREATED)
def create_loan(loan: LoanCreate, db: Session = Depends(get_db)): # noqa: B008
    try:
        return crud.create_loan(db, loan.model_dump())
    except ValueError as e:
        # Если книга уже выдана или не найдена — отдаем 409 Conflict
        raise HTTPException(status_code=409, detail=str(e)) from e