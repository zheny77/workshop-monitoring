"""
Роуты для создания фоновых задач (jobs) и получения их статуса.

Каждое значимое действие сопровождается структурированным логом,
чтобы по логам можно было восстановить весь жизненный цикл задачи.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db, Job
from core.logging_config import get_logger
from tasks.celery_tasks import process_job

logger = get_logger(__name__)

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("/")
def create_job(payload: dict, db: Session = Depends(get_db)):
    """Создаёт новую фоновую задачу и отправляет её в очередь Celery."""
    job_id = str(uuid.uuid4())

    logger.info("Создание новой задачи", extra={"job_id": job_id, "payload": payload})

    job = Job(id=job_id, status="pending")
    db.add(job)
    db.commit()

    try:
        process_job.delay(job_id, payload)
        logger.info("Задача отправлена в очередь Celery", extra={"job_id": job_id})
    except Exception:
        logger.exception("Не удалось отправить задачу в очередь", extra={"job_id": job_id})
        raise HTTPException(status_code=500, detail="Не удалось поставить задачу в очередь")

    return {"job_id": job_id, "status": job.status}


@router.get("/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    """Возвращает текущий статус и результат задачи."""
    logger.info("Запрос статуса задачи", extra={"job_id": job_id})

    job = db.query(Job).filter(Job.id == job_id).first()

    if job is None:
        logger.warning("Задача не найдена", extra={"job_id": job_id})
        raise HTTPException(status_code=404, detail="Задача не найдена")

    return {
        "job_id": job.id,
        "status": job.status,
        "result": job.result,
        "created_at": job.created_at,
        "updated_at": job.updated_at,
    }
