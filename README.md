# Plann.er

A FastAPI backend for trip planning, built with Clean Architecture. Plann.er lets you create trips, invite participants, confirm attendance, and organize activities and useful links around each trip.

## Features

- **Trip management** - Create trips, fetch trip details, and confirm trips.
- **Participant invitations** - Add invitees by email and confirm participation.
- **Activities** - Schedule activities within the trip date range.
- **Links** - Attach relevant links to a confirmed trip.
- **Email notifications** - Send confirmation emails through background tasks with SMTP.
- **Async persistence** - PostgreSQL storage with SQLAlchemy async sessions and Alembic migrations.

## Tech Stack

- [Python](https://www.python.org/) 3.14+
- [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/)
- [SQLAlchemy](https://www.sqlalchemy.org/) (async) + [asyncpg](https://github.com/MagicStack/asyncpg)
- [PostgreSQL](https://www.postgresql.org/)
- [Alembic](https://alembic.sqlalchemy.org/) for migrations
- [Pydantic](https://docs.pydantic.dev/) / pydantic-settings for validation and config
- [pytest](https://docs.pytest.org/) + pytest-asyncio + httpx for tests

## Architecture

The project follows a Clean Architecture layout:

```text
app/
├── domain/              # Entities, value objects, exceptions, ports
│   └── ports/           # Input ports (use cases) and output ports (repos, UoW, notifications)
├── application/         # Use cases and DTOs
├── adapters/
│   ├── inbound/         # FastAPI routes, schemas, dependency wiring
│   └── outbound/        # SQLAlchemy models/repositories/mappers, email adapters
└── infrastructure/      # Settings, database engine/session, unit of work
```

Key patterns used in the codebase:

- **Ports and adapters** to keep domain/application logic independent from frameworks.
- **Unit of Work** (`SqlAlchemyUnitOfWork`) for transaction boundaries.
- **Repository pattern** with SQLAlchemy implementations behind domain ports.
- **Mappers** between domain entities and persistence models.

## Getting Started

### Prerequisites

- Python 3.14+ (the Dev Container uses Python 3.14)
- PostgreSQL 17+ (or Docker)
- `pip`

### Option 1: Dev Container (recommended)

The repository includes a Dev Container configuration with the app and two PostgreSQL services:

| Service | Purpose | Internal Port | Host Port |
| --- | --- | --- | ---: |
| `app` | Development container | - | - |
| `db` | Development database | 5432 | 5434 |
| `db-test` | Test database | 5432 | 5433 |

1. Open the repository in VS Code Dev Containers.
2. Wait for the container to build and start.
3. Install dependencies and configure environment variables.

You can also start the services manually:

```bash
docker compose -f .devcontainer/docker-compose.yml up -d
```

### Option 2: Local setup

1. Clone the repository and create a virtual environment:

```bash
git clone <repository-url>
cd plann.er
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root.

## Configuration

The application reads configuration from `.env` via `pydantic-settings`. Example:

```env
APP_HOST=localhost
APP_PORT=8000
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/planner
TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@db-test:5432/planner_test
API_PREFIX=/api
OWNER_NAME=Your Name
EMAIL_USERNAME=your-smtp-username
EMAIL_PASSWORD=your-smtp-password
```

> [!IMPORTANT]
> Do not commit real credentials. The SMTP adapter is currently configured for Ethereal test SMTP (`smtp.ethereal.email:587`).

## Database Migrations

The application does **not** create tables automatically. Apply Alembic migrations before starting the API:

```bash
alembic upgrade head
```

To create a new migration after model changes:

```bash
alembic revision --autogenerate -m "description"
```

> [!NOTE]
> Run Alembic commands from the repository root. Autogeneration depends on models imported in `alembic/env.py`.

## Running the Application

Start the FastAPI server after configuring the database and applying migrations:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:

- API base: `http://localhost:8000/api`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Overview

All routes are prefixed with `/api/trips`.

| Method | Path | Description | Status |
| --- | --- | --- | ---: |
| `POST` | `/api/trips` | Create a new trip | 201 |
| `GET` | `/api/trips/{trip_id}` | Get trip details | 200 |
| `POST` | `/api/trips/{trip_id}/confirm` | Confirm a trip | 204 |
| `POST` | `/api/trips/{trip_id}/links` | Add a link to a confirmed trip | 201 |
| `POST` | `/api/trips/{trip_id}/activities` | Add an activity to a confirmed trip | 201 |
| `POST` | `/api/trips/{trip_id}/emails_to_invite` | Add an invitee email | 201 |
| `POST` | `/api/trips/{trip_id}/emails_to_invite/{email_to_invite_id}/confirm` | Confirm participant attendance | 204 |
| `GET` | `/api/trips/{trip_id}/emails_to_invite` | List invited emails | 200 |
| `GET` | `/api/trips/{trip_id}/activities` | List trip activities | 200 |

### Example: Create a trip

```bash
curl -X POST "http://localhost:8000/api/trips" \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Florianópolis, SC",
    "start_date": "2026-12-20",
    "end_date": "2026-12-27",
    "owner_name": "Jane Doe",
    "owner_email": "jane@example.com",
    "emails_to_invite": [
      { "email_to_invite": "guest@example.com" }
    ]
  }'
```

## Testing

The test suite uses `pytest` with async support. The default test configuration includes a session-scoped database setup fixture, so the test database must be reachable.

```bash
# Run all tests
pytest

# Run a specific test file
pytest tests/application/use_cases/test_create_trip_use_case.py

# Run with coverage
pytest --cov=app
```

> [!IMPORTANT]
> `pytest` expects `TEST_DATABASE_URL` to point to a running PostgreSQL instance. In the Dev Container setup, this is the `db-test` service.

## Project Structure

```text
.
├── alembic/                 # Migration environment and versions
├── app/
│   ├── adapters/            # Inbound API and outbound DB/email adapters
│   ├── application/         # Use cases and DTOs
│   ├── domain/              # Entities, value objects, exceptions, ports
│   ├── infrastructure/      # Config, DB session, unit of work
│   └── main.py              # FastAPI application entrypoint
├── tests/                   # Application/use case tests
├── .devcontainer/           # Dev Container and Docker Compose setup
├── alembic.ini
├── pytest.ini
└── requirements.txt
```
