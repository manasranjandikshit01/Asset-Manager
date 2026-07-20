"""Default layout detector — stub implementation for the plugin interface.

Replace this class with a real model integration (LayoutLMv3, Detectron2,
YOLOv8-document, etc.) without touching the pipeline or business logic.
"""
from __future__ import annotations

from app.core.logging import get_logger
from app.models.document import BlockType, BoundingBox
from app.processing.layout.base import DetectedRegion, LayoutDetector, LayoutResult

logger = get_logger(__name__)


class DefaultLayoutDetector(LayoutDetector):
    """Placeholder layout detector used until a real model is integrated.

    Returns a minimal plausible layout so the end-to-end pipeline can be
    exercised without a real model.
    """

    async def detect(self, page_images: list[bytes]) -> LayoutResult:
        """Generate a stub layout for each page image.

        TODO: Replace with a real layout model, e.g.:
          - Microsoft LayoutLMv3 (HuggingFace transformers):
              from transformers import LayoutLMv3Processor, LayoutLMv3ForTokenClassification
          - Detectron2 with a document-layout config:
              from detectron2.engine import DefaultPredictor
          - PaddleOCR's layout analysis module.
          - YOLOv8 fine-tuned on DocLayNet dataset.
        """
        logger.debug("layout_detection_stub", num_pages=len(page_images))
        regions: list[DetectedRegion] = []
        widths: list[float] = []
        heights: list[float] = []

        for page_idx, _ in enumerate(page_images):
            # Stub: assume A4 at 300 DPI → 2480×3508 pixels
            w, h = 2480.0, 3508.0
            widths.append(w)
            heights.append(h)

            # Stub regions: heading + two paragraphs
            regions.append(DetectedRegion(
                block_type=BlockType.HEADING,
                bounding_box=BoundingBox(x=100, y=100, width=2280, height=150),
                confidence=0.95,
                page_index=page_idx,
            ))
            regions.append(DetectedRegion(
                block_type=BlockType.PARAGRAPH,
                bounding_box=BoundingBox(x=100, y=300, width=2280, height=600),
                confidence=0.90,
                page_index=page_idx,
            ))
            regions.append(DetectedRegion(
                block_type=BlockType.PARAGRAPH,
                bounding_box=BoundingBox(x=100, y=950, width=2280, height=600),
                confidence=0.88,
                page_index=page_idx,
            ))

        reading_order = list(range(len(regions)))
        return LayoutResult(
            regions=regions,
            page_widths=widths,
            page_heights=heights,
            reading_order=reading_order,
        )

    async def classify(self, layout_result: LayoutResult) -> LayoutResult:
        """Refine classification of detected regions.

        TODO: Apply a secondary classifier (e.g. a fine-tuned BERT model)
              to distinguish headings from bold paragraphs, numbered lists
              from bullet lists, etc.
        """
        return layout_result

    async def detect_text_regions(self, layout_result: LayoutResult) -> list[DetectedRegion]:
        """Return text-bearing regions in reading order."""
        text_types = {
            BlockType.HEADING,
            BlockType.PARAGRAPH,
            BlockType.LIST,
            BlockType.LIST_ITEM,
            BlockType.CAPTION,
            BlockType.HEADER,
            BlockType.FOOTER,
        }
        ordered = [layout_result.regions[i] for i in layout_result.reading_order
                   if i < len(layout_result.regions)]
        return [r for r in ordered if r.block_type in text_types]
