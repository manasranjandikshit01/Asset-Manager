"""Prompt templates for LLM-based reasoning stages.

Prompts are kept here as named constants so they can be versioned,
A/B tested, and updated without touching business logic.
"""
from __future__ import annotations

from string import Template


# ---------------------------------------------------------------------------
# Grammar correction prompts
# ---------------------------------------------------------------------------

GRAMMAR_CORRECTION_SYSTEM = """You are a document transcription specialist.
You will receive raw text extracted from handwritten documents by an OCR engine.
Your task is to correct spelling, grammar, and obvious OCR misreads while
preserving the original meaning, structure, and any domain-specific terminology.

Rules:
- Fix spelling errors and grammatical mistakes.
- Correct obvious OCR errors (e.g. '0' for 'O', 'l' for '1', 'rn' for 'm').
- Preserve paragraph breaks and line structure.
- Do NOT add information that is not in the original.
- Do NOT summarise or paraphrase.
- Return ONLY the corrected text, nothing else."""

GRAMMAR_CORRECTION_USER = Template("""Correct the following OCR-extracted text:

$raw_text""")


# ---------------------------------------------------------------------------
# Heading detection prompts
# ---------------------------------------------------------------------------

HEADING_DETECTION_SYSTEM = """You are a document structure analyst.
Identify which lines are headings and at what heading level (H1–H6).
Return a JSON array of objects with fields: line_index (int), heading_level (1-6)."""

HEADING_DETECTION_USER = Template("""Analyse the following text and identify headings:

$text""")


# ---------------------------------------------------------------------------
# Reading order prompts
# ---------------------------------------------------------------------------

READING_ORDER_SYSTEM = """You are a document layout expert.
Given a list of text regions with their bounding box coordinates, determine
the natural reading order.  Return a JSON array of region indices in order."""

READING_ORDER_USER = Template("""Determine reading order for these regions:

$regions_json""")


# ---------------------------------------------------------------------------
# List reconstruction prompts
# ---------------------------------------------------------------------------

LIST_RECONSTRUCTION_SYSTEM = """You are a document formatter.
Identify list items in the text and determine whether they are ordered (numbered)
or unordered (bulleted).  Return structured JSON."""

LIST_RECONSTRUCTION_USER = Template("""Identify and structure list items in:

$text""")


# ---------------------------------------------------------------------------
# Formatting inference prompts
# ---------------------------------------------------------------------------

FORMATTING_INFERENCE_SYSTEM = """You are a typography expert.
Infer the appropriate formatting for each text block: font size, bold, italic,
alignment, and spacing.  Base your decisions on the semantic role of each block
(heading, body text, caption, etc.).  Return JSON."""

FORMATTING_INFERENCE_USER = Template("""Infer formatting for these blocks:

$blocks_json""")


def render(template: Template, **kwargs: str) -> str:
    """Render a prompt template with the given substitutions."""
    return template.substitute(**kwargs)
