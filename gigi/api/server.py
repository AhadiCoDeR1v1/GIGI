"""
FastAPI Server Application for Project GIGI.
Provides high-performance ASGI REST endpoints and interactive Swagger OpenAPI documentation.
"""

from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn

from gigi.config import API_HOST, API_PORT
from gigi.db.session import init_db
from gigi.api.routes import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initializes the database tables on startup."""
    init_db()
    yield

def create_app() -> FastAPI:
    """FastAPI Application Factory."""
    app = FastAPI(
        title="⚡ Project GIGI API Backend",
        description=(
            "Enterprise-grade, autonomous desktop companion & systems engineering orchestrator for Linux Mint / POSIX power users. "
            "Exposes REST endpoints for LLM agent conversation, real-time hardware telemetry, SQLite session persistence, "
            "Layer 3 deterministic guardrail auditing, and PDF diagnostic report compilation."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan
    )

    # Enable CORS for frontend and desktop widgets
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Mount UI Static Assets
    ui_static_dir = Path(__file__).resolve().parent.parent / "ui" / "static"
    if ui_static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(ui_static_dir)), name="static")

        @app.get("/", include_in_schema=False)
        @app.get("/ui", include_in_schema=False)
        def serve_ui():
            return FileResponse(str(ui_static_dir / "index.html"))

    # Mount API routes
    app.include_router(router)

    return app

app = create_app()

if __name__ == "__main__":
    uvicorn.run("gigi.api.server:app", host=API_HOST, port=API_PORT, reload=True)
