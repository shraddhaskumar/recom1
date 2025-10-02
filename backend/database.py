from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from .settings import get_settings

settings = get_settings()

if not settings.POSTGRES_URL:
    raise RuntimeError("POSTGRES_URL is required")

engine = create_engine("postgresql+psycopg2://postgres:1234@localhost:5432/mental_health_bot")
SessionLocal = sessionmaker(bind=engine, autoflush=False)

class Base(DeclarativeBase):
    pass