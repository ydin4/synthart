"""Integration tests for NLP pipeline with audio processing."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

from app.core.audio.stages import SynthesisStage
from app.core.nlp.sentiment_analyzer import SentimentAnalyzer
from app.core.nlp.models import SentimentResult, EmotionResult, LyricsAnalysisResult
from app.models.creative_intent import CreativeIntent


class TestNLPIntegration:
    """Integration tests for NLP components with audio pipeline."""
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_synthesis_stage_with_sentiment_analysis(self, mock_pipeline):
        """Test SynthesisStage integration with sentiment analysis."""
        # Mock the transformers pipelines
        mock_sentiment_pipeline = Mock()
        mock_sentiment_pipeline.return_value = [[
            {'label': 'POSITIVE', 'score': 0.85},
            {'label': 'NEGATIVE', 'score': 0.15}
        ]]
        
        mock_emotion_pipeline = Mock()
        mock_emotion_pipeline.return_value = [[
            {'label': 'joy', 'score': 0.8},
            {'label': 'surprise', 'score': 0.6},
            {'label': 'sadness', 'score': 0.2},
            {'label': 'neutral', 'score': 0.1}
        ]]
        
        mock_pipeline.side_effect = [mock_sentiment_pipeline, mock_emotion_pipeline]
        
        # Create synthesis stage
        stage = SynthesisStage()
        
        # Mock input data with lyrics
        input_data = {
            "lyrics": "This is such a beautiful and joyful song about love and happiness!",
            "lyric_keywords": ["beautiful", "joyful", "love", "happiness"],
            "librosa_results": {
                "tempo_bpm": 120.0,
                "spectral_centroid": 2000.0,
                "rms_energy": 0.15
            },
            "essentia_results": {
                "key": "C",
                "mode": "major",
                "mood": "happy"
            },
            "spleeter_results": {
                "stem_dominance": {"vocals": 0.4, "drums": 0.3, "bass": 0.2, "other": 0.1}
            },
            "musicnn_results": {
                "instrument_probabilities": {"piano": 0.7, "guitar": 0.5}
            },
            "fingerprint": "abcd1234"
        }
        
        # Process the stage
        result = stage.process(input_data)
        
        # Verify successful processing
        assert result.success is True
        assert "creative_intent" in result.data
        
        # Extract CreativeIntent and verify sentiment fields
        creative_intent_data = result.data["creative_intent"]
        creative_intent = CreativeIntent(**creative_intent_data)
        
        assert creative_intent.lyric_sentiment == "positive"
        assert "joy" in creative_intent.lyric_emotions
        assert creative_intent.dominant_emotion == "joy"
        assert creative_intent.emotional_intensity > 0.5  # Should be reasonably high
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_synthesis_stage_without_lyrics(self, mock_pipeline):
        """Test SynthesisStage when no lyrics are provided."""
        # Mock pipelines (shouldn't be called)
        mock_sentiment_pipeline = Mock()
        mock_emotion_pipeline = Mock()
        mock_pipeline.side_effect = [mock_sentiment_pipeline, mock_emotion_pipeline]
        
        stage = SynthesisStage()
        
        # Input data without lyrics
        input_data = {
            "lyric_keywords": [],
            "librosa_results": {
                "tempo_bpm": 140.0,
                "spectral_centroid": 3000.0,
                "rms_energy": 0.25
            },
            "essentia_results": {
                "key": "A",
                "mode": "minor",
                "mood": "energetic"
            },
            "spleeter_results": {
                "stem_dominance": {"vocals": 0.2, "drums": 0.5, "bass": 0.2, "other": 0.1}
            },
            "musicnn_results": {
                "instrument_probabilities": {"drums": 0.8, "guitar": 0.6}
            },
            "fingerprint": "efgh5678"
        }
        
        result = stage.process(input_data)
        
        # Verify successful processing
        assert result.success is True
        
        # Extract CreativeIntent and verify sentiment fields are None/empty
        creative_intent_data = result.data["creative_intent"]
        creative_intent = CreativeIntent(**creative_intent_data)
        
        assert creative_intent.lyric_sentiment is None
        assert creative_intent.lyric_emotions == []
        assert creative_intent.dominant_emotion is None
        assert creative_intent.emotional_intensity == 0.0
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_synthesis_stage_sentiment_analysis_failure(self, mock_pipeline):
        """Test SynthesisStage when sentiment analysis fails."""
        # Mock pipeline initialization to fail
        mock_pipeline.side_effect = Exception("Model loading failed")
        
        stage = SynthesisStage()
        
        input_data = {
            "lyrics": "Test lyrics that should fail analysis",
            "lyric_keywords": ["test"],
            "librosa_results": {
                "tempo_bpm": 100.0,
                "spectral_centroid": 1500.0,
                "rms_energy": 0.1
            },
            "essentia_results": {
                "key": "F",
                "mode": "major",
                "mood": "calm"
            },
            "spleeter_results": {
                "stem_dominance": {"vocals": 0.6, "drums": 0.1, "bass": 0.2, "other": 0.1}
            },
            "musicnn_results": {
                "instrument_probabilities": {"piano": 0.9}
            },
            "fingerprint": "ijkl9012"
        }
        
        result = stage.process(input_data)
        
        # Should still succeed but with no sentiment data
        assert result.success is True
        
        creative_intent_data = result.data["creative_intent"]
        creative_intent = CreativeIntent(**creative_intent_data)
        
        # Sentiment fields should be None/empty due to analysis failure
        assert creative_intent.lyric_sentiment is None
        assert creative_intent.lyric_emotions == []
        assert creative_intent.dominant_emotion is None
        assert creative_intent.emotional_intensity == 0.0
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_color_mapping_with_sentiment(self, mock_pipeline):
        """Test that sentiment data influences color mapping."""
        from app.core.color.synesthesia_mapper import SynesthesiaMapper
        
        # Mock pipelines
        mock_sentiment_pipeline = Mock()
        mock_emotion_pipeline = Mock()
        mock_pipeline.side_effect = [mock_sentiment_pipeline, mock_emotion_pipeline]
        
        # Create a CreativeIntent with sentiment data
        creative_intent = CreativeIntent(
            tempo_bpm=120.0,
            key="C",
            mode="major",
            energy=0.7,
            spectral_brightness=0.6,
            dominant_instruments=[],
            mood="happy",
            lyric_keywords=["love", "joy"],
            lyric_sentiment="positive",
            lyric_emotions=["joy", "surprise"],
            dominant_emotion="joy",
            emotional_intensity=0.8,
            color_theme="",
            palette=[],
            abstraction="stylized",
            prompt_seed=12345
        )
        
        # Test color mapping
        mapper = SynesthesiaMapper()
        color_theme, primary_color = mapper.map_musical_features_to_color(creative_intent)
        
        # Verify that color mapping completes successfully
        assert color_theme is not None
        assert primary_color is not None
        assert primary_color.startswith("#")
        assert len(primary_color) == 7  # Hex color format
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_prompt_building_with_sentiment(self, mock_pipeline):
        """Test that sentiment data is incorporated into prompt generation."""
        from app.core.prompt_builder import PromptBuilder
        
        # Mock pipelines
        mock_sentiment_pipeline = Mock()
        mock_emotion_pipeline = Mock()
        mock_pipeline.side_effect = [mock_sentiment_pipeline, mock_emotion_pipeline]
        
        # Create a CreativeIntent with sentiment data
        creative_intent = CreativeIntent(
            tempo_bpm=140.0,
            key="G",
            mode="minor",
            energy=0.8,
            spectral_brightness=0.7,
            dominant_instruments=[],
            mood="energetic",
            lyric_keywords=["power", "strength"],
            lyric_sentiment="positive",
            lyric_emotions=["anger", "surprise"],
            dominant_emotion="anger",
            emotional_intensity=0.9,
            color_theme="vibrant_warm",
            palette=["#FF4500", "#FF6347", "#FFD700"],
            abstraction="stylized",
            prompt_seed=54321
        )
        
        # Test prompt building
        builder = PromptBuilder()
        prompt = builder.build_prompt(creative_intent)
        
        # Verify that prompt includes emotional context
        assert "Emotional tone:" in prompt
        assert len(prompt) > 100  # Should be a substantial prompt
        assert "Album cover art" in prompt
    
    def test_sentiment_analyzer_edge_cases(self):
        """Test sentiment analyzer with various edge cases."""
        # Test with very short text
        analyzer = SentimentAnalyzer()
        
        # These should not crash
        result = analyzer.analyze_lyrics("Hi")
        assert isinstance(result, LyricsAnalysisResult)
        
        result = analyzer.analyze_lyrics("   ")  # Whitespace only
        assert isinstance(result, LyricsAnalysisResult)
        
        # Test with very long text
        long_lyrics = "This is a test song. " * 100
        result = analyzer.analyze_lyrics(long_lyrics)
        assert isinstance(result, LyricsAnalysisResult)
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_end_to_end_lyrics_processing(self, mock_pipeline):
        """Test complete end-to-end lyrics processing flow."""
        # Mock realistic sentiment analysis results
        mock_sentiment_pipeline = Mock()
        mock_sentiment_pipeline.return_value = [[
            {'label': 'NEGATIVE', 'score': 0.7},
            {'label': 'POSITIVE', 'score': 0.3}
        ]]
        
        mock_emotion_pipeline = Mock()
        mock_emotion_pipeline.return_value = [[
            {'label': 'sadness', 'score': 0.8},
            {'label': 'fear', 'score': 0.5},
            {'label': 'anger', 'score': 0.3},
            {'label': 'joy', 'score': 0.1}
        ]]
        
        mock_pipeline.side_effect = [mock_sentiment_pipeline, mock_emotion_pipeline]
        
        # Test lyrics with clear negative sentiment
        test_lyrics = "I'm feeling so lost and alone in this dark world of pain and sorrow"
        
        # Create and process through synthesis stage
        stage = SynthesisStage()
        
        input_data = {
            "lyrics": test_lyrics,
            "lyric_keywords": ["lost", "alone", "dark", "pain", "sorrow"],
            "librosa_results": {
                "tempo_bpm": 80.0,
                "spectral_centroid": 1200.0,
                "rms_energy": 0.08
            },
            "essentia_results": {
                "key": "D",
                "mode": "minor",
                "mood": "melancholic"
            },
            "spleeter_results": {
                "stem_dominance": {"vocals": 0.7, "drums": 0.1, "bass": 0.1, "other": 0.1}
            },
            "musicnn_results": {
                "instrument_probabilities": {"piano": 0.8, "strings": 0.6}
            },
            "fingerprint": "sad123"
        }
        
        result = stage.process(input_data)
        
        # Verify processing succeeded
        assert result.success is True
        
        # Extract and verify sentiment analysis results
        creative_intent_data = result.data["creative_intent"]
        creative_intent = CreativeIntent(**creative_intent_data)
        
        assert creative_intent.lyric_sentiment == "negative"
        assert creative_intent.dominant_emotion == "sadness"
        assert creative_intent.emotional_intensity > 0.5
        assert "sadness" in creative_intent.lyric_emotions
        
        # Test that this flows through to color mapping and prompt generation
        from app.core.color.synesthesia_mapper import SynesthesiaMapper
        from app.core.prompt_builder import PromptBuilder
        
        # Color mapping should work with sentiment data
        mapper = SynesthesiaMapper()
        color_theme, primary_color = mapper.map_musical_features_to_color(creative_intent)
        assert color_theme is not None
        
        # Prompt building should include emotional context
        builder = PromptBuilder()
        prompt = builder.build_prompt(creative_intent)
        assert "melancholic" in prompt or "sorrowful" in prompt or "introspective" in prompt