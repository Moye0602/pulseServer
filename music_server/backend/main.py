"""
main.py — FastAPI application entry point.

Run locally:
    uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

The --host 0.0.0.0 flag binds to all network interfaces so the client
laptop on the same LAN can reach the server.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.database import engine
from backend.models.models import Base
from backend.routers import auth, music, users

# Create all tables on startup (no-op if they already exist)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Music app API — local dev build",
    docs_url="/docs",       # Swagger UI at http://<server-ip>:8000/docs
    redoc_url="/redoc",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
# Allow the client laptop (and localhost) to make cross-origin requests.
# Tighten this to specific origins before any public deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # Replace with ["http://192.168.x.x:5173"] for stricter dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(music.router)
app.include_router(users.router)


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok", "app": settings.app_name}
