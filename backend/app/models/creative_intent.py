import uuid
from typing import List

from pydantic import BaseModel, Field


class DominantInstrument(BaseModel):
    """Represents a dominant instrument with its confidence score."""

    name: str
    score: float


class CreativeIntent(BaseModel):
    """
    Central data structure that connects analysis and generation phases.
    Contains all musical features extracted from audio analysis.
    """

    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    tempo_bpm: float
    key: str
    mode: str
    energy: float
    spectral_brightness: float
    dominant_instruments: List[DominantInstrument]
    mood: str
    lyric_keywords: List[str]
    color_theme: str
    palette: List[str]
    abstraction: str
    prompt_seed: int
