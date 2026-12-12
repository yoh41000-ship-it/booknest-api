from datetime import datetime

from pydantic import BaseModel, Field


class LoanCreate(BaseModel):
    book_id: str
    user_id: str
    due_date: datetime = Field(..., description="Дата возврата")

class LoanRead(BaseModel):
    id: str
    book_id: str
    user_id: str
    borrowed_at: datetime
    due_date: datetime
    returned_at: datetime | None