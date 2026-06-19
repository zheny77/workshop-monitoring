"""
Метрики Prometheus для API и воркера.

Содержит объявление всех метрик приложения и вспомогательные функции
для их использования в middleware и задачах Celery.
"""

from prometheus_client import Counter, Histogram, Gauge

# ---- Метрики HTTP-запросов (API) ----

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Общее количество HTTP-запросов",
    ["method", "endpoint", "status_code"],
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "Длительность обработки HTTP-запроса в секундах",
    ["method", "endpoint"],
)

HTTP_REQUESTS_IN_PROGRESS = Gauge(
    "http_requests_in_progress",
    "Количество HTTP-запросов, находящихся в обработке сейчас",
    ["method", "endpoint"],
)

# ---- Метрики фоновых задач (Celery worker) ----

CELERY_TASKS_TOTAL = Counter(
    "celery_tasks_total",
    "Общее количество выполненных задач Celery",
    ["task_name", "status"],
)

CELERY_TASK_DURATION_SECONDS = Histogram(
    "celery_task_duration_seconds",
    "Длительность выполнения задачи Celery в секундах",
    ["task_name"],
)

CELERY_TASKS_IN_PROGRESS = Gauge(
    "celery_tasks_in_progress",
    "Количество задач Celery, выполняемых в данный момент",
    ["task_name"],
)


def observe_request(method: str, endpoint: str, status_code: int, duration: float) -> None:
    """Записывает метрики по завершённому HTTP-запросу."""
    HTTP_REQUESTS_TOTAL.labels(method=method, endpoint=endpoint, status_code=status_code).inc()
    HTTP_REQUEST_DURATION_SECONDS.labels(method=method, endpoint=endpoint).observe(duration)


def observe_task(task_name: str, status: str, duration: float) -> None:
    """Записывает метрики по завершённой задаче Celery."""
    CELERY_TASKS_TOTAL.labels(task_name=task_name, status=status).inc()
    CELERY_TASK_DURATION_SECONDS.labels(task_name=task_name).observe(duration)
