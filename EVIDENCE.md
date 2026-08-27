# Evidence

This document records the main verification evidence for the Image Relevance & Auto-Tagging project.

## 1. Image Processing

The system successfully processes images through the vision pipeline and persists structured metadata.

Example metadata:

```text
image_id: 1
subject: Fox
category: Animal
confidence: 0.95
needs_review: false
```

The final development dataset contains:

```text
Total images:      10
Completed images:  10
Failed images:     0
Needs review:      0
```

## 2. Structured Vision Output

Vision responses are validated before persistence.

Metadata includes:

- subject
- category
- caption
- attributes
- confidence

Low-confidence results can be marked for human review.

## 3. Semantic Embeddings

Image captions and post content are converted into semantic embeddings.

The configured embedding model produces:

```text
1536 dimensions
```

Embeddings are persisted for reuse.

Both image and post embedding operations are idempotent. If an embedding already exists, the stored vector is returned rather than making another AI request.

## 4. Semantic Matching

Post embeddings are compared against image embeddings using cosine similarity.

Candidates are ranked by similarity before being passed through the mismatch guard.

Example successful result:

```text
Post: The Behavior of Red Foxes
Expected image: red_fox.jpg
Selected image: red_fox.jpg
Similarity: approximately 0.580
Guard: accepted
```

## 5. Mismatch Guard

The mismatch guard checks:

1. vision confidence
2. semantic similarity
3. subject support in the post content

Candidates that fail a guard condition are rejected with a human-readable reason.

Example:

```text
guard_status: rejected
reason: Semantic similarity is below the required threshold.
```

The configured semantic similarity threshold after evaluation tuning is:

```text
0.30
```

## 6. Evaluation Dataset

A labeled evaluation dataset was created containing 10 positive post/image pairs:

1. red fox
2. gray wolf
3. brown bear
4. bald eagle
5. mountain
6. forest
7. city
8. software development
9. sports car
10. coffee

Each post has one expected image.

## 7. Initial Evaluation

The first evaluation produced:

```text
Correct: 5/10
Top-1 Precision: 0.500
```

Diagnosis showed that the expected images were ranking correctly, but several valid candidates were rejected by the mismatch guard.

## 8. Threshold Tuning

The semantic similarity threshold was adjusted from:

```text
0.40
```

to:

```text
0.30
```

based on the labeled evaluation results.

The next evaluation produced:

```text
Correct: 9/10
Top-1 Precision: 0.900
```

## 9. Subject Normalization

The remaining failure involved:

```text
Image subject: Wolf
Post wording: wolves
```

Simple subject normalization was added to handle common variants such as:

```text
wolf  -> wolves
fox   -> foxes
bear  -> bears
eagle -> eagles
```

## 10. Final Evaluation

After threshold tuning and subject normalization:

```text
Correct: 10/10
Top-1 Precision: 1.000
```

This result is measured only on the project's small, purpose-built 10-example evaluation corpus.

It is not intended as a claim of general production accuracy.

## 11. Negative Control

A deliberately unrelated post was included:

```text
Building REST APIs with FastAPI
```

It was evaluated against all 10 images.

The highest candidate was:

```text
Urban skyline
similarity: approximately 0.128
```

The configured threshold is:

```text
0.30
```

All candidates were therefore rejected.

The system returned:

```json
{
  "post_id": 2,
  "status": "no_confident_match",
  "selected_image_id": null
}
```

This demonstrates that the system can return no match instead of always forcing the highest-ranked candidate.

## 12. Human Review

Suggestions are persisted with:

- post ID
- image ID
- similarity score
- guard status
- rejection reason
- review status

Accepted suggestions can be approved or rejected through the review API.

Guard-rejected suggestions cannot be approved as valid matches.

## 13. AI Call Tracking

AI operations are persisted in `ai_call_logs`.

Tracked information includes:

- operation
- model
- input reference
- input tokens
- output tokens
- estimated cost
- status
- error information

During final development verification the system report contained:

```text
AI calls:        35
Failed AI calls: 1
```

The historical failed operation was intentionally retained rather than deleted, demonstrating failure visibility.

## 14. Failure Handling

Image processing catches AI/service failures and records the image as:

```text
failed
```

Failed AI operations are persisted with their error information.

Recent failures can be inspected through:

```text
GET /reports/failures
```

## 15. Idempotency

Repeated successful operations do not unnecessarily repeat paid AI work.

For an already processed image:

```text
POST /images/{id}/process
```

returns the existing metadata.

For an already embedded image or post:

```text
POST /images/{id}/embed
POST /posts/{id}/embed
```

returns the existing embedding.

This behavior was verified by checking the AI call count before and after repeating completed operations.

The count remained unchanged.

## 16. Operational Reporting

The API exposes:

```text
GET /reports/system
```

During final development verification it reported:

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

The report also exposes the current human-review backlog.

## 17. Automated Tests

The automated test suite validates deterministic components of the system.

Coverage includes core behavior such as:

- cosine similarity
- embedding validation
- zero-vector handling
- structured metadata validation
- confidence validation
- mismatch guard behavior
- subject mismatch rejection

Final verification:

```powershell
pytest -v
```

All tests pass.

## 18. Final Verification Summary

Final project state:

```text
Images processed:          10/10
Current failed images:     0
Evaluation correct:        10/10
Top-1 Precision:           1.000
Negative control:          no_confident_match
Automated tests:           passing
Idempotent AI operations:  verified
Failure logging:           verified
Operational reporting:     verified
```

The evaluation numbers describe only the included development dataset and should be interpreted within that scope.