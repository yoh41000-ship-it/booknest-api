import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.models import User, Author, Book, Loan, Profile, Genre # Добавили модели для очистки
from app.core.security import get_password_hash

SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Создаем таблицы один раз за сессию
@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

# НОВАЯ ФИКСТУРА: Очищает базу перед каждым тестом
@pytest.fixture(autouse=True)
def clean_db():
    yield
    db = TestingSessionLocal()
    # Удаляем все данные из таблиц
    for table in reversed(Base.metadata.sorted_tables):
        db.execute(table.delete())
    db.commit()
    db.close()

@pytest.fixture()
def client():
    return TestClient(app)

@pytest.fixture()
def db_session():
    db = TestingSessionLocal()
    yield db
    db.close()

@pytest.fixture()
def librarian_token(client):
    user = User(email="lib@test.com", name="Lib", role="librarian", password_hash=get_password_hash("password123"))
    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    db.close()
    
    response = client.post("/api/v1/auth/token", data={"username": "lib@test.com", "password": "password123"})
    return response.json()["access_token"]

@pytest.fixture()
def member_token(client):
    user = User(email="mem@test.com", name="Mem", role="member", password_hash=get_password_hash("password123"))
    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    db.close()
    
    response = client.post("/api/v1/auth/token", data={"username": "mem@test.com", "password": "password123"})
    return response.json()["access_token"]