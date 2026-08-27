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



---

## Phase 2 — Backend Persistence Foundation

### Database

PostgreSQL was added as the persistent database and runs locally through Docker.

SQLAlchemy is used for ORM-based database access.

Alembic is used to manage database schema migrations.

The initial database contains models for:

- images
- image metadata
- image embeddings
- posts
- post embeddings
- suggestions
- AI call logs

### API and Repository Layer

Pydantic schemas were added for image and post requests and responses.

Repository classes were added to keep SQLAlchemy database operations separate from the HTTP layer.

The following API endpoints were implemented:

- POST /images
- GET /images
- GET /images/{image_id}
- POST /posts
- GET /posts
- GET /posts/{post_id}

Input validation rejects invalid requests before they reach the database.

Missing resources return a clean 404 response instead of causing an internal server error.

### AI Assistance

AI was used to help:

- define the initial SQLAlchemy models
- configure the repository pattern
- create Pydantic request and response schemas
- implement the first CRUD API endpoints
- configure Alembic migrations

### Decisions I Made

I kept database access inside repository classes rather than writing SQLAlchemy queries directly inside API routes.

I kept the first image endpoint metadata-based instead of implementing file uploads immediately. The image processing pipeline will be added separately so storage concerns and AI processing remain separated.

Post and image records can now exist independently before embeddings or AI metadata are generated.

### Problems and Corrections

No major issues were encountered during this stage.


---

## Phase 2 — Image Understanding Pipeline

### Vision Processing

The first image-understanding pipeline was implemented using the OpenAI API.

The pipeline:

- loads an image from the local image library
- sends the image to a vision-capable model
- requests structured metadata
- validates the response with Pydantic
- stores valid metadata in PostgreSQL
- checks the model confidence
- flags low-confidence results for review

The structured metadata contains:

- subject
- category
- attributes
- caption
- confidence

The first successful test image was classified as a fox with a confidence score of 0.95.

The result was stored successfully in the `image_metadata` table.

### Reliability

AI responses are not stored directly.

The output must first pass a strict Pydantic schema.

The schema rejects unexpected fields and requires all expected metadata fields.

A configurable confidence threshold determines whether an image is considered complete or requires review.

### Problems and Corrections

Several issues were found while integrating structured vision output.

The first structured-output schema was rejected because strict JSON schemas required `additionalProperties` to be disabled.

This was fixed by configuring the Pydantic model with `extra="forbid"`.

The `attributes` field originally had a default value, which caused it not to appear as required in the generated JSON schema.

This was corrected by making `attributes` explicitly required.

The initial image file had a `.jpg` filename but actually contained AVIF image data.

The image was converted to a real JPEG before being sent to the vision API.

After these corrections, image classification completed successfully and the metadata was stored in PostgreSQL.

### AI Assistance

AI was used to help:

- implement the vision service
- configure structured output
- diagnose JSON schema validation errors
- diagnose the image format mismatch
- implement confidence-based review handling

### Result

The first image successfully completed the image-understanding pipeline.

Stored metadata included:

- subject: Fox
- category: Animal
- confidence: 0.95
- needs_review: false