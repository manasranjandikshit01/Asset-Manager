"""Border removal processor — crops scanner borders and white margins."""
from __future__ import annotations

from app.processing.image_processing.base import ImageProcessor


class BorderRemovalProcessor(ImageProcessor):
    """Removes extraneous borders introduced by scanner beds or dark edges.

    Scanner borders and bright/dark frame artefacts interfere with layout
    detection by creating false column or margin boundaries.
    """

    @property
    def name(self) -> str:
        return "border_removal"

    async def process(self, image_bytes: bytes) -> bytes:
        """Detect and crop scanner/page borders.

        TODO: Implement using:
          1. Binarise the image.
          2. Find the bounding box of non-background content:
             - cv2.findNonZero on inverted binary image
             - cv2.boundingRect to get x, y, w, h
          3. Crop to that bounding box with a small configurable padding.

          Alternative: Flood-fill from corners to detect connected background
          regions, then crop to the content bounding box.

          For scanner dark borders: threshold at a low value, find the
          largest bright rectangle, and crop to it.
        """
        # TODO: Replace stub with actual border removal implementation
        return image_bytes
