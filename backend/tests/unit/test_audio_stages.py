from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import numpy as np
import pytest

from app.core.audio.stages import (
    EssentiaStage,
    LibROSAStage,
    MusicnnStage,
    SpleeterStage,
    SynthesisStage,
    ValidationStage,
)
from app.models.audio import ProcessingStage
from app.models.creative_intent import DominantInstrument


class TestValidationStage:
    """Test cases for ValidationStage."""

    def test_validation_stage_init(self):
        """Test ValidationStage initialization."""
        stage = ValidationStage()
        assert stage.stage_name == ProcessingStage.VALIDATION

    @patch("app.core.audio.stages.validate_audio_file")
    @patch("app.core.audio.stages.calculate_file_fingerprint")
    @patch("app.core.audio.stages.librosa.load")
    @patch("app.core.audio.stages.librosa.effects.trim")
    def test_validation_stage_success(
        self, mock_trim, mock_load, mock_fingerprint, mock_validate
    ):
        """Test successful validation stage processing."""
        # Setup mocks
        mock_validate.return_value = (True, None)
        mock_fingerprint.return_value = "abc123"
        mock_load.return_value = (np.random.random(44100), 44100)  # 1 second of audio
        mock_trim.return_value = (np.random.random(44100), None)

        stage = ValidationStage()
        input_data = {"file_path": "/test/audio.wav"}

        result = stage.process(input_data)

        assert result.success is True
        assert result.stage == ProcessingStage.VALIDATION
        assert "audio_data" in result.data
        assert "sample_rate" in result.data
        assert result.data["sample_rate"] == 44100

    @patch("app.core.audio.stages.validate_audio_file")
    def test_validation_stage_invalid_file(self, mock_validate):
        """Test validation stage with invalid file."""
        mock_validate.return_value = (False, "Invalid format")

        stage = ValidationStage()
        input_data = {"file_path": "/test/invalid.txt"}

        result = stage.process(input_data)

        assert result.success is False
        assert "Invalid format" in result.error_message


class TestLibROSAStage:
    """Test cases for LibROSAStage."""

    def test_librosa_stage_init(self):
        """Test LibROSAStage initialization."""
        stage = LibROSAStage()
        assert stage.stage_name == ProcessingStage.LIBROSA

    @patch("app.core.audio.stages.librosa.beat.beat_track")
    @patch("app.core.audio.stages.librosa.feature.chroma_cqt")
    @patch("app.core.audio.stages.librosa.feature.mfcc")
    @patch("app.core.audio.stages.librosa.feature.spectral_centroid")
    @patch("app.core.audio.stages.librosa.feature.spectral_rolloff")
    @patch("app.core.audio.stages.librosa.feature.rms")
    @patch("app.core.audio.stages.librosa.feature.zero_crossing_rate")
    def test_librosa_stage_success(
        self,
        mock_zcr,
        mock_rms,
        mock_rolloff,
        mock_centroid,
        mock_mfcc,
        mock_chroma,
        mock_beat,
    ):
        """Test successful LibROSA stage processing."""
        # Setup mocks
        mock_beat.return_value = (120.0, np.array([0, 100, 200]))
        mock_chroma.return_value = np.random.random((12, 100))
        mock_mfcc.return_value = np.random.random((13, 100))
        mock_centroid.return_value = np.array([[1500.0] * 100])
        mock_rolloff.return_value = np.array([[3000.0] * 100])
        mock_rms.return_value = np.array([[0.1] * 100])
        mock_zcr.return_value = np.array([[0.05] * 100])

        stage = LibROSAStage()
        input_data = {"audio_data": np.random.random(44100), "sample_rate": 44100}

        result = stage.process(input_data)

        assert result.success is True
        assert result.stage == ProcessingStage.LIBROSA
        assert result.data["tempo_bpm"] == 120.0
        assert "chroma_vector" in result.data
        assert "mfcc_vector" in result.data
        assert len(result.data["chroma_vector"]) == 12
        assert len(result.data["mfcc_vector"]) == 13


class TestEssentiaStage:
    """Test cases for EssentiaStage."""

    def test_essentia_stage_init(self):
        """Test EssentiaStage initialization."""
        stage = EssentiaStage()
        assert stage.stage_name == ProcessingStage.ESSENTIA

    @patch("app.core.audio.stages.librosa.feature.chroma_cqt")
    @patch("app.core.audio.stages.np.corrcoef")
    def test_essentia_stage_key_detection(self, mock_corrcoef, mock_chroma):
        """Test key and mode detection."""
        # Mock chroma with C major pattern
        mock_chroma.return_value = np.array(
            [[1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1]] * 100
        ).T
        mock_corrcoef.side_effect = [
            np.array([[1.0, 0.8], [0.8, 1.0]]),  # Major correlation
            np.array([[1.0, 0.3], [0.3, 1.0]]),  # Minor correlation
        ]

        stage = EssentiaStage()
        input_data = {
            "audio_data": np.random.random(44100),
            "sample_rate": 44100,
            "tempo_bpm": 120,
            "rms_energy": 0.15,
        }

        result = stage.process(input_data)

        assert result.success is True
        assert result.data["key"] == "C"
        assert result.data["mode"] == "major"
        assert "mood" in result.data


class TestSpleeterStage:
    """Test cases for SpleeterStage."""

    def test_spleeter_stage_init(self):
        """Test SpleeterStage initialization."""
        stage = SpleeterStage()
        assert stage.stage_name == ProcessingStage.SPLEETER

    @patch("app.core.audio.stages.librosa.effects.hpss")
    @patch("app.core.audio.stages.librosa.feature.rms")
    def test_spleeter_stage_separation(self, mock_rms, mock_hpss):
        """Test harmonic/percussive separation."""
        # Mock separation
        harmonic = np.random.random(44100) * 0.5
        percussive = np.random.random(44100) * 0.3
        mock_hpss.return_value = (harmonic, percussive)

        # Mock RMS calculations
        mock_rms.side_effect = [
            np.array([[0.4] * 100]),  # Harmonic RMS
            np.array([[0.2] * 100]),  # Percussive RMS
        ]

        stage = SpleeterStage()
        input_data = {"audio_data": np.random.random(44100), "sample_rate": 44100}

        result = stage.process(input_data)

        assert result.success is True
        assert "stem_dominance" in result.data
        assert "vocals" in result.data["stem_dominance"]
        assert "drums" in result.data["stem_dominance"]


class TestMusicnnStage:
    """Test cases for MusicnnStage."""

    def test_musicnn_stage_init(self):
        """Test MusicnnStage initialization."""
        stage = MusicnnStage()
        assert stage.stage_name == ProcessingStage.MUSICNN

    @patch("app.core.audio.stages.librosa.feature.spectral_centroid")
    @patch("app.core.audio.stages.librosa.feature.spectral_rolloff")
    @patch("app.core.audio.stages.librosa.feature.mfcc")
    def test_musicnn_stage_instrument_detection(
        self, mock_mfcc, mock_rolloff, mock_centroid
    ):
        """Test instrument detection heuristics."""
        mock_centroid.return_value = np.array([[2000.0] * 100])  # Piano range
        mock_rolloff.return_value = np.array([[5000.0] * 100])  # High rolloff (synth)
        mock_mfcc.return_value = np.random.random((13, 100))

        stage = MusicnnStage()
        input_data = {
            "audio_data": np.random.random(44100),
            "sample_rate": 44100,
            "percussive_energy": 0.3,
            "harmonic_energy": 0.2,
        }

        result = stage.process(input_data)

        assert result.success is True
        assert "instrument_probabilities" in result.data
        instruments = result.data["instrument_probabilities"]
        assert "piano" in instruments
        assert "guitar" in instruments
        assert "synthesizer" in instruments
        assert instruments["piano"] > 0.5  # Should detect piano
        assert instruments["synthesizer"] > 0.5  # Should detect synth


class TestSynthesisStage:
    """Test cases for SynthesisStage."""

    def test_synthesis_stage_init(self):
        """Test SynthesisStage initialization."""
        stage = SynthesisStage()
        assert stage.stage_name == ProcessingStage.SYNTHESIS

    def test_synthesis_stage_creative_intent(self):
        """Test CreativeIntent synthesis."""
        stage = SynthesisStage()
        input_data = {
            "fingerprint": "abcdef123456",
            "librosa_results": {
                "tempo_bpm": 128.0,
                "spectral_centroid": 2000.0,
                "rms_energy": 0.15,
            },
            "essentia_results": {"key": "G", "mode": "minor", "mood": "melancholic"},
            "spleeter_results": {"stem_dominance": {"vocals": 0.4, "drums": 0.3}},
            "musicnn_results": {
                "instrument_probabilities": {"piano": 0.8, "guitar": 0.6, "drums": 0.4}
            },
            "lyric_keywords": ["love", "heart", "night"],
        }

        result = stage.process(input_data)

        assert result.success is True
        assert "creative_intent" in result.data

        intent_data = result.data["creative_intent"]
        assert intent_data["tempo_bpm"] == 128.0
        assert intent_data["key"] == "G"
        assert intent_data["mode"] == "minor"
        assert intent_data["mood"] == "melancholic"
        assert len(intent_data["dominant_instruments"]) > 0
        assert intent_data["lyric_keywords"] == ["love", "heart", "night"]
        assert intent_data["prompt_seed"] > 0
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_synthesis_stage_with_sentiment_analysis(self, mock_pipeline):
        """Test SynthesisStage with sentiment analysis integration."""
        # Mock the transformers pipelines
        mock_sentiment_pipeline = Mock()
        mock_sentiment_pipeline.return_value = [[
            {'label': 'POSITIVE', 'score': 0.9},
            {'label': 'NEGATIVE', 'score': 0.1}
        ]]
        
        mock_emotion_pipeline = Mock()
        mock_emotion_pipeline.return_value = [[
            {'label': 'joy', 'score': 0.8},
            {'label': 'surprise', 'score': 0.6},
            {'label': 'sadness', 'score': 0.2}
        ]]
        
        mock_pipeline.side_effect = [mock_sentiment_pipeline, mock_emotion_pipeline]
        
        stage = SynthesisStage()
        input_data = {
            "fingerprint": "test123",
            "lyrics": "This is such a wonderful and joyful song!",
            "lyric_keywords": ["wonderful", "joyful"],
            "librosa_results": {
                "tempo_bpm": 140.0,
                "spectral_centroid": 2500.0,
                "rms_energy": 0.2,
            },
            "essentia_results": {"key": "C", "mode": "major", "mood": "happy"},
            "spleeter_results": {"stem_dominance": {"vocals": 0.5, "drums": 0.3}},
            "musicnn_results": {
                "instrument_probabilities": {"guitar": 0.7, "drums": 0.5}
            },
        }
        
        result = stage.process(input_data)
        
        assert result.success is True
        assert "creative_intent" in result.data
        
        intent_data = result.data["creative_intent"]
        assert intent_data["lyric_sentiment"] == "positive"
        assert "joy" in intent_data["lyric_emotions"]
        assert intent_data["dominant_emotion"] == "joy"
        assert intent_data["emotional_intensity"] > 0.5
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_synthesis_stage_sentiment_analysis_failure(self, mock_pipeline):
        """Test SynthesisStage when sentiment analysis fails."""
        # Mock pipeline to fail during initialization
        mock_pipeline.side_effect = Exception("Model loading failed")
        
        stage = SynthesisStage()
        input_data = {
            "fingerprint": "test456",
            "lyrics": "Test lyrics",
            "lyric_keywords": ["test"],
            "librosa_results": {
                "tempo_bpm": 120.0,
                "spectral_centroid": 2000.0,
                "rms_energy": 0.15,
            },
            "essentia_results": {"key": "A", "mode": "minor", "mood": "calm"},
            "spleeter_results": {"stem_dominance": {"vocals": 0.4, "drums": 0.2}},
            "musicnn_results": {
                "instrument_probabilities": {"piano": 0.8}
            },
        }
        
        result = stage.process(input_data)
        
        # Should still succeed but with no sentiment data
        assert result.success is True
        assert "creative_intent" in result.data
        
        intent_data = result.data["creative_intent"]
        assert intent_data["lyric_sentiment"] is None
        assert intent_data["lyric_emotions"] == []
        assert intent_data["dominant_emotion"] is None
        assert intent_data["emotional_intensity"] == 0.0
    
    def test_synthesis_stage_no_lyrics(self):
        """Test SynthesisStage when no lyrics are provided."""
        stage = SynthesisStage()
        input_data = {
            "fingerprint": "test789",
            "lyric_keywords": [],
            "librosa_results": {
                "tempo_bpm": 100.0,
                "spectral_centroid": 1800.0,
                "rms_energy": 0.1,
            },
            "essentia_results": {"key": "F", "mode": "major", "mood": "peaceful"},
            "spleeter_results": {"stem_dominance": {"vocals": 0.2, "drums": 0.1}},
            "musicnn_results": {
                "instrument_probabilities": {"piano": 0.9, "strings": 0.6}
            },
        }
        
        result = stage.process(input_data)
        
        assert result.success is True
        assert "creative_intent" in result.data
        
        intent_data = result.data["creative_intent"]
        # Sentiment fields should be None/empty when no lyrics provided
        assert intent_data["lyric_sentiment"] is None
        assert intent_data["lyric_emotions"] == []
        assert intent_data["dominant_emotion"] is None
        assert intent_data["emotional_intensity"] == 0.0


# Integration test for stage chaining
class TestStageIntegration:
    """Test integration between stages."""

    @patch("app.core.audio.stages.validate_audio_file")
    @patch("app.core.audio.stages.calculate_file_fingerprint")
    @patch("app.core.audio.stages.librosa.load")
    @patch("app.core.audio.stages.librosa.effects.trim")
    def test_validation_to_librosa_data_flow(
        self, mock_trim, mock_load, mock_fingerprint, mock_validate
    ):
        """Test data flow from validation to LibROSA stage."""
        # Setup validation stage
        mock_validate.return_value = (True, None)
        mock_fingerprint.return_value = "test123"
        audio_data = np.random.random(44100)
        mock_load.return_value = (audio_data, 44100)
        mock_trim.return_value = (audio_data, None)

        validation_stage = ValidationStage()
        validation_result = validation_stage.process({"file_path": "/test/audio.wav"})

        assert validation_result.success is True

        # Use validation output as LibROSA input
        with patch("app.core.audio.stages.librosa.beat.beat_track") as mock_beat:
            mock_beat.return_value = (120.0, np.array([0, 100]))

            librosa_stage = LibROSAStage()
            librosa_result = librosa_stage.process(validation_result.data)

            assert librosa_result.success is True
            assert librosa_result.data["tempo_bpm"] == 120.0
