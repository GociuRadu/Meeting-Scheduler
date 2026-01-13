# meeting_scheduler/services/validators.py
"""
Input validation utilities.

Provides reusable validation functions for user input,
ensuring data integrity and clear error messages.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Iterable, List


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_non_empty(label: str, value: str) -> str:
    """
    Validate that a string value is non-empty.

    Args:
        label (str): Field name for error messages.
        value (str): Value to validate.

    Returns:
        str: Stripped value.

    Raises:
        ValueError: If value is empty or None.
    """
    if value is None:
        raise ValueError(f"{label} is required.")
    v = value.strip()
    if not v:
        raise ValueError(f"{label} cannot be empty.")
    return v


def validate_full_name(name: str) -> str:
    """
    Validate a person's full name.
    """
    v = validate_non_empty("Full name", name)
    if len(v) > 60:
        raise ValueError("Full name is too long (max 60 characters).")
    return v


def validate_email(email: str) -> str:
    """
    Validate an email address.
    """
    v = validate_non_empty("Email", email).lower()
    if len(v) > 60:
        raise ValueError("Email is too long (max 60 characters).")
    if not _EMAIL_RE.match(v):
        raise ValueError("Invalid email format.")
    return v


def validate_title(title: str) -> str:
    """
    Validate a meeting title.
    """
    v = validate_non_empty("Title", title)
    if len(v) > 200:
        raise ValueError("Title is too long (max 200 characters).")
    return v


def validate_time_range(start: datetime, end: datetime) -> None:
    """
    Validate that start time is before end time.
    """
    if start is None or end is None:
        raise ValueError("Start time and end time are required.")
    if start >= end:
        raise ValueError("Start time must be before end time.")


def validate_participants(participants: Iterable[int]) -> List[int]:
    """
    Validate and normalize participant IDs.

    Returns:
        List[int]: Unique participant IDs in original order.
    """
    if participants is None:
        raise ValueError("At least one participant is required.")

    ids = [int(x) for x in participants]
    if not ids:
        raise ValueError("At least one participant is required.")

    seen = set()
    result = []
    for pid in ids:
        if pid not in seen:
            seen.add(pid)
            result.append(pid)

    return result
