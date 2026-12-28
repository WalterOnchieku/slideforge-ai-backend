# SlideForge AI

**AI-powered presentation generation platform**

SlideForge AI is a web-based application for creating professional, editable PowerPoint presentations using artificial intelligence.

Users can describe a presentation, upload supporting documents, optionally conduct web research, generate structured slide content, edit their presentations in the browser, and export the final result as PowerPoint or PDF.

---

## Project Status

**Current phase:** Backend development
**Current milestone:** B2 — Database Foundation
**Implementation status:** B0, B1, and B2 complete. B2 implementation, migration lifecycle, schema verification, and automated checks are complete. PR #3 review and merge remain pending.

The project is being developed incrementally. Architecture, implementation milestones, acceptance criteria, and the development history are maintained in:

`slideforge_ai_backend_development_plan.md`

### Verified implementation

- B0 repository and development environment established.
- B1 FastAPI application, configuration, API versioning, logging, and health-check foundation implemented.
- PostgreSQL 16 running locally through Docker Compose.
- SQLAlchemy asynchronous engine and `asyncpg` driver configured.
- Reusable asynchronous session factory and request-scoped FastAPI database dependency implemented.
- Transaction handling verified, including rollback behavior.
- FastAPI lifespan disposes of the database engine during application shutdown.
- Application and database health endpoints implemented.
- Alembic configured for the asynchronous SQLAlchemy application, using shared declarative metadata and application settings.
- **14 SQLAlchemy domain models** implemented across identity/tenancy, presentations, research/evidence, processing, exports, and usage tracking.
- Initial migration `7996b0cb8196` applied successfully to PostgreSQL.
- Database schema verified: 14 application tables, 92 constraints, and 64 indexes.
- Important integrity rules include case-insensitive user-email uniqueness, workspace membership uniqueness, presentation/version ownership, citation evidence-source exclusivity, and export storage-location pairing.
- SQLAlchemy mappers configure without `SAWarning` warnings.
- **Automated test suite: 13 tests passing.**
- Ruff linting, formatting, and dependency checks passing.

B2 technical implementation and verification are complete. The feature branch PR #3 is awaiting review and approval before B3 begins.

---

## Core Features

The planned platform will support:

- AI-powered presentation generation.
- Custom presentation instructions and audience targeting.
- Document uploads and content extraction.
- Optional web research.
- Editable presentation outlines.
- Structured slide generation.
- Multiple presentation themes and layouts.
- Browser-based presentation editing.
- Speaker notes and source citations.
- PowerPoint export (`.pptx`).
- PDF export.
- Presentation previews.
- Presentation version history.

---

## Technology Stack

### Backend

- Python 3.12+
- FastAPI
- Pydantic v2 and Pydantic Settings
- SQLAlchemy 2.x (asynchronous)
- PostgreSQL 16
- `asyncpg`
- Alembic (configured; initial B2 migration applied)

### AI and Background Processing

- PydanticAI
- Redis
- Celery

### Presentation Rendering

- Node.js
- PptxGenJS
- LibreOffice

### Frontend

- Next.js
- JavaScript
- Tailwind CSS
- Motion

### Infrastructure and Quality

- Docker
- Docker Compose
- Local filesystem storage during development
- S3-compatible object storage for production
- pytest
- Ruff

Technology choices may evolve as implementation progresses. Dependencies are pinned in the API requirements files.

---

## Architecture Overview

The application follows a modular monolith architecture for its primary backend, supported by separate background workers and a presentation rendering service.

```text
Next.js Frontend
       |
       v
FastAPI Backend
       |
       +------ PostgreSQL
       |
       +------ Redis
       |
       +------ Object Storage
       |
       v
Celery Workers
       |
       +------ Document Processing
       |
       +------ Web Research
       |
       +------ AI Generation
       |
       v
Presentation Specification
       |
       v
Node.js Renderer
       |
       +------ PowerPoint (.pptx)
       |
       +------ PDF
       |
       +------ Slide Previews
```

The presentation specification will be the source of truth for generated presentations. Both the browser editor and rendering service will operate against this structured representation.

The primary API uses an asynchronous SQLAlchemy database layer. Request-scoped sessions are supplied through a FastAPI dependency. Transaction boundaries are controlled by the service layer rather than automatically committing at the end of every request.

---

## Repository Structure

The target monorepo structure is:

```text
slideforge-ai/
│
├── apps/
│   ├── api/
│   │   ├── app/
│   │   │   ├── api/
│   │   │   ├── core/
│   │   │   └── db/
│   │   ├── tests/
│   │   │   ├── unit/
│   │   │   └── integration/
│   │   ├── requirements/
│   │   └── Dockerfile
│   │
│   └── renderer/
│
├── workers/
│   └── ai/
│
├── packages/
│   └── presentation-spec/
│
├── infrastructure/
│   └── docker/
│
├── docs/
│   ├── architecture/
│   ├── api/
│   └── decisions/
│
├── migrations/                     # Alembic migrations
├── alembic.ini
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

Directories will be introduced progressively as their corresponding milestones begin. The actual current API layout is documented in the living backend development plan.

---

## Development Requirements

Install the following tools:

- Python 3.12+
- Docker Engine
- Docker Compose
- Node.js LTS
- npm
- Git

Verify the installations:

```bash
python3.12 --version
docker --version
docker compose version
node --version
npm --version
git --version
```

---

## Local Development Setup

The current backend workspace is located at:

```text
~/saas/slideforge_ai/backend
```

### 1. Activate the existing virtual environment

```bash
cd ~/saas/slideforge_ai/backend
source venv/bin/activate
```

### 2. Install backend dependencies

Development dependencies are managed through requirement files:

```bash
pip install -r apps/api/requirements/development.txt
pip check
```

The dependency files are organized as follows:

- `base.txt` — runtime dependencies.
- `development.txt` — base dependencies plus testing and code-quality tools.
- `production.txt` — production runtime dependencies.

### 3. Configure environment variables

The backend uses a root `.env` file and a corresponding `.env.example`.

Keep real credentials in `.env`. Never commit `.env` or paste secrets into issue reports or logs.

### 4. Start PostgreSQL

From the backend root:

```bash
docker compose up -d db
docker compose ps
```

The current local PostgreSQL service uses host port `5434` and container port `5432`. Database credentials are defined in the local environment file; do not place real credentials in this README.

Do not remove Docker volumes or reset the database as a routine troubleshooting step.

---

## Running the API

Run these commands from the backend root with the virtual environment activated:

```bash
cd ~/saas/slideforge_ai/backend

PYTHONPATH=apps/api uvicorn app.main:app --reload
```

The API exposes:

| Endpoint | Purpose |
|---|---|
| `GET /` | Basic application status |
| `GET /api/v1/` | API version availability |
| `GET /health` | Application process health |
| `GET /health/database` | PostgreSQL connectivity check |
| `GET /openapi.json` | OpenAPI schema |

The database health endpoint executes a lightweight query and returns HTTP 503 when the database is unavailable. Redis readiness is not yet implemented because Redis integration belongs to a later milestone.

---

## Testing and Code Quality

Run the full test suite from the backend root:

```bash
pytest -v
```

Run the health-check tests independently:

```bash
pytest -v apps/api/tests/integration/test_health.py
```

Run Ruff linting and formatting checks:

```bash
ruff check apps/api/app/ apps/api/tests/
ruff format --check apps/api/app/ apps/api/tests/
```

**Latest verified result:** 13 tests passed. Ruff lint and formatting checks also passed at the latest verification checkpoint.

Run these checks again after making changes. A previous passing result does not guarantee that subsequent changes remain valid.

---

## Development Roadmap

| Milestone | Description | Status |
|---|---|---|
| B0 | Repository and environment setup | Complete |
| B1 | FastAPI foundation | Complete |
| B2 | Database foundation | Complete — implementation and migration lifecycle verified; PR review pending |
| B3 | Authentication and workspaces | Pending |
| B4 | Presentation management and versioning | Pending |
| B5 | File storage and uploads | Pending |
| B6 | Document extraction | Pending |
| B7 | Research subsystem | Pending |
| B8 | Presentation specification | Pending |
| B9 | AI generation pipeline | Pending |
| B10 | Background jobs and progress | Pending |
| B11 | Renderer and exports | Pending |
| B12 | Slide editing API | Pending |
| B13 | Hardening and deployment | Pending |

### B2 implementation completed

- Configured Alembic to use the application's asynchronous database settings and shared SQLAlchemy metadata.
- Implemented 14 domain models: `User`, `Workspace`, `WorkspaceMember`, `WorkspaceInvitation`, `Theme`, `Presentation`, `PresentationVersion`, `Slide`, `SourceDocument`, `ResearchSource`, `SlideCitation`, `GenerationJob`, `Export`, and `UsageEvent`.
- Generated and reviewed the initial migration: `7996b0cb8196_b2_initial_database_schema.py`.
- Applied the migration successfully. `alembic current` reports `7996b0cb8196 (head)`.
- `alembic check` reports no new upgrade operations.
- Verified 14 application tables, 92 constraints, and 64 indexes in PostgreSQL.
- Verified composite foreign keys that ensure presentation versions belong to their parent presentation, including the current-version relationship.
- Verified case-insensitive user email uniqueness and source/evidence, storage, and workspace integrity constraints.
- Mapper configuration succeeds with SQLAlchemy warnings treated as errors.

### B2 verification and handover

- Tested migration upgrade, downgrade to base, and re-upgrade against the isolated PostgreSQL database `slideforge_migration_test`.
- Confirmed revision `7996b0cb8196` at head and all 14 application tables restored after re-upgrade.
- Confirmed `alembic check` reports no new upgrade operations.
- Confirmed Ruff linting, formatting, all 13 automated tests, and `pip check` pass.
- The normal development database and Docker volume were not reset or modified by the lifecycle test.

B2 technical acceptance is complete. PR #3 review and merge remain pending. Begin B3 after the B2 pull request has been reviewed and merged.

---

## Engineering Principles

1. Architecture before implementation.
2. Small, testable development batches.
3. Clear separation between business logic and infrastructure.
4. Structured AI outputs rather than unvalidated generated content.
5. Presentation rendering independent of AI generation.
6. Secure file handling and resource authorization.
7. Reliable background job processing.
8. Automated testing throughout development.
9. Versioned API and presentation contracts.
10. Prefer free and self-hostable development tools where practical.

---

## Documentation

The main implementation reference is:

`slideforge_ai_backend_development_plan.md`

It contains:

- Detailed backend architecture.
- Database design direction.
- API development milestones.
- AI generation workflow.
- Document processing strategy.
- Renderer integration.
- Testing and security requirements.
- Acceptance criteria.
- Architecture decision log.
- Development session log.

All significant implementation changes and architectural decisions should be reflected in that document.

---

## License

License to be determined.
