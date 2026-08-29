
cd backend
python -m venv .venv


# Money Movement

A full-stack money movement application (transfers, requests, transactions) built with FastAPI + MySQL on the backend and React + TypeScript on the frontend.

## Structure
- `backend/` - FastAPI app, SQLAlchemy models, Alembic migrations, tests
- `frontend/` - React + Vite + TypeScript client

## Quick start
```bash
docker compose up --build
```

Backend: http://localhost:8000/docs
Frontend: http://localhost:5173
