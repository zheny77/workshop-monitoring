"""Точка входа FastAPI-приложения."""

import os

from fastapi import FastAPI
from fastapi.responses import Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from core.logging_config import setup_logging, get_logger
from core.database import init_db
from middleware.request_id import RequestIDMiddleware
from routes import job

setup_logging(os.getenv("LOG_LEVEL", "INFO"))
logger = get_logger(__name__)

app = FastAPI(title="Monitoring Workshop API")

app.add_middleware(RequestIDMiddleware)
app.include_router(job.router)


@app.on_event("startup")
def on_startup():
    logger.info("Запуск приложения")
    init_db()


@app.get("/health")
def health():
    """Эндпоинт для проверки живости сервиса."""
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    """Эндпоинт, который опрашивает Prometheus."""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
