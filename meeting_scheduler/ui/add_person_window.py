"""
Person creation window.

Provides a GUI for adding a new person with input validation.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from ..services.create_person import add_person


BG_COLOR = "#121212"
FG_COLOR = "#ffffff"
ENTRY_BG = "#1e1e1e"
BUTTON_BG = "#2a2a2a"
BUTTON_ACTIVE_BG = "#3a3a3a"
FONT_MAIN = ("Segoe UI", 11)


def add_person_window() -> None:
    """
    Open the Add Person window.
    """
    win = tk.Toplevel()
    win.title("Add Person")
    win.geometry("520x360")
    win.configure(bg=BG_COLOR)
    win.resizable(False, False)

    frame = tk.Frame(win, bg=BG_COLOR)
    frame.pack(fill="both", expand=True, padx=24, pady=24)

    tk.Label(
        frame,
        text="Add new person",
        bg=BG_COLOR,
        fg=FG_COLOR,
        font=("Segoe UI", 16, "bold"),
    ).pack(pady=(0, 18))

    tk.Label(frame, text="Full name", bg=BG_COLOR, fg=FG_COLOR, font=FONT_MAIN).pack(anchor="w")
    name_entry = tk.Entry(
        frame, bg=ENTRY_BG, fg=FG_COLOR, insertbackground=FG_COLOR,
        relief="flat", font=FONT_MAIN
    )
    name_entry.pack(fill="x", pady=(6, 14), ipady=7)

    tk.Label(frame, text="Email", bg=BG_COLOR, fg=FG_COLOR, font=FONT_MAIN).pack(anchor="w")
    email_entry = tk.Entry(
        frame, bg=ENTRY_BG, fg=FG_COLOR, insertbackground=FG_COLOR,
        relief="flat", font=FONT_MAIN
    )
    email_entry.pack(fill="x", pady=(6, 18), ipady=7)

    def submit_person() -> None:
        """
        Validate input and add the person.
        """
        try:
            add_person(name_entry.get(), email_entry.get())
            messagebox.showinfo("Success", "Person added successfully.")
            name_entry.delete(0, tk.END)
            email_entry.delete(0, tk.END)
        except (ValueError, RuntimeError) as exc:
            messagebox.showerror("Error", str(exc))

    tk.Button(
        frame,
        text="Add person",
        command=submit_person,
        bg=BUTTON_BG,
        fg=FG_COLOR,
        activebackground=BUTTON_ACTIVE_BG,
        activeforeground=FG_COLOR,
        relief="flat",
        font=FONT_MAIN,
        cursor="hand2",
        padx=12,
        pady=10,
    ).pack(fill="x")
