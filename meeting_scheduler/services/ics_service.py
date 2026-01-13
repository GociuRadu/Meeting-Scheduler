"""
ICS import/export utilities.

This module is responsible for converting meetings between:
- the app's internal format (Python dicts / DB rows)
- the standard iCalendar (.ics) text format used by calendar apps
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List
import uuid

from .validators import validate_title, validate_time_range
from .meeting_service import add_meeting
from .create_person import get_all_persons


@dataclass
class IcsEvent:
    """
    Minimal representation of an ICS event we care about.

    We only store:
    - title (maps to ICS: SUMMARY)
    - start datetime (maps to ICS: DTSTART)
    - end datetime (maps to ICS: DTEND)
    """
    title: str
    start: datetime
    end: datetime


def export_meetings_to_ics(meetings: List[Dict], file_path: str) -> None:
    """
    Export meetings to an iCalendar (.ics) file.

    Input format expected for each meeting dict:
        {
            "title": str,
            "start": datetime,
            "end": datetime,
            ... (participants may exist but are ignored for ICS)
        }

    Output:
        Writes a valid .ics file with one VEVENT per meeting.
    """

    # Helper: convert a datetime to the ICS timestamp format.
    # Example: 2026-01-10 14:30:00 -> "20260110T143000"
    def fmt(dt: datetime) -> str:
        return dt.strftime("%Y%m%dT%H%M%S")

    # DTSTAMP is the "generation time" of the event record.
    # Using UTC + "Z" suffix is standard.
    now_stamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

    # Write the ICS file as plain text.
    with open(file_path, "w", encoding="utf-8") as f:
        # Calendar header block
        f.write("BEGIN:VCALENDAR\n")
        f.write("VERSION:2.0\n")
        f.write("CALSCALE:GREGORIAN\n")
        f.write("PRODID:-//Meeting Scheduler//EN\n")

        # Each meeting becomes one VEVENT block.
        for m in meetings:
            # Unique ID for the event; required by many calendar apps.
            uid = f"{uuid.uuid4()}@meeting-scheduler"

            f.write("BEGIN:VEVENT\n")
            f.write(f"UID:{uid}\n")
            f.write(f"DTSTAMP:{now_stamp}\n")
            f.write(f"SUMMARY:{m['title']}\n")
            f.write(f"DTSTART:{fmt(m['start'])}\n")
            f.write(f"DTEND:{fmt(m['end'])}\n")
            f.write("END:VEVENT\n")

        # Calendar end block
        f.write("END:VCALENDAR\n")


def _parse_dt(value: str) -> datetime:
    """
    Parse a datetime string from an ICS line into a Python datetime.

    ICS commonly uses:
      - YYYYMMDDTHHMMSS
      - sometimes ends with "Z" for UTC, e.g. YYYYMMDDTHHMMSSZ
      - sometimes date-only: YYYYMMDD

    We support both date+time and date-only.
    """
    # Remove trailing "Z" if present (UTC marker).
    value = value.rstrip("Z")

    # If contains "T" => has time component.
    if "T" in value:
        return datetime.strptime(value, "%Y%m%dT%H%M%S")

    # Otherwise it's date-only.
    return datetime.strptime(value, "%Y%m%d")


def parse_ics_file(path: str) -> List[IcsEvent]:
    """
    Parse an ICS file into a list of IcsEvent objects.

    Logic:
    - scan the file line by line
    - only read data inside BEGIN:VEVENT ... END:VEVENT
    - extract:
        SUMMARY -> title
        DTSTART -> start datetime
        DTEND   -> end datetime
    - validate title and time range
    """

    # Read all lines (splitlines removes trailing '\n').
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.read().splitlines()

    events: List[IcsEvent] = []

    # State machine: are we currently inside an event block?
    in_event = False

    # Temporary storage for current event fields
    title = start = end = None

    for line in lines:
        # Start of an event
        if line == "BEGIN:VEVENT":
            in_event = True
            title = start = end = None  # reset for the new event
            continue

        # End of an event: if fields exist, create IcsEvent
        if line == "END:VEVENT":
            if title and start and end:
                # Ensure start < end (same validation rule as DB meetings)
                validate_time_range(start, end)

                # Store the parsed event
                events.append(IcsEvent(title, start, end))
            in_event = False
            continue

        # Ignore everything outside event blocks
        if not in_event:
            continue

        # Inside the event: parse fields we care about
        if line.startswith("SUMMARY:"):
            # Remove "SUMMARY:" (8 chars) and validate the title.
            title = validate_title(line[8:].strip())

        elif line.startswith("DTSTART"):
            # DTSTART can be like "DTSTART:20260110T130000"
            # or "DTSTART;TZID=...:20260110T130000"
            start = _parse_dt(line.split(":", 1)[1].strip())

        elif line.startswith("DTEND"):
            end = _parse_dt(line.split(":", 1)[1].strip())

    # If we found no VEVENT blocks with valid data
    if not events:
        raise ValueError("No events found in ICS file.")

    return events
