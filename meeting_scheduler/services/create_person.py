"""
Person management services.

This module provides functions for adding persons to the database
and retrieving existing persons, with full input validation.
"""

from __future__ import annotations

from typing import List, Tuple

from ..db.db_utils import db_cursor
from .validators import validate_full_name, validate_email


def add_person(name: str, email: str) -> None:
    """
    Add a new person to the database.

    Args:
        name (str): Full name of the person.
        email (str): Email address (must be unique).

    Raises:
        RuntimeError: If a person with the same email already exists.
        ValueError: If validation fails.
    """
    name_v = validate_full_name(name)
    email_v = validate_email(email)

    with db_cursor() as (_, cursor):
        cursor.execute(
            "SELECT 1 FROM persons WHERE email = %s;",
            (email_v,),
        )
        if cursor.fetchone() is not None:
            raise RuntimeError("A person with this email already exists.")

        cursor.execute(
            "INSERT INTO persons (full_name, email) VALUES (%s, %s);",
            (name_v, email_v),
        )


def get_all_persons() -> List[Tuple[int, str, str]]:
    """
    Retrieve all persons from the database.

    Returns:
        List[Tuple[int, str, str]]:
        List of (person_id, full_name, email).
    """
    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            SELECT person_id, full_name, email
            FROM persons
            ORDER BY full_name;
            """
        )
        return cursor.fetchall()
