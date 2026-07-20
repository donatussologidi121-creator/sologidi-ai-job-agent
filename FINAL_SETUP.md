# Final Greenhouse Live Job Setup

## Upgrade

1. Stop the previous Docker run with `Control + C`.
2. Extract this v4 ZIP.
3. Copy your existing `.env` into the new folder, or copy `.env.example` to `.env`.
4. Keep your new OpenAI API key in `.env`.
5. Run:

```bash
docker compose up --build
```

6. Open:

`http://localhost:5173`

7. Click **Find Live Jobs**.
8. Click **Analyse** beside any vacancy.

## Greenhouse boards

The system checks the comma-separated tokens in:

`GREENHOUSE_BOARD_TOKENS`

Invalid boards are skipped. Add or remove board tokens in `.env`, then restart Docker.

## Scope

This integration uses Greenhouse's public GET job-board endpoints. It does not automatically submit applications. Final submission remains manual.
