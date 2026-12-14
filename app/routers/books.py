from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import Pagination, require_role
from app.models import User
from app.repositories import db as crud
from app.schemas.book import BookCreate, BookRead, BookUpdate

router = APIRouter(prefix="/books", tags=["Books"])

@router.get("/", response_model=dict)
def get_books(
    db: Session = Depends(get_db),  # noqa: B008
    q: str | None = None,
    genre: str | None = None,
    available_only: bool = False,
    pagination: Pagination = Depends()  # noqa: B008
):
    books = crud.get_books(db)
    if q:
        books = [b for b in books if q.lower() in b.title.lower()]
    if available_only:
        books = [b for b in books if b.available]
    
    total = len(books)
    paginated_books = books[pagination.offset : pagination.offset + pagination.size]
    
    # ИСПРАВЛЕНИЕ: Превращаем объекты SQLAlchemy в словари через схему BookRead
    items_data = [BookRead.model_validate(b).model_dump() for b in paginated_books]
    
    return {"items": items_data, "total": total, "page": pagination.page, "size": pagination.size}

@router.get("/{book_id}", response_model=BookRead)
def get_book(book_id: str, db: Session = Depends(get_db)):  # noqa: B008
    book = crud.get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@router.post("/", response_model=BookRead, status_code=status.HTTP_201_CREATED)
def create_book(
    book: BookCreate, 
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(require_role("librarian"))  # noqa: B008
):
    existing = crud.get_book_by_isbn(db, book.isbn)
    if existing:
        raise HTTPException(status_code=409, detail="Book with this ISBN already exists")
    return crud.create_book(db, book.model_dump())

@router.patch("/{book_id}", response_model=BookRead)
def update_book(
    book_id: str, 
    book_update: BookUpdate, 
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(require_role("librarian"))  # noqa: B008
):
    book = crud.get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return crud.update_book(db, book_id, book_update.model_dump(exclude_unset=True))

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: str, 
    db: Session = Depends(get_db),  # noqa: B008
    current_user: User = Depends(require_role("librarian"))  # noqa: B008
):
    book = crud.get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    crud.delete_book(db, book_id)