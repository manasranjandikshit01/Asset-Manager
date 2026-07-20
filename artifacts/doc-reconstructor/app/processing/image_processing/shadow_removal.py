"""Shadow removal processor — eliminates shadows from document scans."""
from __future__ import annotations

from app.processing.image_processing.base import ImageProcessor


class ShadowRemovalProcessor(ImageProcessor):
    """Removes shadows caused by uneven lighting, page curl, or fingers.

    Shadow removal normalises the background brightness and dramatically
    improves binarisation quality on poorly lit scans.
    """

    @property
    def name(self) -> str:
        return "shadow_removal"

    async def process(self, image_bytes: bytes) -> bytes:
        """Detect and remove shadow regions from a document image.

        TODO: Implement using background normalisation:
          1. Convert to greyscale.
          2. Dilate the image to approximate the background
             (large structuring element, e.g. 91×91 kernel).
          3. Compute background = dilated image (smooth it with GaussianBlur).
          4. Subtract background from original (or divide and rescale).
          5. Normalise result to 0–255.

          Alternative: Use illumination correction in LAB colour space —
          normalise the L channel only to preserve ink colour fidelity.
        """
        # TODO: Replace stub with actual shadow removal implementation
        return image_bytes
