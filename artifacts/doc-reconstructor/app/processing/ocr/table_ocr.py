"""Table OCR engine — extracts structured data from table regions."""
from __future__ import annotations

from app.core.logging import get_logger
from app.processing.ocr.base import OCREngine, OCRPageResult

logger = get_logger(__name__)


class TableOCREngine(OCREngine):
    """Extracts tabular data from detected table regions.

    Returns structured cell data rather than plain text so the
    reconstruction engine can render a proper formatted table.
    """

    @property
    def engine_name(self) -> str:
        return "table_ocr"

    @property
    def supported_content_types(self) -> frozenset[str]:
        return frozenset({"table"})

    async def recognise(self, image_bytes: bytes, page_index: int = 0) -> OCRPageResult:
        """Extract table structure and cell content.

        TODO: Integrate one of:
          - Microsoft Table Transformer (TATR) — HuggingFace:
              from transformers import TableTransformerForObjectDetection
              model = TableTransformerForObjectDetection.from_pretrained(
                  "microsoft/table-transformer-structure-recognition")

          - PaddleOCR table recognition:
              from paddleocr import PPStructure
              table_engine = PPStructure(table=True)
              result = table_engine(image_bytes)

          - Camelot (for PDF tables — stream or lattice mode):
              import camelot
              tables = camelot.read_pdf("file.pdf", pages="1")

          - Amazon Textract TABLES feature:
              response = client.analyze_document(
                  Document={"Bytes": image_bytes},
                  FeatureTypes=["TABLES"])
        """
        logger.debug("table_ocr_stub", page_index=page_index)
        return OCRPageResult(
            page_index=page_index,
            full_text="[TODO: Table OCR structured output]",
            average_confidence=0.0,
            engine_name=self.engine_name,
        )
