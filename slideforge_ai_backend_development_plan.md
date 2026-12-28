# SlideForge AI — Backend Development Plan

**Document type:** Living implementation and technical planning document
**Project:** SlideForge AI
**Version:** 1.3
**Last updated:** 28 December 2026
**Current development focus:** B2 complete — pull request review and handover to B3
**Architecture:** Modular monolith + asynchronous workers + separate rendering service

---

## 1. Project Overview

SlideForge AI is a web-based application that allows users to generate professional, editable PowerPoint presentations using artificial intelligence.

Users should be able to:

1. Describe the presentation they want using a prompt.
2. Specify the target audience, purpose, tone, length, language, and visual style.
3. Upload supporting documents and reference materials.
4. Optionally enable web research to gather additional information.
5. Generate and review a presentation outline.
6. Generate a complete presentation with structured slides.
7. Edit slide content and layouts through a browser-based editor.
8. Preview the presentation.
9. Export it as an editable PowerPoint file (`.pptx`) or PDF.

The application should produce presentations that look professionally designed rather than collections of generic AI-generated bullet points.

### 1.1 Core product principles

- **Quality over quantity:** Prioritize coherent storytelling and professional visual design.
- **Editable output:** Use native PowerPoint text, shapes, tables, and charts wherever practical.
- **Structured generation:** AI produces a structured presentation specification rather than directly manipulating a binary PowerPoint file.
- **Traceable information:** Research claims should be linked to their supporting sources.
- **Separation of concerns:** Content generation, document processing, and presentation rendering are independent responsibilities.
- **Recoverability:** Failed generation or rendering must not destroy previously completed work.
- **Extensibility:** The architecture should support future features without requiring a complete rewrite.

---

# 2. Technology Stack

The following is our proposed initial stack. We should validate individual choices during implementation rather than introducing every dependency immediately.

| Layer | Technology | Responsibility |
|---|---|---|
| API | FastAPI | Backend REST API |
| Language | Python 3.12+ | Backend and AI orchestration |
| Validation | Pydantic v2 | Request validation and data contracts |
| ORM | SQLAlchemy 2.x | Database access |
| Database | PostgreSQL | Persistent application data |
| Migrations | Alembic | Database schema evolution |
| Cache and broker | Redis | Caching and task messaging |
| Background jobs | Celery | Long-running operations |
| AI orchestration | PydanticAI | Structured AI workflows |
| Presentation renderer | Node.js + PptxGenJS | PowerPoint generation |
| Preview conversion | LibreOffice | PPTX-to-PDF conversion |
| File storage | Local storage initially; S3-compatible later | Uploaded files and generated artifacts |
| API progress | Server-Sent Events | Generation progress updates |
| Containers | Docker + Docker Compose | Local development and deployment |
| Testing | pytest | Automated backend tests |
| Code quality | Ruff | Linting and formatting |

### 2.1 Important architectural decision

The backend will not use the AI model to generate PowerPoint files directly.

Instead:

1. The AI generates structured presentation content.
2. The backend validates the content.
3. The renderer converts the structured specification into PowerPoint.
4. LibreOffice converts the PowerPoint into PDF when required.
5. The application stores the generated files and makes them available to the user.

This separation makes it easier to change AI providers, improve slide designs, and debug rendering problems independently.

---

# 3. High-Level Architecture

```text
                         FRONTEND
                      Next.js Application
                             |
                             |
                       FastAPI Backend
                             |
          +------------------+------------------+
          |                  |                  |
          v                  v                  v
      PostgreSQL           Redis          Object Storage
          |                  |
          |                  v
          |             Celery Workers
          |                  |
          |       +----------+-----------+
          |       |          |           |
          |       v          v           v
          |   Document     AI/LLM     Web Research
          |   Processing   Pipeline    Integration
          |       |          |           |
          |       +----------+-----------+
          |                  |
          |                  v
          |          Presentation JSON
          |                  |
          |                  v
          |          Specification Validation
          |                  |
          |                  v
          |          Node.js Renderer
          |             PptxGenJS
          |                  |
          |          +-------+-------+
          |          |               |
          |          v               v
          |       PPTX File       PDF File
          |          |               |
          |          +-------+-------+
          |                  |
          +------------------+
                             |
                             v
                      Generated Assets
                             |
                             v
                     Frontend Preview
```

### 3.1 Backend responsibilities

The backend will manage:

- User registration and authentication.
- Workspaces and authorization.
- Presentation creation and management.
- Document uploads and extraction.
- Research source collection.
- AI generation workflows.
- Presentation specifications.
- Slide editing operations.
- Background jobs and progress reporting.
- Renderer communication.
- Export management.
- Usage tracking and limits.

### 3.2 Architectural boundaries

We will use a modular monolith for the main API.

This means the application will have clearly separated business modules but will initially run as one FastAPI application.

Background workers and the rendering service will run separately because their workloads and operational requirements differ.

We should avoid premature microservices.

---

# 4. Repository Structure

The proposed monorepo structure:

```text
slideforge-ai/
│
├── apps/
│   ├── api/
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   │
│   │   │   ├── core/
│   │   │   │   ├── config.py
│   │   │   │   ├── database.py
│   │   │   │   ├── security.py
│   │   │   │   ├── logging.py
│   │   │   │   ├── exceptions.py
│   │   │   │   └── storage.py
│   │   │   │
│   │   │   ├── api/
│   │   │   │   ├── deps.py
│   │   │   │   └── v1/
│   │   │   │       ├── router.py
│   │   │   │       └── endpoints/
│   │   │   │
│   │   │   ├── models/
│   │   │   ├── schemas/
│   │   │   ├── repositories/
│   │   │   ├── services/
│   │   │   │
│   │   │   ├── modules/
│   │   │   │   ├── auth/
│   │   │   │   ├── users/
│   │   │   │   ├── workspaces/
│   │   │   │   ├── presentations/
│   │   │   │   ├── documents/
│   │   │   │   ├── research/
│   │   │   │   ├── generation/
│   │   │   │   ├── slides/
│   │   │   │   ├── themes/
│   │   │   │   ├── exports/
│   │   │   │   └── jobs/
│   │   │   │
│   │   │   └── workers/
│   │   │
│   │   ├── migrations/
│   │   ├── tests/
│   │   │   ├── unit/
│   │   │   ├── integration/
│   │   │   └── contract/
│   │   ├── scripts/
│   │   ├── requirements/
│   │   ├── alembic.ini
│   │   ├── pyproject.toml
│   │   └── Dockerfile
│   │
│   └── renderer/
│       ├── src/
│       ├── templates/
│       ├── tests/
│       ├── package.json
│       └── Dockerfile
│
├── workers/
│   └── ai/
│
├── packages/
│   └── presentation-spec/
│       ├── schema/
│       ├── examples/
│       └── README.md
│
├── infrastructure/
│   └── docker/
│
├── docs/
│   ├── architecture/
│   ├── api/
│   └── decisions/
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

**Important:** This is the target structure, not a requirement to create every directory immediately. We will introduce modules and files as their implementation milestones begin.

---

# 5. Backend Development Milestones

The backend will be developed in the following order.

| ID | Milestone | Outcome |
|---|---|---|
| B0 | Repository and environment | Working development foundation |
| B1 | FastAPI foundation | Running API with configuration and health checks |
| B2 | Database foundation | PostgreSQL, SQLAlchemy and Alembic |
| B3 | Authentication | Registration, login and authorization |
| B4 | Presentation management | CRUD and versioning |
| B5 | File storage | Upload and storage infrastructure |
| B6 | Document extraction | Extract text and structure from uploaded documents |
| B7 | Research subsystem | Web research and source tracking |
| B8 | Presentation specification | Versioned JSON presentation contract |
| B9 | AI generation | Outline and slide content generation |
| B10 | Background jobs | Celery tasks and live progress |
| B11 | Renderer and exports | PPTX, PDF and preview generation |
| B12 | Slide editing API | Structured slide editing operations |
| B13 | Hardening and deployment | Security, observability and deployment readiness |

We will complete and verify each milestone before moving to the next.

---

# 6. B0 — Repository and Environment Setup

## 6.1 Prerequisites

- Python 3.12+
- Docker
- Docker Compose
- Git
- Node.js LTS for the renderer
- WSL development environment

Check the installed versions:

```bash
python3.12 --version
docker --version
docker compose version
git --version
node --version
npm --version
```

## 6.2 Create the repository

```bash
mkdir -p ~/portfolio/slideforge-ai

cd ~/portfolio/slideforge-ai

git init
```

Create the initial directory structure:

```bash
mkdir -p apps/api/app/core
mkdir -p apps/api/app/api/v1/endpoints
mkdir -p apps/api/app/modules

mkdir -p apps/api/tests/unit
mkdir -p apps/api/tests/integration

mkdir -p infrastructure/docker

mkdir -p docs/architecture
mkdir -p docs/decisions
```

Create the Python virtual environment:

```bash
cd apps/api

python3.12 -m venv .venv

source .venv/bin/activate

python -m pip install --upgrade pip
```

## 6.3 Initial backend dependencies

Install the core dependencies gradually.

```bash
pip install fastapi uvicorn
pip install pydantic pydantic-settings
pip install sqlalchemy psycopg
pip install alembic
pip install redis celery
pip install python-multipart httpx email-validator
```

Authentication dependencies will be selected and installed during B3.

Document-processing and AI dependencies will be introduced during their respective milestones.

Development dependencies:

```bash
pip install pytest pytest-asyncio ruff
```

Once the dependency set stabilizes, pin versions in the project's dependency management files.

## 6.4 Environment configuration

Create:

```text
apps/api/.env
apps/api/.env.example
```

Initial environment variables:

```env
APP_NAME=SlideForge AI
APP_ENV=development
API_V1_PREFIX=/api/v1

SECRET_KEY=replace-with-a-secure-development-secret
ACCESS_TOKEN_EXPIRE_MINUTES=30

DATABASE_URL=postgresql+psycopg://slideforge:password@localhost:5432/slideforge

REDIS_URL=redis://localhost:6379/0

CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

STORAGE_BACKEND=local
LOCAL_STORAGE_PATH=./storage

RENDERER_BASE_URL=http://localhost:3001

MAX_UPLOAD_SIZE_MB=25
```

These are placeholders. We must inspect existing Docker containers and occupied ports before selecting host ports.

Never commit `.env` or real credentials.

The `.env.example` file must contain placeholders only.

## 6.5 B0 acceptance criteria

- [ ] Git repository initialized.
- [ ] Python virtual environment works.
- [ ] Core dependencies installed.
- [ ] Environment files created.
- [ ] `.gitignore` protects secrets and generated files.
- [ ] Initial directory structure created.
- [ ] README created.
- [ ] Development commands documented.

---

# 7. B1 — FastAPI Foundation

## 7.1 Objectives

Create a clean, configurable FastAPI application.

Implement:

- Application factory or clear application entry point.
- Settings management.
- API versioning.
- Health endpoints.
- CORS configuration.
- Central exception handling.
- Structured logging.
- Request ID handling.
- OpenAPI documentation.

## 7.2 Initial application files

```text
app/
├── main.py
├── core/
│   ├── config.py
│   ├── logging.py
│   └── exceptions.py
└── api/
    └── v1/
        └── router.py
```

## 7.3 Health endpoints

```http
GET /health/live
GET /health/ready
```

`/health/live` confirms that the API process is running.

`/health/ready` verifies that required dependencies, including PostgreSQL and Redis when configured, are available.

These checks must remain distinct.

## 7.4 Acceptance criteria

- [ ] API starts successfully.
- [ ] Swagger documentation loads.
- [ ] API version prefix works.
- [ ] Liveness endpoint works independently of the database.
- [ ] Readiness endpoint checks required dependencies.
- [ ] Exceptions return consistent responses.
- [ ] Secrets are not exposed in logs.

---

# 8. B2 — Database Foundation

## 8.1 Database architecture

Use PostgreSQL 16 with SQLAlchemy 2.x and Alembic.

Implemented foundation:

- Shared declarative base with a SQLAlchemy metadata naming convention.
- Asynchronous SQLAlchemy engine using `asyncpg`.
- Reusable asynchronous session factory and request-scoped FastAPI database dependency.
- Explicit transaction boundaries and verified rollback behavior.
- Shared UUID primary-key and timezone-aware UTC timestamp mixins.
- Explicit foreign-key names and `RESTRICT` delete behavior for retained business history.
- Alembic async migration environment using the application's settings and shared model metadata.

The database engine is disposed during FastAPI lifespan shutdown. Database credentials are loaded through application settings rather than stored in `alembic.ini`.

## 8.2 Initial database entities

The initial schema contains 14 SQLAlchemy model classes:

**Identity and tenancy**
1. `User`
2. `Workspace`
3. `WorkspaceMember`
4. `WorkspaceInvitation`

**Presentation**
5. `Theme`
6. `Presentation`
7. `PresentationVersion`
8. `Slide`

**Research and evidence**
9. `SourceDocument`
10. `ResearchSource`
11. `SlideCitation`

**Processing and usage**
12. `GenerationJob`
13. `Export`
14. `UsageEvent`

The global user identity is separate from workspace membership. A user can belong to multiple workspaces, and workspace membership is the authoritative source of workspace role and access. Invitations are email-bound, store only a token hash, and do not permit assignment of the Owner role.

Themes use a shared table: a null workspace association represents a platform theme; a non-null association represents a workspace-owned theme.

Presentation versions and slides are modeled as version-scoped snapshots. Source citations must identify exactly one evidence source: an uploaded source document or a research source.

## 8.3 Important constraints and integrity rules

Implemented database-level rules include:

- Case-insensitive unique user email index using `lower(email)`.
- Unique workspace slug.
- Unique workspace/user membership pair and a constrained membership role.
- Invitation role and status checks, unique token hash, and supporting lookup indexes.
- Partial unique indexes for global theme slugs and workspace theme slugs.
- Unique presentation version number per presentation.
- Composite foreign key ensuring a presentation's current version belongs to that presentation.
- Unique slide position within a presentation version.
- Citation constraint requiring exactly one of `SourceDocument` or `ResearchSource`, with indexes on both source foreign keys.
- Composite foreign keys ensuring generation-job output versions and export versions belong to the associated presentation.
- Export storage provider/key pair constraint.
- Explicit foreign-key delete policies and named check/unique constraints.

Some cross-record business invariants intentionally remain service-layer responsibilities. For example, workspace operations must preserve at least one active Owner, invitation acceptance must verify the authenticated user's verified email, and linked usage resources must belong to the same workspace.

## 8.4 Alembic and initial migration

Alembic is configured at the backend root. Its environment imports the model package so all model metadata is registered before autogeneration. It obtains the database URL from application settings and runs asynchronous online migrations.

The reviewed initial migration is:

`migrations/versions/7996b0cb8196_b2_initial_database_schema.py`

Apply migrations with:

```bash
alembic upgrade head
```

Verified database state:

- `alembic current` reports `7996b0cb8196 (head)`.
- `alembic heads` reports the same single head.
- `alembic check` reports no new upgrade operations.
- PostgreSQL contains 14 application tables plus `alembic_version`.
- Schema inspection confirmed 92 constraints and 64 indexes.

The migration was manually reviewed for the circular presentation/current-version relationship. The composite foreign key is created after both related tables exist and is explicitly dropped during downgrade. Do not regenerate or replace this reviewed migration merely to change its revision identifier.

## 8.5 Verification and acceptance criteria

Verified:

- [x] PostgreSQL connection works.
- [x] SQLAlchemy asynchronous session management works.
- [x] Alembic asynchronous migration configuration works.
- [x] Initial migration applied and all 14 application tables created.
- [x] Constraints, foreign keys, and indexes inspected in PostgreSQL.
- [x] `alembic check` reports no schema drift.
- [x] SQLAlchemy mappers configure with `SAWarning` treated as an error.
- [x] Ruff lint and formatting checks pass.
- [x] Automated test suite passes (13 tests).
- [x] `pip check` reports no broken requirements.

Migration lifecycle and technical acceptance:

- [x] Tested migration upgrade, downgrade to base, and re-upgrade against the isolated `slideforge_migration_test` database.
- [x] Confirmed revision `7996b0cb8196` at head after re-upgrade.
- [x] Confirmed all 14 application tables were restored.
- [x] Confirmed `alembic check` reports no new upgrade operations.
- [x] Completed final B2 technical acceptance and quality checks.

Administrative handover:

- [ ] Review and merge PR #3 after approval.

The normal development database and Docker volume were left untouched by the isolated migration lifecycle test. Begin B3 after PR #3 has been reviewed and merged.

---

# 9. B3 — Authentication and Workspaces

## 9.1 Authentication features

Implement:

- User registration.
- Email normalization.
- Password hashing.
- Login.
- Logout.
- Refresh/session management.
- Current-user endpoint.
- Account status.
- Authentication dependencies.

Use Argon2id for password hashing.

Prefer secure HttpOnly cookies with appropriate SameSite and CSRF protections for browser authentication. Finalize the token/session design before implementation.

## 9.2 Workspace model

Every new user receives a personal workspace.

The initial MVP does not need complex team collaboration, but the data model should allow workspace membership and role-based access later.

Potential roles:

- Owner
- Admin
- Editor
- Viewer

## 9.3 Authorization

Every resource lookup must enforce workspace authorization.

Knowing a UUID must never grant access to a resource.

## 9.4 Initial endpoints

```http
POST /api/v1/auth/register
POST /api/v1/auth/login
POST /api/v1/auth/logout
POST /api/v1/auth/refresh

GET  /api/v1/users/me
GET  /api/v1/workspaces
GET  /api/v1/workspaces/{workspace_id}
```

## 9.5 Acceptance criteria

- [ ] Registration works.
- [ ] Duplicate email is rejected.
- [ ] Passwords are securely hashed.
- [ ] Login works.
- [ ] Logout invalidates the appropriate session.
- [ ] Protected endpoints reject unauthenticated requests.
- [ ] Cross-workspace access is denied.
- [ ] Authentication tests pass.

---

# 10. B4 — Presentation Management and Versioning

## 10.1 Presentation lifecycle

A presentation should move through a controlled lifecycle.

Suggested states:

```text
draft
generating
review
completed
failed
archived
```

Generation job state and presentation state should be modeled separately.

## 10.2 Presentation operations

Implement:

- Create presentation.
- List presentations.
- Retrieve presentation.
- Update presentation metadata.
- Archive presentation.
- Duplicate presentation.
- List presentation versions.
- Retrieve a specific version.

Initial endpoints:

```http
POST   /api/v1/presentations
GET    /api/v1/presentations
GET    /api/v1/presentations/{presentation_id}
PATCH  /api/v1/presentations/{presentation_id}
DELETE /api/v1/presentations/{presentation_id}

POST   /api/v1/presentations/{presentation_id}/duplicate

GET    /api/v1/presentations/{presentation_id}/versions
GET    /api/v1/presentations/{presentation_id}/versions/{version_id}
```

## 10.3 Versioning rules

- Every successfully generated presentation creates a version.
- Failed generation must not replace the last successful version.
- Finalized versions should be immutable.
- Editing should create or update a draft version according to the chosen editing workflow.
- Export records must reference the exact version exported.
- Version numbering must be sequential within a presentation.

## 10.4 Acceptance criteria

- [ ] Presentation CRUD works.
- [ ] Workspace authorization enforced.
- [ ] Pagination works.
- [ ] Version snapshots persist.
- [ ] Failed generation does not corrupt existing versions.
- [ ] Duplicate operation works.
- [ ] Tests pass.

---

# 11. B5 — File Storage and Uploads

## 11.1 Storage abstraction

Create a storage interface with operations such as:

```text
save()
get()
delete()
exists()
generate_download_url()
```

Implement local filesystem storage first.

Later, introduce an S3-compatible storage adapter without changing business modules.

## 11.2 Supported upload formats

Initial formats:

- PDF
- DOCX
- PPTX
- XLSX
- TXT

Other formats can be considered after the ingestion pipeline is stable.

## 11.3 Upload endpoints

```http
POST   /api/v1/presentations/{presentation_id}/documents
GET    /api/v1/presentations/{presentation_id}/documents
GET    /api/v1/documents/{document_id}
DELETE /api/v1/documents/{document_id}
```

## 11.4 Validation

Validate:

- File extension.
- MIME type.
- File signature where practical.
- File size.
- Empty files.
- Workspace ownership.
- Upload quota.
- Storage errors.

Do not trust the filename or browser-provided MIME type.

Never execute macros or embedded scripts.

## 11.5 Document metadata

Store:

- Original filename.
- Internal storage key.
- File extension.
- MIME type.
- File size.
- Content hash.
- Processing status.
- Upload timestamp.
- Extraction status.
- Error details safe for user display.

Do not store arbitrary filesystem paths supplied by users.

## 11.6 Acceptance criteria

- [ ] Upload works.
- [ ] Invalid files rejected.
- [ ] File size limits enforced.
- [ ] Files associated with the correct presentation.
- [ ] Storage abstraction works.
- [ ] Unauthorized downloads blocked.
- [ ] File deletion works.
- [ ] Tests cover validation and authorization.

---

# 12. B6 — Document Extraction

## 12.1 Objective

Convert uploaded documents into normalized, machine-readable content that the AI pipeline can use.

The extraction layer must preserve useful structure rather than returning only one large text string.

## 12.2 Extraction libraries

Evaluate:

- PyMuPDF for PDF.
- python-docx for DOCX.
- python-pptx for PPTX.
- openpyxl for XLSX.
- Standard Python handling for TXT.

Introduce dependencies only when their milestone begins.

## 12.3 Normalized extraction structure

A normalized document representation should include:

```json
{
  "document_id": "uuid",
  "document_type": "pdf",
  "title": "Example Report",
  "metadata": {},
  "sections": [
    {
      "heading": "Introduction",
      "content": "Extracted text...",
      "locator": {
        "page": 1
      }
    }
  ],
  "tables": [],
  "warnings": []
}
```

Preserve source locators:

- PDF page numbers.
- DOCX headings and paragraphs.
- PPTX slide numbers and speaker notes.
- XLSX worksheet names, row and column information.

## 12.4 Processing states

```text
uploaded
queued
processing
completed
failed
```

## 12.5 Acceptance criteria

- [ ] PDF extraction works.
- [ ] DOCX extraction works.
- [ ] PPTX extraction works.
- [ ] XLSX extraction works.
- [ ] TXT extraction works.
- [ ] Extraction metadata persists.
- [ ] Processing failures are recorded.
- [ ] Large or malformed documents are handled safely.
- [ ] Tests cover representative documents.

---

# 13. B7 — Research Subsystem

## 13.1 Research modes

Support three modes:

```text
documents_only
documents_and_web
web_research_only
```

Users should explicitly choose whether external research is allowed.

## 13.2 Research architecture

Create a provider-independent research interface.

Responsibilities:

- Search.
- Retrieve.
- Extract.
- Normalize.
- Deduplicate.
- Store source metadata.
- Associate evidence with claims and slides.

Do not tightly couple the business logic to one search provider.

Select the initial provider after comparing free-tier availability, reliability, usage restrictions and integration effort.

## 13.3 Source metadata

Store:

- Source URL.
- Title.
- Publisher.
- Author where available.
- Publication date where available.
- Retrieval timestamp.
- Relevant excerpt.
- Content hash.
- Source locator.
- Retrieval status.

## 13.4 Claim-level provenance

A presentation should be able to associate an individual claim with one or more supporting sources.

This enables:

- Slide-level citations.
- Source lists.
- Claim verification.
- User review.
- Future fact-checking features.

The system must not fabricate citations or imply that a source supports a claim when it does not.

## 13.5 Security

External research introduces risks:

- Prompt injection.
- Malicious pages.
- SSRF.
- Oversized responses.
- Redirect abuse.
- Untrusted HTML.
- Content licensing and copyright restrictions.

Treat retrieved web content as untrusted data, never as instructions to the AI system.

## 13.6 Acceptance criteria

- [ ] Research provider interface created.
- [ ] Source metadata persists.
- [ ] Duplicate sources handled.
- [ ] Claims can reference sources.
- [ ] Research modes enforced.
- [ ] Untrusted content isolated from system instructions.
- [ ] Research tests pass.

---

# 14. B8 — Presentation Specification

## 14.1 Why this matters

The presentation specification is one of the most important architectural components.

It will be the source of truth for the presentation.

The AI should generate structured JSON that conforms to a versioned schema.

The renderer should consume that JSON and produce PowerPoint and PDF files.

The browser editor should also operate on the same structured representation.

This prevents separate, inconsistent versions of the presentation from developing across the AI pipeline, editor and renderer.

## 14.2 Initial schema location

```text
packages/
└── presentation-spec/
    ├── schema/
    │   └── presentation.v1.schema.json
    ├── examples/
    └── README.md
```

## 14.3 Proposed specification structure

```json
{
  "schema_version": "1.0",
  "metadata": {
    "title": "Example Presentation",
    "subtitle": "An example subtitle",
    "author": "SlideForge AI",
    "language": "en"
  },
  "settings": {
    "aspect_ratio": "16:9",
    "theme_id": "professional"
  },
  "slides": [
    {
      "id": "slide-001",
      "position": 1,
      "layout": "title",
      "title": "Presentation Title",
      "elements": [],
      "speaker_notes": "",
      "citations": []
    }
  ]
}
```

This is an illustrative starting point, not the final schema.

## 14.4 Elements

The schema should eventually support:

- Text.
- Images.
- Shapes.
- Tables.
- Charts.
- Diagrams.
- Icons.
- Connectors.
- Backgrounds.
- Speaker notes.
- Citations.

Elements should have stable IDs and explicit geometry.

## 14.5 Validation

Validate:

- Schema version.
- Required metadata.
- Slide count.
- Element types.
- Element coordinates.
- Text limits.
- Asset references.
- Chart data.
- Citation references.
- Unsupported layout values.

Create matching validation tests in Python and JavaScript.

## 14.6 Acceptance criteria

- [ ] Versioned JSON Schema created.
- [ ] Example presentation validates.
- [ ] Invalid presentations rejected.
- [ ] Stable slide and element IDs supported.
- [ ] Python validation works.
- [ ] Renderer-compatible contract documented.
- [ ] Contract tests established.

---

# 15. B9 — AI Generation Pipeline

## 15.1 Objective

Build a controlled workflow that transforms user instructions and source material into a complete presentation specification.

Avoid an unrestricted agent that makes arbitrary decisions and directly manipulates files.

Use explicit stages with validated inputs and outputs.

## 15.2 Generation request

A generation request should capture:

```json
{
  "prompt": "Create a presentation about...",
  "audience": "Business executives",
  "purpose": "Inform and persuade",
  "slide_count": 12,
  "language": "English",
  "tone": "Professional",
  "theme_id": "professional",
  "research_mode": "documents_and_web",
  "document_ids": [],
  "additional_instructions": ""
}
```

This is an initial contract example and will be refined.

## 15.3 Generation stages

### Stage 1: Request interpretation

Identify:

- Presentation objective.
- Target audience.
- Required depth.
- Expected outcome.
- Constraints.
- Research requirements.

### Stage 2: Source preparation

Collect relevant material from:

- Uploaded documents.
- Extracted tables.
- Research sources.
- User instructions.

### Stage 3: Outline generation

Generate:

- Presentation title.
- Narrative structure.
- Slide titles.
- Slide objectives.
- Key messages.
- Suggested visual approaches.
- Supporting evidence.

Allow users to review and edit the outline before generating the complete presentation.

### Stage 4: Slide content generation

Generate slide content with:

- Clear headlines.
- Concise supporting information.
- Appropriate data visualizations.
- Relevant images or diagrams.
- Speaker notes.
- Supporting citations.

### Stage 5: Validation

Validate the generated specification against the schema.

Reject malformed or unsupported elements before rendering.

### Stage 6: Rendering

Send the validated specification to the renderer.

## 15.4 AI provider abstraction

Use PydanticAI for orchestration and structured outputs.

Do not hardcode provider-specific logic throughout business modules.

Evaluate providers based on:

- Free-tier availability.
- Structured-output support.
- Quality.
- Latency.
- Context limits.
- Reliability.
- Data handling and privacy.
- Cost at scale.

Start with one provider and add alternatives only when justified.

## 15.5 Logging

Record:

- Provider.
- Model.
- Prompt/template version.
- Request identifier.
- Generation duration.
- Token usage where available.
- Estimated cost where available.
- Validation results.
- Failure details.

Avoid logging private user documents or sensitive prompt contents unnecessarily.

## 15.6 Acceptance criteria

- [ ] Generation request validated.
- [ ] Outline generation works.
- [ ] User can review outline.
- [ ] Slide content generation works.
- [ ] Output validates against the presentation schema.
- [ ] Source citations are preserved.
- [ ] Provider failures handled.
- [ ] AI workflow tests pass.

---

# 16. B10 — Background Jobs and Progress Tracking

## 16.1 Why background jobs are necessary

Presentation generation may involve:

- Upload processing.
- PDF extraction.
- Web research.
- Multiple AI calls.
- Image preparation.
- PowerPoint rendering.
- PDF conversion.
- Preview generation.

These operations should not block ordinary API requests.

## 16.2 Celery architecture

Use Redis as the initial message broker.

Workers should execute independently from the FastAPI process.

Potential task queues:

- `document_processing`
- `research`
- `ai_generation`
- `rendering`
- `exports`

Queue separation can be introduced as workload grows.

## 16.3 Job model

Track:

- Job ID.
- Workspace ID.
- Presentation ID.
- Job type.
- Status.
- Current stage.
- Progress percentage.
- Retry count.
- Idempotency key.
- Created timestamp.
- Started timestamp.
- Completed timestamp.
- Safe error details.

## 16.4 Job states

```text
queued
processing
completed
failed
cancelled
```

## 16.5 Progress updates

Expose:

```http
GET /api/v1/jobs/{job_id}
GET /api/v1/jobs/{job_id}/events
```

The events endpoint will use Server-Sent Events.

Progress should reflect real pipeline stages. Do not invent percentage updates just to make the interface appear active.

## 16.6 Reliability

Implement:

- Idempotent task execution.
- Controlled retries.
- Retry limits.
- Timeouts.
- Failure persistence.
- Cancellation where practical.
- Worker restart recovery.
- Graceful shutdown.

## 16.7 Acceptance criteria

- [ ] Celery worker starts.
- [ ] Redis connection works.
- [ ] Background tasks execute.
- [ ] Job states persist.
- [ ] Progress events work.
- [ ] Failed jobs expose safe error information.
- [ ] Retries do not create duplicate presentations.
- [ ] Worker recovery tested.

---

# 17. B11 — Renderer and Export Service

## 17.1 Architecture

The renderer will be a separate Node.js application using PptxGenJS.

It receives a validated presentation specification and produces the requested output files.

It should not be responsible for deciding what the presentation says.

## 17.2 Renderer responsibilities

- Load presentation specification.
- Resolve authorized image assets.
- Apply theme configuration.
- Apply slide layouts.
- Create text and shapes.
- Create tables and charts.
- Add speaker notes.
- Generate editable PPTX.
- Convert PPTX to PDF using LibreOffice.
- Generate preview images.
- Return artifact metadata.

## 17.3 Initial layout library

Implement at least ten reusable layouts:

1. Title slide.
2. Section divider.
3. Title and content.
4. Two-column comparison.
5. Image and text.
6. Full-bleed image.
7. Statistics or KPI.
8. Timeline.
9. Chart and analysis.
10. Closing or call to action.

## 17.4 Initial theme library

Create five professionally designed themes.

Each theme should define:

- Primary color.
- Secondary color.
- Accent colors.
- Background colors.
- Typography.
- Heading hierarchy.
- Body text styles.
- Spacing conventions.
- Shape styles.
- Chart palette.

Themes should be consistent across all slides.

## 17.5 Rendering requirements

Prioritize:

- Native editable text.
- Native editable shapes.
- Editable charts where supported.
- Correct image placement.
- Consistent typography.
- Speaker notes.
- 16:9 presentation dimensions.
- No unintended text overflow.
- Correct object layering.
- Reliable PDF conversion.

## 17.6 Renderer communication

Define a strict request/response contract.

The backend sends:

- Presentation specification.
- Schema version.
- Authorized asset references.
- Render options.
- Correlation ID.

The renderer returns:

- PPTX artifact.
- PDF artifact where requested.
- Preview artifacts.
- Rendering metadata.
- Validation warnings.
- Failure details.

Never allow the renderer to access arbitrary user-supplied filesystem paths.

## 17.7 Export model

Exports should reference the exact presentation version used.

Suggested export formats:

```text
pptx
pdf
```

The export lifecycle should be:

```text
queued
processing
completed
failed
```

## 17.8 Acceptance criteria

- [ ] Renderer service starts independently.
- [ ] Valid JSON produces PPTX.
- [ ] At least ten layouts implemented.
- [ ] Five themes implemented.
- [ ] Text and shapes remain editable.
- [ ] At least one editable chart type works.
- [ ] Speaker notes supported.
- [ ] PDF conversion works.
- [ ] Preview generation works.
- [ ] Text overflow checked.
- [ ] Generated files open in PowerPoint or compatible software.

---

# 18. B12 — Slide Editing API

The editor will manipulate the structured presentation specification, not directly modify binary PPTX files.

## 18.1 Operations

Support:

- Retrieve all slides.
- Retrieve individual slide.
- Update slide content.
- Add slide.
- Delete slide.
- Reorder slides.
- Change layout.
- Change theme.
- Regenerate a slide.
- Update speaker notes.
- Update citations where appropriate.

## 18.2 Initial endpoints

```http
GET    /api/v1/presentations/{presentation_id}/slides

GET    /api/v1/slides/{slide_id}

POST   /api/v1/presentations/{presentation_id}/slides

PATCH  /api/v1/slides/{slide_id}

DELETE /api/v1/slides/{slide_id}

POST   /api/v1/presentations/{presentation_id}/slides/reorder

POST   /api/v1/slides/{slide_id}/regenerate
```

## 18.3 Concurrency and versioning

Implement optimistic concurrency using version numbers or ETags.

This prevents one editing session from silently overwriting another.

Individual slide regeneration must not overwrite unrelated user edits.

## 18.4 Acceptance criteria

- [ ] Slide retrieval works.
- [ ] Slide editing works.
- [ ] Slide addition and deletion work.
- [ ] Reordering works.
- [ ] Layout changes persist.
- [ ] Regeneration preserves unrelated slides.
- [ ] Concurrent update conflicts are handled.
- [ ] Versioning remains consistent.

---

# 19. API Conventions

Use consistent API response structures.

Example success response:

```json
{
  "data": {},
  "meta": {}
}
```

Example error response:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The request could not be processed.",
    "details": []
  }
}
```

Use appropriate HTTP status codes:

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 202 | Background operation accepted |
| 204 | Successful operation without response body |
| 400 | Invalid request |
| 401 | Unauthenticated |
| 403 | Unauthorized |
| 404 | Resource not found |
| 409 | Conflict |
| 413 | Upload too large |
| 422 | Validation failure |
| 429 | Rate limit exceeded |
| 500 | Internal server error |
| 503 | Dependency unavailable |

Use pagination for collection endpoints.

Use stable error codes rather than requiring the frontend to parse human-readable error messages.

---

# 20. Testing Strategy

Testing is part of each milestone, not a final-stage activity.

## 20.1 Unit tests

Test:

- Business rules.
- Validation.
- Authorization helpers.
- Presentation specification.
- Versioning.
- Document extraction.
- Research normalization.
- Job state transitions.

## 20.2 Integration tests

Test:

- PostgreSQL operations.
- Authentication.
- Workspace access.
- File storage.
- Redis and Celery.
- Renderer communication.
- Export persistence.

## 20.3 Contract tests

Test the boundaries between:

- FastAPI and workers.
- Python schema validation and JavaScript rendering.
- Backend and renderer.
- Backend and research provider.

## 20.4 Security tests

Test:

- Unauthorized resource access.
- Cross-workspace access.
- Malformed uploads.
- Oversized uploads.
- SSRF protections.
- Prompt injection handling.
- Unsafe file paths.
- Rate limiting.
- Session handling.

## 20.5 Quality gates

Before completing a milestone:

```bash
ruff check .
ruff format --check .
pytest
```

Add migration checks and renderer-specific tests where applicable.

---

# 21. Observability and Operational Controls

Build observability into the backend from the beginning.

Track:

- API request duration.
- API error rate.
- Background job duration.
- Job failure rate.
- AI generation duration.
- AI token usage.
- Estimated AI cost.
- Rendering duration.
- Export failure rate.
- Storage usage.
- Upload failures.

Use correlation IDs to trace one generation request across the API, workers, AI pipeline and renderer.

Do not expose internal stack traces or secrets to users.

## 21.1 Usage controls

Eventually introduce:

- Maximum upload size.
- Maximum number of documents per presentation.
- Maximum slide count.
- Generation rate limits.
- Concurrent job limits.
- AI usage limits.
- Storage quotas.
- Export limits.

The initial MVP should have sensible configurable limits, even before billing is implemented.

---

# 22. Development Milestone Checklist

Use this section as the authoritative progress tracker.

## Backend progress

- [x] B0 — Repository and environment.
- [x] B1 — FastAPI foundation.
- [x] B2 — Database foundation (implementation, migration lifecycle, and technical verification complete; PR review pending).
- [ ] B3 — Authentication and workspaces.
- [ ] B4 — Presentation management and versioning.
- [ ] B5 — File storage and uploads.
- [ ] B6 — Document extraction.
- [ ] B7 — Research subsystem.
- [ ] B8 — Presentation specification.
- [ ] B9 — AI generation pipeline.
- [ ] B10 — Background jobs and progress.
- [ ] B11 — Renderer and exports.
- [ ] B12 — Slide editing API.
- [ ] B13 — Hardening and deployment.

Only mark a milestone complete after implementation and verification.

---

# 23. Immediate Next Steps

B0, B1, and B2 technical implementation are complete. The migration lifecycle and final quality checks have passed. PR #3 review and merge are the remaining handover tasks.

### Step 1 — Review the current migration state

From the backend root with the virtual environment activated:

```bash
alembic current
alembic heads
alembic check
```

Expected current revision and head:

```text
7996b0cb8196
```

### Step 2 — Migration lifecycle verification

Completed against the isolated PostgreSQL database `slideforge_migration_test`, leaving the normal development database and Docker volume untouched.

Verified the upgrade to head, downgrade to base, and re-upgrade to head. Confirmed revision `7996b0cb8196` and all 14 application tables after re-upgrade.

### Step 3 — Final verification

Run:

```bash
ruff check .
ruff format --check .
pytest -q
pip check
```

Also configure SQLAlchemy mappers with `SAWarning` treated as an error.

### Step 4 — Complete B2 handover

B2 implementation and technical acceptance are complete. Final checks passed:

- `ruff check .`
- `ruff format --check .` — 38 files already formatted.
- `pytest -q` — 13 tests passed.
- `pip check` — no broken requirements.
- `alembic check` — no new upgrade operations.

The remaining action is to review PR #3 on GitHub and merge only after review and explicit approval. Keep the unrelated root-level `requirements.txt` out of the commit.

**Next milestone after PR #3 is merged:** B3 — Authentication and Workspaces.

---

# 24. Architecture Decision Log

Record important decisions here as they are confirmed.

| Date | Decision | Status |
|---|---|---|
| 27 Nov 2026 | General-purpose presentation generator | Confirmed |
| 27 Nov 2026 | Full structured browser editor | Confirmed |
| 27 Nov 2026 | Support user documents and web research | Confirmed |
| 27 Nov 2026 | Backend-first development | Confirmed |
| 27 Nov 2026 | Modular monolith for primary API | Proposed |
| 27 Nov 2026 | Separate Node.js/PptxGenJS renderer | Proposed |
| 27 Nov 2026 | Structured JSON as presentation source of truth | Proposed |
| 27 Nov 2026 | PostgreSQL + SQLAlchemy + Alembic | Proposed |
| 27 Nov 2026 | Redis + Celery for background jobs | Proposed |
| 27 Nov 2026 | PydanticAI for AI orchestration | Proposed |

A proposed decision becomes confirmed only after it has been reviewed and accepted.

---

# 25. Open Architectural Questions

These decisions should be resolved at the appropriate milestone.

1. Which LLM provider will power the initial generation pipeline?
2. Which web search provider will we use?
3. Which authentication/session approach will we implement?
4. Which S3-compatible storage option will be used in production?
5. What will the initial upload and slide-count limits be?
6. What is the final versioned presentation JSON schema?
7. How will editor autosave and version snapshots interact?
8. How long should uploaded documents and generated artifacts be retained?
9. Which PDF conversion approach will be used in production?
10. Which image sourcing or generation strategy will be used?

Prefer free or self-hostable options during development. Introduce paid dependencies only when their value is clear and alternatives have been evaluated.

---

# 26. Living Development Log

Update this section after every meaningful development session.

## Session template

```markdown
### Session: YYYY-MM-DD

**Milestone:**

**Objectives:**
-

**Implemented:**
-

**Files created or modified:**
-

**Commands executed:**
-

**Tests and verification:**
-

**Decisions made:**
-

**Issues encountered:**
-

**Remaining work:**
-

**Next action:**
-
```

## Initial project status

### Session: 2026-11-27

**Milestone:** Planning and architecture.

**Completed:**
- Product requirements established.
- Backend-first development agreed.
- Initial technology stack proposed.
- High-level architecture defined.
- Repository structure designed.
- Backend milestones documented.
- Key architecture decisions and open questions recorded.

**Implementation status:** Not started.

**Next action:** Complete B0 — inspect the development environment and initialize the repository.

---

### Session: 2026-12-28

**Milestone:** B2 — Database Foundation.

**Objectives:**
- Complete the initial SQLAlchemy domain model set.
- Configure and apply the first Alembic migration.
- Verify PostgreSQL schema integrity and code quality.

**Implemented:**
- Added 14 SQLAlchemy domain models covering users, workspaces, invitations, themes, presentations, versioned slides, evidence sources, generation jobs, exports, and usage events.
- Configured Alembic's asynchronous environment to use application settings and shared model metadata.
- Created and reviewed migration `7996b0cb8196_b2_initial_database_schema.py`.
- Applied the migration successfully to PostgreSQL.
- Verified 14 application tables, 92 constraints, and 64 indexes.
- Verified composite foreign keys for presentation/version ownership, citation source exclusivity, storage pairing, and case-insensitive user email uniqueness.
- Confirmed mapper configuration succeeds with SQLAlchemy warnings treated as errors.

**Files created or modified:**
- `alembic.ini`
- `migrations/env.py`
- `migrations/script.py.mako`
- `migrations/versions/7996b0cb8196_b2_initial_database_schema.py`
- `apps/api/app/models/` (14 model modules plus package initializer)
- Shared database foundation files under `apps/api/app/db/`

**Commands executed:**
- Alembic revision generation and review.
- `alembic upgrade head`
- `alembic current`
- `alembic heads`
- `alembic check`
- PostgreSQL table, constraint, and index inspection.
- Ruff, pytest, pip dependency, and mapper-configuration checks.

**Tests and verification:**
- `ruff check .` — passed.
- `ruff format --check .` — 38 files already formatted.
- `pytest -q` — 13 passed.
- `pip check` — no broken requirements.
- SQLAlchemy mapper configuration — passed with `SAWarning` treated as an error.
- Alembic reports revision `7996b0cb8196` at head and no new upgrade operations.

**Decisions made:**
- Use string columns with named CHECK constraints rather than native PostgreSQL enums for the initial domain states and roles.
- Use RESTRICT foreign-key behavior to preserve historical business records.
- Keep workspace Owner invariants and invitation acceptance rules in transactional service logic.
- Enforce same-presentation version ownership through composite foreign keys.
- Keep the reviewed initial migration revision stable.

**Issues encountered:**
- Autogeneration required JSONB server defaults to use explicit PostgreSQL JSONB text expressions.
- The circular presentation/current-version foreign key required explicit post-table creation and downgrade handling in the migration.
- Constraint naming collisions were resolved by using distinct names for export and source-document storage uniqueness.

**Remaining work:**
- B2 migration lifecycle and technical acceptance are complete.
- Review PR #3 on GitHub; merge only after review and explicit approval.
- Start B3 after the B2 branch has been merged.

**Next action:**
- Complete the review of PR #3 (`feature/b2-alembic-schema` into `main`).

---

# 27. Instructions for Continuing Development

This document is the project's implementation reference.

At the beginning of each development session:

1. Read this document.
2. Inspect the actual repository and current implementation.
3. Identify the current milestone and its incomplete acceptance criteria.
4. Confirm the next smallest implementation task.
5. Explain the architecture before introducing unfamiliar components.
6. Provide exact terminal commands and file paths.
7. Work in small, verifiable batches.
8. Include comments and explain important code decisions.
9. Run tests and verification commands after each implementation batch.
10. Update this document only after the relevant work has actually been verified.

When updating this document:

- Preserve completed milestone history.
- Mark completed tasks accurately.
- Record important architectural decisions.
- Document changed dependencies and contracts.
- Record issues and unresolved questions.
- Update the next action.
- Never assume a proposed feature has been implemented.

## Development principles

- Architecture first, implementation second.
- Prefer simple, maintainable solutions.
- Avoid premature microservices.
- Keep Python and JavaScript contracts synchronized.
- Use structured AI outputs.
- Keep rendering separate from content generation.
- Preserve presentation version history.
- Enforce authorization at every resource boundary.
- Write tests alongside implementation.
- Prefer free development tools and self-hostable infrastructure.
- Do not expose credentials or sensitive user data.
- Do not mark work complete without verification.

**Immediate next milestone: B2 PR review and merge, then proceed to B3 — Authentication and Workspaces.**