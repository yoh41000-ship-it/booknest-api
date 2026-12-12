import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())

# --- M:N Связь книг и жанров ---
book_genres = Table(
    "book_genres",
    Base.metadata,
    Column("book_id", String, ForeignKey("books.id", ondelete="CASCADE"), primary_key=True),
    Column("genre_id", String, ForeignKey("genres.id", ondelete="CASCADE"), primary_key=True),
)

class Author(Base):
    __tablename__ = "authors"
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String(100), nullable=False)
    bio = Column(String(500), nullable=True)
    
    # Связь 1:N (Один автор - много книг)
    books = relationship("Book", back_populates="author", cascade="all, delete-orphan")

class Genre(Base):
    __tablename__ = "genres"
    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String(50), unique=True, nullable=False)
    
    # Связь M:N
    books = relationship("Book", secondary=book_genres, back_populates="genres")

class Book(Base):
    __tablename__ = "books"
    id = Column(String, primary_key=True, default=generate_uuid)
    title = Column(String(200), nullable=False)
    isbn = Column(String(13), unique=True, nullable=False, index=True) # Индекс для поиска
    year = Column(Integer, nullable=False)
    available = Column(Boolean, default=True)
    
    # Связь N:1 (Книга - один автор)
    author_id = Column(String, ForeignKey("authors.id", ondelete="RESTRICT"), nullable=False)
    author = relationship("Author", back_populates="books")
    
    # Связь M:N
    genres = relationship("Genre", secondary=book_genres, back_populates="books")

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=generate_uuid)
    email = Column(String(100), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    
    password_hash = Column(String, nullable=False)
    role = Column(String, default="member", nullable=False) # "member" или "librarian"
    
    # Связь 1:1 (Один пользователь - один профиль)
    profile = relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    # Связь 1:N (Один пользователь - много выдач)
    loans = relationship("Loan", back_populates="user")

class Profile(Base):
    __tablename__ = "profiles"
    id = Column(String, primary_key=True, default=generate_uuid)
    address = Column(String(200), nullable=True)
    phone = Column(String(20), nullable=True)
    
    # Связь 1:1
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    user = relationship("User", back_populates="profile")

class Loan(Base):
    __tablename__ = "loans"
    id = Column(String, primary_key=True, default=generate_uuid)
    book_id = Column(String, ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    borrowed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    due_date = Column(DateTime, nullable=False)
    returned_at = Column(DateTime, nullable=True)
    
    # Связи N:1
    book = relationship("Book")
    user = relationship("User", back_populates="loans")