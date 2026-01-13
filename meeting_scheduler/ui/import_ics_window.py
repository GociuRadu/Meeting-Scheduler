"""
ICS import preview window.
"""

from tkinter import filedialog, messagebox

from ..services.ics_service import parse_ics_file
from .calendar_view_window import calendar_view_window


def import_ics_window() -> None:
    """
    Open file dialog and preview imported ICS events.
    """
    path = filedialog.askopenfilename(
        title="Import ICS file",
        filetypes=[("ICS files", "*.ics")],
    )
    if not path:
        return

    try:
        events = parse_ics_file(path)
        calendar_view_window(imported_events=events)
    except Exception as exc:
        messagebox.showerror("Import error", str(exc))
