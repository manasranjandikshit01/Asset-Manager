# API Reference

Base URL: `http://localhost:8000`  
Interactive docs: `http://localhost:8000/docs` (Swagger UI)  
Alternative docs: `http://localhost:8000/redoc` (ReDoc)

---

## POST /api/upload

Upload a handwritten document for reconstruction.

**Request:** `multipart/form-data`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | binary | ✅ | Handwritten document (PDF, JPG, PNG, TIFF, BMP) |

**Response:** `202 Accepted`

```json
{
  "job_id": "3f47a2b1-7c8d-4e9f-a012-b345c678d901",
  "message": "Document upload accepted. Processing has started.",
  "filename": "handwritten_notes.pdf",
  "status": "queued"
}
```

**Error responses:**

| Status | Code | Cause |
|--------|------|-------|
| 422 | `EMPTY_FILE` | File has no content |
| 422 | `FILE_TOO_LARGE` | Exceeds `MAX_FILE_SIZE_MB` |
| 422 | `UNSUPPORTED_FILE_TYPE` | Extension not in allowlist |

**Example (curl):**

```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@handwritten_notes.pdf"
```

---

## GET /api/job/{job_id}

Get the current processing status of a job.

**Path parameters:**

| Param | Type | Description |
|-------|------|-------------|
| `job_id` | UUID string | Job identifier returned by `/api/upload` |

**Response:** `200 OK`

```json
{
  "job_id": "3f47a2b1-7c8d-4e9f-a012-b345c678d901",
  "status": "processing",
  "current_stage": "handwriting_recognition",
  "progress": 0.60,
  "progress_percent": 60.0,
  "created_at": "2024-01-15T10:30:00Z",
  "started_at": "2024-01-15T10:30:01Z",
  "estimated_completion_at": "2024-01-15T10:32:00Z",
  "error_message": null
}
```

**Status values:**

| Status | Meaning |
|--------|---------|
| `queued` | Waiting to start |
| `processing` | Pipeline running |
| `completed` | PDF ready for download |
| `failed` | Error — check `error_message` |

**Processing stages (in order):**

```
upload → validation → image_extraction → image_enhancement → page_restoration
→ layout_detection → content_classification → text_detection → ocr_routing
→ handwriting_recognition → grammar_correction → document_understanding
→ semantic_modelling → layout_reconstruction → pdf_generation → complete
```

**Error responses:**

| Status | Code | Cause |
|--------|------|-------|
| 404 | `JOB_NOT_FOUND` | No job with given ID |

**Example (poll until complete):**

```bash
while true; do
  STATUS=$(curl -s http://localhost:8000/api/job/3f47a2b1-... | jq -r .status)
  echo "Status: $STATUS"
  [[ "$STATUS" == "completed" || "$STATUS" == "failed" ]] && break
  sleep 3
done
```

---

## GET /api/result/{job_id}

Get the result metadata of a completed job.

**Response:** `200 OK` (job completed)

```json
{
  "job_id": "3f47a2b1-7c8d-4e9f-a012-b345c678d901",
  "status": "completed",
  "download_url": "/api/download/3f47a2b1-7c8d-4e9f-a012-b345c678d901",
  "page_count": 3,
  "overall_confidence": 0.91,
  "duration_seconds": 87.4,
  "completed_at": "2024-01-15T10:31:29Z",
  "metadata": {}
}
```

**Error responses:**

| Status | Code | Cause |
|--------|------|-------|
| 404 | `JOB_NOT_FOUND` | No job with given ID |
| 409 | `JOB_NOT_COMPLETE` | Job still processing |

---

## GET /api/download/{job_id}

Download the reconstructed PDF.

**Response:** `200 OK`

- Content-Type: `application/pdf`
- Content-Disposition: `attachment; filename="reconstructed_notes.pdf"`
- Body: raw PDF bytes

**Error responses:**

| Status | Code | Cause |
|--------|------|-------|
| 404 | `JOB_NOT_FOUND` | No job with given ID |
| 409 | `JOB_NOT_COMPLETE` | Job still processing |

**Example:**

```bash
curl -o output.pdf \
  http://localhost:8000/api/download/3f47a2b1-7c8d-4e9f-a012-b345c678d901
```

---

## GET /api/health

Health check endpoint. Returns `200 OK` when the service is ready.

**Response:**

```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "1.0.0",
  "service": "Handwritten Document Reconstruction API"
}
```

---

## Error Response Format

All errors return a consistent JSON structure:

```json
{
  "error_code": "UNSUPPORTED_FILE_TYPE",
  "message": "File extension '.exe' is not supported",
  "detail": "Allowed: bmp, jpeg, jpg, pdf, png, tiff"
}
```

| Field | Description |
|-------|-------------|
| `error_code` | Machine-readable error identifier |
| `message` | Human-readable error description |
| `detail` | Optional additional context |

---

## Complete Workflow

```mermaid
sequenceDiagram
    participant C as Client
    participant API as API Server
    participant P as Pipeline (async)
    participant S as Storage

    C->>API: POST /api/upload (file)
    API->>S: Save upload
    API->>P: Enqueue job (non-blocking)
    API-->>C: 202 { job_id }

    loop Poll until done
        C->>API: GET /api/job/{job_id}
        API-->>C: { status, progress, stage }
    end

    P->>S: Save output PDF
    P->>API: Mark job completed

    C->>API: GET /api/result/{job_id}
    API-->>C: { download_url, page_count, confidence }

    C->>API: GET /api/download/{job_id}
    API->>S: Read PDF bytes
    API-->>C: application/pdf (binary)
```
