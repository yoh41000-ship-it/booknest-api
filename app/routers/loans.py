from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models import User
from app.repositories import db as crud
from app.schemas.loan import LoanCreate, LoanRead

router = APIRouter(prefix="/loans", tags=["Loans"])

@router.post("/", response_model=LoanRead, status_code=status.HTTP_201_CREATED)
def create_loan(
    loan: LoanCreate, 
    db: Session = Depends(get_db), # noqa: B008
    current_user: User = Depends(get_current_user) # noqa: B008
):
    try:
        # Создаем выдачу для текущего пользователя
        loan_data = loan.model_dump()
        loan_data["user_id"] = current_user.id # Принудительно ставим ID текущего юзера
        return crud.create_loan(db, loan_data)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e

@router.get("/{loan_id}", response_model=LoanRead)
def get_loan(
    loan_id: str, 
    db: Session = Depends(get_db), # noqa: B008
    current_user: User = Depends(get_current_user) # noqa: B008
):
    loan = crud.get_loan_by_id(db, loan_id)
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    # ПРОВЕРКА ВЛАДЕНИЯ (IDOR): 
    # Если это не библиотекарь и не владелец выдачи — возвращаем 404 (чтобы не палить существование)
    if current_user.role != "librarian" and loan.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Loan not found")
        
    return loan