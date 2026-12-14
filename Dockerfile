# Используем slim-образ Python (меньше размер)
FROM python:3.12-slim

# Устанавливаем системные зависимости для psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Создаем непривилегированного пользователя
RUN useradd -m -u 1000 appuser

WORKDIR /app

# Сначала копируем только зависимости (для кэша слоев)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Теперь копируем код
COPY . .

# Меняем владельца файлов на нашего пользователя
RUN chown -R appuser:appuser /app

USER appuser

# Открываем порт
EXPOSE 8000

# Запускаем сервер
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]