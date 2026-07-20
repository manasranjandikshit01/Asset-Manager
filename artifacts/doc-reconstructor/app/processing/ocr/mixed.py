"""Mixed content OCR engine — handles pages with both handwritten and printed text."""
from __future__ import annotations

from app.core.logging import get_logger
from app.processing.ocr.base import OCREngine, OCRPageResult

logger = get_logger(__name__)


class MixedOCREngine(OCREngine):
    """Handles pages that contain a mixture of content types.

    Internally dispatches to specialised engines per region, then merges
    results in reading order.  This engine is the most general — use it
    as the fallback when the content type is uncertain.
    """

    @property
    def engine_name(self) -> str:
        return "mixed_ocr"

    @property
    def supported_content_types(self) -> frozenset[str]:
        return frozenset({"handwriting", "printed", "mixed"})

    async def recognise(self, image_bytes: bytes, page_index: int = 0) -> OCRPageResult:
        """Run mixed-content recognition.

        TODO: Implement a region-based dispatch strategy:
          1. Run a content-type classifier on sub-regions of the page
             (e.g. a small CNN or a call to the layout detector).
          2. Route each sub-region to the appropriate specialised engine
             (HandwritingOCREngine, PrintedOCREngine, MathOCREngine).
          3. Collect all sub-region results.
          4. Merge them in reading order.
          5. Return as a unified OCRPageResult.

          Google Document AI is a strong choice here — it handles mixed
          content natively and returns structured form/table data alongside
          plain text.
        """
        logger.debug("mixed_ocr_stub", page_index=page_index)
        return OCRPageResult(
            page_index=page_index,
            full_text="[TODO: Mixed OCR output]",
            average_confidence=0.0,
            engine_name=self.engine_name,
        )
