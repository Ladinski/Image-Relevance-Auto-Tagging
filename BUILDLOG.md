# Build Log

This file documents the development of the Image Relevance & Auto-Tagging project, including where AI assistance was used, decisions I made, problems encountered, and changes made during development.

---

## Phase 1 — Project Setup and Design

### Project Setup

I chose Python and FastAPI for the backend.

I created the initial project structure with separate directories for:

- API routes
- configuration
- database models
- schemas
- services
- repositories
- background jobs

I also created the required project documentation and configuration files:

- README.md
- DESIGN.md
- BUILDLOG.md
- EVIDENCE.md
- capstone.yaml
- .env.example
- .gitignore
- requirements.txt

A Python virtual environment was created using `venv`.

The initial FastAPI application includes:

- `GET /`
- `GET /health`

The API was tested locally using Uvicorn and FastAPI Swagger UI.

### Design

I created the initial system design before implementing the main features.

The design defines:

- the image metadata schema
- the database model plan
- the API surface
- the layered architecture
- the image processing pipeline
- the semantic matching approach
- the mismatch guard
- background processing
- AI cost tracking
- human review
- the evaluation strategy
- the initial dataset scope
- the testing strategy
- an explicit non-goal

The main reliability decision is that semantic similarity alone will not determine whether an image should be recommended.

Candidates will also pass through a mismatch guard that considers information such as the detected subject, category, confidence, and similarity threshold.

If no candidate is good enough, the system should return no confident match instead of selecting the least-bad image.

### AI Assistance

AI was used to help:

- plan the initial project structure
- draft the initial system design
- define the planned database entities
- define the initial API surface
- plan the layered architecture
- outline the semantic matching pipeline
- design the mismatch guard
- plan the evaluation approach

### Decisions I Made

I chose Python instead of JavaScript for the implementation.

I chose FastAPI as the API framework.

I chose a layered architecture so HTTP handling, business logic, database access, schemas, and background processing remain separated.

I decided to keep the mismatch guard separate from the similarity ranking logic so it can be tested independently.

I decided to keep the image dataset relatively small and controlled instead of building a large image search platform.

The initial dataset will contain similar subjects so the system has meaningful difficult cases, such as distinguishing a fox from a wolf.

### Problems and Corrections

No major implementation problems have been encountered yet.

The project is currently in the initial design and setup stage. This section will be updated throughout development whenever AI-generated suggestions are incorrect, implementation problems occur, or the original design needs to change.

---

## Next Step

Set up PostgreSQL and SQLAlchemy and begin implementing the persistent data model.