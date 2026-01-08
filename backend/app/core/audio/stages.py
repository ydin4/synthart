import logging
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import librosa
import numpy as np

from app.core.audio.utils import calculate_file_fingerprint, validate_audio_file
from app.core.color import SynesthesiaMapper, PaletteGenerator
from app.core.nlp import MAX_EMOTIONS_LIMIT
from app.models.audio import PipelineResult, ProcessingStage
from app.models.creative_intent import CreativeIntent, DominantInstrument

logger = logging.getLogger(__name__)


class BaseStage:
    """Base class for all processing stages."""

    def __init__(self, stage_name: ProcessingStage):
        self.stage_name = stage_name

    def process(self, input_data: Dict[str, Any]) -> PipelineResult:
        """Process input data and return result."""
        start_time = time.time()

        try:
            result_data = self._process_impl(input_data)
            processing_time = (time.time() - start_time) * 1000  # Convert to ms

            return PipelineResult(
                stage=self.stage_name,
                success=True,
                data=result_data,
                processing_time_ms=processing_time,
            )

        except Exception as e:
            processing_time = (time.time() - start_time) * 1000
            logger.error(f"Error in {self.stage_name} stage: {e}")

            return PipelineResult(
                stage=self.stage_name,
                success=False,
                error_message=str(e),
                processing_time_ms=processing_time,
            )

    def _process_impl(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Implement stage-specific processing logic."""
        raise NotImplementedError


class ValidationStage(BaseStage):
    """Stage 1: Input validation and normalization using FFmpeg."""

    def __init__(self) -> None:
        super().__init__(ProcessingStage.VALIDATION)

    def _process_impl(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        file_path = Path(input_data["file_path"])
        options = input_data.get("options", {})

        # Validate the audio file
        is_valid, error_msg = validate_audio_file(file_path)
        if not is_valid:
            raise ValueError(f"Audio validation failed: {error_msg}")

        # Calculate file fingerprint for caching
        fingerprint = calculate_file_fingerprint(file_path)

        # Load audio with librosa (handles format conversion internally)
        y, sr = librosa.load(str(file_path), sr=44100, mono=True)

        # Check duration (configurable via options)
        duration = len(y) / sr
        max_duration = options.get("max_duration_seconds", 240)  # Default 4 minutes
        if duration > max_duration:
            raise ValueError(
                f"Audio duration ({duration:.1f}s) exceeds maximum ({max_duration}s)"
            )

        # Trim silence from beginning and end
        y_trimmed, _ = librosa.effects.trim(y, top_db=20)

        return {
            "audio_data": y_trimmed,
            "sample_rate": sr,
            "duration": len(y_trimmed) / sr,
            "fingerprint": fingerprint,
            "original_path": str(file_path),
        }


class LibROSAStage(BaseStage):
    """Stage 2: Low-level feature extraction using LibROSA."""

    def __init__(self) -> None:
        super().__init__(ProcessingStage.LIBROSA)

    def _process_impl(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        y = input_data["audio_data"]
        sr = input_data["sample_rate"]

        # Tempo and beat tracking
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)

        # Chroma features (pitch class profiles)
        chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
        chroma_mean = np.mean(chroma, axis=1)

        # MFCCs (Mel-frequency cepstral coefficients)
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        mfcc_mean = np.mean(mfccs, axis=1)

        # Spectral features
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)
        spectral_centroid_mean = np.mean(spectral_centroids)

        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)
        spectral_rolloff_mean = np.mean(spectral_rolloff)

        # RMS energy
        rms = librosa.feature.rms(y=y)
        rms_mean = np.mean(rms)

        # Zero crossing rate
        zcr = librosa.feature.zero_crossing_rate(y)
        zcr_mean = np.mean(zcr)

        return {
            "tempo_bpm": float(tempo),
            "chroma_vector": chroma_mean.tolist(),
            "mfcc_vector": mfcc_mean.tolist(),
            "spectral_centroid": float(spectral_centroid_mean),
            "spectral_rolloff": float(spectral_rolloff_mean),
            "rms_energy": float(rms_mean),
            "zero_crossing_rate": float(zcr_mean),
            "beat_frames": beat_frames.tolist(),
        }


class EssentiaStage(BaseStage):
    """Stage 3: High-level MIR analysis using Essentia (mocked for now)."""

    def __init__(self) -> None:
        super().__init__(ProcessingStage.ESSENTIA)

    def _process_impl(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # TODO: Replace with real Essentia implementation
        # For now, we'll implement basic key/mode detection using librosa
        # and mock mood classification until Essentia is properly integrated

        y = input_data["audio_data"]
        sr = input_data["sample_rate"]

        # Key detection using chroma features
        chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
        chroma_mean = np.mean(chroma, axis=1)

        # Simple key detection based on strongest chroma bin
        key_names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
        key_idx = np.argmax(chroma_mean)
        detected_key = key_names[key_idx]

        # Simple mode detection based on chroma distribution
        # Major keys tend to have stronger 1st, 3rd, and 5th scale degrees
        major_template = np.array([1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1])
        minor_template = np.array([1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0])

        major_correlation = np.corrcoef(chroma_mean, major_template)[0, 1]
        minor_correlation = np.corrcoef(chroma_mean, minor_template)[0, 1]

        mode = "major" if major_correlation > minor_correlation else "minor"

        # Mock mood classification based on tempo and energy
        tempo = input_data.get("tempo_bpm", 120)
        energy = input_data.get("rms_energy", 0.1)

        if tempo > 140 and energy > 0.15:
            mood = "energetic"
        elif tempo < 80 and energy < 0.1:
            mood = "calm"
        elif mode == "minor":
            mood = "melancholic"
        else:
            mood = "happy"

        return {
            "key": detected_key,
            "mode": mode,
            "mood": mood,
            "key_confidence": float(max(major_correlation, minor_correlation)),
            "danceability": min(1.0, tempo / 140.0),  # Simple danceability metric
        }


class SpleeterStage(BaseStage):
    """Stage 4: Source separation using Spleeter (mocked for now)."""

    def __init__(self) -> None:
        super().__init__(ProcessingStage.SPLEETER)

    def _process_impl(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # TODO: Replace with real Spleeter implementation
        # Mock implementation - in reality would use Spleeter to separate stems
        # For now, we'll estimate instrument dominance using spectral analysis

        y = input_data["audio_data"]
        sr = input_data["sample_rate"]

        # Separate harmonic and percussive components
        y_harmonic, y_percussive = librosa.effects.hpss(y)

        # Calculate RMS energy for each component
        harmonic_energy = np.mean(librosa.feature.rms(y=y_harmonic))
        percussive_energy = np.mean(librosa.feature.rms(y=y_percussive))
        total_energy = harmonic_energy + percussive_energy

        # Estimate stem dominance
        stems = {
            "vocals": harmonic_energy * 0.4,  # Assume vocals are part of harmonic
            "drums": percussive_energy,
            "bass": harmonic_energy * 0.3,  # Low-frequency harmonic content
            "other": harmonic_energy * 0.3,  # Remaining harmonic content
        }

        # Normalize to get relative dominance
        stem_dominance = {k: v / total_energy for k, v in stems.items()}

        return {
            "stem_dominance": stem_dominance,
            "harmonic_energy": float(harmonic_energy),
            "percussive_energy": float(percussive_energy),
        }


class MusicnnStage(BaseStage):
    """Stage 5: Instrument tagging using musicnn (mocked for now)."""

    def __init__(self) -> None:
        super().__init__(ProcessingStage.MUSICNN)

    def _process_impl(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # TODO: Replace with real musicnn implementation
        # Mock implementation - would use musicnn for instrument detection
        # For now, we'll use spectral features to estimate instrument presence

        y = input_data["audio_data"]
        sr = input_data["sample_rate"]

        # Analyze spectral characteristics to estimate instruments
        spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
        spectral_rolloff = np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr))
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)

        # Simple heuristics for instrument detection
        instruments = {}

        # Piano detection (broad spectral content)
        if 1000 < spectral_centroid < 3000:
            instruments["piano"] = 0.7
        else:
            instruments["piano"] = 0.2

        # Guitar detection (mid-range spectral content)
        if 800 < spectral_centroid < 2500:
            instruments["guitar"] = 0.6
        else:
            instruments["guitar"] = 0.1

        # Drums detection (high percussive energy)
        percussive_energy = input_data.get("percussive_energy", 0.1)
        instruments["drums"] = min(1.0, percussive_energy * 5)

        # Synthesizer detection (high spectral rolloff)
        if spectral_rolloff > 4000:
            instruments["synthesizer"] = 0.8
        else:
            instruments["synthesizer"] = 0.3

        # Strings detection (harmonic content)
        harmonic_energy = input_data.get("harmonic_energy", 0.1)
        instruments["strings"] = min(1.0, harmonic_energy * 3)

        return {"instrument_probabilities": instruments}


class SynthesisStage(BaseStage):
    """Stage 6: Creative intent synthesis - combines all analysis results."""

    def __init__(self) -> None:
        super().__init__(ProcessingStage.SYNTHESIS)
        self._sentiment_analyzer = None

    def _process_impl(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # Gather data from all previous stages
        librosa_data = input_data.get("librosa_results", {})
        essentia_data = input_data.get("essentia_results", {})
        spleeter_data = input_data.get("spleeter_results", {})
        musicnn_data = input_data.get("musicnn_results", {})

        # Extract dominant instruments
        instrument_probs = musicnn_data.get("instrument_probabilities", {})
        dominant_instruments = []

        for instrument, score in instrument_probs.items():
            if score > 0.3:  # Threshold for considering an instrument dominant
                dominant_instruments.append(
                    DominantInstrument(name=instrument, score=score)
                )

        # Sort by score (highest first)
        dominant_instruments.sort(key=lambda x: x.score, reverse=True)

        # Calculate spectral brightness (normalized spectral centroid)
        spectral_centroid = librosa_data.get("spectral_centroid", 1000)
        spectral_brightness = min(1.0, spectral_centroid / 4000.0)

        # Calculate energy from RMS
        energy = min(1.0, librosa_data.get("rms_energy", 0.1) * 10)

        # Generate deterministic seed from audio fingerprint
        fingerprint = input_data.get("fingerprint", "default")
        # Ensure we have at least 8 hex characters
        if len(fingerprint) >= 8:
            try:
                prompt_seed = int(fingerprint[:8], 16) % (2**32 - 1)
            except ValueError:
                # If fingerprint is not hex, use hash of the string
                import hashlib

                hash_obj = hashlib.md5(fingerprint.encode())
                prompt_seed = int(hash_obj.hexdigest()[:8], 16) % (2**32 - 1)
        else:
            # Fallback for short fingerprints
            import hashlib

            hash_obj = hashlib.md5(fingerprint.encode())
            prompt_seed = int(hash_obj.hexdigest()[:8], 16) % (2**32 - 1)

        # Get lyrics keywords if provided
        lyric_keywords = input_data.get("lyric_keywords", [])
        
        # Analyze lyrics sentiment and emotions if lyrics are provided
        lyrics = input_data.get("lyrics")
        lyric_sentiment = None
        lyric_emotions = []
        dominant_emotion = None
        emotional_intensity = 0.0
        
        if lyrics:
            try:
                # Lazy initialization of sentiment analyzer
                if self._sentiment_analyzer is None:
                    from app.core.nlp import SentimentAnalyzer
                    self._sentiment_analyzer = SentimentAnalyzer()
                
                lyrics_analysis = self._sentiment_analyzer.analyze_lyrics(lyrics)
                lyric_sentiment = lyrics_analysis.sentiment.label if lyrics_analysis.sentiment else None
                lyric_emotions = [emotion.label for emotion in lyrics_analysis.emotions[:MAX_EMOTIONS_LIMIT]]
                dominant_emotion = lyrics_analysis.dominant_emotion
                emotional_intensity = lyrics_analysis.emotional_intensity
                
                logger.info(f"Lyrics sentiment analysis: sentiment={lyric_sentiment}, "
                           f"dominant_emotion={dominant_emotion}, intensity={emotional_intensity:.2f}")
            except (RuntimeError, OSError, MemoryError) as e:
                logger.error(f"Critical error in lyrics sentiment analysis: {e}")
                raise  # Re-raise critical errors
            except Exception as e:
                logger.warning(f"Lyrics sentiment analysis failed: {e}")

        # Create initial CreativeIntent object (without colors)
        creative_intent = CreativeIntent(
            tempo_bpm=librosa_data.get("tempo_bpm", 120.0),
            key=essentia_data.get("key", "C"),
            mode=essentia_data.get("mode", "major"),
            energy=energy,
            spectral_brightness=spectral_brightness,
            dominant_instruments=dominant_instruments,
            mood=essentia_data.get("mood", "neutral"),
            lyric_keywords=lyric_keywords,
            lyric_sentiment=lyric_sentiment,
            lyric_emotions=lyric_emotions,
            dominant_emotion=dominant_emotion,
            emotional_intensity=emotional_intensity,
            color_theme="",  # Will be populated by color mapping
            palette=[],  # Will be populated by color mapping
            abstraction="stylized",  # Default abstraction level
            prompt_seed=prompt_seed,
        )

        # Generate colors using synesthesia mapping
        try:
            synesthesia_mapper = SynesthesiaMapper()
            color_theme, primary_color = synesthesia_mapper.map_musical_features_to_color(creative_intent)
            
            # Generate palette using the primary color and theme
            palette_generator = PaletteGenerator()
            palette = palette_generator.generate_palette(color_theme, primary_color, 4)
            
            # Update CreativeIntent with color information
            creative_intent.color_theme = color_theme
            creative_intent.palette = palette
            
            logger.info(f"Generated color theme '{color_theme}' with {len(palette)} colors")
            
        except Exception as e:
            logger.error(f"Error generating colors: {e}")
            # Use fallback colors
            creative_intent.color_theme = "neutral"
            creative_intent.palette = ["#808080", "#A0A0A0", "#606060", "#C0C0C0"]

        return {"creative_intent": creative_intent.model_dump()}
