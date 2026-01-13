"""
Meeting Scheduler application entry point.

Initializes the database schema and starts the GUI.

Run:
    python -m meeting_scheduler.main
"""
from __future__ import annotations

from .db.init_db import (
    create_persons_db,
    create_meetings_db,
    create_meeting_participants_db,
    delete_all_meetings
)
from .ui.main_window import main_window


def main() -> None:
    """
    Initialize database tables and launch the GUI.
    """
    create_persons_db()
    create_meetings_db()
    create_meeting_participants_db()
    main_window()


if __name__ == "__main__":
    main()
