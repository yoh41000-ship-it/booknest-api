# BookNest API (ЛР 7 и ЛР 8)

REST API для управления книгами и авторами на FastAPI с подключением к PostgreSQL.

## Технологии
* Python 3, FastAPI, SQLAlchemy
* PostgreSQL (драйвер psycopg2)
* Alembic (миграции)
* Ruff (линтер)

## Как запустить (Лабораторная 8)
1. Установить PostgreSQL и создать базу:
   ```sql
   CREATE DATABASE booknest_db;
   CREATE USER booknest_user WITH PASSWORD 'superpassword';
   GRANT ALL PRIVILEGES ON DATABASE booknest_db TO booknest_user;
   GRANT ALL ON SCHEMA public TO booknest_user;
## Запуск тестов
     Бэкенд (API):
    ```bash
    python -m pytest tests/ -v 