# Missari's Work — Daily Task Board

<p align="center">
  <img src="frontend/logo.png" alt="Missari's Work logo" width="140" style="border-radius:28px; box-shadow:0 12px 40px rgba(0,0,0,0.35);" />
</p>

<p align="center">
  <strong>A daily task board with voice notes and project spaces.</strong>
</p>

A monolithic to-do and project journal app. The backend is Python Flask with SQLite. The frontend is Vue.js. Everything runs on one server at `http://localhost:5000`.

## Features

- Daily task board with 7-day view, priorities, inline edit, and done toggle.
- Voice notes: record, play in an audio player, and delete. Multiple voice notes per task.
- Task descriptions.
- Projects: create project folders and store readable text entries and hearable voice notes.
- Search tasks.

## Requirements

- Python 3.10+
- Node.js 18+ (only needed to rebuild the frontend)

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

The frontend is already built in `frontend/dist`. To rebuild it:

```bash
cd frontend
npm install
npm run build
cd ..
```

## Run

```bash
source venv/bin/activate
python app.py
```

Then open http://localhost:5000 in your browser.

Or use the launcher:

```bash
./launch.sh
```

## Project structure

```
app.py            Flask backend + API + static serving
frontend/         Vue.js frontend (Vite)
frontend/dist/    Built frontend served by Flask
venv/             Python virtual environment (not committed)
tasks.db          SQLite database (created on first run)
uploads/          Stored voice notes (created on first run)
launch.sh         Desktop launcher
```

## License

MIT
```