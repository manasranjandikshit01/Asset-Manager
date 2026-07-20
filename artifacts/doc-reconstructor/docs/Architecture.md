# Architecture

## Design Principles

This system follows **Clean Architecture** with **SOLID principles**:

- **Single Responsibility** — each module has one job
- **Open/Closed** — extend via plugins without modifying core
- **Liskov Substitution** — all OCR/AI engines are interchangeable
- **Interface Segregation** — narrow interfaces per concern
- **Dependency Inversion** — business logic depends on abstractions only

---

## Architecture Diagram

```mermaid
graph TB
    Client(["HTTP Client"])
    subgraph API["API Layer (FastAPI)"]
        upload["/api/upload"]
        status["/api/job/{id}"]
        result["/api/result/{id}"]
        download["/api/download/{id}"]
        health["/api/health"]
    end
    subgraph Services["Service Layer"]
        JS[JobService]
        SS[StorageService]
        PS[PipelineService]
    end
    subgraph Repo["Repository Layer"]
        JR[JobRepository\n«interface»]
        MemJR[InMemoryJobRepository]
        DBJR[DatabaseJobRepository\n«future»]
    end
    subgraph Pipeline["Processing Pipeline"]
        IMG[Image Processing Module]
        LAY[Layout Detection Module]
        OCR[OCR Module]
        RSN[AI Reasoning Module]
        REC[Reconstruction Module]
        EXP[Export Module]
    end
    subgraph Models["Domain Models"]
        Job[Job]
        SemDoc[SemanticDocument]
    end
    subgraph Storage["Storage"]
        Uploads[uploads/]
        Outputs[outputs/]
    end

    Client --> API
    API --> Services
    Services --> Repo
    Services --> Pipeline
    Repo --> MemJR
    Repo -.->|"swap"| DBJR
    Pipeline --> Models
    Services --> Storage
    Pipeline --> Storage
```

---

## Layer Responsibilities

### API Layer (`app/api/`)
- Receives HTTP requests
- Validates input (file type, size)
- Returns immediate responses (job IDs)
- Delegates all work to the service layer
- Never contains business logic

### Service Layer (`app/services/`)
- **JobService** — manages job lifecycle (create, advance, complete, fail)
- **StorageService** — file I/O for uploads and outputs
- **PipelineService** — bridges API → Pipeline (enqueues background tasks)

### Repository Layer (`app/repositories/`)
- Abstracts data persistence behind an interface
- Current implementation: in-memory (single process)
- Replace with any persistence backend by implementing `JobRepository`

### Processing Layer (`app/processing/`)
- Contains all AI/model integration points
- Each stage is an independent module
- No stage depends on another stage's internals
- All modules expose clean abstract interfaces

### Domain Models (`app/models/`)
- `Job` — tracks processing lifecycle and state
- `SemanticDocument` — intermediate representation between OCR and PDF

---

## Plugin Architecture

### Adding a New OCR Engine

1. Subclass `OCREngine` from `app/processing/ocr/base.py`
2. Implement `engine_name`, `supported_content_types`, and `recognise()`
3. Register with the `OCRRouter`:

```python
router.register("handwriting", MyNewOCREngine())
```

No other code changes required.

### Adding a New Layout Detector

1. Subclass `LayoutDetector` from `app/processing/layout/base.py`
2. Implement `detect()`, `classify()`, `detect_text_regions()`
3. Pass to `ReconstructionPipeline`:

```python
pipeline = ReconstructionPipeline(
    storage_service=storage,
    layout_detector=MyLayoutDetector(),
)
```

### Adding a New PDF Backend

1. Subclass `PDFReconstructorInterface` from `app/processing/reconstruction/base.py`
2. Implement `reconstruct()` using your preferred library
3. Pass to `ReconstructionPipeline`:

```python
pipeline = ReconstructionPipeline(
    storage_service=storage,
    pdf_reconstructor=WeasyPrintReconstructor(),
)
```

---

## Dependency Flow

```mermaid
graph LR
    API --> Services
    Services --> Repositories
    Services --> Processing
    Processing --> Models
    Models --> Pydantic
    Processing --> |"plugins"| AIModels["AI Models\n(external)"]
    Repositories --> |"current"| Memory["In-Memory Store"]
    Repositories --> |"future"| DB["PostgreSQL / MongoDB"]
```

The critical rule: **arrows always point inward**. AI models and databases are
implementation details — business logic never imports them directly.

---

## Job State Machine

```mermaid
stateDiagram-v2
    [*] --> QUEUED : upload accepted
    QUEUED --> PROCESSING : pipeline starts
    PROCESSING --> COMPLETED : all stages succeed
    PROCESSING --> FAILED : any stage throws
    COMPLETED --> [*] : PDF available for download
    FAILED --> [*] : error details available
```

---

## Concurrency Model

- Upload endpoint is fully async (`async def` route handler)
- `asyncio.create_task()` runs pipeline stages without blocking the HTTP server
- `InMemoryJobRepository` uses `asyncio.Lock` for safe concurrent access
- Each pipeline stage is an `async def` function — I/O-bound work (file reads, API calls) should be awaited
- CPU-bound stages (image processing, model inference) should use `asyncio.to_thread()` or a process pool
