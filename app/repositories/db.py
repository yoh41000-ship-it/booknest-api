from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models import Author, Book, Loan, User


# --- РАБОТА С КНИГАМИ ---
def get_books(db: Session):
    return db.query(Book).all()

def get_book_by_id(db: Session, book_id: str):
    return db.query(Book).filter(Book.id == book_id).first()

def get_book_by_isbn(db: Session, isbn: str):
    return db.query(Book).filter(Book.isbn == isbn).first()

def create_book(db: Session, book_data: dict):
    # Оставляем только те поля, которые есть в модели Book
    valid_data = {k: v for k, v in book_data.items() if k in ["title", "isbn", "year", "available", "author_id"]}
    db_book = Book(**valid_data)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

def update_book(db: Session, book_id: str, update_data: dict):
    db_book = get_book_by_id(db, book_id)
    if db_book:
        for key, value in update_data.items():
            setattr(db_book, key, value)
        db.commit()
        db.refresh(db_book)
    return db_book

def delete_book(db: Session, book_id: str):
    db_book = get_book_by_id(db, book_id)
    if db_book:
        db.delete(db_book)
        db.commit()
    return db_book

# --- РАБОТА С АВТОРАМИ ---
def get_authors(db: Session):
    return db.query(Author).all()

def get_author_by_id(db: Session, author_id: str):
    return db.query(Author).filter(Author.id == author_id).first()

def create_author(db: Session, author_data: dict):
    db_author = Author(**author_data)
    db.add(db_author)
    db.commit()
    db.refresh(db_author)
    return db_author

def update_author(db: Session, author_id: str, update_data: dict):
    db_author = get_author_by_id(db, author_id)
    if db_author:
        for key, value in update_data.items():
            setattr(db_author, key, value)
        db.commit()
        db.refresh(db_author)
    return db_author

def get_author_books(db: Session, author_id: str):
    return db.query(Book).filter(Book.author_id == author_id).all()

# --- РАБОТА С ВЫДАЧАМИ (ТРАНЗАКЦИИ) ---
def create_loan(db: Session, loan_data: dict):
    # Проверяем книгу
    book = db.query(Book).filter(Book.id == loan_data["book_id"]).first()
    if not book:
        raise ValueError("Book not found")
    if not book.available:
        raise ValueError("Book is not available (already loaned)")
    
    # Проверяем пользователя
    user = db.query(User).filter(User.id == loan_data["user_id"]).first()
    if not user:
        raise ValueError("User not found")

    # Создаем запись о выдаче
    db_loan = Loan(
        book_id=loan_data["book_id"],
        user_id=loan_data["user_id"],
        due_date=loan_data["due_date"],
        borrowed_at=datetime.now(UTC)
    )
    
    # Помечаем книгу как выданную (недоступную)
    book.available = False
    
    db.add(db_loan)
    db.commit()
    db.refresh(db_loan)
    return db_loan