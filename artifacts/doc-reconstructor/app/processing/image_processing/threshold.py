"""Adaptive threshold processor — binarises document images."""
from __future__ import annotations

from app.processing.image_processing.base import ImageProcessor


class AdaptiveThresholdProcessor(ImageProcessor):
    """Converts a greyscale document image to binary (black/white).

    Adaptive (local) thresholding handles uneven lighting and shadows far
    better than a single global threshold, making it ideal for handwritten
    documents where ink density varies across the page.
    """

    @property
    def name(self) -> str:
        return "adaptive_threshold"

    async def process(self, image_bytes: bytes) -> bytes:
        """Binarise the image using adaptive local thresholding.

        TODO: Implement using:
          cv2.adaptiveThreshold(
              src=grey_image,
              maxValue=255,
              adaptiveMethod=cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
              thresholdType=cv2.THRESH_BINARY,
              blockSize=11,   # size of neighbourhood area
              C=2,            # constant subtracted from mean
          )

          Otsu's method (cv2.threshold with cv2.THRESH_OTSU) is a good
          alternative for uniformly lit documents.

          Sauvola's method (scikit-image) handles low-contrast handwriting
          better than standard adaptive thresholding.
        """
        # TODO: Replace stub with actual threshold implementation
        return image_bytes
