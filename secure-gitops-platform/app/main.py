"""Small FastAPI service deployed through the secure GitOps platform."""
import os
import platform

from fastapi import FastAPI

app = FastAPI(title="secure-gitops-demo")

VERSION = os.getenv("APP_VERSION", "dev")


@app.get("/healthz")
def healthz() -> dict:
    """Liveness/readiness probe endpoint."""
    return {"status": "ok"}


@app.get("/info")
def info() -> dict:
    """Return build and runtime information."""
    return {
        "service": "secure-gitops-demo",
        "version": VERSION,
        "python": platform.python_version(),
        "pod": os.getenv("HOSTNAME", "local"),
    }
