def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200

def test_create_book_unauthorized(client):
    # 401 без токена
    response = client.post("/api/v1/books/", json={})
    assert response.status_code == 401

def test_create_book_forbidden(client, member_token):
    # 403 если роль member
    response = client.post(
        "/api/v1/books/",
        json={"title": "Test", "isbn": "1234567890123", "year": 2020, "author_id": "123", "genre": "fantasy"},
        headers={"Authorization": f"Bearer {member_token}"}
    )
    assert response.status_code == 403

def test_create_author_and_book(client, librarian_token):
    # 201 создание
    auth_headers = {"Authorization": f"Bearer {librarian_token}"}
    
    # Сначала создадим автора
    auth_resp = client.post("/api/v1/authors/", json={"name": "Test Author", "bio": "Bio"}, headers=auth_headers)
    author_id = auth_resp.json()["id"]

    # Создаем книгу
    book_data = {
        "title": "Test Book",
        "isbn": "1234567890123",
        "year": 2020,
        "genre": "fantasy",
        "author_id": author_id,
        "available": True
    }
    response = client.post("/api/v1/books/", json=book_data, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["title"] == "Test Book"

def test_create_book_duplicate_isbn(client, librarian_token):
    # 409 дубликат ISBN
    auth_headers = {"Authorization": f"Bearer {librarian_token}"}
    auth_resp = client.post("/api/v1/authors/", json={"name": "Author 2"}, headers=auth_headers)
    author_id = auth_resp.json()["id"]
    
    book_data = {"title": "Book", "isbn": "9999999999999", "year": 2021, "genre": "fantasy", "author_id": author_id}
    
    client.post("/api/v1/books/", json=book_data, headers=auth_headers)
    response = client.post("/api/v1/books/", json=book_data, headers=auth_headers)
    assert response.status_code == 409

def test_get_book_not_found(client):
    # 404 нет книги
    response = client.get("/api/v1/books/random-id")
    assert response.status_code == 404

def test_create_book_validation_error(client, librarian_token):
    # 422 ошибка валидации (неверный ISBN)
    auth_headers = {"Authorization": f"Bearer {librarian_token}"}
    book_data = {"title": "Book", "isbn": "123", "year": 2020, "genre": "fantasy", "author_id": "123"}
    response = client.post("/api/v1/books/", json=book_data, headers=auth_headers)
    assert response.status_code == 422

def test_login_invalid_credentials(client):
    # 401 при неверном логине
    response = client.post("/api/v1/auth/token", data={"username": "wrong@test.com", "password": "wrong"})
    assert response.status_code == 401