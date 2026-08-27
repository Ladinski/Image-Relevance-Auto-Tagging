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









---

## Phase 2 — Background Processing and AI Call Tracking

### Background Processing

Image processing was moved off the normal request path using FastAPI background tasks.

The API now supports:

- processing one image in the background
- processing multiple pending or failed images as a batch
- updating image processing state
- continuing even if an individual image fails

The batch workflow successfully processed the test fox image and returned it to the completed state.

### Retry Handling

The vision service retries failed AI requests up to three times before marking the operation as failed.

This prevents temporary model or network failures from immediately causing permanent processing failure.

### AI Usage Tracking

Every successful image-analysis operation is recorded in the `ai_call_logs` table.

The log includes:

- operation type
- model
- input token count
- output token count
- estimated cost
- processing status
- failure message when applicable

The first successful tracked vision call recorded:

- model: gpt-4o-mini
- input tokens: 8617
- output tokens: 61
- status: success

Multiple successful background-processing calls were also recorded.

### Cost Tracking

A dedicated cost service calculates estimated cost using configurable per-million-token rates.

Pricing values are stored in environment configuration instead of being hardcoded into the application.

The current development configuration uses zero-value placeholder pricing until production pricing values are configured.

### Problems and Corrections

Background processing required each background task to create and close its own database session rather than reusing the request-scoped session.

Batch processing was implemented so failure of one image does not prevent remaining images from being processed.

### Result

The image-processing pipeline now supports:

- structured AI output
- schema validation
- confidence-based review
- retries
- background execution
- batch processing
- AI usage tracking
- configurable cost tracking

The test image successfully completed background and batch processing and remained stored as a completed image.


---

## Phase 3 — Semantic Matching and Mismatch Guard

### Embeddings

Image captions and post content are converted into semantic embeddings using OpenAI embeddings.

Image and post embeddings are stored in PostgreSQL.

The current embedding model produces 1536-dimensional vectors.

### Semantic Matching

Cosine similarity is used to compare post embeddings with image embeddings.

The first fox article produced:

- fox image similarity: 0.5799
- wolf image similarity: 0.2894

The fox image correctly ranked above the wolf image.

### Mismatch Guard

A mismatch guard was implemented as a separate service.

The guard checks:

- semantic similarity
- vision classification confidence
- detected subject
- post content

Candidates that do not meet the required conditions are rejected with a human-readable explanation.

For the fox article:

- the fox image was accepted
- the wolf image was rejected

### No Confident Match

A deliberately unrelated FastAPI article was added to test safe rejection.

The available images were a fox and a wolf.

The matching scores were:

- fox: 0.0662
- wolf: -0.0193

Both candidates were rejected.

The system returned no confident match instead of selecting the highest-scoring incorrect image.

### Review Workflow

Matching results are persisted as suggestions.

Suggestions contain:

- post ID
- image ID
- similarity score
- guard status
- rejection reason
- review status

Accepted suggestions can be approved or rejected by a reviewer.

Suggestions rejected by the mismatch guard cannot be manually approved through the approval endpoint.

The fox suggestion was successfully approved and persisted with an approved review status.

### AI Assistance

AI was used to help:

- implement embedding generation
- implement cosine similarity
- create the semantic ranking service
- design the mismatch guard
- implement suggestion persistence
- create the approve/reject workflow
- test the no-confident-match case

### Result

The system can now:

- understand images
- generate structured tags
- create image embeddings
- create post embeddings
- rank images semantically
- reject mismatched images
- explain rejection decisions
- return no confident match
- persist suggestions
- support human review




---

## Phase 4 — Automated Tests and Evaluation Framework

### Automated Tests

Automated tests were added for core deterministic behavior.

The test suite covers:

- cosine similarity
- identical vectors
- orthogonal vectors
- invalid embedding dimensions
- zero vectors
- valid vision metadata
- invalid confidence values
- empty subjects
- unexpected AI output fields
- mismatch guard acceptance
- low-similarity rejection
- low-confidence rejection
- wolf-versus-fox rejection

The mismatch guard is tested independently from the external AI provider so its safety behavior remains deterministic.

### Evaluation Framework

A labeled evaluation dataset and evaluation script were added.

Each evaluation item maps:

- a post ID
- the expected correct image ID

The evaluator runs the real matching pipeline and compares the system's selected image against the labeled result.

The primary metric is Top-1 Precision.

The initial evaluation dataset contains one known fox example while the evaluation framework is being developed.

The final evaluation dataset will contain at least ten labeled post/image pairs before completion.

### Result

The project now has reproducible automated checks for its core safety and matching logic, as well as a script for objectively measuring retrieval quality.


---

## Phase 5 — Evaluation and Guard Tuning

### Evaluation Dataset

The evaluation corpus was expanded to ten labeled post/image pairs across multiple categories:

- red fox
- gray wolf
- brown bear
- bald eagle
- mountain landscape
- forest
- city
- software development
- sports car
- coffee

Each post has one expected image, allowing the matching pipeline to be evaluated using a reproducible Top-1 metric.

### Initial Evaluation

The first evaluation run produced:

- Correct matches: 5/10
- Top-1 Precision: 0.500

Diagnosis showed that the semantic ranking itself was performing well. The expected image ranked first for the evaluation posts, but several correct candidates were being rejected by the mismatch guard.

The main issue was an overly strict semantic similarity threshold.

### Threshold Tuning

The similarity threshold was adjusted from 0.40 to 0.30 based on the labeled evaluation results.

After this change:

- 9/10 expected images were accepted
- Top-1 Precision increased to 0.900

The remaining failure involved a linguistic mismatch between the detected subject `Wolf` and the plural form `wolves` in the post.

### Subject Normalization

The mismatch guard was updated to support simple subject variants and plural forms.

Examples include:

- wolf -> wolves
- fox -> foxes
- bear -> bears
- eagle -> eagles

This allowed the guard to recognize valid subject references without weakening the semantic similarity requirement.

### Final Evaluation

After threshold tuning and subject normalization:

- Correct matches: 10/10
- Top-1 Precision: 1.000

This result is measured on the project's ten-example labeled evaluation corpus and should not be interpreted as general production accuracy.

### Negative Control

An unrelated article about building REST APIs with FastAPI was evaluated against the complete image library.

The highest similarity score was approximately 0.128, below the 0.30 similarity threshold.

All ten candidate images were rejected.

The system returned:

- status: `no_confident_match`
- selected image: `null`

This confirms that improving recall on the labeled positive examples did not cause the known unrelated example to receive a forced image match.

### Automated Validation

The automated test suite also passes after the guard changes.

The final evaluation stage therefore demonstrates:

- semantic ranking
- threshold-based mismatch rejection
- subject-aware mismatch rejection
- no-confident-match behavior
- reproducible Top-1 evaluation
- deterministic automated tests



---

## Phase 6 — Production Hardening

### Idempotency

Successful image processing and embedding generation were made idempotent.

If an image has already been successfully processed, repeating the processing request returns the existing metadata instead of calling the vision model again.

If an image or post already has an embedding, the existing vector is returned instead of generating another embedding.

This prevents repeated successful requests from causing unnecessary AI calls or cost.

### Operational Reporting

System reporting endpoints were added.

`GET /reports/system` reports:

- total images
- completed images
- failed images
- images requiring review
- AI call count
- failed AI call count
- estimated AI cost
- pending accepted suggestions requiring human review

`GET /reports/failures` exposes recent recorded AI failures for debugging and operational inspection.

### Failure Visibility

Failed AI operations are persisted in the AI call log with:

- operation
- model
- input reference
- error message
- timestamp

Previous development failures remain visible instead of being silently removed.

### Verification

The final development dataset contains:

- 10 images
- 10 completed image classifications
- 0 currently failed images
- 0 images requiring low-confidence review

The system report recorded 35 AI operations, including one historical failed operation from development.

Idempotency was verified by repeating processing and embedding operations for an already completed image and confirming that the AI call count did not increase.

The automated test suite remains passing.

The labeled evaluation remains:

- Correct: 10/10
- Top-1 Precision: 1.000

The unrelated FastAPI article continues to return `no_confident_match`.