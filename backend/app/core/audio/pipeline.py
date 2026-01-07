import logging
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.audio.stages import (
    EssentiaStage,
    LibROSAStage,
    MusicnnStage,
    SpleeterStage,
    SynthesisStage,
    ValidationStage,
)
from app.core.audio.utils import cleanup_temp_directory, create_temp_directory
from app.models.audio import PipelineResult
from app.models.creative_intent import CreativeIntent

logger = logging.getLogger(__name__)


class AudioProcessingPipeline:
    """
    Main orchestrator for the audio processing pipeline.
    Coordinates all 6 processing stages and handles errors.
    """

    def __init__(self) -> None:
        self.pipeline_id = uuid.uuid4()
        self.stages = [
            ValidationStage(),
            LibROSAStage(),
            EssentiaStage(),
            SpleeterStage(),
            MusicnnStage(),
            SynthesisStage(),
        ]
        self.temp_dir: Optional[Path] = None

    def process_audio(
        self,
        file_path: Path,
        lyrics: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> CreativeIntent:
        """
        Process an audio file through the complete pipeline.

        Args:
            file_path: Path to the audio file
            lyrics: Optional lyrics text for analysis
            options: Optional processing options

        Returns:
            CreativeIntent object with all extracted features

        Raises:
            Exception: If any critical stage fails
        """
        start_time = time.time()
        logger.info(
            f"Starting audio processing pipeline {self.pipeline_id} for {file_path}"
        )

        # Create temporary directory for processing (outside try block)
        temp_dir = None
        try:
            temp_dir = create_temp_directory()
            self.temp_dir = temp_dir

            # Initialize pipeline data
            pipeline_data = {
                "file_path": str(file_path),
                "lyrics": lyrics,
                "options": options or {},
                "temp_dir": str(self.temp_dir),
                "pipeline_id": str(self.pipeline_id),
            }

            # Process lyrics if provided
            if lyrics:
                pipeline_data["lyric_keywords"] = self._extract_lyric_keywords(lyrics)

            # Execute each stage in sequence
            stage_results: Dict[str, Any] = {}

            for stage in self.stages:
                logger.info(f"Executing stage: {stage.stage_name}")

                # Add previous stage results to input data
                stage_input = {**pipeline_data}
                for key, value in stage_results.items():
                    stage_input.update(value)

                # Process the stage
                result = stage.process(stage_input)

                if not result.success:
                    error_msg = (
                        f"Stage {stage.stage_name} failed: {result.error_message}"
                    )
                    logger.error(error_msg)
                    raise Exception(error_msg)

                # Store results for next stage
                stage_key = f"{stage.stage_name.value}_results"
                stage_results[stage_key] = result.data

                logger.info(
                    f"Stage {stage.stage_name} completed in {result.processing_time_ms:.1f}ms"
                )

            # Extract the final CreativeIntent from synthesis stage
            synthesis_results = stage_results.get("synthesis_results", {})
            creative_intent_data = synthesis_results.get("creative_intent")

            if not creative_intent_data:
                raise Exception("Failed to generate CreativeIntent object")

            creative_intent = CreativeIntent(**creative_intent_data)

            total_time = (time.time() - start_time) * 1000
            logger.info(
                f"Pipeline {self.pipeline_id} completed successfully in {total_time:.1f}ms"
            )

            return creative_intent

        except Exception as e:
            logger.error(f"Pipeline {self.pipeline_id} failed: {e}")
            raise

        finally:
            # Clean up temporary directory with existence check
            if temp_dir and temp_dir.exists():
                cleanup_temp_directory(temp_dir)

    def _extract_lyric_keywords(self, lyrics: str) -> List[str]:
        """
        Extract keywords from lyrics text.
        Simple implementation - in production would use NLP libraries.

        Args:
            lyrics: Raw lyrics text

        Returns:
            List of extracted keywords
        """
        if not lyrics:
            return []

        # Simple keyword extraction - remove common words and extract nouns/adjectives
        import re

        # Clean the text
        cleaned = re.sub(r"[^\w\s]", " ", lyrics.lower())
        words = cleaned.split()

        # Remove common stop words
        stop_words = {
            "the",
            "a",
            "an",
            "and",
            "or",
            "but",
            "in",
            "on",
            "at",
            "to",
            "for",
            "of",
            "with",
            "by",
            "is",
            "are",
            "was",
            "were",
            "be",
            "been",
            "being",
            "have",
            "has",
            "had",
            "do",
            "does",
            "did",
            "will",
            "would",
            "could",
            "should",
            "may",
            "might",
            "must",
            "can",
            "i",
            "you",
            "he",
            "she",
            "it",
            "we",
            "they",
            "me",
            "him",
            "her",
            "us",
            "them",
            "my",
            "your",
            "his",
            "her",
            "its",
            "our",
            "their",
        }

        # Filter words
        keywords = []
        for word in words:
            if len(word) > 3 and word not in stop_words and word.isalpha():
                keywords.append(word)

        # Remove duplicates and limit to top 10
        unique_keywords = list(dict.fromkeys(keywords))[:10]

        logger.info(f"Extracted {len(unique_keywords)} keywords from lyrics")
        return unique_keywords

    def get_pipeline_info(self) -> Dict[str, Any]:
        """Get information about the pipeline configuration."""
        return {
            "pipeline_id": str(self.pipeline_id),
            "stages": [stage.stage_name.value for stage in self.stages],
            "stage_count": len(self.stages),
        }


class CachedAudioProcessingPipeline(AudioProcessingPipeline):
    """
    Extended pipeline with caching capabilities.
    Caches results based on audio file fingerprint.
    """

    def __init__(self) -> None:
        super().__init__()
        self._cache: Dict[str, CreativeIntent] = {}

    def process_audio(
        self,
        file_path: Path,
        lyrics: Optional[str] = None,
        options: Optional[Dict[str, Any]] = None,
    ) -> CreativeIntent:
        """
        Process audio with caching based on file fingerprint and lyrics.
        """
        # For MVP, we'll skip caching to keep it simple
        # In production, would implement Redis or file-based caching
        return super().process_audio(file_path, lyrics, options)

    def clear_cache(self) -> None:
        """Clear the processing cache."""
        self._cache.clear()
        logger.info("Processing cache cleared")

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "cache_size": len(self._cache),
            "cached_items": list(self._cache.keys()),
        }
