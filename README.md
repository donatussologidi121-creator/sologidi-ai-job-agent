# Sologidi AI Job Agent Platform

Production-style foundation for an AI-assisted job discovery, matching, document generation, approval and application tracking platform.

## Included

- FastAPI backend
- PostgreSQL-ready SQLAlchemy models
- JWT authentication foundation
- Background worker structure
- AI job-fit analysis
- Human approval workflow
- Job-source adapter interface
- React + Vite frontend
- Docker Compose
- Local SQLite fallback
- Personalised career profile for Sologidi
- API documentation
- Seed data
- Security defaults

## Quick start with Docker

1. Copy `.env.example` to `.env`
2. Add your new OpenAI API key
3. Run:

```bash
docker compose up --build
```

4. Open:
   - Frontend: http://localhost:5173
   - API docs: http://localhost:8000/docs

## Local backend

```bash
cd backend
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env
uvicorn app.main:app --reload
```

## Local frontend

```bash
cd frontend
npm install
npm run dev
```

## Important

The platform prepares applications but does not submit them automatically. Final submission always requires human approval.
