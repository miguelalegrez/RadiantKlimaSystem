"""SQLAlchemy 2.0 database engine, session factory, and declarative base."""

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM table models."""


def create_db_engine(database_url: str) -> Engine:
    """Creates a SQLAlchemy engine with connection pool health checks."""
    return create_engine(database_url, pool_pre_ping=True)


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Creates a factory of SQLAlchemy sessions bound to the given engine."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
