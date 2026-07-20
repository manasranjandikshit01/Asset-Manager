"""Resolution enhancement processor — upscales low-DPI document images."""
from __future__ import annotations

from app.processing.image_processing.base import ImageProcessor


class ResolutionEnhancementProcessor(ImageProcessor):
    """Upscales document images to a target DPI for improved OCR accuracy.

    Most OCR engines are optimised for 300 DPI.  Images captured at lower
    resolutions benefit from super-resolution upscaling before recognition.
    """

    TARGET_DPI: int = 300

    @property
    def name(self) -> str:
        return "resolution_enhancement"

    async def process(self, image_bytes: bytes) -> bytes:
        """Upscale the image to target DPI if needed.

        TODO: Implement using one of:
          - Simple Lanczos interpolation (Pillow):
              img.resize((new_w, new_h), Image.LANCZOS)
            Fast, good enough for already-clean images.

          - OpenCV super-resolution module (cv2.dnn_superres):
              sr = cv2.dnn_superres.DnnSuperResImpl_create()
              sr.readModel("ESPCN_x4.pb")  # 4× upscale
              sr.setModel("espcn", 4)
              upscaled = sr.upsample(image)

          - Real-ESRGAN or GFPGAN for text-aware super resolution
            (best quality, GPU recommended).

          - doctr's built-in pre-processing handles DPI normalisation
            internally — no manual upscaling needed when using doctr OCR.
        """
        # TODO: Replace stub with actual resolution enhancement implementation
        return image_bytes
