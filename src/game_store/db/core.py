from sqlalchemy import Column, Integer, String, Text, ForeignKey, Boolean, create_engine, Date, Float
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
import os
from typing import Any

from ..logging import get_logger

logger = get_logger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "game_store.db")
SQLITE_URL = f"sqlite:///{DB_PATH}"

logger.debug(f"Database path: {DB_PATH}")

engine = create_engine(SQLITE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def sql_for_statement(stmt: Any) -> str:
    """Return a readable SQL string for a SQLAlchemy query or statement.

    Attempts to compile with literal binds to inline parameters for readability.
    Falls back to str(stmt) if compilation fails.
    """
    try:
        # If it's a Query with a .statement attribute (ORM Query), get the statement
        stmt_obj = getattr(stmt, "statement", stmt)
        return str(stmt_obj.compile(compile_kwargs={"literal_binds": True}, dialect=engine.dialect))
    except Exception:
        try:
            return str(stmt)
        except Exception:
            return "<unprintable statement>"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=True)
    phone = Column(String, unique=True, index=True, nullable=True)
    password_hash = Column(String, nullable=False)
    is_creator = Column(Boolean, default=False)
    games = relationship("Game", back_populates="owner")


class Game(Base):
    __tablename__ = "games"
    # Use Steam `appid` as the primary key for games
    appid = Column(Integer, primary_key=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    release_date = Column(String, nullable=True)
    price_cents = Column(Integer, default=0)
    genres = Column(String, nullable=True)
    categories = Column(String, nullable=True)
    developer = Column(String, nullable=True)
    publisher = Column(String, nullable=True)
    recommendations = Column(Integer, default=0)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    owner = relationship("User", back_populates="games")


class Purchase(Base):
    __tablename__ = "purchases"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    # References games.appid now that appid is the game's PK
    game_id = Column(Integer, ForeignKey("games.appid"), nullable=False)


def init_db() -> None:
    logger.debug("Creating database directory if needed...")
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    logger.debug("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info(f"Database ready at {DB_PATH}")
