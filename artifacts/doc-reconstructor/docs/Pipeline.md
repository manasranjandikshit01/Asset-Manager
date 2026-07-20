# Processing Pipeline

The pipeline processes every uploaded document through 15 ordered stages.
Each stage is independent and communicates via well-defined data structures.

---

## Pipeline Diagram

```mermaid
flowchart TD
    A["📄 Document Upload\nPOST /api/upload"] --> B
    B["✅ Input Validation\nFile type · Size · Magic bytes"] --> C
    C["🖼️ Image Extraction\nPDF→images · Multi-page support"] --> D
    D["🔧 Image Enhancement\n8 independent processors"] --> E
    E["🔄 Page Restoration\nSuper-resolution · Inpainting"] --> F
    F["📐 Layout Detection\nBlock regions · Reading order"] --> G
    G["🏷️ Content Classification\nHeading · Paragraph · Table · List"] --> H
    H["🔍 Text Detection\nText region extraction"] --> I
    I["🔀 OCR Routing\nSelect engine per region type"] --> J
    J["✍️ Handwriting Recognition\nWord · Line · Confidence"] --> K
    K["📝 Grammar & Context Correction\nLLM-powered correction"] --> L
    L["🧠 Document Understanding\nStructure · Hierarchy · Formatting"] --> M
    M["📊 Semantic Document Model\nDocument→Page→Block→Paragraph→Word"] --> N
    N["🏗️ Layout Reconstruction\nMap semantic model → PDF layout"] --> O
    O["📑 PDF Generation\nReportLab · Fonts · Tables · Spacing"] --> P
    P["⬇️ Return Final PDF\nGET /api/download/{job_id}"]

    style A fill:#4CAF50,color:#fff
    style P fill:#2196F3,color:#fff
    style D fill:#FF9800,color:#fff
    style J fill:#9C27B0,color:#fff
    style K fill:#9C27B0,color:#fff
    style M fill:#F44336,color:#fff
```

---

## Stage Details

### Stage 1 — Document Upload
**Module:** `app/api/endpoints/upload.py`

Accepts the file via multipart form upload.  Immediately returns a `job_id`.
The pipeline runs asynchronously — the HTTP response is never blocked on processing.

---

### Stage 2 — Input Validation
**Module:** `app/utils/validators.py`

| Check | Detail |
|-------|--------|
| Empty file | Reject zero-byte uploads |
| File size | Configurable via `MAX_FILE_SIZE_MB` |
| Extension | Allowlist from `ALLOWED_EXTENSIONS` |
| Magic bytes | Content matches declared extension |

---

### Stage 3 — Image Extraction
**Module:** `app/processing/pipeline.py` → `_extract_images()`

Converts source documents to per-page image bytes:
- **PDF** → `pdf2image` (poppler) or `PyMuPDF`
- **Images** → direct Pillow load, single-page

**TODO:** Integrate `pdf2image` or `PyMuPDF` for real PDF extraction.

---

### Stage 4 — Image Enhancement
**Module:** `app/processing/image_processing/`

8 independent processors applied in sequence:

```mermaid
flowchart LR
    A[Raw Image] --> B[Deskew]
    B --> C[Denoise]
    C --> D[Shadow Removal]
    D --> E[Adaptive Threshold]
    E --> F[Perspective Correction]
    F --> G[Border Removal]
    G --> H[Contrast Enhancement]
    H --> I[Resolution Enhancement]
    I --> J[Enhanced Image]
```

Each processor implements `ImageProcessor.process(bytes) → bytes`.  
Add, remove, or reorder processors without changing the pipeline.

---

### Stage 5 — Page Restoration
**Module:** `app/processing/pipeline.py` → `_restore_pages()`

Post-enhancement restoration for degraded documents.

**TODO:** Integrate super-resolution (Real-ESRGAN) or inpainting (LaMa) for severely degraded pages.

---

### Stage 6 — Layout Detection
**Module:** `app/processing/layout/detector.py`

Detects structural regions on each page:

| Region Type | Description |
|-------------|-------------|
| Heading     | Section titles (H1–H6) |
| Paragraph   | Body text blocks |
| List        | Bulleted or numbered lists |
| Table       | Tabular data |
| Image       | Embedded figures |
| Header      | Page header area |
| Footer      | Page footer area |

**TODO:** Integrate LayoutLMv3, Detectron2, or YOLOv8 fine-tuned on DocLayNet.

---

### Stage 7 — Content Classification
**Module:** `app/processing/layout/detector.py` → `classify()`

Refines initial detections — distinguishes headings from bold paragraphs, ordered from unordered lists, etc.

**TODO:** Fine-tuned BERT or LayoutLMv3 classifier.

---

### Stage 8 — Text Detection
**Module:** `app/processing/layout/detector.py` → `detect_text_regions()`

Filters and sorts regions to extract only text-bearing blocks in reading order.

---

### Stage 9 — OCR Routing
**Module:** `app/processing/ocr/router.py`

Routes each region to the most suitable OCR engine:

| Content Type | Engine |
|--------------|--------|
| handwriting  | `HandwritingOCREngine` |
| printed      | `PrintedOCREngine` |
| math         | `MathOCREngine` |
| table        | `TableOCREngine` |
| mixed        | `MixedOCREngine` |

---

### Stage 10 — Handwriting Recognition
**Module:** `app/processing/ocr/handwriting.py`

The primary OCR stage.  Returns `Word → Line → Page` hierarchy with confidence scores.

**TODO:** Integrate TrOCR, Google Cloud Vision AI, Azure OCR, or EasyOCR.

---

### Stage 11 — Grammar & Context Correction
**Module:** `app/processing/reasoning/grammar.py`

LLM-powered correction of OCR misreads, spelling errors, and grammatical mistakes.
Uses prompt templates from `app/processing/reasoning/prompts.py`.

**TODO:** Connect to OpenAI GPT-4o, Claude 3.5 Sonnet, or a local Ollama model.

---

### Stage 12 — Document Understanding
**Module:** `app/processing/reasoning/reconstruction.py`

Higher-level semantic analysis:
- Heading hierarchy detection
- List reconstruction
- Reading order verification
- Formatting inference

---

### Stage 13 — Semantic Document Model
**Module:** `app/models/document.py`

Produces the `SemanticDocument` intermediate representation:

```
SemanticDocument
└── DocumentPage (1..N)
    └── DocumentBlock (heading | paragraph | list | table | image)
        ├── Paragraph
        │   └── Sentence
        │       └── Word (text, confidence, bounding_box)
        ├── TableBlock (rows × cols of TableCell)
        └── ImageBlock (path, caption)
```

Every block carries: `BoundingBox`, `Formatting`, `confidence`, `reading_order`.

---

### Stage 14 — Layout Reconstruction
**Module:** `app/processing/reconstruction/pdf_reconstructor.py`

Maps the `SemanticDocument` → ReportLab Platypus flowables:

| Block Type | ReportLab Element |
|------------|------------------|
| Heading    | `Paragraph` with bold style (H1–H6 sizes) |
| Paragraph  | `Paragraph` with body style |
| List item  | `Paragraph` with bullet prefix |
| Table      | `Table` with cell borders |
| Page break | `PageBreak` |

---

### Stage 15 — PDF Generation
**Module:** `app/processing/reconstruction/pdf_reconstructor.py` + `app/export/pdf_exporter.py`

- `PDFReconstructor.reconstruct()` — builds PDF bytes via ReportLab
- `PDFExporter.export()` — writes bytes to `storage/outputs/{job_id}.pdf`
- Client downloads via `GET /api/download/{job_id}`

---

## Error Handling

Each stage can raise a typed exception:

| Exception | Stage | HTTP Status |
|-----------|-------|-------------|
| `ValidationError` | Validation | 422 |
| `StorageError` | Upload/Download | 500 |
| `ImageProcessingError` | Enhancement | 500 |
| `LayoutDetectionError` | Layout | 500 |
| `OCRError` | Any OCR stage | 500 |
| `ReasoningError` | Grammar/Understanding | 500 |
| `ReconstructionError` | Reconstruction | 500 |
| `ExportError` | PDF Export | 500 |
| `PipelineTimeoutError` | Any stage | 504 |

All failures set the job status to `FAILED` with a structured error message.
