"""Abstract OCR engine interface.

The business logic never imports a concrete OCR library.  All OCR
interactions go through ``OCREngine``.  Adding a new engine is as
simple as subclassing and registering it with the ``OCRRouter``.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from app.models.document import BoundingBox


@dataclass
class OCRWord:
    """Single word result from an OCR engine."""

    text: str
    confidence: float
    bounding_box: BoundingBox
    is_handwritten: bool = True


@dataclass
class OCRLine:
    """A line of recognised text."""

    text: str
    words: list[OCRWord] = field(default_factory=list)
    confidence: float = 0.0
    bounding_box: BoundingBox | None = None


@dataclass
class OCRPageResult:
    """OCR output for a single page."""

    page_index: int
    lines: list[OCRLine] = field(default_factory=list)
    full_text: str = ""
    average_confidence: float = 0.0
    engine_name: str = "unknown"


@dataclass
class OCRResult:
    """Aggregated OCR output for the entire document."""

    pages: list[OCRPageResult] = field(default_factory=list)

    @property
    def full_text(self) -> str:
        return "\n\n".join(p.full_text for p in self.pages)


class OCREngine(ABC):
    """Abstract interface for any OCR engine.

    Supports: handwriting, printed text, math, tables, and mixed content.
    """

    @property
    @abstractmethod
    def engine_name(self) -> str:
        """Unique identifier for this engine (e.g. 'tesseract', 'google_vision')."""

    @property
    @abstractmethod
    def supported_content_types(self) -> frozenset[str]:
        """Set of content type strings this engine can handle.

        Possible values: 'handwriting', 'printed', 'math', 'table', 'mixed'
        """

    @abstractmethod
    async def recognise(self, image_bytes: bytes, page_index: int = 0) -> OCRPageResult:
        """Run recognition on a single page image.

        Args:
            image_bytes: Enhanced page image bytes.
            page_index:  Zero-based index of the page in the document.

        Returns:
            ``OCRPageResult`` with all recognised lines and words.

        Raises:
            OCRError: If recognition fails unrecoverably.
        """

    async def is_available(self) -> bool:
        """Return True if the underlying model/service is available.

        Override in concrete engines to perform a health-check.
        """
        return True
