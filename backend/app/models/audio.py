import uuid
from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class AudioFormat(str, Enum):
    """Supported audio file formats."""

    MP3 = "mp3"
    WAV = "wav"
    FLAC = "flac"
    OGG = "ogg"
    AAC = "aac"


class ProcessingStage(str, Enum):
    """Audio processing pipeline stages."""

    VALIDATION = "validation"
    LIBROSA = "librosa"
    ESSENTIA = "essentia"
    SPLEETER = "spleeter"
    MUSICNN = "musicnn"
    SYNTHESIS = "synthesis"


class AudioFile(BaseModel):
    """Represents an uploaded audio file with metadata."""

    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    filename: str
    format: AudioFormat
    size_bytes: int
    duration_seconds: Optional[float] = None
    sample_rate: Optional[int] = None
    channels: Optional[int] = None
    fingerprint: Optional[str] = None  # SHA256 hash for caching


class PipelineResult(BaseModel):
    """Result from a processing pipeline stage."""

    stage: ProcessingStage
    success: bool
    data: Dict[str, Any] = Field(default_factory=dict)
    error_message: Optional[str] = None
    processing_time_ms: Optional[float] = None
