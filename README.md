# Football Intelligence Platform

A production-style football analytics and live data platform inspired by Sofascore, FotMob, FBref, and modern sports intelligence dashboards.

## Stack

- Frontend: React, Vite, Tailwind CSS, Recharts, Framer Motion, Zustand
- Backend: FastAPI, WebSockets, Pydantic
- Data layer: PostgreSQL and Redis via Docker Compose
- DevOps: Docker Compose baseline, GitHub Actions CI

## Project Structure

```text
apps/
  api/       FastAPI backend and live websocket feed
  web/       React dashboard frontend
infra/
  postgres/ Database bootstrap scripts
.github/
  workflows/ CI pipeline
```

## Quick Start

This machine currently does not have Node.js or Python installed directly, so Docker is the easiest path.

```powershell
docker compose up --build
```

Then open:

- Frontend: http://localhost:5173
- API docs: http://localhost:8001/docs
- Health: http://localhost:8001/health

## Real-Time Data

The app is wired for API-Football. Add a provider key to a local `.env` file:

```powershell
API_FOOTBALL_KEY=your_key_here
FOOTBALL_SEASON=2025
```

Then restart:

```powershell
docker compose up -d --build api web
```

Check the current data mode at:

- http://localhost:8001/data/status

## MVP Modules Included

- Live Match Center with score, timeline, tactical metrics, xG and stream-ready state
- League standings and trending fixtures
- Club dashboard preview with form, KPIs and squad leaders
- Player analytics preview with radar and contribution trends
- AI prediction cards powered by backend mock model output
- FastAPI endpoints for matches, clubs, players, standings, predictions and websocket live updates

## Next Build Steps

1. Add PostgreSQL persistence with SQLAlchemy/Alembic models.
2. Replace seeded data with API-Football or SportMonks ingestion jobs.
3. Implement JWT auth and Google OAuth.
4. Add Redis pub/sub for live events.
5. Train the first prediction baseline from historical fixtures.
