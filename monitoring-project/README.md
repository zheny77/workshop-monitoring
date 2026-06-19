# Monitoring Workshop

Учебный проект демонстрирует логирование и мониторинг распределённого
приложения на FastAPI + Celery с использованием Prometheus и Grafana.

## Сервисы (docker compose)

| Сервис      | Назначение                              | Порт |
|-------------|------------------------------------------|------|
| db          | PostgreSQL — хранение данных о задачах   | 5432 |
| redis       | Брокер и backend для Celery              | 6379 |
| app         | FastAPI API                              | 8000 |
| worker      | Celery worker — выполнение фоновых задач | —    |
| flower      | Мониторинг Celery worker                 | 5555 |
| prometheus  | Сбор метрик с app и flower               | 9090 |
| grafana     | Визуализация метрик из Prometheus        | 3000 |

## Структура проекта

```
.
├── core/
│   ├── celery_app.py       # конфигурация Celery
│   ├── config.py           # настройки из переменных окружения
│   ├── database.py         # подключение к PostgreSQL, модель Job
│   ├── logging_config.py   # JSON-логирование + request_id
│   └── monitoring.py       # метрики Prometheus
├── middleware/
│   └── request_id.py       # middleware: request_id, логи, метрики запросов
├── routes/
│   └── job.py               # эндпоинты создания/получения задач
├── tasks/
│   ├── executor.py          # бизнес-логика обработки задачи
│   └── celery_tasks.py      # Celery-задачи
├── grafana/
│   └── provisioning/
│       ├── datasources/prometheus.yaml
│       └── dashboards/dashboards.yaml
├── prometheus.yaml          # конфигурация Prometheus
├── compose.yaml
├── Dockerfile
├── main.py
└── requirements.txt
```

## Запуск

```bash
cp .env.example .env
docker compose up --build
```

После запуска:

- API: http://localhost:8000/docs
- Метрики API: http://localhost:8000/metrics
- Flower: http://localhost:5555
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin / admin)

## Проверка работы

Создать задачу:

```bash
curl -X POST http://localhost:8000/jobs/ -H "Content-Type: application/json" -d '{"key": "value"}'
```

Проверить статус:

```bash
curl http://localhost:8000/jobs/<job_id>
```
