"""
Middleware, который генерирует (или подхватывает из заголовка) уникальный
request_id для каждого HTTP-запроса, кладёт его в контекстную переменную
(используется логированием) и в заголовок ответа, а также собирает
метрики Prometheus по запросу.
"""

import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.types import ASGIApp

from core.logging_config import request_id_ctx_var, get_logger
from core.monitoring import (
    observe_request,
    HTTP_REQUESTS_IN_PROGRESS,
)

logger = get_logger(__name__)

REQUEST_ID_HEADER = "X-Request-ID"


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Добавляет request_id к каждому запросу и логирует его выполнение."""

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get(REQUEST_ID_HEADER, str(uuid.uuid4()))
        token = request_id_ctx_var.set(request_id)

        method = request.method
        endpoint = request.url.path

        HTTP_REQUESTS_IN_PROGRESS.labels(method=method, endpoint=endpoint).inc()
        start_time = time.perf_counter()

        logger.info(
            "Запрос получен",
            extra={"method": method, "path": endpoint, "client": request.client.host},
        )

        try:
            response = await call_next(request)
        except Exception:
            logger.exception("Необработанная ошибка при обработке запроса")
            raise
        finally:
            duration = time.perf_counter() - start_time
            HTTP_REQUESTS_IN_PROGRESS.labels(method=method, endpoint=endpoint).dec()
            request_id_ctx_var.reset(token)

        observe_request(method, endpoint, response.status_code, duration)

        response.headers[REQUEST_ID_HEADER] = request_id

        logger.info(
            "Запрос обработан",
            extra={
                "method": method,
                "path": endpoint,
                "status_code": response.status_code,
                "duration_ms": round(duration * 1000, 2),
            },
        )

        return response
