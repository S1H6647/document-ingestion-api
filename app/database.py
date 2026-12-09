"""SQLite database: the documents table and its sessions."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from app import config


# Base class that all database models use.
class Base(DeclarativeBase):
    """Base class for database models."""


# One row for every uploaded document.
class Document(Base):
    """Metadata about an uploaded document."""

    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    file_type: Mapped[str] = mapped_column(String(10))
    chunking_strategy: Mapped[str] = mapped_column(String(20))
    chunk_count: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )


# SQLite needs this flag because FastAPI uses more than one thread.
engine = create_engine(
    config.DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


# Create the documents table if it does not exist.
def init_db() -> None:
    """Create all database tables."""
    Base.metadata.create_all(bind=engine)


# Create a new database session.
def get_db() -> Session:
    """Return a new SQLAlchemy session."""
    return SessionLocal()
