"""
Meeting management services.

Creates meetings with conflict detection and retrieves meetings overlapping
a given time interval (including participant details).

Key invariant:
    A meeting overlaps [start, end] iff meeting.start < end AND meeting.end > start.
"""

from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Set

from ..db.db_utils import db_cursor
from .validators import validate_participants, validate_time_range, validate_title


def add_meeting(
    title: str,
    start_time: datetime,
    end_time: datetime,
    participants: List[int],
) -> None:
    """
    Create a new meeting and link participants.

    Raises:
        ValueError: Validation errors.
        RuntimeError: Missing participants or scheduling conflicts.
    """
    title_v = validate_title(title)
    validate_time_range(start_time, end_time)
    participant_ids = validate_participants(participants)

    with db_cursor() as (_, cursor):
        # Ensure participants exist (robust casting to int[])
        cursor.execute(
            """
            SELECT person_id
            FROM persons
            WHERE person_id = ANY(%s::int[]);
            """,
            (participant_ids,),
        )
        existing_ids: Set[int] = {row[0] for row in cursor.fetchall()}
        missing = set(participant_ids) - existing_ids
        if missing:
            raise RuntimeError(f"Participants not found: {sorted(missing)}")

        # Conflict: overlap on ANY selected participant
        cursor.execute(
            """
            SELECT DISTINCT mp.person_id
            FROM meetings m
            JOIN meeting_participants mp ON mp.meeting_id = m.meeting_id
            WHERE mp.person_id = ANY(%s::int[])
              AND %s < m.end_time
              AND %s > m.start_time;
            """,
            (participant_ids, start_time, end_time),
        )
        conflicted = {row[0] for row in cursor.fetchall()}
        if conflicted:
            raise RuntimeError(f"Scheduling conflict for participants: {sorted(conflicted)}")

        # Insert meeting
        cursor.execute(
            """
            INSERT INTO meetings (title, start_time, end_time)
            VALUES (%s, %s, %s)
            RETURNING meeting_id;
            """,
            (title_v, start_time, end_time),
        )
        meeting_id = cursor.fetchone()[0]

        # Link participants
        cursor.executemany(
            """
            INSERT INTO meeting_participants (meeting_id, person_id)
            VALUES (%s, %s);
            """,
            [(meeting_id, pid) for pid in participant_ids],
        )


def get_meetings_in_interval(start_time: datetime, end_time: datetime) -> List[Dict]:
    """
    Return all meetings that overlap [start_time, end_time], grouped with participants.

    Returns:
        List[Dict]: Each item:
            {
              "meeting_id": int,
              "title": str,
              "start": datetime,
              "end": datetime,
              "participants": [{"person_id": int, "full_name": str, "email": str}, ...]
            }
    """
    validate_time_range(start_time, end_time)

    with db_cursor() as (_, cursor):
        cursor.execute(
            """
            SELECT
                m.meeting_id,
                m.title,
                m.start_time,
                m.end_time,
                p.person_id,
                p.full_name,
                p.email
            FROM meetings m
            JOIN meeting_participants mp ON mp.meeting_id = m.meeting_id
            JOIN persons p ON p.person_id = mp.person_id
            WHERE m.start_time < %s
              AND m.end_time > %s
            ORDER BY m.start_time, m.meeting_id, p.full_name;
            """,
            (end_time, start_time),
        )
        rows = cursor.fetchall()

    grouped: Dict[int, Dict] = {}
    for mid, title, start, end, pid, name, email in rows:
        if mid not in grouped:
            grouped[mid] = {
                "meeting_id": mid,
                "title": title,
                "start": start,
                "end": end,
                "participants": [],
            }
        grouped[mid]["participants"].append(
            {"person_id": pid, "full_name": name, "email": email}
        )

    return list(grouped.values())
