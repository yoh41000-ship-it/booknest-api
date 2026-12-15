import time

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.config import API_PREFIX, APP_TITLE, APP_VERSION
from app.core.exceptions import http_exception_handler, validation_exception_handler
from app.routers import (
    auth,
    authors,
    books,
    loans,
    users,
)

app = FastAPI(title=APP_TITLE, version=APP_VERSION)

# Настройка CORS для связи с React (локально и Render)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://booknest-frontend-fmgy.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Единый формат ошибок
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

# Middleware логирования
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    print(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.2f}ms")
    return response

@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok"}

# Подключение роутеров
app.include_router(books.router, prefix=API_PREFIX)
app.include_router(authors.router, prefix=API_PREFIX)
app.include_router(loans.router, prefix=API_PREFIX)
app.include_router(users.router, prefix=API_PREFIX)
app.include_router(auth.router, prefix=API_PREFIX)