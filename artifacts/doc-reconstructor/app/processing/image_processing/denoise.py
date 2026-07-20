"""Denoise processor — reduces noise in scanned document images."""
from __future__ import annotations

from app.processing.image_processing.base import ImageProcessor


class DenoiseProcessor(ImageProcessor):
    """Removes digital noise artefacts introduced by scanning or compression.

    Noise reduction is applied before thresholding to prevent it from being
    binarised into false ink marks.
    """

    @property
    def name(self) -> str:
        return "denoise"

    async def process(self, image_bytes: bytes) -> bytes:
        """Apply noise reduction to the image.

        TODO: Implement using one of:
          - cv2.fastNlMeansDenoising for greyscale or
            cv2.fastNlMeansDenoisingColored for colour images
          - Gaussian blur (cv2.GaussianBlur) as a lighter alternative
          - Median filter (cv2.medianBlur) for salt-and-pepper noise
          - Bilateral filter to preserve edges while smoothing flat regions

        Recommended parameters for document scanning:
          - h=10 (filter strength)
          - templateWindowSize=7
          - searchWindowSize=21
        """
        # TODO: Replace stub with actual denoising implementation
        return image_bytes
