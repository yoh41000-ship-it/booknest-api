from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import Pagination
from app.repositories import db as crud
from app.schemas.author import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.book import BookRead

router = APIRouter(prefix="/authors", tags=["Authors"])

@router.get("/", response_model=list[AuthorRead])
def get_authors(db: Session = Depends(get_db), pagination: Pagination = Depends()): # noqa: B008
    authors = crud.get_authors(db)
    return authors[pagination.offset : pagination.offset + pagination.size]

@router.post("/", response_model=AuthorRead, status_code=status.HTTP_201_CREATED)
def create_author(author: AuthorCreate, db: Session = Depends(get_db)):  # noqa: B008
    return crud.create_author(db, author.model_dump())

@router.patch("/{author_id}", response_model=AuthorRead)
def update_author(author_id: str, author_update: AuthorUpdate, db: Session = Depends(get_db)):  # noqa: B008
    author = crud.get_author_by_id(db, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return crud.update_author(db, author_id, author_update.model_dump(exclude_unset=True))

@router.get("/{author_id}", response_model=AuthorRead)
def get_author(author_id: str, db: Session = Depends(get_db)):  # noqa: B008
    author = crud.get_author_by_id(db, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author

@router.get("/{author_id}/books", response_model=list[BookRead])
def get_author_books(author_id: str, db: Session = Depends(get_db)):  # noqa: B008
    author = crud.get_author_by_id(db, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return crud.get_author_books(db, author_id)