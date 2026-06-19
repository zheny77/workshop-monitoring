"""
Конфигурация Celery-приложения.

Celery использует Redis одновременно как брокер сообщений и как backend
для хранения результатов задач.
"""

import os
from celery import Celery
from celery.signals import setup_logging as celery_setup_logging_signal

from core.logging_config import setup_logging

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = os.getenv("REDIS_PORT", "6379")
REDIS_DB = os.getenv("REDIS_DB", "0")

CELERY_BROKER_URL = os.getenv(
    "CELERY_BROKER_URL", f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
)
CELERY_RESULT_BACKEND = os.getenv(
    "CELERY_RESULT_BACKEND", f"redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}"
)

celery_app = Celery(
    "worker",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=["tasks.celery_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    result_expires=3600,
    worker_send_task_events=True,
    task_send_sent_event=True,
)


@celery_setup_logging_signal.connect
def configure_celery_logging(**kwargs):
    """
    Подключаем наше JSON-логирование вместо дефолтного логирования Celery,
    чтобы логи воркера были в том же формате, что и логи API.
    """
    setup_logging(os.getenv("LOG_LEVEL", "INFO"))


if __name__ == "__main__":
    celery_app.start()
