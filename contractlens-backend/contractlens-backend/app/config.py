"""
config.py — loads all environment variables into one place.
Every other module imports from here, never from os.environ directly.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

# Database (Supabase PostgreSQL)
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/postgres"
)

# App
MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "20"))
UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

# CORS
ALLOWED_ORIGINS: list[str] = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000"
).split(",")

# Embedding model
EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMS  = 1536

# LLM model
CHAT_MODEL = "gpt-4o-mini"   # fast + cheap; swap to gpt-4o for production

# Ensure upload dir exists
os.makedirs(UPLOAD_DIR, exist_ok=True)
