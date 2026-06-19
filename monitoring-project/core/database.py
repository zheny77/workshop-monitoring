"""Настройка подключения к PostgreSQL через SQLAlchemy."""

from sqlalchemy import create_engine, Column, String, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base
from datetime import datetime, timezone

from core.config import DATABASE_URL

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Job(Base):
    """Модель фоновой задачи (job), создаваемой через API и исполняемой воркером."""

    __tablename__ = "jobs"

    id = Column(String, primary_key=True)
    status = Column(String, default="pending", nullable=False)
    result = Column(String, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )


def init_db() -> None:
    """Создаёт таблицы в БД, если их ещё нет."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI dependency: отдаёт сессию БД и гарантированно закрывает её."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
