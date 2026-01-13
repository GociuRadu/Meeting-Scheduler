"""
Meeting creation window.

Provides a GUI for scheduling a new meeting with validated input
and participant selection.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta

from ..services.meeting_service import add_meeting
from ..services.create_person import get_all_persons


BG = "#121212"
FG = "#ffffff"
ENTRY_BG = "#1e1e1e"
BTN = "#2a2a2a"


def add_meeting_window() -> None:
    """
    Open the Create Meeting window.
    """
    win = tk.Toplevel()
    win.title("Create Meeting")
    win.geometry("650x400")
    win.configure(bg=BG)
    win.resizable(False, False)

    # LEFT — meeting details
    left = tk.Frame(win, bg=BG)
    left.pack(side="left", fill="both", expand=True, padx=20, pady=20)

    tk.Label(left, text="Title", bg=BG, fg=FG).pack(anchor="w")
    title_entry = tk.Entry(left, bg=ENTRY_BG, fg=FG, insertbackground=FG)
    title_entry.pack(fill="x", pady=(5, 15))

    tk.Label(left, text="Start time (YYYY-MM-DD HH:MM)", bg=BG, fg=FG).pack(anchor="w")
    start_entry = tk.Entry(left, bg=ENTRY_BG, fg=FG, insertbackground=FG)
    start_entry.pack(fill="x", pady=(5, 15))

    tk.Label(left, text="End time (YYYY-MM-DD HH:MM)", bg=BG, fg=FG).pack(anchor="w")
    end_entry = tk.Entry(left, bg=ENTRY_BG, fg=FG, insertbackground=FG)
    end_entry.pack(fill="x", pady=(5, 20))

    now = datetime.now().replace(second=0, microsecond=0)
    start_entry.insert(0, now.strftime("%Y-%m-%d %H:%M"))
    end_entry.insert(0, (now + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M"))

    # RIGHT — participants
    right = tk.Frame(win, bg=BG)
    right.pack(side="right", fill="y", padx=20, pady=20)

    tk.Label(right, text="Participants", bg=BG, fg=FG).pack()

    persons = get_all_persons()
    if not persons:
        messagebox.showerror("Error", "No persons available. Add a person first.")
        win.destroy()
        return

    listbox = tk.Listbox(
        right,
        selectmode=tk.MULTIPLE,
        bg=ENTRY_BG,
        fg=FG,
        width=30,
        height=15,
    )
    listbox.pack(pady=10)

    for pid, name, email in persons:
        listbox.insert(tk.END, f"{pid} | {name} ({email})")

    def submit_meeting() -> None:
        """
        Validate input and create the meeting.
        """
        try:
            title = title_entry.get()
            start = datetime.strptime(start_entry.get().strip(), "%Y-%m-%d %H:%M")
            end = datetime.strptime(end_entry.get().strip(), "%Y-%m-%d %H:%M")

            selected = listbox.curselection()
            if not selected:
                raise ValueError("Select at least one participant.")

            participant_ids = [persons[i][0] for i in selected]

            add_meeting(title, start, end, participant_ids)
            messagebox.showinfo("Success", "Meeting created successfully.")
            win.destroy()

        except (ValueError, RuntimeError) as exc:
            messagebox.showerror("Error", str(exc))

    tk.Button(
        left,
        text="Schedule Meeting",
        bg=BTN,
        fg=FG,
        relief="flat",
        command=submit_meeting,
    ).pack(pady=10)
