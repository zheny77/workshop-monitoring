"""
Конфигурация логирования для приложения.

Настраивает структурированные JSON-логи, которые удобно парсить
системами агрегации логов (ELK, Loki и т.п.), а также добавляет
в каждую запись лога request_id (если он установлен в контексте запроса).
"""

import logging
import sys
import json
import contextvars
from datetime import datetime, timezone

# Контекстная переменная, в которую middleware кладёт request_id
request_id_ctx_var: contextvars.ContextVar[str] = contextvars.ContextVar(
    "request_id", default="-"
)


class JSONFormatter(logging.Formatter):
    """Форматирует лог-записи в JSON с дополнительными полями."""

    def format(self, record: logging.LogRecord) -> str:
        log_record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "request_id": request_id_ctx_var.get(),
        }

        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)

        # Дополнительные поля, переданные через extra={}
        reserved = {
            "name", "msg", "args", "levelname", "levelno", "pathname",
            "filename", "module", "exc_info", "exc_text", "stack_info",
            "lineno", "funcName", "created", "msecs", "relativeCreated",
            "thread", "threadName", "processName", "process", "message",
        }
        for key, value in record.__dict__.items():
            if key not in reserved and not key.startswith("_"):
                log_record[key] = value

        return json.dumps(log_record, ensure_ascii=False)


def setup_logging(level: str = "INFO") -> None:
    """
    Инициализирует корневой логгер приложения.

    Вызывается один раз при старте приложения (FastAPI или Celery worker).
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(level.upper())

    # Убираем дефолтные хендлеры, чтобы не дублировать логи
    root_logger.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    root_logger.addHandler(handler)

    # Снижаем "шум" от сторонних библиотек
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("watchfiles").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Возвращает именованный логгер модуля."""
    return logging.getLogger(name)
