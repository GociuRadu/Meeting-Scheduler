"""
Low-level database helpers.

This module defines safe, transactional helpers for executing
database operations.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator, Tuple

from psycopg2 import DatabaseError, extensions

from .connection import get_connection


@contextmanager
def db_cursor() -> Iterator[Tuple[extensions.connection, extensions.cursor]]:
    """
    Context manager for a database cursor with automatic commit/rollback.

    Yields:
        (connection, cursor)

    Raises:
        RuntimeError: Wrapped database error.
    """
    conn = get_connection()
    cur = conn.cursor()
    try:
        yield conn, cur
        conn.commit()
    except DatabaseError as exc:
        conn.rollback()
        raise RuntimeError(f"Database error: {exc}") from exc
    finally:
        cur.close()
        conn.close()
