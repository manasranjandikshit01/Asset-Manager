# Handwritten Document Reconstruction System

> Accepts handwritten documents and returns professionally formatted computer-written PDFs.

This is **not** an OCR application. The goal is full document reconstruction — preserving structure, hierarchy, spacing, and formatting from handwritten source material.

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env

# Start the server
python run.py
```

The API will be available at `http://localhost:8000`.  
Interactive API docs: `http://localhost:8000/docs`

---

## Supported Input Formats

| Format | MIME Type          |
|--------|--------------------|
| PDF    | application/pdf    |
| JPG    | image/jpeg         |
| JPEG   | image/jpeg         |
| PNG    | image/png          |
| TIFF   | image/tiff         |
| BMP    | image/bmp          |

**Output:** PDF only.

---

## API Endpoints

| Method | Path                      | Description                        |
|--------|---------------------------|------------------------------------|
| POST   | `/api/upload`             | Upload a document → returns job_id |
| GET    | `/api/job/{job_id}`       | Real-time processing status        |
| GET    | `/api/result/{job_id}`    | Final result metadata              |
| GET    | `/api/download/{job_id}`  | Download the reconstructed PDF     |
| GET    | `/api/health`             | Service health check               |

See [API.md](./API.md) for full request/response schemas.

---

## Processing Pipeline

The system processes documents through 15 sequential stages:

```
Upload → Validation → Image Extraction → Image Enhancement → Page Restoration
→ Layout Detection → Content Classification → Text Detection → OCR Routing
→ Handwriting Recognition → Grammar Correction → Document Understanding
→ Semantic Modelling → Layout Reconstruction → PDF Generation
```

See [Pipeline.md](./Pipeline.md) for details on each stage.

---

## Architecture

Built on Clean Architecture principles:

- **API Layer** — FastAPI REST endpoints
- **Service Layer** — Business logic, job orchestration
- **Processing Layer** — Independent stage modules
- **Repository Layer** — Data access abstraction
- **Domain Models** — Job, SemanticDocument, etc.

See [Architecture.md](./Architecture.md) for the full architecture description.

---

## Configuration

All configuration is via environment variables or `.env` file:

| Variable                    | Default            | Description                         |
|-----------------------------|--------------------|-------------------------------------|
| `PORT`                      | `8000`             | HTTP port                           |
| `UPLOAD_DIR`                | `storage/uploads`  | Directory for uploaded files        |
| `OUTPUT_DIR`                | `storage/outputs`  | Directory for reconstructed PDFs    |
| `MAX_FILE_SIZE_MB`          | `50`               | Maximum upload size in MB           |
| `ALLOWED_EXTENSIONS`        | `pdf,jpg,jpeg,png,tiff,bmp` | Accepted file types        |
| `PROCESSING_TIMEOUT_SECONDS`| `300`              | Max processing time per job         |
| `LOG_LEVEL`                 | `INFO`             | Logging verbosity                   |
| `LOG_FORMAT`                | `json`             | `json` or `console`                 |

---

## Running Tests

```bash
pip install pytest httpx
python -m pytest tests/ -v
```

---

## Integrating AI Models

Every AI model integration point is marked with a `# TODO:` comment.  
See [Architecture.md](./Architecture.md) for the plugin architecture guide.

Key integration points:

| Module | Location | Suggested Models |
|--------|----------|-----------------|
| Handwriting OCR | `app/processing/ocr/handwriting.py` | TrOCR, Google Vision AI, Azure OCR |
| Printed OCR | `app/processing/ocr/printed.py` | Tesseract, PaddleOCR, doctr |
| Math OCR | `app/processing/ocr/math_ocr.py` | Mathpix, LaTeX-OCR, UniMERNet |
| Table OCR | `app/processing/ocr/table_ocr.py` | Table Transformer, Amazon Textract |
| Layout Detection | `app/processing/layout/detector.py` | LayoutLMv3, YOLOv8, Detectron2 |
| Grammar Correction | `app/processing/reasoning/grammar.py` | GPT-4o, Claude 3.5, Llama 3 |
| Image Enhancement | `app/processing/image_processing/` | OpenCV, scikit-image |
