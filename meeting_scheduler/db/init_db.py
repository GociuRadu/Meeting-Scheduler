"""
Database schema initialization.

Creates all required tables for the Meeting Scheduler application.
Also provides a utility to clear all meetings from the database.
"""

from __future__ import annotations

from .connection import get_connection


def create_persons_db() -> None:
    """
    Create the `persons` table if it does not already exist.
    """
    sql = """
    CREATE TABLE IF NOT EXISTS persons (
        person_id SERIAL PRIMARY KEY,
        full_name VARCHAR(60) NOT NULL,
        email VARCHAR(60) NOT NULL UNIQUE
    );
    """
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(sql)
        conn.commit()
    finally:
        cur.close()
        conn.close()


def create_meetings_db() -> None:
    """
    Create the `meetings` table if it does not already exist.
    """
    sql = """
    CREATE TABLE IF NOT EXISTS meetings (
        meeting_id SERIAL PRIMARY KEY,
        title VARCHAR(200) NOT NULL,
        start_time TIMESTAMP NOT NULL,
        end_time TIMESTAMP NOT NULL
    );
    """
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(sql)
        conn.commit()
    finally:
        cur.close()
        conn.close()


def create_meeting_participants_db() -> None:
    """
    Create the `meeting_participants` junction table if it does not exist.
    """
    sql = """
    CREATE TABLE IF NOT EXISTS meeting_participants (
        meeting_id INTEGER NOT NULL,
        person_id INTEGER NOT NULL,
        PRIMARY KEY (meeting_id, person_id),
        FOREIGN KEY (meeting_id)
            REFERENCES meetings(meeting_id)
            ON DELETE CASCADE,
        FOREIGN KEY (person_id)
            REFERENCES persons(person_id)
            ON DELETE CASCADE
    );
    """
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(sql)
        conn.commit()
    finally:
        cur.close()
        conn.close()


def delete_all_meetings() -> int:
    """
    Delete all meetings (and their participant mappings) from the database.

    Notes:
        Because `meeting_participants.meeting_id` has `ON DELETE CASCADE`,
        deleting from `meetings` is sufficient to remove all mappings too.

    Returns:
        int: Number of meetings deleted.
    """
    sql = "DELETE FROM meetings;"
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(sql)
        deleted = cur.rowcount
        conn.commit()
        return deleted
    finally:
        cur.close()
        conn.close()
