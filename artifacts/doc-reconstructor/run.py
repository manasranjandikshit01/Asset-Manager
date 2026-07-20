"""Entry point for the Handwritten Document Reconstruction API server."""
import os

import uvicorn

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    app_env = os.getenv("APP_ENV", "development")

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=port,
        reload=(app_env == "development"),
        log_level=os.getenv("LOG_LEVEL", "info").lower(),
        access_log=True,
    )
