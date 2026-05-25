"""
main.py — FastAPI application entry point.

Run with:
  uvicorn main:app --reload --port 8000

API docs (auto-generated):
  http://localhost:8000/docs       ← Swagger UI
  http://localhost:8000/redoc      ← ReDoc
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import ALLOWED_ORIGINS, ENVIRONMENT
from app.db.database import create_tables
from app.routers.analysis import router as analysis_router

# ── Logging ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)


# ── Lifespan (startup / shutdown) ───────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs once on startup."""
    logger.info("🚀 ContractLens API starting...")
    try:
        create_tables()
        logger.info("✅ Database ready")
    except Exception as e:
        logger.warning(f"⚠️  Database not available: {e}")
        logger.warning("   Running without DB — upload/analysis endpoints will fail")
        logger.warning("   Check your Supabase DATABASE_URL in .env")
    yield
    logger.info("ContractLens API shutting down")


# ── App ──────────────────────────────────────────────────────────────────
app = FastAPI(
    title="ContractLens API",
    description="AI-powered contract risk analysis for everyday people",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# ── CORS — allows the frontend (localhost:3000) to call the API ──────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes ───────────────────────────────────────────────────────────────
app.include_router(analysis_router)


@app.get("/")
def root():
    return {
        "service": "ContractLens API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }
