# Sologidi AI Job Agent v5

AI-assisted job discovery, structured matching, fact-constrained application preparation, human review, and application tracking.

## Safety guarantees

- The platform never submits an application automatically.
- The UI stops at preparation and approval; submission happens manually on the employer's website.
- CVs, cover letters, and outreach copy are assembled only from the verified master career profile.
- Structured AI match output is schema-validated before it is stored.
- Generated document downloads are restricted to the configured generated-document directory.

## Stack

- FastAPI, SQLAlchemy, Alembic, PostgreSQL, Redis, and RQ
- React 18 and Vite
- Docker Compose
- OpenAI Responses API for structured job matching
- Greenhouse public job-board discovery
- `python-docx` for CV and cover-letter generation

## Features

- Live Greenhouse discovery with duplicate URL protection
- Fit score, recommendation, strengths, gaps, ATS keywords, sponsorship risk, and rationale
- Tailored DOCX CV and cover letter using verified facts only
- Recruiter email, LinkedIn message, and short introduction
- Review and approval UI with secure document downloads
- Enforced `draft`, `ready_for_review`, `approved`, `submitted`, `interview`, `offer`, `rejected`, and `withdrawn` transitions
- Authenticated multi-user APIs and an optional local single-user dashboard

## Docker setup

1. Copy `.env.example` to `.env` and replace every placeholder secret.
2. Add an OpenAI API key to enable live AI matching. Without one, analysis returns a safe `configuration_required` result.
3. Start the stack:

```bash
docker compose up --build
```

Open the dashboard at <http://localhost:5173> and API documentation at <http://localhost:8000/docs>.

The backend runs `alembic upgrade head` before starting. PostgreSQL and Redis remain on the private Compose network rather than exposing database ports to the host.

## Local development and checks

```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements-dev.txt
npm install --prefix frontend

PYTHONPATH=backend backend/.venv/bin/pytest -q backend/tests
backend/.venv/bin/ruff check backend
backend/.venv/bin/ruff format --check backend
npm run build --prefix frontend
```

Run migrations locally with:

```bash
PYTHONPATH=backend backend/.venv/bin/alembic upgrade head
```

## Verified profile

Local mode seeds `backend/data/master_profile.json`. Review and correct that file before generating application materials. Never add claims that cannot be verified.

## Application workflow

Discover a role, analyse it, prepare materials, download and review them, then approve or request changes. After manually submitting on the employer's website, use **Mark submitted** to update tracking. The application contains no automated final-submit action.
