"""PDF exporter — persists reconstruction results to the output directory."""
from __future__ import annotations

from app.core.exceptions import ExportError
from app.core.logging import get_logger
from app.processing.reconstruction.base import ReconstructionResult

logger = get_logger(__name__)


class PDFExporter:
    """Writes the final PDF bytes to the output storage location.

    Keeps export concerns (where to write, how to name) out of the
    reconstruction engine (what to write).
    """

    def __init__(self, storage_service) -> None:  # noqa: ANN001
        self._storage = storage_service

    async def export(self, result: ReconstructionResult, job_id: str) -> str:
        """Save the reconstructed PDF and return its output path.

        Args:
            result: Output of the PDF reconstructor.
            job_id: The job identifier used to name the output file.

        Returns:
            Absolute path string of the saved PDF.

        Raises:
            ExportError: If the PDF cannot be written.
        """
        if not result.pdf_bytes:
            raise ExportError("Reconstruction produced an empty PDF")

        try:
            output_path = await self._storage.save_output(job_id, result.pdf_bytes)
            logger.info(
                "pdf_exported",
                job_id=job_id,
                output_path=output_path,
                size_bytes=len(result.pdf_bytes),
                page_count=result.page_count,
            )
            return output_path
        except Exception as exc:
            raise ExportError(f"Failed to export PDF for job {job_id}: {exc}") from exc
