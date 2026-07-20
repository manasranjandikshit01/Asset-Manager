"""Abstract interfaces for layout detection.

Business logic never depends on a concrete layout detector — only on
these abstract types.  Plug in any model (YOLOv8, LayoutLMv3, Detectron2,
etc.) by subclassing ``LayoutDetector``.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from app.models.document import BoundingBox, BlockType


@dataclass
class DetectedRegion:
    """A single region detected by the layout model."""

    block_type: BlockType
    bounding_box: BoundingBox
    confidence: float = 0.0
    page_index: int = 0
    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass
class LayoutResult:
    """Full layout detection output for all pages."""

    regions: list[DetectedRegion] = field(default_factory=list)
    page_widths: list[float] = field(default_factory=list)
    page_heights: list[float] = field(default_factory=list)
    reading_order: list[int] = field(default_factory=list)  # indices into regions

    def regions_for_page(self, page_index: int) -> list[DetectedRegion]:
        return [r for r in self.regions if r.page_index == page_index]


class LayoutDetector(ABC):
    """Abstract interface for document layout detection models.

    Implementors plug in any layout model without touching business logic.
    """

    @abstractmethod
    async def detect(self, page_images: list[bytes]) -> LayoutResult:
        """Detect all regions across all page images.

        Args:
            page_images: One bytes entry per page (enhanced image bytes).

        Returns:
            ``LayoutResult`` with all detected regions.
        """

    @abstractmethod
    async def classify(self, layout_result: LayoutResult) -> LayoutResult:
        """Refine region classifications after initial detection.

        Some models detect generic regions; a separate classifier can
        distinguish headings from paragraphs, lists from captions, etc.

        Args:
            layout_result: Output of ``detect()``, modified in-place.

        Returns:
            The updated ``LayoutResult``.
        """

    @abstractmethod
    async def detect_text_regions(self, layout_result: LayoutResult) -> list[DetectedRegion]:
        """Return only text-bearing regions in reading order."""
