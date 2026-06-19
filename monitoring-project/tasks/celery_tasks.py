"""
Определение задач Celery.

Каждая задача логирует своё начало, завершение и ошибки, а также
обновляет метрики Prometheus и статус job в базе данных.
"""

import time

from core.celery_app import celery_app
from core.logging_config import get_logger
from core.monitoring import (
    observe_task,
    CELERY_TASKS_IN_PROGRESS,
)
from core.database import SessionLocal, Job
from tasks.executor import execute_job

logger = get_logger(__name__)


@celery_app.task(name="tasks.process_job", bind=True, max_retries=3, default_retry_delay=10)
def process_job(self, job_id: str, payload: dict):
    """Обрабатывает фоновую задачу, обновляя её статус в БД."""
    task_name = self.name
    CELERY_TASKS_IN_PROGRESS.labels(task_name=task_name).inc()
    start_time = time.perf_counter()

    logger.info("Celery-задача запущена", extra={"job_id": job_id, "task_id": self.request.id})

    db = SessionLocal()
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if job:
            job.status = "in_progress"
            db.commit()

        result = execute_job(job_id, payload)

        if job:
            job.status = "completed"
            job.result = result
            db.commit()

        duration = time.perf_counter() - start_time
        observe_task(task_name, "success", duration)

        logger.info(
            "Celery-задача успешно завершена",
            extra={"job_id": job_id, "duration_sec": round(duration, 3)},
        )
        return result

    except Exception as exc:
        duration = time.perf_counter() - start_time
        observe_task(task_name, "failure", duration)

        logger.exception("Celery-задача завершилась с ошибкой", extra={"job_id": job_id})

        job = db.query(Job).filter(Job.id == job_id).first()
        if job:
            job.status = "failed"
            job.result = str(exc)
            db.commit()

        try:
            raise self.retry(exc=exc)
        except self.MaxRetriesExceededError:
            logger.error(
                "Превышено максимальное число попыток выполнения задачи",
                extra={"job_id": job_id},
            )
            raise

    finally:
        CELERY_TASKS_IN_PROGRESS.labels(task_name=task_name).dec()
        db.close()
