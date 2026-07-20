"""Abstract interface for the PDF reconstruction engine.

The reconstruction engine reads ONLY from the SemanticDocument.
It never accesses the original image or OCR output directly.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from app.models.document import SemanticDocument


@dataclass
class ReconstructionResult:
    """Output of the reconstruction engine — ready-to-export PDF bytes."""

    pdf_bytes: bytes = b""
    page_count: int = 0
    metadata: dict = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


class PDFReconstructorInterface(ABC):
    """Abstract interface for reconstructing a PDF from the semantic model.

    Implementors decide the PDF generation library (ReportLab, WeasyPrint,
    pdfminer, fpdf2, LaTeX, etc.).  The SemanticDocument is the only input.
    """

    @abstractmethod
    async def reconstruct(self, document: SemanticDocument) -> ReconstructionResult:
        """Generate a PDF from the semantic document model.

        Args:
            document: The fully populated SemanticDocument.

        Returns:
            ``ReconstructionResult`` containing PDF bytes and metadata.

        Raises:
            ReconstructionError: If PDF generation fails.
        """
