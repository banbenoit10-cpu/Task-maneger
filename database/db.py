"""Gestion de la connexion et de la session SQLAlchemy."""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from database.models import Base

# Chemin de la base de données dans AppData local
_APP_DATA_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "TaskManager")
_DB_PATH = os.path.join(_APP_DATA_DIR, "taskmanager.db")

_engine = None
_SessionFactory = None


def get_db_path() -> str:
    """Retourne le chemin du fichier de base de données."""
    return _DB_PATH


def init_db() -> None:
    """Initialise la base de données : crée le dossier, le fichier et les tables."""
    global _engine, _SessionFactory

    os.makedirs(_APP_DATA_DIR, exist_ok=True)

    _engine = create_engine(f"sqlite:///{_DB_PATH}", echo=False)
    Base.metadata.create_all(_engine)

    _SessionFactory = sessionmaker(bind=_engine)


def get_session() -> Session:
    """Retourne une nouvelle session SQLAlchemy."""
    if _SessionFactory is None:
        init_db()
    return _SessionFactory()


def get_engine():
    """Retourne l'engine SQLAlchemy."""
    if _engine is None:
        init_db()
    return _engine
