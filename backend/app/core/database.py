from collections.abc import Generator
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

connect_args = (
    {"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ensure_schema_updates() -> None:
    """Safely add new columns to existing SQLite/Postgres tables."""
    inspector = inspect(engine)
    if "expenses" in inspector.get_table_names():
        cols = {c["name"] for c in inspector.get_columns("expenses")}
        if "split_between_user_ids" not in cols:
            with engine.begin() as conn:
                conn.execute(
                    text("ALTER TABLE expenses ADD COLUMN split_between_user_ids JSON DEFAULT '[]'")
                )
