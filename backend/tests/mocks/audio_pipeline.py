"""
Mock implementation of audio processing pipeline for testing.
This allows integration tests to run without full audio dependencies.
"""
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

from app.models.creative_intent import CreativeIntent, DominantInstrument


class MockAudioProcessingPipeline:
    """Mock audio processing pipeline for testing."""
    
    def __init__(self) -> None:
        self.pipeline_id = uuid.uuid4()
    
    def process_audio(
        self,
        file_path: Path,
        lyrics: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> CreativeIntent:
        """Return a mock CreativeIntent for testing."""
        return CreativeIntent(
            id=uuid.uuid4(),
            tempo_bpm=120.0,
            key="C",
            mode="major",
            energy=0.7,
            spectral_brightness=0.6,
            dominant_instruments=[
                DominantInstrument(name="piano", score=0.8),
                DominantInstrument(name="guitar", score=0.6)
            ],
            mood="happy",
            lyric_keywords=["test", "mock"] if lyrics else [],
            color_theme="warm",
            palette=["#ff6b6b", "#4ecdc4", "#45b7d1"],
            abstraction="stylized",
            prompt_seed=42
        )
