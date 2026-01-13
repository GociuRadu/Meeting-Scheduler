"""
Main application window.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, filedialog
from datetime import datetime

from .add_person_window import add_person_window
from .add_meeting_window import add_meeting_window
from .import_ics_window import import_ics_window
from .calendar_view_window import calendar_view_window

from ..services.meeting_service import get_meetings_in_interval
from ..services.ics_service import export_meetings_to_ics


BG = "#121212"
FG = "#ffffff"
BTN = "#2a2a2a"


def main_window() -> None:
    """
    Launch the Meeting Scheduler application.
    """
    root = tk.Tk()
    root.title("Meeting Scheduler")
    root.geometry("420x420")
    root.configure(bg=BG)
    root.resizable(False, False)

    tk.Label(
        root,
        text="Meeting Scheduler",
        bg=BG,
        fg=FG,
        font=("Segoe UI", 16, "bold"),
    ).pack(pady=25)

    tk.Button(root, text="Create Person", width=22, bg=BTN, fg=FG,
              relief="flat", command=add_person_window).pack(pady=8)

    tk.Button(root, text="Create Meeting", width=22, bg=BTN, fg=FG,
              relief="flat", command=add_meeting_window).pack(pady=8)

    def export_ics() -> None:
        try:
            meetings = get_meetings_in_interval(
                datetime(2000, 1, 1),
                datetime(2100, 1, 1),
            )
            if not meetings:
                messagebox.showinfo("Export", "No meetings to export.")
                return

            path = filedialog.asksaveasfilename(
                defaultextension=".ics",
                filetypes=[("iCalendar files", "*.ics")],
            )
            if not path:
                return

            export_meetings_to_ics(meetings, path)
            messagebox.showinfo("Export", "Meetings exported successfully.")
        except Exception as exc:
            messagebox.showerror("Export error", str(exc))

    tk.Button(root, text="Export to ICS", width=22, bg=BTN, fg=FG,
              relief="flat", command=export_ics).pack(pady=12)

    tk.Button(root, text="Import ICS", width=22, bg=BTN, fg=FG,
              relief="flat", command=import_ics_window).pack(pady=8)

    tk.Button(root, text="Calendar View", width=22, bg=BTN, fg=FG,
              relief="flat", command=calendar_view_window).pack(pady=8)

    root.mainloop()
