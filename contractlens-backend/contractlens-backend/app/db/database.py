"""
db/database.py — SQLAlchemy engine, session factory, and Base.

Tables created:
  - documents   : one row per uploaded contract
  - clauses     : one row per extracted clause (with pgvector embedding)
  - risk_results: one row per risk finding per clause
"""
from sqlalchemy import create_engine, Column, String, Integer, Float, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector
import uuid
from datetime import datetime
from app.config import DATABASE_URL, EMBEDDING_DIMS

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    connect_args={"options": "-c statement_timeout=60000"}  # 60s query timeout
)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


# ── Models ──────────────────────────────────────────────────────────────

class Document(Base):
    __tablename__ = "documents"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename    = Column(String(255), nullable=False)
    page_count  = Column(Integer, default=0)
    clause_count= Column(Integer, default=0)
    risk_score  = Column(Float, default=0.0)        # 0–100
    status      = Column(String(50), default="processing")  # processing | done | error
    created_at  = Column(DateTime, default=datetime.utcnow)

    clauses     = relationship("Clause", back_populates="document", cascade="all, delete")


class Clause(Base):
    __tablename__ = "clauses"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"))
    clause_number = Column(String(50))              # e.g. "8.2"
    title       = Column(String(255))
    text        = Column(Text, nullable=False)
    page        = Column(Integer, default=1)
    embedding   = Column(Vector(EMBEDDING_DIMS))    # pgvector column

    document    = relationship("Document", back_populates="clauses")
    risk_results= relationship("RiskResult", back_populates="clause", cascade="all, delete")


class RiskResult(Base):
    __tablename__ = "risk_results"

    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    clause_id   = Column(UUID(as_uuid=True), ForeignKey("clauses.id", ondelete="CASCADE"))
    category    = Column(String(100))               # e.g. "Liability cap"
    severity    = Column(Integer, default=0)        # 0–5
    risk_level  = Column(String(20), default="low") # low | medium | high
    explanation = Column(Text)
    flagged_text= Column(Text)
    negotiate_tip = Column(Text)

    clause      = relationship("Clause", back_populates="risk_results")


# ── Helpers ─────────────────────────────────────────────────────────────

def get_db():
    """FastAPI dependency — yields a DB session and closes it after request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Run once at startup to create all tables (and pgvector extension)."""
    with engine.connect() as conn:
        try:
            conn.execute(__import__("sqlalchemy").text("CREATE EXTENSION IF NOT EXISTS vector"))
            conn.commit()
        except Exception as e:
            # On Supabase, the vector extension may already be enabled
            # or require enabling via the dashboard
            print(f"[WARN] Could not create vector extension (may already exist): {e}")
            conn.rollback()
    Base.metadata.create_all(bind=engine)
    print("[OK] Database tables ready")
