import uuid
from typing import List, Optional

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
    lyric_sentiment: Optional[str] = Field(None, description="Primary sentiment from lyrics (positive, negative, neutral)")
    lyric_emotions: List[str] = Field(default_factory=list, description="Detected emotions from lyrics")
    dominant_emotion: Optional[str] = Field(None, description="Most prominent emotion from lyrics")
    emotional_intensity: float = Field(0.0, ge=0.0, le=1.0, description="Overall emotional intensity from lyrics")
    color_theme: str
    palette: List[str]
    abstraction: str
    prompt_seed: int
