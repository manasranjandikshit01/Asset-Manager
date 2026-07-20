"""OCR router — selects the appropriate OCR engine for each region.

The router inspects each detected region's ``block_type`` and routes it
to the most suitable engine.  All engines are swappable via the plugin
interface.
"""
from __future__ import annotations

from app.core.exceptions import OCRError
from app.core.logging import get_logger
from app.models.document import BlockType
from app.processing.layout.base import DetectedRegion
from app.processing.ocr.base import OCREngine, OCRPageResult, OCRResult

logger = get_logger(__name__)


class OCRRouter:
    """Routes page regions to the correct OCR engine.

    Engine selection priority:
      1. Explicit engine registered for a content type.
      2. Default fallback engine.
    """

    def __init__(self, default_engine: OCREngine) -> None:
        self._default = default_engine
        self._registry: dict[str, OCREngine] = {}

    def register(self, content_type: str, engine: OCREngine) -> None:
        """Register an engine for a specific content type.

        Args:
            content_type: One of 'handwriting', 'printed', 'math', 'table', 'mixed'.
            engine: Concrete ``OCREngine`` implementation.
        """
        self._registry[content_type] = engine
        logger.info("ocr_engine_registered", content_type=content_type, engine=engine.engine_name)

    def _select_engine(self, region: DetectedRegion) -> OCREngine:
        """Return the best engine for a given region."""
        content_type = self._region_content_type(region)
        engine = self._registry.get(content_type, self._default)
        return engine

    @staticmethod
    def _region_content_type(region: DetectedRegion) -> str:
        """Map a region block type to an OCR content type."""
        mapping = {
            BlockType.TABLE: "table",
            BlockType.EQUATION: "math",
        }
        return mapping.get(region.block_type, "handwriting")

    async def process(
        self,
        regions: list[DetectedRegion],
        page_images: list[bytes],
    ) -> OCRResult:
        """Run OCR on all text regions across all pages.

        Args:
            regions:     Text-bearing regions in reading order.
            page_images: Enhanced page images (one per page).

        Returns:
            ``OCRResult`` with recognised text for each page.
        """
        page_results: dict[int, OCRPageResult] = {}

        for region in regions:
            page_idx = region.page_index
            if page_idx >= len(page_images):
                logger.warning("ocr_page_index_out_of_range", page_idx=page_idx)
                continue

            engine = self._select_engine(region)

            try:
                result = await engine.recognise(page_images[page_idx], page_idx)
                if page_idx not in page_results:
                    page_results[page_idx] = result
                else:
                    # Merge lines from multiple regions on the same page
                    page_results[page_idx].lines.extend(result.lines)
                    page_results[page_idx].full_text += "\n" + result.full_text
            except Exception as exc:
                logger.error(
                    "ocr_region_failed",
                    engine=engine.engine_name,
                    page_idx=page_idx,
                    error=str(exc),
                )
                raise OCRError(f"OCR failed on page {page_idx}: {exc}") from exc

        # Ensure every page has a result (even if empty)
        for page_idx in range(len(page_images)):
            if page_idx not in page_results:
                page_results[page_idx] = OCRPageResult(page_index=page_idx)

        ordered = [page_results[i] for i in sorted(page_results)]
        return OCRResult(pages=ordered)
