# Runbook развёртывания BookNest

## Стек
- Backend: FastAPI + SQLAlchemy + Alembic (Render Web Service)
- База данных: PostgreSQL (Neon)
- Frontend: React + Vite (Render Static Site)

## Публичные адреса
- Frontend: https://booknest-frontend-fmgy.onrender.com
- Backend (Swagger): https://booknest-api-ntmi.onrender.com/docs
- Healthcheck: https://booknest-api-ntmi.onrender.com/health

## Тестовые учётные записи
- Библиотекарь: admin@test.com / password123
- Читатель: member@test.com / password123

## Переменные окружения (задаются в Render, НЕ в репозитории)
Backend (`booknest-api`):
- DATABASE_URL — строка подключения Neon (postgresql://...)
- SECRET_KEY — случайный ключ (сгенерирован для продакшена)
- ALGORITHM — HS256
- ACCESS_TOKEN_EXPIRE_MINUTES — 30
- REFRESH_TOKEN_EXPIRE_DAYS — 7

Frontend (`booknest-frontend`):
- VITE_API_URL — https://booknest-api-ntmi.onrender.com/api/v1

## Развёртывание / обновление
1. Внести изменения в код.
2. Закоммитить и запушить в ветку `main` репозитория.
3. Render автоматически пересоберёт сервис (или вручную: Manual Deploy → Deploy latest commit).
4. Миграции применяются автоматически при старте бэкенда (`alembic upgrade head` в Start Command).

## Резервное копирование
Дамп базы Neon:
```bash
pg_dump "$DATABASE_URL" > backup.sql