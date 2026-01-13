"""
Database connection utilities.

This module provides a single entry point for establishing a secure
connection to the PostgreSQL database using environment variables.
"""

from __future__ import annotations

import os

from dotenv import load_dotenv
import psycopg2
from psycopg2 import OperationalError, extensions

load_dotenv()


def get_connection() -> extensions.connection:
    """
    Create and return a PostgreSQL database connection.

    Environment variables used:
        DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT

    Returns:
        psycopg2.extensions.connection: Active database connection.

    Raises:
        RuntimeError: If DB_PASSWORD is missing.
        OperationalError: If the connection cannot be established.
    """
    dbname = os.getenv("DB_NAME", "meetingscheduler")
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST", "localhost")
    port = int(os.getenv("DB_PORT", "5432"))

    if password is None:
        raise RuntimeError(
            "Environment variable DB_PASSWORD is not set."
        )

    try:
        return psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port,
        )
    except OperationalError:
        raise
