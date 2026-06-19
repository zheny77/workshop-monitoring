"""Общие настройки приложения, читаемые из переменных окружения."""

import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@db:5432/app_db",
)

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
