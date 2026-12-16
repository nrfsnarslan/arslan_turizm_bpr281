"""SQLite connection and schema initialization helpers for Arslan Turizm."""

from contextlib import contextmanager
from pathlib import Path
import os
import sqlite3
from typing import Iterator


_PROJECT_DIR = Path(__file__).resolve().parent
_SCHEMA_PATH = _PROJECT_DIR / "schema.sql"
_DEFAULT_DB_PATH = _PROJECT_DIR / "arslan_turizm.db"
_DB_PATH_ENV = "ARSLAN_TURIZM_DB_PATH"


def get_db_connection(db_path: str | os.PathLike[str] | None = None) -> sqlite3.Connection:
    """Create a configured SQLite connection.

    The path can be supplied directly or through ``ARSLAN_TURIZM_DB_PATH``.
    Callers should close the returned connection, preferably with
    :func:`db_connection`.
    """
    path = db_path or os.environ.get(_DB_PATH_ENV) or _DEFAULT_DB_PATH
    if str(path) != ":memory:" and not str(path).startswith("file:"):
        Path(path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(path, uri=str(path).startswith("file:"))
    connection.row_factory = sqlite3.Row
    return connection


@contextmanager
def db_connection(
    db_path: str | os.PathLike[str] | None = None,
) -> Iterator[sqlite3.Connection]:
    """Yield a connection and always close it when the operation completes."""
    connection = get_db_connection(db_path)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def init_db(db_path: str | os.PathLike[str] | None = None) -> None:
    """Create the database tables without replacing existing data."""
    schema = _SCHEMA_PATH.read_text(encoding="utf-8")
    with db_connection(db_path) as connection:
        connection.executescript(schema)
