---
name: structlog PrintLogger compatibility
description: Which structlog processors are incompatible with PrintLoggerFactory
---

When using `structlog.PrintLoggerFactory()` (the default non-stdlib factory), the `structlog.stdlib.add_logger_name` processor crashes with `AttributeError: 'PrintLogger' object has no attribute 'name'`.

**Why:** `add_logger_name` reads `logger.name` which only exists on stdlib `logging.Logger` objects, not on structlog's own `PrintLogger`.

**How to apply:** Remove `structlog.stdlib.add_logger_name` from the shared_processors list when using PrintLoggerFactory. Only include it when using `structlog.stdlib.LoggerFactory()`.
