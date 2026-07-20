"""Abstract interfaces for the AI reasoning module.

The reasoning engine operates on OCR output and produces semantically
corrected, structurally understood text.  Any LLM or NLP model can be
plugged in by implementing these interfaces.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from app.processing.ocr.base import OCRResult


@dataclass
class CorrectedText:
    """Result of grammar and context correction."""

    original: str
    corrected: str
    confidence: float = 0.0
    corrections_made: int = 0
    page_index: int = 0


@dataclass
class CorrectedDocument:
    """Full document after grammar and semantic correction."""

    pages: list[CorrectedText] = field(default_factory=list)

    @property
    def full_corrected_text(self) -> str:
        return "\n\n".join(p.corrected for p in self.pages)


class GrammarCorrectionInterface(ABC):
    """Abstract interface for grammar and context correction engines."""

    @abstractmethod
    async def correct(self, ocr_result: OCRResult) -> CorrectedDocument:
        """Apply grammar and contextual correction to OCR output.

        Args:
            ocr_result: Raw OCR output from all pages.

        Returns:
            ``CorrectedDocument`` with corrected text per page.
        """


class DocumentReconstructionInterface(ABC):
    """Abstract interface for the document understanding and semantic modelling stage."""

    @abstractmethod
    async def build_semantic_model(
        self,
        corrected: CorrectedDocument,
        layout_result,  # LayoutResult — avoid circular import with string annotation
        job,            # Job
    ):
        """Build the ``SemanticDocument`` from corrected text and layout.

        Args:
            corrected:     Grammar-corrected document text.
            layout_result: Detected layout regions.
            job:           The current job (for metadata).

        Returns:
            ``SemanticDocument`` — the intermediate representation.
        """
