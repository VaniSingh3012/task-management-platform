# Task Management & Collaboration Platform (Trello Clone)

Project #66 — HCLTech Career Shaper Programme

Full-stack Kanban board: FastAPI backend, React (Vite) frontend, drag-and-drop
columns, task assignment, priority, deadline/overdue alerts, per-task activity log.
Seeded from the project's own `dataset_cleaned.csv` so the demo isn't empty data.

## Stack

- Backend: FastAPI + SQLAlchemy + SQLite (swap the `DATABASE_URL` in
  `backend/database.py` for a Postgres URL if your mentor wants Postgres —
  no other code changes needed, SQLAlchemy abstracts it)
- Frontend: React + Vite + `@hello-pangea/dnd` (maintained fork of
  react-beautiful-dnd) + axios

## Run it

### 1. Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate   # optional but recommended
pip install -r requirements.txt
python3 seed.py          # one-time: loads dataset_cleaned.csv into trello.db
uvicorn main:app --reload --port 8000
```

Backend runs at http://localhost:8000 — docs at http://localhost:8000/docs (FastAPI
auto-generates these, good to show in your demo/viva).

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at http://localhost:5173 and proxies `/api/*` to the backend
(see `vite.config.js`).

## What satisfies the brief

| Brief requirement | Where |
|---|---|
| Full-stack project management tool | FastAPI + React, this folder |
| Drag-and-drop boards | `@hello-pangea/dnd` in `App.jsx` / `TaskCard.jsx` |
| Task assignment | Assignee dropdown in `TaskDetail.jsx` / `NewTaskModal.jsx` |
| Deadline alerts | `is_overdue` computed server-side in `main.py`, shown as red cards + "(overdue)" label + `/api/tasks/overdue` endpoint + overdue counter in the top bar |
| Activity log | `Activity` model, logged on create/status-change/reassign/priority-change, shown per-task and as a global feed sidebar |
| Uses the provided dataset | `seed.py` loads `dataset_cleaned.csv` (see `../dataset_cleaned.csv`, produced by the EDA notebook) |

## Notes for your report

- Dates in the seeded demo are shifted forward from the original dataset
  (which was dated 2024) so the overdue/upcoming logic is meaningful against
  today's date — mention this as a deliberate choice if asked, not a bug.
- The original dataset had real data-quality issues (documented in the EDA
  notebook): ~48% of rows had `due_date` before `created_date`, ~59% had a
  status/completion mismatch. These were cleaned/flagged, not silently
  dropped — worth a paragraph in your report's "Challenges Faced" section.
