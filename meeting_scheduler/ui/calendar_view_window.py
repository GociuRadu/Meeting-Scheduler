# meeting_scheduler/ui/calendar_view_window.py
"""
Calendar view window.

Renders a weekly calendar grid with minute-accurate positioning.
Meeting rectangles are:
- placed EXACTLY based on start/end minutes
- dynamically expanded in height to fully fit text
- grid height auto-expands if needed so nothing overlaps or clips
"""

from __future__ import annotations

import tkinter as tk
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from ..services.meeting_service import get_meetings_in_interval
from ..services.ics_service import IcsEvent


BG = "#121212"
FG = "#ffffff"

GRID_BG_1 = "#242424"
GRID_BG_2 = "#1f1f1f"
LINE = "#3a3a3a"

EVENT_BG = "#3a3a8a"
HEADER_BG = "#1e1e1e"

START_HOUR = 7
END_HOUR = 22

TIME_COL_WIDTH = 80
DAY_WIDTH = 160
HEADER_HEIGHT = 52

PIXELS_PER_MINUTE = 1.3
MIN_EVENT_HEIGHT = 22


class CalendarView:
    def __init__(self, imported_events: Optional[List[IcsEvent]] = None):
        self.win = tk.Toplevel()
        self.win.title("Calendar")
        self.win.geometry("1200x650")
        self.win.configure(bg=BG)

        self.week_start = self._current_week_start()
        self.imported_events = imported_events

        self._build_controls()
        self._build_canvas()
        self.render()

    def _current_week_start(self) -> datetime:
        now = datetime.now()
        monday = now - timedelta(days=now.weekday())
        return monday.replace(hour=0, minute=0, second=0, microsecond=0)

    def _build_controls(self) -> None:
        bar = tk.Frame(self.win, bg=BG)
        bar.pack(fill="x", padx=10, pady=6)

        tk.Button(bar, text="← Previous", command=self.prev_week, bg=HEADER_BG, fg=FG).pack(side="left")
        tk.Button(bar, text="Next →", command=self.next_week, bg=HEADER_BG, fg=FG).pack(side="left", padx=6)

        self.label = tk.Label(bar, bg=BG, fg=FG)
        self.label.pack(side="left", padx=20)

    def _build_canvas(self) -> None:
        container = tk.Frame(self.win, bg=BG)
        container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(container, bg=BG, highlightthickness=0)
        self.scroll = tk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scroll.set)

        self.scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

    def _visible_bounds(self) -> Tuple[datetime, datetime]:
        start = self.week_start
        end = start + timedelta(days=7)
        return start, end

    def _events_from_import(self, start: datetime, end: datetime) -> List[Dict[str, Any]]:
        out = []
        for ev in self.imported_events or []:
            if ev.end > start and ev.start < end:
                out.append({"title": ev.title, "start": ev.start, "end": ev.end, "participants": []})
        return out

    def _grid_size(self) -> Tuple[int, int]:
        total_minutes = (END_HOUR - START_HOUR) * 60
        height = HEADER_HEIGHT + int(total_minutes * PIXELS_PER_MINUTE) + 40
        width = TIME_COL_WIDTH + 7 * DAY_WIDTH + 2
        return width, height

    def _draw_grid(self, start: datetime) -> None:
        self.canvas.delete("all")
        width, height = self._grid_size()
        self.canvas.configure(scrollregion=(0, 0, width, height))

        # header
        self.canvas.create_rectangle(0, 0, width, HEADER_HEIGHT, fill=BG, outline="")

        for d in range(7):
            day = start + timedelta(days=d)
            x0 = TIME_COL_WIDTH + d * DAY_WIDTH
            x1 = x0 + DAY_WIDTH
            self.canvas.create_rectangle(x0, 0, x1, HEADER_HEIGHT, fill=HEADER_BG, outline=LINE)
            self.canvas.create_text(
                (x0 + x1) / 2,
                HEADER_HEIGHT / 2,
                text=day.strftime("%A\n%d %b"),
                fill=FG,
                font=("Segoe UI", 10, "bold"),
                justify="center",
            )

        # hours
        for h in range(START_HOUR, END_HOUR + 1):
            y = HEADER_HEIGHT + int((h - START_HOUR) * 60 * PIXELS_PER_MINUTE)
            self.canvas.create_text(
                TIME_COL_WIDTH / 2,
                y,
                text=f"{h:02d}:00",
                fill=FG,
                font=("Segoe UI", 10),
                anchor="n",
            )
            self.canvas.create_line(0, y, width, y, fill=LINE)

    def _draw_meeting(self, week_start: datetime, m: Dict[str, Any]) -> None:
        start = m["start"]
        end = m["end"]

        day_idx = (start.date() - week_start.date()).days
        if not 0 <= day_idx < 7:
            return

        start_minutes = start.hour * 60 + start.minute - START_HOUR * 60
        end_minutes = end.hour * 60 + end.minute - START_HOUR * 60

        start_minutes = max(start_minutes, 0)
        end_minutes = min(end_minutes, (END_HOUR - START_HOUR) * 60)
        if end_minutes <= start_minutes:
            return

        x0 = TIME_COL_WIDTH + day_idx * DAY_WIDTH + 6
        x1 = x0 + DAY_WIDTH - 12

        y0 = HEADER_HEIGHT + int(start_minutes * PIXELS_PER_MINUTE)
        base_height = int((end_minutes - start_minutes) * PIXELS_PER_MINUTE)

        participants = m.get("participants", [])
        emails = "\n".join(p.get("email", "") for p in participants if p.get("email"))

        text = f"{m['title']}\n{start.strftime('%H:%M')}–{end.strftime('%H:%M')}"
        if emails:
            text += "\n" + emails

        # estimate required height from text
        lines = text.count("\n") + 1
        text_height = lines * 14 + 10
        height = max(base_height, text_height, MIN_EVENT_HEIGHT)

        y1 = y0 + height

        self.canvas.create_rectangle(x0, y0, x1, y1, fill=EVENT_BG, outline="")
        self.canvas.create_text(
            x0 + 6,
            y0 + 6,
            text=text,
            fill=FG,
            font=("Segoe UI", 9),
            anchor="nw",
            width=(x1 - x0 - 12),
        )

    def render(self) -> None:
        start, end = self._visible_bounds()
        self.label.config(text=f"{start.strftime('%d %b %Y')} → {end.strftime('%d %b %Y')}")

        if self.imported_events is not None:
            meetings = self._events_from_import(start, end)
        else:
            meetings = get_meetings_in_interval(start, end)

        self._draw_grid(start)

        for m in meetings:
            self._draw_meeting(start, m)

    def prev_week(self) -> None:
        self.week_start -= timedelta(days=7)
        self.render()

    def next_week(self) -> None:
        self.week_start += timedelta(days=7)
        self.render()


def calendar_view_window(imported_events: Optional[List[IcsEvent]] = None) -> None:
    CalendarView(imported_events=imported_events)
