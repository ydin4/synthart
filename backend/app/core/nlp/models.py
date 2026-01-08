"""Pydantic models for sentiment and emotion analysis results."""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class SentimentResult(BaseModel):
    """Sentiment analysis result."""
    
    label: Literal["positive", "negative", "neutral"] = Field(..., description="Sentiment label")
    score: float = Field(..., ge=0.0, le=1.0, description="Confidence score")


class EmotionResult(BaseModel):
    """Emotion detection result."""
    
    label: Literal["joy", "sadness", "anger", "fear", "surprise", "disgust", "neutral"] = Field(..., description="Emotion label")
    score: float = Field(..., ge=0.0, le=1.0, description="Confidence score")


class LyricsAnalysisResult(BaseModel):
    """Complete lyrics analysis result combining sentiment and emotions."""
    
    sentiment: Optional[SentimentResult] = Field(None, description="Primary sentiment")
    emotions: List[EmotionResult] = Field(default_factory=list, description="Detected emotions")
    dominant_emotion: Optional[str] = Field(None, description="Most confident emotion label")
    emotional_intensity: float = Field(0.0, ge=0.0, le=1.0, description="Overall emotional intensity")