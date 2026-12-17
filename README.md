# Navora

Navora is a delivery management platform intended for multi-vehicle route optimization. Phase 1 covers local infrastructure, API health checks, migrations and a connectivity page. Delivery models, maps, spatial indexing, tracking, WebSockets and optimization algorithms are future work.

## Architecture

React and TypeScript run in Vite. The page sends a REST request through Axios to FastAPI. A single backend application separates routing, Pydantic Settings and synchronous SQLAlchemy sessions. Psycopg 3 connects to PostgreSQL 16 with PostGIS 3.5 in Docker Compose. Alembic uses the same engine and declarative metadata. MapLibre GL, React Router DOM and GeoAlchemy2 are installed for later phases.

```text
.env.example             Compose and API settings
docker-compose.yml       PostgreSQL with persistent storage
Backend/
  app/
    main.py              Application lifecycle and CORS
    api.py               Information and health routes
    config.py            Settings
    database.py          Engine, session dependency and Base
  alembic.ini
  migrations/versions/   Revision history
  tests/test_api.py      Pytest and FastAPI TestClient checks
  requirements.txt
Frontend/
  .env.example
  src/
    main.tsx             React entry point
    App.tsx              Connectivity page
    api.ts               Axios client
    App.css, index.css   Styles
  package.json
  pnpm-lock.yaml
```

## Windows PowerShell setup

Start Docker Desktop with Linux containers. Use Python 3.13, Node.js 22.23 and pnpm or compatible versions. Start each terminal in the repository root.

### First setup only

Skip existing environments and installed dependencies. For a fresh checkout run

```powershell
Copy-Item .env.example .env -NoClobber
Copy-Item Frontend/.env.example Frontend/.env.local -NoClobber
py -3.13 -m venv Backend/.venv
.\Backend\.venv\Scripts\python.exe -m pip install -r Backend/requirements.txt
pnpm.cmd --dir Frontend install --frozen-lockfile
```

Edit the root .env before starting Compose. Replace both occurrences of replace_me with the same password. Use a URL-encoded password in DATABASE_URL. An existing database volume retains its original password even when the file changes. Keep local environment files private.

| Setting | Purpose |
| --- | --- |
| POSTGRES_PASSWORD | Compose initialization password for navora_user |
| DATABASE_URL | SQLAlchemy postgresql+psycopg URL for navora on 127.0.0.1 port 5433 |
| APP_NAME | FastAPI title and root service name |
| ENVIRONMENT | Runtime environment label, defaults to development |
| CORS_ORIGINS | JSON array of allowed origins, including localhost and 127.0.0.1 on port 5173 |
| VITE_API_URL | Public API base URL in Frontend/.env.local, defaults to http://localhost:8001 |

Process variables override file settings. Restart the affected service after edits. Vite embeds public variables at build time. Never put secrets in VITE_ variables.

### Terminal 1 - database and backend

```powershell
docker compose config --quiet
docker compose up -d --wait postgres
docker compose ps
Set-Location Backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001
```

### Terminal 2 - frontend

```powershell
Set-Location Frontend
pnpm.cmd dev --port 5173 --strictPort
```

| Address | Expected behavior |
| --- | --- |
| http://localhost:5173 | Checks readiness on load and offers retry on failure |
| http://localhost:8001/ | Service name and running status |
| http://localhost:8001/docs | Swagger UI |
| http://localhost:8001/health | Liveness independent of database |
| http://localhost:8001/health/ready | HTTP 200 when PostGIS responds, generic 503 on database or extension failure |
| 127.0.0.1:5433 | PostgreSQL mapped to container port 5432 |

Stop the development servers with Ctrl+C. Run `docker compose stop postgres` from the root to stop the database while keeping its data.

## Verification and migrations

With PostgreSQL running, use a third terminal from the root. The readiness and PostGIS tests require the live database. Failure tests simulate SQLAlchemy exceptions.

```powershell
docker compose exec -T postgres psql -U navora_user -d navora -c "SELECT version(), postgis_lib_version()"
Set-Location Backend
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m alembic current
.\.venv\Scripts\python.exe -m alembic check
Set-Location ../Frontend
pnpm.cmd exec tsc -b
pnpm.cmd lint
pnpm.cmd build
```

Phase 1 has no domain revisions. An empty current revision is expected. Alembic targets public and skips the PostGIS spatial_ref_sys table. For future model changes, import models into the migration environment so Base.metadata includes them. From Backend generate a revision, review its upgrade and downgrade operations, then apply it.

```powershell
.\.venv\Scripts\python.exe -m alembic revision --autogenerate -m "describe change"
.\.venv\Scripts\python.exe -m alembic upgrade head
```
