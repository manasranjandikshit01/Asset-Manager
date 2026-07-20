"""Math OCR engine — recognises mathematical expressions and equations."""
from __future__ import annotations

from app.core.logging import get_logger
from app.processing.ocr.base import OCREngine, OCRPageResult

logger = get_logger(__name__)


class MathOCREngine(OCREngine):
    """Recognises handwritten and typeset mathematical expressions.

    Outputs LaTeX markup that can be rendered in the reconstructed PDF.
    """

    @property
    def engine_name(self) -> str:
        return "math_ocr"

    @property
    def supported_content_types(self) -> frozenset[str]:
        return frozenset({"math"})

    async def recognise(self, image_bytes: bytes, page_index: int = 0) -> OCRPageResult:
        """Recognise mathematical notation and return LaTeX.

        TODO: Integrate one of:
          - Mathpix API (best-in-class, cloud, paid):
              POST https://api.mathpix.com/v3/text
              with image_bytes and API credentials

          - LaTeX-OCR (open-source, runs locally):
              from pix2tex.cli import LatexOCR
              model = LatexOCR()
              result = model(Image.open(io.BytesIO(image_bytes)))

          - InftyReader (academic, supports complex equations)

          - UniMERNet (recent, strong on handwritten math):
              Available on HuggingFace: wanderkid/unimernet
        """
        logger.debug("math_ocr_stub", page_index=page_index)
        return OCRPageResult(
            page_index=page_index,
            full_text="[TODO: LaTeX output from Math OCR]",
            average_confidence=0.0,
            engine_name=self.engine_name,
        )
