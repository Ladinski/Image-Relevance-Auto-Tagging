# Image Relevance & Auto-Tagging

A Python backend system that uses AI vision and semantic embeddings to automatically classify images, generate structured metadata, and match relevant images to written content.

The system is designed to avoid blindly selecting the highest-scoring image. Candidate matches pass through a mismatch guard, and uncertain or irrelevant matches can be rejected instead of forcing an incorrect result.

## What It Does

The pipeline:

1. Registers images in PostgreSQL.
2. Uses an OpenAI vision model to analyze each image.
3. Stores structured metadata such as subject, category, caption, attributes, and confidence.
4. Generates semantic embeddings for images and posts.
5. Calculates cosine similarity between post and image embeddings.
6. Ranks candidate images by relevance.
7. Applies a mismatch guard before accepting a candidate.
8. Stores suggestions and human review decisions.
9. Tracks AI calls, token usage, estimated cost, and failures.
10. Provides operational reporting endpoints.

## Architecture

```text
                         ┌─────────────────┐
                         │     FastAPI     │
                         │       API       │
                         └────────┬────────┘
                                  │
                 ┌────────────────┼────────────────┐
                 │                │                │
                 ▼                ▼                ▼
          Image Processing   Semantic        Matching /
             Service         Processing      Review
                 │             Service        Service
                 │                │                │
                 ▼                ▼                ▼
          OpenAI Vision      OpenAI           Cosine
             Model          Embeddings       Similarity
                 │                │                │
                 └────────────┬───┴────────────────┘
                              │
                              ▼
                        Mismatch Guard
                              │
                   ┌──────────┴──────────┐
                   │                     │
                   ▼                     ▼
                Accepted              Rejected
                   │                     │
                   └──────────┬──────────┘
                              ▼
                         PostgreSQL
                              │
                  ┌───────────┼───────────┐
                  ▼           ▼           ▼
               Metadata   Suggestions   AI Logs
```

## Main Features

### Structured Image Analysis

Images are analyzed using an OpenAI vision model.

The model returns structured metadata including:

- subject
- category
- caption
- attributes
- confidence

The response is validated before being persisted.

### Semantic Embeddings

Embeddings are generated for both:

- image captions
- post title and content

The vectors are stored in PostgreSQL and reused for future matching operations.

Embedding generation is idempotent. Existing vectors are returned instead of unnecessarily repeating an AI request.

### Relevance Matching

For a post, the system compares its embedding against available image embeddings using cosine similarity.

Candidates are ranked from most to least semantically relevant.

### Mismatch Guard

Ranking alone is not enough to determine whether an image is safe to use.

The mismatch guard checks:

- semantic similarity
- vision confidence
- whether the detected image subject is supported by the post

A candidate can therefore rank first and still be rejected.

If no candidate satisfies the guard, the system returns:

```json
{
  "status": "no_confident_match",
  "selected_image_id": null
}
```

This prevents the system from forcing an irrelevant image into a post.

### Human Review

Suggestions are persisted with:

- post ID
- image ID
- similarity score
- guard status
- rejection reason
- review status

Accepted suggestions can then be approved or rejected through the API.

### AI Usage and Failure Tracking

AI operations are logged with information including:

- operation
- model
- input reference
- input tokens
- output tokens
- estimated cost
- status
- error information

This provides visibility into AI usage and failures.

### Idempotency

Successful image processing and embedding generation are idempotent.

Repeating an operation for an already processed resource returns the existing result instead of generating another unnecessary AI call.

## Evaluation

The matching pipeline was evaluated using a small labeled dataset containing 10 post/image pairs across multiple categories.

The dataset includes:

- red fox
- gray wolf
- brown bear
- bald eagle
- mountain
- forest
- city
- software development
- sports car
- coffee

### Initial Result

The first evaluation produced:

```text
Correct: 5/10
Top-1 Precision: 0.500
```

Diagnosis showed that the expected images were ranking correctly, but the mismatch guard was rejecting several valid candidates.

### Guard Tuning

The semantic similarity threshold was adjusted based on the labeled evaluation data.

This improved the result to:

```text
Correct: 9/10
Top-1 Precision: 0.900
```

The remaining failure involved the detected subject `Wolf` and the plural form `wolves` in the post.

Simple subject normalization was then added.

### Final Result

```text
Correct: 10/10
Top-1 Precision: 1.000
```

This score represents performance on the project's small, purpose-built evaluation dataset. It should not be interpreted as general production accuracy.

### Negative Control

A deliberately unrelated post about building REST APIs with FastAPI was also tested against the image library.

The highest image similarity was approximately:

```text
0.128
```

With the configured acceptance threshold of:

```text
0.30
```

all candidates were rejected.

The system correctly returned:

```text
status: no_confident_match
selected_image_id: null
```

This provides a basic check that improving recall on the positive evaluation examples did not cause the known unrelated example to receive a forced match.

## Tech Stack

- Python 3.11
- FastAPI
- SQLAlchemy
- PostgreSQL
- Pydantic
- OpenAI API
- Docker Compose
- pytest

## Project Structure

```text
image-relevance-auto-tagging/
│
├── app/
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── main.py
│
├── data/
│   └── images/
│
├── evaluation/
│   ├── eval_set.json
│   ├── evaluate.py
│   └── diagnose.py
│
├── scripts/
│   ├── seed_eval_data.py
│   └── prepare_eval_data.py
│
├── tests/
│
├── BUILDLOG.md
├── DESIGN.md
├── EVIDENCE.md
├── capstone.yaml
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd image-relevance-auto-tagging
```

### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy:

```text
.env.example
```

to:

```text
.env
```

Then configure your OpenAI API key.

Example:

```env
OPENAI_API_KEY=your_api_key_here
```

Never commit the real `.env` file.

### 5. Start PostgreSQL

```powershell
docker compose up -d
```

Verify:

```powershell
docker compose ps
```

### 6. Start the API

```powershell
uvicorn app.main:app --reload
```

Swagger documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## Evaluation Dataset

Seed the development evaluation records:

```powershell
python -m scripts.seed_eval_data
```

Prepare metadata and embeddings:

```powershell
python -m scripts.prepare_eval_data
```

This step can make OpenAI API calls for resources that have not already been processed.

## Run Evaluation

```powershell
python -m evaluation.evaluate
```

The final development evaluation produced:

```text
Correct: 10/10
Top-1 Precision: 1.000
```

Diagnostic candidate information can be inspected with:

```powershell
python -m evaluation.diagnose
```

## Run Tests

```powershell
pytest -v
```

The automated suite covers deterministic parts of the system such as similarity calculations, validation, and mismatch-guard behavior.

## API Examples

### Process an Image

```text
POST /images/{image_id}/process
```

Runs vision analysis and persists structured metadata.

### Embed an Image

```text
POST /images/{image_id}/embed
```

Generates or returns the existing image embedding.

### Embed a Post

```text
POST /posts/{post_id}/embed
```

Generates or returns the existing post embedding.

### Find Images for a Post

```text
GET /posts/{post_id}/images
```

Ranks image candidates and applies the mismatch guard.

### System Report

```text
GET /reports/system
```

Reports:

- image processing state
- AI call count
- failed AI calls
- estimated cost
- human review backlog

### Failure Report

```text
GET /reports/failures
```

Returns recent recorded AI failures for operational inspection.

## Example System Report

During final development verification:

```json
{
  "images": {
    "total": 10,
    "completed": 10,
    "failed": 0,
    "needs_review": 0
  },
  "ai": {
    "calls": 35,
    "failed_calls": 1,
    "estimated_cost": 0
  }
}
```

The failed AI call is a historical development failure retained in the log for visibility.

## Design Decisions

### Why embeddings instead of keyword matching?

Image captions and article content can describe the same concept using different words. Semantic embeddings allow relevance to be measured beyond exact keyword overlap.

### Why use a mismatch guard?

The highest similarity score does not necessarily represent a safe or relevant match.

The guard provides an explicit acceptance layer after ranking.

### Why allow no match?

Forcing the best available image is dangerous when every available image is irrelevant.

The system therefore supports:

```text
no_confident_match
```

as a valid result.

### Why store AI call logs?

AI-powered systems introduce variable cost and external failure modes.

Persisting AI usage makes those operations observable instead of treating model calls as invisible implementation details.

### Why use idempotency?

Repeated requests should not unnecessarily repeat paid AI operations.

Existing successful metadata and embeddings are therefore reused.

## Limitations

The current project is intentionally small and has several limitations:

- The evaluation dataset contains only 10 labeled positive examples.
- Thresholds were tuned against this project-specific dataset.
- Subject normalization uses simple linguistic rules rather than a full NLP pipeline.
- Embeddings are stored directly in PostgreSQL rather than a dedicated vector database.
- Processing is currently synchronous.
- The project does not include a production job queue.
- The current cost model is an estimate and should not be treated as billing data.
- The project uses a small local image corpus rather than a large production media library.

These trade-offs keep the project understandable while still demonstrating the full AI processing, matching, safety, evaluation, and review pipeline.

## Future Improvements

Possible next steps include:

- background processing with a task queue
- retry policies with exponential backoff
- larger labeled evaluation datasets
- Precision@K and Recall@K metrics
- vector indexing with pgvector or a dedicated vector database
- richer entity and subject matching
- automated threshold experiments
- monitoring dashboards
- authentication and role-based review permissions
- object storage for image assets

## Documentation

Additional project documentation:

- `DESIGN.md` — architecture and design decisions
- `BUILDLOG.md` — implementation history and evaluation tuning
- `EVIDENCE.md` — verification and evaluation evidence
- `capstone.yaml` — project metadata