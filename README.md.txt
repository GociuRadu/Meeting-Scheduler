# Meeting Scheduler

Desktop application for managing meetings using Python, Tkinter, and PostgreSQL, with full support for iCalendar (.ics) import, export, and weekly calendar visualization.

## Features
- Add persons
- Create meetings with multiple participants
- Conflict detection per participant
- Weekly calendar view with minute-accurate placement
- Import meetings from `.ics`
- Export meetings to `.ics`

## Technologies
- Python 3
- Tkinter (GUI)
- PostgreSQL
- psycopg2
- python-dotenv
- iCalendar (.ics)

## Database Schema
- `persons(person_id, full_name, email)`
- `meetings(meeting_id, title, start_time, end_time)`
- `meeting_participants(meeting_id, person_id)`

One meeting with N participants creates N rows in `meeting_participants`.

## Project Structure

meeting_scheduler/
db/
connection.py
db_utils.py
init_db.py
services/
meeting_service.py
ics_service.py
create_person.py
validators.py
ui/
main_window.py
add_meeting_window.py
calendar_view_window.py
main.py


## ICS Flow
- DB → ICS: `export_meetings_to_ics`
- ICS → DB: `parse_ics_file` → `import_ics_into_db`
- ICS → Calendar preview: parsed as `IcsEvent`, no DB insert

## How to Run
```bash
python -m venv .venv
source .venv/bin/activate      # Linux / macOS
.venv\Scripts\activate         # Windows
pip install -r requirements.txt
python -m meeting_scheduler.main

DB_NAME=meetingscheduler
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
