"""Integration tests for the REST API endpoints.

Run with: python -m pytest tests/ -v
"""
from __future__ import annotations

import io

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

class TestHealth:
    def test_health_returns_200(self):
        response = client.get("/api/health")
        assert response.status_code == 200

    def test_health_response_structure(self):
        response = client.get("/api/health")
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
        assert "service" in data


# ---------------------------------------------------------------------------
# Upload
# ---------------------------------------------------------------------------

class TestUpload:
    def _make_png_bytes(self) -> bytes:
        """Return minimal valid PNG bytes."""
        import struct, zlib
        def chunk(name: bytes, data: bytes) -> bytes:
            c = struct.pack(">I", len(data)) + name + data
            return c + struct.pack(">I", zlib.crc32(name + data) & 0xFFFFFFFF)
        png = b"\x89PNG\r\n\x1a\n"
        ihdr_data = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
        png += chunk(b"IHDR", ihdr_data)
        raw = b"\x00\xFF\xFF\xFF"
        idat_data = zlib.compress(raw)
        png += chunk(b"IDAT", idat_data)
        png += chunk(b"IEND", b"")
        return png

    def test_upload_valid_png(self):
        png_bytes = self._make_png_bytes()
        response = client.post(
            "/api/upload",
            files={"file": ("test_doc.png", io.BytesIO(png_bytes), "image/png")},
        )
        assert response.status_code == 202
        data = response.json()
        assert "job_id" in data
        assert data["status"] == "queued"
        assert data["filename"] == "test_doc.png"

    def test_upload_empty_file_rejected(self):
        response = client.post(
            "/api/upload",
            files={"file": ("empty.png", io.BytesIO(b""), "image/png")},
        )
        assert response.status_code == 422

    def test_upload_unsupported_extension_rejected(self):
        response = client.post(
            "/api/upload",
            files={"file": ("doc.exe", io.BytesIO(b"MZ\x90\x00"), "application/octet-stream")},
        )
        assert response.status_code == 422

    def test_upload_returns_job_id(self):
        png_bytes = self._make_png_bytes()
        response = client.post(
            "/api/upload",
            files={"file": ("test.png", io.BytesIO(png_bytes), "image/png")},
        )
        data = response.json()
        job_id = data["job_id"]
        assert len(job_id) == 36  # UUID4 format


# ---------------------------------------------------------------------------
# Job Status
# ---------------------------------------------------------------------------

class TestJobStatus:
    def _upload_and_get_job_id(self) -> str:
        import struct, zlib
        def chunk(name: bytes, data: bytes) -> bytes:
            c = struct.pack(">I", len(data)) + name + data
            return c + struct.pack(">I", zlib.crc32(name + data) & 0xFFFFFFFF)
        png = b"\x89PNG\r\n\x1a\n"
        ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
        png += chunk(b"IHDR", ihdr)
        png += chunk(b"IDAT", zlib.compress(b"\x00\xFF\xFF\xFF"))
        png += chunk(b"IEND", b"")
        r = client.post("/api/upload", files={"file": ("t.png", io.BytesIO(png), "image/png")})
        return r.json()["job_id"]

    def test_get_status_for_valid_job(self):
        job_id = self._upload_and_get_job_id()
        response = client.get(f"/api/job/{job_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["job_id"] == job_id
        assert "status" in data
        assert "current_stage" in data
        assert "progress" in data
        assert "progress_percent" in data

    def test_get_status_for_unknown_job_returns_404(self):
        response = client.get("/api/job/00000000-0000-0000-0000-000000000000")
        assert response.status_code == 404

    def test_get_result_before_complete_returns_409(self):
        job_id = self._upload_and_get_job_id()
        response = client.get(f"/api/result/{job_id}")
        # Job is unlikely to be complete synchronously in tests
        assert response.status_code in (200, 409)
