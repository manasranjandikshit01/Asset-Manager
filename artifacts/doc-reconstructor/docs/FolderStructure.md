# Folder Structure

```mermaid
graph TD
    ROOT["📁 doc-reconstructor/"]

    ROOT --> APP["📁 app/"]
    ROOT --> TESTS["📁 tests/"]
    ROOT --> DOCS["📁 docs/"]
    ROOT --> STORAGE["📁 storage/"]
    ROOT --> REQ["📄 requirements.txt"]
    ROOT --> ENV["📄 .env.example"]
    ROOT --> RUN["📄 run.py"]

    APP --> MAIN["📄 main.py\nFastAPI app factory"]
    APP --> API_DIR["📁 api/"]
    APP --> CONFIG["📁 config/\nsettings.py"]
    APP --> CORE["📁 core/\nexceptions.py · logging.py"]
    APP --> MODELS["📁 models/\njob.py · document.py"]
    APP --> SCHEMAS["📁 schemas/\nupload.py · job.py"]
    APP --> REPOS["📁 repositories/\njob_repository.py"]
    APP --> SVCS["📁 services/\njob · storage · pipeline"]
    APP --> PROC["📁 processing/"]
    APP --> EXPORT["📁 export/\npdf_exporter.py"]
    APP --> UTILS["📁 utils/\nfile_utils · validators"]
    APP --> MW["📁 middleware/\nerror_handler · logging"]

    API_DIR --> ROUTER["📄 router.py"]
    API_DIR --> DEPS["📄 deps.py\nDependency injection"]
    API_DIR --> EP["📁 endpoints/\nhealth · upload · jobs"]

    PROC --> PIPE["📄 pipeline.py\nOrchestrator"]
    PROC --> IMG["📁 image_processing/\n8 processors"]
    PROC --> LAY["📁 layout/\nbase · detector"]
    PROC --> OCR["📁 ocr/\nbase · router · 5 engines"]
    PROC --> RSN["📁 reasoning/\nbase · grammar · reconstruction · prompts"]
    PROC --> REC["📁 reconstruction/\nbase · pdf_reconstructor"]

    STORAGE --> UPL["📁 uploads/\nInput files"]
    STORAGE --> OUT["📁 outputs/\nReconstructed PDFs"]
```

---

## Full File Tree

```
doc-reconstructor/
├── run.py                          # Entry point — starts uvicorn
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
│
├── app/
│   ├── main.py                     # FastAPI app factory + lifespan
│   │
│   ├── api/
│   │   ├── router.py               # Aggregates all routers under /api
│   │   ├── deps.py                 # Dependency injection factories
│   │   └── endpoints/
│   │       ├── health.py           # GET /api/health
│   │       ├── upload.py           # POST /api/upload
│   │       └── jobs.py             # GET /api/job, /result, /download
│   │
│   ├── config/
│   │   └── settings.py             # Pydantic Settings (env vars)
│   │
│   ├── core/
│   │   ├── exceptions.py           # Full exception hierarchy
│   │   └── logging.py              # structlog configuration
│   │
│   ├── models/                     # Domain objects
│   │   ├── job.py                  # Job, JobStatus, ProcessingStage
│   │   └── document.py             # SemanticDocument + all sub-types
│   │
│   ├── schemas/                    # API request/response schemas
│   │   ├── upload.py               # UploadResponse
│   │   └── job.py                  # JobStatusResponse, JobResultResponse
│   │
│   ├── repositories/
│   │   └── job_repository.py       # Abstract + InMemory implementation
│   │
│   ├── services/
│   │   ├── job_service.py          # Job lifecycle management
│   │   ├── storage_service.py      # Async file I/O
│   │   └── pipeline_service.py     # Bridges API → Pipeline
│   │
│   ├── processing/
│   │   ├── pipeline.py             # 15-stage orchestrator
│   │   │
│   │   ├── image_processing/       # Stage 4: Image Enhancement
│   │   │   ├── base.py             # ImageProcessor interface
│   │   │   ├── deskew.py           # Rotation correction
│   │   │   ├── denoise.py          # Noise reduction
│   │   │   ├── shadow_removal.py   # Shadow elimination
│   │   │   ├── threshold.py        # Adaptive binarisation
│   │   │   ├── perspective.py      # Perspective warp correction
│   │   │   ├── border_removal.py   # Scanner border crop
│   │   │   ├── contrast.py         # CLAHE contrast enhancement
│   │   │   └── resolution.py       # DPI upscaling
│   │   │
│   │   ├── layout/                 # Stages 6-8: Layout
│   │   │   ├── base.py             # LayoutDetector interface + DTOs
│   │   │   └── detector.py         # DefaultLayoutDetector (stub)
│   │   │
│   │   ├── ocr/                    # Stages 9-10: OCR
│   │   │   ├── base.py             # OCREngine interface + DTOs
│   │   │   ├── router.py           # Engine selection router
│   │   │   ├── handwriting.py      # HandwritingOCREngine (stub)
│   │   │   ├── printed.py          # PrintedOCREngine (stub)
│   │   │   ├── math_ocr.py         # MathOCREngine (stub)
│   │   │   ├── table_ocr.py        # TableOCREngine (stub)
│   │   │   └── mixed.py            # MixedOCREngine (stub)
│   │   │
│   │   ├── reasoning/              # Stages 11-13: AI Reasoning
│   │   │   ├── base.py             # Abstract reasoning interfaces
│   │   │   ├── grammar.py          # Grammar correction engine (stub)
│   │   │   ├── reconstruction.py   # Semantic model builder (stub)
│   │   │   └── prompts.py          # LLM prompt templates
│   │   │
│   │   └── reconstruction/         # Stage 14: Layout Reconstruction
│   │       ├── base.py             # PDFReconstructorInterface + DTOs
│   │       └── pdf_reconstructor.py # ReportLab-based reconstructor
│   │
│   ├── export/
│   │   └── pdf_exporter.py         # Writes PDF bytes to storage
│   │
│   ├── utils/
│   │   ├── file_utils.py           # Extension detection, MIME sniffing
│   │   └── validators.py           # Upload validation (size, type, magic)
│   │
│   └── middleware/
│       ├── error_handler.py        # Global exception → JSON response
│       └── logging_middleware.py   # Per-request structured logging
│
├── tests/
│   └── test_api.py                 # Integration tests (pytest + TestClient)
│
├── docs/
│   ├── README.md                   # This file — project overview
│   ├── Architecture.md             # Architecture diagrams + decisions
│   ├── Pipeline.md                 # Per-stage pipeline documentation
│   ├── API.md                      # Full REST API reference
│   └── FolderStructure.md          # Folder tree + diagram
│
└── storage/
    ├── uploads/                    # Uploaded source documents
    └── outputs/                    # Reconstructed PDF files
```
