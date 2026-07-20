# Handwritten Document Reconstruction System

Accepts handwritten documents (PDF, JPG, PNG, TIFF, BMP) and reconstructs them as professionally formatted computer-written PDFs using a 15-stage AI processing pipeline.

## Run & Operate

- `cd artifacts/doc-reconstructor && python run.py` — start the Python FastAPI server (port 8000)
- `pip install -r artifacts/doc-reconstructor/requirements.txt` — install Python dependencies
- `python -m pytest artifacts/doc-reconstructor/tests/ -v` — run API tests
- `http://localhost:8000/docs` — Swagger UI (interactive API docs)
- `http://localhost:8000/redoc` — ReDoc API docs

## Stack

- Python 3.11, FastAPI, uvicorn
- Pydantic v2 + pydantic-settings (config + validation)
- structlog (structured JSON logging)
- ReportLab (PDF generation)
- Pillow (image handling)
- asyncio (background job processing)
- In-memory job repository (swap for DB-backed impl)

## Where things live

_Populate as you build — short repo map plus pointers to the source-of-truth file for DB schema, API contracts, theme files, etc._

## Architecture decisions

_Populate as you build — non-obvious choices a reader couldn't infer from the code (3-5 bullets)._

## Product

_Describe the high-level user-facing capabilities of this app once they exist._

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

_Populate as you build — sharp edges, "always run X before Y" rules._

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
