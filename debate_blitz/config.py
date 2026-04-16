"""
Configuration module for Debate Blitz.
Uses Pydantic for typed settings and python-dotenv for optional env vars.
"""

import os
from functools import lru_cache
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseModel):
    # ── Game parameters ──────────────────────────────────────────────────────
    ROUND_DURATION_SECONDS: int = Field(default=60, ge=10, le=300)
    MIN_ARGUMENT_LENGTH_CHARS: int = Field(default=15)
    MAX_ARGUMENTS_PER_ROUND: int = Field(default=50)

    # ── Scoring weights ───────────────────────────────────────────────────────
    FALLACY_WEIGHT: float = Field(default=0.65)   # how much fallaciousness hurts
    LENGTH_WEIGHT: float = Field(default=0.10)    # bonus for longer, richer text
    CONNECTOR_BONUS: float = Field(default=8.0)   # flat bonus for logical connectors

    # ── Hugging Face model IDs ────────────────────────────────────────────────
    FALLACY_MODEL_ID: str = "q3fer/distilbert-base-fallacy-classification"
    VALIDITY_MODEL_ID: str = "Navy0067/Fallacy-detector-binary"
    PIPELINE_TASK: str = "text-classification"

    # ── Optional HF token (for private models / higher rate limits) ───────────
    HF_TOKEN: str | None = Field(default_factory=lambda: os.getenv("HF_TOKEN") or None)

    class Config:
        # allow extra fields from env without crashing
        extra = "ignore"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a singleton Settings instance."""
    return Settings()
