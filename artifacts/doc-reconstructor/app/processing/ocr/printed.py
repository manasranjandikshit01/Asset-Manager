"""Printed text OCR engine — for typed or printed regions on a page."""
from __future__ import annotations

from app.core.logging import get_logger
from app.processing.ocr.base import OCREngine, OCRPageResult

logger = get_logger(__name__)


class PrintedOCREngine(OCREngine):
    """Recognises machine-printed text on document pages.

    Suitable for mixed documents that contain both handwritten and
    printed sections (e.g. forms with handwritten answers).
    """

    @property
    def engine_name(self) -> str:
        return "printed_ocr"

    @property
    def supported_content_types(self) -> frozenset[str]:
        return frozenset({"printed"})

    async def recognise(self, image_bytes: bytes, page_index: int = 0) -> OCRPageResult:
        """Recognise printed text on the page.

        TODO: Integrate one of:
          - Tesseract OCR (excellent for printed text):
              pytesseract.image_to_data(img, config="--psm 3 --oem 3")
          - PaddleOCR (fast, multi-language, excellent printed accuracy):
              from paddleocr import PaddleOCR
              ocr = PaddleOCR(use_angle_cls=True, lang="en")
              result = ocr.ocr(image_bytes, cls=True)
          - doctr from Mindee (clean API, good accuracy):
              from doctr.io import DocumentFile
              from doctr.models import ocr_predictor
              model = ocr_predictor(pretrained=True)
              doc = DocumentFile.from_images(image_bytes)
              result = model(doc)
        """
        logger.debug("printed_ocr_stub", page_index=page_index)
        return OCRPageResult(
            page_index=page_index,
            full_text="[TODO: Printed OCR output]",
            average_confidence=0.0,
            engine_name=self.engine_name,
        )
