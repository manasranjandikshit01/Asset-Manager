"""Handwriting OCR engine — stub plugin for handwritten text recognition."""
from __future__ import annotations

from app.core.logging import get_logger
from app.models.document import BoundingBox
from app.processing.ocr.base import OCREngine, OCRLine, OCRPageResult, OCRWord

logger = get_logger(__name__)


class HandwritingOCREngine(OCREngine):
    """Recognises handwritten text on document page images.

    This is the primary engine for this system.  Replace the stub with
    one of the integrations listed in the TODO block below.
    """

    @property
    def engine_name(self) -> str:
        return "handwriting_ocr"

    @property
    def supported_content_types(self) -> frozenset[str]:
        return frozenset({"handwriting", "mixed"})

    async def recognise(self, image_bytes: bytes, page_index: int = 0) -> OCRPageResult:
        """Run handwriting recognition on a single page image.

        TODO: Integrate one of the following engines:
          ── Google Cloud Vision AI ────────────────────────────────────────
          from google.cloud import vision
          client = vision.ImageAnnotatorClient()
          image = vision.Image(content=image_bytes)
          response = client.document_text_detection(image=image)
          full_text = response.full_text_annotation.text

          ── Microsoft Azure Computer Vision ──────────────────────────────
          from azure.cognitiveservices.vision.computervision import ComputerVisionClient
          # Use read_in_stream() + get_read_result() for async handwriting

          ── Amazon Textract ───────────────────────────────────────────────
          import boto3
          client = boto3.client("textract")
          response = client.analyze_document(Document={"Bytes": image_bytes},
                                             FeatureTypes=["TABLES", "FORMS"])

          ── Tesseract OCR (open-source, lower accuracy on handwriting) ────
          import pytesseract
          from PIL import Image
          img = Image.open(io.BytesIO(image_bytes))
          data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)

          ── TrOCR (HuggingFace, state-of-the-art for handwriting) ─────────
          from transformers import TrOCRProcessor, VisionEncoderDecoderModel
          processor = TrOCRProcessor.from_pretrained("microsoft/trocr-large-handwritten")
          model = VisionEncoderDecoderModel.from_pretrained("microsoft/trocr-large-handwritten")

          ── EasyOCR (open-source, decent handwriting support) ─────────────
          import easyocr
          reader = easyocr.Reader(["en"], gpu=True)
          results = reader.readtext(image_bytes)
        """
        logger.debug("handwriting_ocr_stub", page_index=page_index)

        # Stub: return placeholder text to allow pipeline flow
        stub_line = OCRLine(
            text="[TODO: Handwriting OCR output — integrate a real engine]",
            words=[
                OCRWord(
                    text="[OCR_STUB]",
                    confidence=0.0,
                    bounding_box=BoundingBox(x=0, y=0, width=100, height=30),
                    is_handwritten=True,
                )
            ],
            confidence=0.0,
            bounding_box=BoundingBox(x=0, y=0, width=2280, height=60),
        )

        return OCRPageResult(
            page_index=page_index,
            lines=[stub_line],
            full_text=stub_line.text,
            average_confidence=0.0,
            engine_name=self.engine_name,
        )
