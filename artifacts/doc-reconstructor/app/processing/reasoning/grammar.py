"""Grammar correction engine — fixes OCR errors and grammatical mistakes."""
from __future__ import annotations

from app.core.logging import get_logger
from app.processing.ocr.base import OCRResult
from app.processing.reasoning.base import (
    CorrectedDocument,
    CorrectedText,
    GrammarCorrectionInterface,
)
from app.processing.reasoning.prompts import (
    GRAMMAR_CORRECTION_SYSTEM,
    GRAMMAR_CORRECTION_USER,
    render,
)

logger = get_logger(__name__)


class GrammarCorrectionEngine(GrammarCorrectionInterface):
    """Corrects grammar, spelling, and OCR misreads in extracted text.

    Designed to be driven by an LLM — swap the provider without changing
    business logic by implementing the prompt call in the TODO block.
    """

    async def correct(self, ocr_result: OCRResult) -> CorrectedDocument:
        """Apply grammar and contextual correction to all OCR pages.

        TODO: Replace the stub with a real LLM call, e.g.:

          ── OpenAI GPT-4o ─────────────────────────────────────────────────
          from openai import AsyncOpenAI
          client = AsyncOpenAI()

          async def _call_llm(raw_text: str) -> str:
              response = await client.chat.completions.create(
                  model="gpt-4o",
                  messages=[
                      {"role": "system", "content": GRAMMAR_CORRECTION_SYSTEM},
                      {"role": "user",   "content": render(
                          GRAMMAR_CORRECTION_USER, raw_text=raw_text)},
                  ],
                  temperature=0.1,
              )
              return response.choices[0].message.content

          ── Anthropic Claude 3.5 Sonnet ───────────────────────────────────
          import anthropic
          client = anthropic.AsyncAnthropic()
          message = await client.messages.create(
              model="claude-3-5-sonnet-20241022",
              max_tokens=4096,
              system=GRAMMAR_CORRECTION_SYSTEM,
              messages=[{"role": "user", "content": raw_text}],
          )

          ── Local model via Ollama ─────────────────────────────────────────
          import httpx
          async with httpx.AsyncClient() as c:
              r = await c.post("http://localhost:11434/api/generate",
                               json={"model": "llama3", "prompt": raw_text})
        """
        pages: list[CorrectedText] = []
        for page in ocr_result.pages:
            raw = page.full_text
            logger.debug("grammar_correction_stub", page_index=page.page_index, chars=len(raw))

            # TODO: Call LLM here — for now return original text unchanged
            corrected_text = raw  # placeholder

            pages.append(CorrectedText(
                original=raw,
                corrected=corrected_text,
                confidence=0.0,
                corrections_made=0,
                page_index=page.page_index,
            ))

        return CorrectedDocument(pages=pages)
