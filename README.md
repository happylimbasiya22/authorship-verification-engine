# Authorship Verification with Temporal Reconciliation

A deterministic, replayable authorship conflict-resolution engine for academic documents from multiple sources.

## Features

- JSON and CSV ingestion
- TF-IDF + cosine similarity
- Similarity conflict threshold: 0.70
- Temporal reconciliation
- Duplicate event detection using SHA-256 hashes
- Deterministic resolution rules
- Audit trail
- Replay
- Idempotency
- Five required edge-case fixtures
- pytest test suite
- Lightweight browser dashboard

## Requirements

Python 3.10+ recommended.

## Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Run API

```bash
cd backend
python run.py
```

API: http://127.0.0.1:8000  
Swagger docs: http://127.0.0.1:8000/docs

## Run dashboard

Because the browser dashboard calls the local API, serve the frontend with any simple local server.

From the project root:

```bash
cd frontend
python -m http.server 5500
```

Open:

http://127.0.0.1:5500

## API

### POST /events

Accepts:

```json
{
  "id": "paper_001",
  "source": "arXiv",
  "timestamp": "2024-06-01T10:00:00Z",
  "title": "Deep Learning for NLP",
  "abstract": "This paper explores...",
  "authors": ["John Doe"],
  "citation_count": 10
}
```

### POST /events/batch

Send an array of events.

### POST /upload

Upload JSON or CSV.

### GET /decisions

Returns current authorship decisions.

### GET /audit

Returns audit records.

### POST /replay

Reprocesses the supplied event stream deterministically.

### POST /reset

Clears the in-memory engine.

## Resolution rules

1. Exact duplicate event -> retain existing decision.
2. Same document ID from different sources -> prefer more complete metadata.
3. High stylistic similarity (>= 0.70) -> compare temporal evidence.
4. High similarity -> earliest submission is preferred when timestamps are not close.
5. High similarity + timestamps within 24 hours -> prefer more complete metadata.
6. If still tied -> higher citation count.
7. Final tie -> lexicographically smaller document ID.

## Fixtures

`backend/data/fixtures/`

- duplicate_id.json
- stylistic_conflict.json
- late_submission.json
- missing_fields.json
- close_timestamp_conflict.json

## Tests

From `backend`:

```bash
pytest -q
```

## Hackathon demo

1. Start the API.
2. Start the frontend.
3. Upload `backend/data/fixtures/stylistic_conflict.json`.
4. Show the similarity conflict.
5. Open the audit trail.
6. Explain the deterministic rule and confidence.
7. Replay the same events and demonstrate the same decision.

## Design principles

Determinism, replayability, idempotency, auditability, graceful degradation, and local-only processing.
