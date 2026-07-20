"""Abstract base class for image processing operations.

Each concrete processor implements a single, focused transformation.
Processors are composable and can be chained in any order.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from app.core.logging import get_logger

logger = get_logger(__name__)


class ImageProcessor(ABC):
    """Interface for a single image transformation step.

    All processors accept raw image bytes and return processed image bytes.
    This design keeps processors independent of each other and of the
    pipeline orchestrator — swap or reorder them without side-effects.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable name for this processor (used in logs)."""

    @abstractmethod
    async def process(self, image_bytes: bytes) -> bytes:
        """Apply the transformation and return the result.

        Args:
            image_bytes: Raw image data (any supported format).

        Returns:
            Processed image bytes in the same or converted format.

        Raises:
            ImageProcessingError: If the transformation fails.
        """

    async def __call__(self, image_bytes: bytes) -> bytes:
        logger.debug("image_processor_start", processor=self.name)
        result = await self.process(image_bytes)
        logger.debug("image_processor_done", processor=self.name)
        return result
