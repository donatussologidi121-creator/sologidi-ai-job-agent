# Codex Build Task: v5 AI Application Engine

Work from issue #1 on the `development` branch.

## Starting point

Import the currently working local v4 project into this repository before feature development. Preserve its Docker Compose stack, FastAPI backend, React frontend, PostgreSQL database, Redis service and Greenhouse job discovery.

## Required implementation

1. Structured AI match analysis with fit score, recommendation, strengths, gaps, ATS keywords, sponsorship risk and rationale.
2. Tailored ATS CV generation in DOCX using only facts from the verified master career profile.
3. Tailored cover letter generation in DOCX.
4. Recruiter email, LinkedIn message and short introduction generation.
5. Application preparation workflow with `draft`, `ready_for_review`, `approved`, `submitted`, `interview`, `offer`, `rejected` and `withdrawn` states.
6. Frontend job detail, analysis, document preview/download and approval screens.
7. Backend document download endpoints and secure path handling.
8. Tests covering duplicate discovery, match parsing, profile safeguards, document generation and application state transitions.
9. Clear README setup instructions and database migrations.

## Safety requirement

Never automatically submit an application. The browser automation layer must stop before the final submission action and require explicit user approval.

## Completion standard

Run the complete stack and tests, fix failures, then open a pull request from `development` to `main` describing implemented features, tests and remaining limitations.
