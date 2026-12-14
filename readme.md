# AdPilot
Turn advertising data into smarter decisions.

An advertising intelligence platform: CSV import, campaign analytics,
automatic problem detection, AI insights, budget simulation and reports.

## Local setup
1. `cp .env.example .env` and set a password.
2. `docker compose up -d`  (PostgreSQL on port 5433)
3. Backend: `cd backend && python -m venv .venv`, activate it,
   `pip install -r requirements.txt`, then
   `uvicorn app.main:app --reload --port 8000`
4. Frontend: `cd frontend && npm install && npm run dev`

API docs: http://localhost:8000/docs
App: http://localhost:5173

## Status
Day 1 of 12: project foundation.