"""
100 Days Challenge - FastAPI Application Entry Point
Main application with CORS, lifespan events, and route registration.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.errors import add_error_answers
from app.db.database import init_db

# Import routers
from app.api.auth import router as auth_router
from app.api.challenge import router as challenge_router
from app.api.own import router as own_router
from app.services.challenge_content import get_tracks
from app.services.challenge_plan import get_plan


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    # Startup: Initialize database tables
    print(f"[START] Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    await init_db()
    print("[OK] Database tables initialized")

    # Read the 100-day curriculum now, so a mistake in a file is reported at startup
    for track in get_tracks().values():
        print(f"[OK] {track.title}: {len(track.days)} days loaded")

    print(f"[OK] The path: {len(get_plan()[1])} steps")

    yield

    # Shutdown
    print(f"[STOP] Shutting down {settings.APP_NAME}")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Backend of the 100-day challenge: accounts, curriculum and progress",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# Before CORS, so the browser may read the error answers too
add_error_answers(app)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Register Routers ───
app.include_router(auth_router, prefix="/api/v1")
app.include_router(challenge_router, prefix="/api/v1")
app.include_router(own_router, prefix="/api/v1")


@app.get("/", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@app.get("/api/v1/health", tags=["Health"])
async def api_health():
    """API health check."""
    return {"status": "ok"}
