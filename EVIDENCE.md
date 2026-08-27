# Evaluation Evidence

## Labeled Evaluation

The final labeled evaluation corpus contains 10 post/image pairs.

Final result:

- Correct: 10/10
- Top-1 Precision: 1.000
- Similarity threshold: 0.30

The metric represents performance on this small project-specific evaluation corpus and is not intended as a claim of general production accuracy.

## Negative Control

A deliberately unrelated post about building REST APIs with FastAPI was tested against the full image library.

Result:

- status: `no_confident_match`
- selected_image_id: `null`
- all 10 candidates rejected

Highest candidate similarity:

- Urban skyline: approximately 0.128

This remained below the 0.30 acceptance threshold.

## Safety Behavior

The mismatch guard rejects candidates when:

- semantic similarity is below the configured threshold
- vision confidence is below the configured threshold
- the detected image subject is not supported by the post

Rejected suggestions include a human-readable reason.

## Human Review

Suggestions are persisted with:

- post ID
- image ID
- similarity score
- guard status
- rejection reason
- review status

Accepted suggestions can be approved or rejected through the review API.

Candidates rejected by the mismatch guard cannot be approved through the approval endpoint.

## Automated Tests

The automated test suite passes successfully.

Tests cover core deterministic behavior including:

- cosine similarity
- invalid embedding dimensions
- zero vectors
- structured vision metadata validation
- confidence validation
- mismatch guard behavior
- subject mismatch rejection