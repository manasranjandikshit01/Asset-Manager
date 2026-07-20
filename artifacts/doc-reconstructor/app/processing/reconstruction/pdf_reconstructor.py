"""PDF reconstructor — generates the final PDF from the SemanticDocument.

Uses ReportLab as the PDF generation backend.  The reconstruction engine
reads ONLY from the SemanticDocument — it never accesses images or raw OCR.
"""
from __future__ import annotations

import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.core.exceptions import ReconstructionError
from app.core.logging import get_logger
from app.models.document import BlockType, SemanticDocument, TextAlignment
from app.processing.reconstruction.base import PDFReconstructorInterface, ReconstructionResult

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Style helpers
# ---------------------------------------------------------------------------

def _build_styles() -> dict[str, ParagraphStyle]:
    """Build ReportLab paragraph styles mapped to semantic block types."""
    base = getSampleStyleSheet()

    heading_sizes = {1: 24, 2: 20, 3: 16, 4: 14, 5: 12, 6: 11}
    styles: dict[str, ParagraphStyle] = {}

    for level, size in heading_sizes.items():
        styles[f"h{level}"] = ParagraphStyle(
            f"Heading{level}",
            parent=base["Normal"],
            fontSize=size,
            fontName="Helvetica-Bold",
            spaceBefore=size * 0.8,
            spaceAfter=size * 0.4,
            leading=size * 1.3,
        )

    styles["body"] = ParagraphStyle(
        "Body",
        parent=base["Normal"],
        fontSize=11,
        fontName="Helvetica",
        spaceBefore=4,
        spaceAfter=6,
        leading=15,
    )
    styles["list_item"] = ParagraphStyle(
        "ListItem",
        parent=styles["body"],
        leftIndent=20,
        bulletIndent=10,
    )
    styles["header"] = ParagraphStyle(
        "Header",
        parent=base["Normal"],
        fontSize=9,
        fontName="Helvetica",
        textColor=colors.grey,
    )
    styles["footer"] = ParagraphStyle(
        "Footer",
        parent=styles["header"],
    )
    return styles


# ---------------------------------------------------------------------------
# Reconstructor
# ---------------------------------------------------------------------------

class PDFReconstructor(PDFReconstructorInterface):
    """Generates a reconstructed PDF from the SemanticDocument using ReportLab.

    Layout decisions are driven entirely by the SemanticDocument's block
    types, formatting hints, and reading order.

    TODO: Enhance reconstruction with:
      - Font embedding from the inferred font_name / font_style fields.
      - Image insertion from ImageBlock.image_path.
      - Full table rendering from TableBlock cells with borders.
      - Header / footer rendering on every page via ReportLab's
        SimpleDocTemplate onFirstPage / onLaterPages callbacks.
      - Weasyprint as an alternative backend for HTML → PDF rendering
        (simpler styling, supports CSS).
      - LaTeX backend (pypandoc + TeX Live) for academic documents.
    """

    def __init__(self) -> None:
        self._styles = _build_styles()

    async def reconstruct(self, document: SemanticDocument) -> ReconstructionResult:
        """Generate a PDF from the SemanticDocument."""
        logger.info("pdf_reconstruction_start", page_count=len(document.pages))

        try:
            pdf_bytes = self._build_pdf(document)
            return ReconstructionResult(
                pdf_bytes=pdf_bytes,
                page_count=len(document.pages),
                metadata={
                    "title": document.metadata.title,
                    "author": document.metadata.author,
                    "source_filename": document.metadata.source_filename,
                    "overall_confidence": document.average_confidence,
                },
            )
        except Exception as exc:
            logger.error("pdf_reconstruction_failed", error=str(exc))
            raise ReconstructionError(f"PDF reconstruction failed: {exc}") from exc

    def _build_pdf(self, document: SemanticDocument) -> bytes:
        """Build the PDF using ReportLab Platypus."""
        buffer = io.BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
            leftMargin=25 * mm,
            rightMargin=25 * mm,
            title=document.metadata.title or document.metadata.source_filename,
            author=document.metadata.author or "Document Reconstruction System",
        )

        story = []
        for page in document.pages:
            for block in sorted(page.blocks, key=lambda b: b.reading_order):
                elements = self._render_block(block)
                story.extend(elements)

            # Page break between document pages (except the last)
            if page.page_number < len(document.pages):
                from reportlab.platypus import PageBreak
                story.append(PageBreak())

        doc.build(story)
        return buffer.getvalue()

    def _render_block(self, block) -> list:  # noqa: ANN001
        """Convert a DocumentBlock to ReportLab flowable elements."""
        elements = []

        if block.block_type == BlockType.HEADING:
            level = block.heading_level or 1
            level = max(1, min(6, level))
            style = self._styles[f"h{level}"]
            text = self._block_text(block)
            elements.append(Paragraph(text, style))

        elif block.block_type == BlockType.LIST_ITEM:
            style = self._styles["list_item"]
            text = f"• {self._block_text(block)}"
            elements.append(Paragraph(text, style))

        elif block.block_type == BlockType.TABLE and block.table:
            table_element = self._render_table(block.table)
            if table_element:
                elements.append(table_element)
            elements.append(Spacer(1, 6))

        elif block.block_type == BlockType.HEADER:
            elements.append(Paragraph(self._block_text(block), self._styles["header"]))

        elif block.block_type == BlockType.FOOTER:
            elements.append(Paragraph(self._block_text(block), self._styles["footer"]))

        else:
            # Default: treat as body paragraph
            style = self._styles["body"]
            text = self._block_text(block)
            if text.strip():
                elements.append(Paragraph(text, style))
                if block.space_after:
                    elements.append(Spacer(1, block.space_after))

        return elements

    @staticmethod
    def _block_text(block) -> str:  # noqa: ANN001
        """Extract the plain text from a block."""
        parts = []
        for para in block.paragraphs:
            parts.append(para.text)
        return " ".join(parts) if parts else ""

    def _render_table(self, table_block) -> Table | None:  # noqa: ANN001
        """Render a TableBlock as a ReportLab Table."""
        if not table_block.cells:
            return None

        # Build a 2D grid
        grid: list[list[str]] = [
            [""] * table_block.cols for _ in range(table_block.rows)
        ]
        for cell in table_block.cells:
            if cell.row < table_block.rows and cell.col < table_block.cols:
                grid[cell.row][cell.col] = cell.text

        tbl = Table(grid)
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8E8E8")),
            ("FONTNAME",   (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",   (0, 0), (-1, -1), 10),
            ("GRID",       (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN",     (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F8F8")]),
        ]))
        return tbl
