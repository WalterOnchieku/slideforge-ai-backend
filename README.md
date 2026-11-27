# SlideForge AI

**AI-powered presentation generation platform**

SlideForge AI is a web-based application for creating professional, editable PowerPoint presentations using artificial intelligence.

Users can describe a presentation, upload supporting documents, optionally conduct web research, generate structured slide content, edit their presentations in the browser, and export the final result as PowerPoint or PDF.

---

## Project Status

**Current phase:** Backend development  
**Current milestone:** B0 — Repository and Environment Setup  
**Implementation status:** Initial setup

The project is being developed incrementally, with architecture, implementation milestones, and acceptance criteria documented in:

`slideforge_ai_backend_development_plan.md`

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
- Pydantic
- SQLAlchemy 2.x
- PostgreSQL
- Alembic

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

### Infrastructure

- Docker
- Docker Compose
- Local filesystem storage during development
- S3-compatible object storage for production

Technology choices may evolve as implementation progresses.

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

---

## Repository Structure

```text
slideforge-ai/
│
├── apps/
│   ├── api/
│   │   ├── app/
│   │   ├── migrations/
│   │   ├── tests/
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
├── .env.example
├── .gitignore
├── docker-compose.yml
└── README.md
```

Directories will be introduced progressively as their corresponding milestones begin.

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

### 1. Clone or initialize the repository

```bash
git clone <repository-url>
cd slideforge-ai
```

If developing from a newly initialized local repository, navigate to its root directory instead.

### 2. Create the Python virtual environment

```bash
cd apps/api

python3.12 -m venv .venv

source .venv/bin/activate

python -m pip install --upgrade pip
```

### 3. Install initial backend dependencies

```bash
pip install fastapi uvicorn
pip install pydantic pydantic-settings
pip install sqlalchemy psycopg
pip install alembic
pip install redis celery
pip install python-multipart httpx email-validator
pip install pytest pytest-asyncio ruff
```

Dependencies will be refined and pinned as development progresses.

### 4. Configure environment variables

From the repository root:

```bash
cp .env.example .env
```

Update `.env` with the appropriate local database credentials, ports, and secrets.

Never commit `.env`.

### 5. Start infrastructure

Docker Compose configuration will be added during the infrastructure setup milestone.

Once available, the development environment will be started using:

```bash
docker compose up -d
```

---

## Development Commands

Run the FastAPI application from `apps/api`:

```bash
uvicorn app.main:app --reload
```

Run tests:

```bash
pytest
```

Run linting:

```bash
ruff check .
```

Check formatting:

```bash
ruff format --check .
```

These commands will become fully usable as the corresponding application components are implemented.

---

## Development Roadmap

| Milestone | Description | Status |
|---|---|---|
| B0 | Repository and environment setup | In progress |
| B1 | FastAPI foundation | Pending |
| B2 | Database foundation | Pending |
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
