"""Document reconstruction engine — builds the SemanticDocument from corrected text."""
from __future__ import annotations

from app.core.logging import get_logger
from app.models.document import (
    BoundingBox,
    BlockType,
    DocumentBlock,
    DocumentMetadata,
    DocumentPage,
    Formatting,
    PageMargins,
    Paragraph,
    SemanticDocument,
    Sentence,
    Word,
)
from app.processing.reasoning.base import CorrectedDocument, DocumentReconstructionInterface

logger = get_logger(__name__)


class DocumentReconstructionEngine(DocumentReconstructionInterface):
    """Builds the SemanticDocument from corrected text and layout data.

    This is the bridge between the reasoning layer and the reconstruction
    engine.  It maps corrected text + layout regions → SemanticDocument.
    """

    async def build_semantic_model(
        self,
        corrected: CorrectedDocument,
        layout_result,
        job,
    ) -> SemanticDocument:
        """Construct the full SemanticDocument.

        TODO: Enhance this method to:
          1. Use LLM to detect headings, lists, and tables from corrected text.
          2. Infer font sizes and weights from heading levels.
          3. Reconstruct reading order from layout bounding boxes.
          4. Map each corrected text block to a layout region.
          5. Build Word → Sentence → Paragraph → Block hierarchy.
          6. Detect and reconstruct tables from TableOCR output.
          7. Calculate confidence scores per block.
        """
        logger.debug("semantic_model_build_stub", job_id=job.id)

        pages: list[DocumentPage] = []
        for page_idx, corrected_page in enumerate(corrected.pages):
            blocks = self._text_to_blocks(corrected_page.corrected, page_idx, layout_result)
            page_w = layout_result.page_widths[page_idx] if page_idx < len(layout_result.page_widths) else 2480.0
            page_h = layout_result.page_heights[page_idx] if page_idx < len(layout_result.page_heights) else 3508.0

            doc_page = DocumentPage(
                page_number=page_idx + 1,
                width=page_w,
                height=page_h,
                blocks=blocks,
                margins=PageMargins(top=100, bottom=100, left=100, right=100),
            )
            pages.append(doc_page)

        metadata = DocumentMetadata(
            source_filename=job.input_filename,
            page_count=len(pages),
            overall_confidence=0.0,
        )

        return SemanticDocument(metadata=metadata, pages=pages)

    def _text_to_blocks(
        self,
        text: str,
        page_idx: int,
        layout_result,
    ) -> list[DocumentBlock]:
        """Convert plain corrected text into DocumentBlock objects.

        Uses layout regions if available; falls back to paragraph splitting.
        """
        blocks: list[DocumentBlock] = []
        layout_regions = layout_result.regions_for_page(page_idx)

        if layout_regions:
            for order, region in enumerate(layout_regions):
                paragraph = Paragraph(
                    text=text,
                    sentences=[Sentence(
                        text=text,
                        words=[Word(
                            text=text,
                            bounding_box=region.bounding_box,
                            confidence=region.confidence,
                        )],
                        bounding_box=region.bounding_box,
                        confidence=region.confidence,
                    )],
                    bounding_box=region.bounding_box,
                    confidence=region.confidence,
                    reading_order=order,
                )
                block = DocumentBlock(
                    block_type=region.block_type,
                    bounding_box=region.bounding_box,
                    reading_order=order,
                    confidence=region.confidence,
                    paragraphs=[paragraph],
                )
                blocks.append(block)
        else:
            # Fallback: split on double newlines
            raw_paras = [p.strip() for p in text.split("\n\n") if p.strip()]
            for order, para_text in enumerate(raw_paras):
                bbox = BoundingBox(x=100, y=100 + order * 200, width=2280, height=150)
                paragraph = Paragraph(text=para_text, bounding_box=bbox, reading_order=order)
                blocks.append(DocumentBlock(
                    block_type=BlockType.PARAGRAPH,
                    bounding_box=bbox,
                    reading_order=order,
                    paragraphs=[paragraph],
                ))

        return blocks
