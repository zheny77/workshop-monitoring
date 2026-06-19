"""
Исполнитель бизнес-логики фоновой задачи.

Вынесен отдельно от celery_tasks.py, чтобы саму логику обработки
можно было тестировать без поднятия Celery.
"""

import time

from core.logging_config import get_logger

logger = get_logger(__name__)


def execute_job(job_id: str, payload: dict) -> str:
    """
    Выполняет полезную работу по задаче.

    В реальном проекте здесь была бы бизнес-логика (обработка файла,
    вызов внешнего API, расчёты и т.д.). Для демонстрации — имитация
    длительной операции.
    """
    logger.info("Начало выполнения задачи", extra={"job_id": job_id, "payload": payload})

    try:
        # Имитация полезной работы
        time.sleep(2)

        if not payload:
            raise ValueError("Пустой payload задачи")

        result = f"Задача {job_id} успешно обработана, ключей в payload: {len(payload)}"

        logger.info("Задача успешно выполнена", extra={"job_id": job_id, "result": result})
        return result

    except Exception:
        logger.exception("Ошибка во время выполнения задачи", extra={"job_id": job_id})
        raise
