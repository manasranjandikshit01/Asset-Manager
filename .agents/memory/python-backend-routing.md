---
name: Python backend routing
description: How the Python FastAPI server is wired into the monorepo proxy routing
---

The Python FastAPI server (artifacts/doc-reconstructor) is served through the existing `artifacts/api-server` artifact slot at `/api`.

**Why:** createArtifact only supports react-vite/expo/slides/etc — no Python type. Repurposing the api-server artifact.toml is the correct workaround.

**How to apply:** The api-server artifact.toml points localPort=8000 and runs `cd /home/runner/workspace/artifacts/doc-reconstructor && python run.py`. The proxy routes /api → port 8000.

**Port conflict:** If port 8000 is already occupied when restarting the managed workflow, run `lsof -ti:8000 | xargs kill -9` before restarting.
