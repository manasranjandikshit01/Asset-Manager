"""Semantic Document Model — the intermediate representation used across all
reconstruction stages.

Every processing stage reads from and writes to this model.  The PDF
reconstruction engine consumes it as its sole input.
"""
from __future__ import annotations

from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Primitive geometry
# ---------------------------------------------------------------------------


class BoundingBox(BaseModel):
    """Axis-aligned bounding box in pixel coordinates (origin = top-left)."""

    x: float = Field(..., description="Left edge in pixels")
    y: float = Field(..., description="Top edge in pixels")
    width: float = Field(..., description="Width in pixels")
    height: float = Field(..., description="Height in pixels")

    @property
    def x2(self) -> float:
        return self.x + self.width

    @property
    def y2(self) -> float:
        return self.y + self.height

    @property
    def area(self) -> float:
        return self.width * self.height

    @property
    def center(self) -> tuple[float, float]:
        return (self.x + self.width / 2, self.y + self.height / 2)


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------


class TextAlignment(str, Enum):
    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"
    JUSTIFY = "justify"
    UNKNOWN = "unknown"


class FontStyle(str, Enum):
    NORMAL = "normal"
    BOLD = "bold"
    ITALIC = "italic"
    BOLD_ITALIC = "bold_italic"


class Formatting(BaseModel):
    """Typography and layout formatting applied to a text element."""

    font_name: Optional[str] = None
    font_size: Optional[float] = None
    font_style: FontStyle = FontStyle.NORMAL
    alignment: TextAlignment = TextAlignment.LEFT
    line_height: Optional[float] = None
    letter_spacing: Optional[float] = None
    indent: float = 0.0
    is_underlined: bool = False
    is_strikethrough: bool = False
    color: Optional[str] = None  # hex string e.g. "#000000"


# ---------------------------------------------------------------------------
# Atomic text units
# ---------------------------------------------------------------------------


class Word(BaseModel):
    """Smallest recognised text unit."""

    text: str
    bounding_box: BoundingBox
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    is_handwritten: bool = True
    formatting: Formatting = Field(default_factory=Formatting)


class Sentence(BaseModel):
    """Sequence of words forming a single sentence."""

    text: str
    words: list[Word] = Field(default_factory=list)
    bounding_box: BoundingBox
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    formatting: Formatting = Field(default_factory=Formatting)


class Paragraph(BaseModel):
    """Logical paragraph composed of one or more sentences."""

    text: str
    sentences: list[Sentence] = Field(default_factory=list)
    bounding_box: BoundingBox
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    formatting: Formatting = Field(default_factory=Formatting)
    reading_order: int = 0


# ---------------------------------------------------------------------------
# Structural block types
# ---------------------------------------------------------------------------


class BlockType(str, Enum):
    HEADING = "heading"
    PARAGRAPH = "paragraph"
    LIST_ITEM = "list_item"
    LIST = "list"
    TABLE = "table"
    IMAGE = "image"
    HEADER = "header"
    FOOTER = "footer"
    CAPTION = "caption"
    EQUATION = "equation"
    UNKNOWN = "unknown"


class TableCell(BaseModel):
    text: str
    row: int
    col: int
    row_span: int = 1
    col_span: int = 1
    bounding_box: BoundingBox
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class TableBlock(BaseModel):
    """Detected table with its cells."""

    rows: int
    cols: int
    cells: list[TableCell] = Field(default_factory=list)
    bounding_box: BoundingBox
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class ImageBlock(BaseModel):
    """Embedded image or figure region."""

    bounding_box: BoundingBox
    caption: Optional[str] = None
    image_path: Optional[str] = None  # path to extracted image file


class DocumentBlock(BaseModel):
    """A single detected region on a page.

    A block contains either textual content (paragraphs) or a structured
    element (table / image).  ``block_type`` drives reconstruction behaviour.
    """

    block_type: BlockType = BlockType.UNKNOWN
    bounding_box: BoundingBox
    reading_order: int = 0
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    formatting: Formatting = Field(default_factory=Formatting)

    # One of these will be populated depending on block_type
    paragraphs: list[Paragraph] = Field(default_factory=list)
    table: Optional[TableBlock] = None
    image: Optional[ImageBlock] = None

    # Heading level (1–6) — only relevant when block_type == HEADING
    heading_level: Optional[int] = None

    # Spacing from the previous block in points
    space_before: float = 0.0
    space_after: float = 0.0

    # Margins relative to the page in pixels
    margin_left: float = 0.0
    margin_right: float = 0.0


# ---------------------------------------------------------------------------
# Page and Document
# ---------------------------------------------------------------------------


class PageMargins(BaseModel):
    """Page margin measurements in pixels."""

    top: float = 0.0
    bottom: float = 0.0
    left: float = 0.0
    right: float = 0.0


class DocumentPage(BaseModel):
    """Single page of the source document."""

    page_number: int = Field(..., ge=1)
    width: float
    height: float
    dpi: float = 300.0
    blocks: list[DocumentBlock] = Field(default_factory=list)
    margins: PageMargins = Field(default_factory=PageMargins)
    has_header: bool = False
    has_footer: bool = False
    raw_image_path: Optional[str] = None  # path to the (enhanced) page image

    @property
    def text_blocks(self) -> list[DocumentBlock]:
        return [b for b in self.blocks if b.block_type not in (BlockType.IMAGE, BlockType.TABLE)]


class DocumentMetadata(BaseModel):
    """High-level metadata about the source document."""

    title: Optional[str] = None
    author: Optional[str] = None
    language: Optional[str] = None
    page_count: int = 0
    source_filename: str = ""
    overall_confidence: float = 0.0
    extra: dict[str, Any] = Field(default_factory=dict)


class SemanticDocument(BaseModel):
    """Top-level intermediate representation consumed by the reconstruction engine.

    Every pipeline stage populates or refines this object.
    """

    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata)
    pages: list[DocumentPage] = Field(default_factory=list)

    @property
    def all_blocks(self) -> list[DocumentBlock]:
        return [block for page in self.pages for block in page.blocks]

    @property
    def average_confidence(self) -> float:
        blocks = self.all_blocks
        if not blocks:
            return 0.0
        return sum(b.confidence for b in blocks) / len(blocks)
