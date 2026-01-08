"""Unit tests for sentiment analyzer."""

import pytest
from unittest.mock import Mock, patch, MagicMock

from app.core.nlp.sentiment_analyzer import SentimentAnalyzer
from app.core.nlp.models import SentimentResult, EmotionResult, LyricsAnalysisResult


class TestSentimentAnalyzer:
    """Test cases for SentimentAnalyzer class."""
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_initialization_success(self, mock_pipeline):
        """Test successful initialization of sentiment analyzer."""
        mock_sentiment_pipeline = Mock()
        mock_emotion_pipeline = Mock()
        mock_pipeline.side_effect = [mock_sentiment_pipeline, mock_emotion_pipeline]
        
        analyzer = SentimentAnalyzer()
        
        assert analyzer._sentiment_pipeline == mock_sentiment_pipeline
        assert analyzer._emotion_pipeline == mock_emotion_pipeline
        assert mock_pipeline.call_count == 2
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_initialization_failure(self, mock_pipeline):
        """Test initialization failure handling."""
        mock_pipeline.side_effect = Exception("Model loading failed")
        
        analyzer = SentimentAnalyzer()
        
        assert analyzer._sentiment_pipeline is None
        assert analyzer._emotion_pipeline is None
    
    @patch('app.core.nlp.sentiment_analyzer.SentimentAnalyzer._initialize_models')
    def test_analyze_sentiment_empty_text(self, mock_init):
        """Test sentiment analysis with empty text."""
        mock_init.return_value = None  # Mock initialization
        analyzer = SentimentAnalyzer()
        
        result = analyzer.analyze_sentiment("")
        assert result is None
        
        result = analyzer.analyze_sentiment(None)
        assert result is None
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_analyze_sentiment_no_model(self, mock_pipeline):
        """Test sentiment analysis when model is not available."""
        mock_pipeline.side_effect = Exception("Model loading failed")
        analyzer = SentimentAnalyzer()
        
        result = analyzer.analyze_sentiment("test text")
        assert result is None
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_analyze_sentiment_success(self, mock_pipeline):
        """Test successful sentiment analysis."""
        mock_sentiment_pipeline = Mock()
        mock_sentiment_pipeline.return_value = [[
            {'label': 'POSITIVE', 'score': 0.8},
            {'label': 'NEGATIVE', 'score': 0.2}
        ]]
        
        mock_emotion_pipeline = Mock()
        mock_pipeline.side_effect = [mock_sentiment_pipeline, mock_emotion_pipeline]
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze_sentiment("I love this song")
        
        assert isinstance(result, SentimentResult)
        assert result.label == "positive"
        assert result.score == 0.8
    
    @patch('app.core.nlp.sentiment_analyzer.SentimentAnalyzer._initialize_models')
    def test_analyze_emotions_empty_text(self, mock_init):
        """Test emotion analysis with empty text."""
        mock_init.return_value = None  # Mock initialization
        analyzer = SentimentAnalyzer()
        
        result = analyzer.analyze_emotions("")
        assert result == []
        
        result = analyzer.analyze_emotions(None)
        assert result == []
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_analyze_emotions_success(self, mock_pipeline):
        """Test successful emotion analysis."""
        mock_sentiment_pipeline = Mock()
        mock_emotion_pipeline = Mock()
        mock_emotion_pipeline.return_value = [[
            {'label': 'joy', 'score': 0.7},
            {'label': 'sadness', 'score': 0.2},
            {'label': 'anger', 'score': 0.1}
        ]]
        
        mock_pipeline.side_effect = [mock_sentiment_pipeline, mock_emotion_pipeline]
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze_emotions("I'm so happy today")
        
        assert len(result) == 3
        assert isinstance(result[0], EmotionResult)
        assert result[0].label == "joy"
        assert result[0].score == 0.7
        # Results should be sorted by score (highest first)
        assert result[0].score >= result[1].score >= result[2].score
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_analyze_lyrics_complete(self, mock_pipeline):
        """Test complete lyrics analysis."""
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
        
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze_lyrics("This is an amazing, joyful song!")
        
        assert isinstance(result, LyricsAnalysisResult)
        assert result.sentiment.label == "positive"
        assert result.sentiment.score == 0.9
        assert len(result.emotions) == 3
        assert result.dominant_emotion == "joy"
        # Emotional intensity should be average of top 3 emotions
        expected_intensity = (0.8 + 0.6 + 0.2) / 3
        assert abs(result.emotional_intensity - expected_intensity) < 0.01
    
    @patch('app.core.nlp.sentiment_analyzer.SentimentAnalyzer._initialize_models')
    def test_analyze_lyrics_empty(self, mock_init):
        """Test lyrics analysis with empty input."""
        mock_init.return_value = None  # Mock initialization
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze_lyrics("")
        
        assert isinstance(result, LyricsAnalysisResult)
        assert result.sentiment is None
        assert result.emotions == []
        assert result.dominant_emotion is None
        assert result.emotional_intensity == 0.0
    
    @patch('app.core.nlp.sentiment_analyzer.pipeline')
    def test_analyze_lyrics_with_failures(self, mock_pipeline):
        """Test lyrics analysis when individual components fail."""
        # Sentiment pipeline fails, emotion pipeline succeeds
        mock_sentiment_pipeline = Mock()
        mock_sentiment_pipeline.side_effect = Exception("Sentiment analysis failed")
        
        mock_emotion_pipeline = Mock()
        mock_emotion_pipeline.return_value = [[
            {'label': 'neutral', 'score': 0.5}
        ]]
        
        mock_pipeline.side_effect = [mock_sentiment_pipeline, mock_emotion_pipeline]
        
        analyzer = SentimentAnalyzer()
        # Mock the individual methods to simulate partial failure
        analyzer.analyze_sentiment = Mock(return_value=None)
        analyzer.analyze_emotions = Mock(return_value=[
            EmotionResult(label='neutral', score=0.5)
        ])
        
        result = analyzer.analyze_lyrics("test lyrics")
        
        assert isinstance(result, LyricsAnalysisResult)
        assert result.sentiment is None
        assert len(result.emotions) == 1
        assert result.dominant_emotion == "neutral"
        assert result.emotional_intensity == 0.5


class TestSentimentModels:
    """Test cases for sentiment analysis models."""
    
    def test_sentiment_result_validation(self):
        """Test SentimentResult model validation."""
        # Valid result
        result = SentimentResult(label="positive", score=0.8)
        assert result.label == "positive"
        assert result.score == 0.8
        
        # Invalid score (out of range)
        with pytest.raises(ValueError):
            SentimentResult(label="positive", score=1.5)
        
        with pytest.raises(ValueError):
            SentimentResult(label="positive", score=-0.1)
    
    def test_emotion_result_validation(self):
        """Test EmotionResult model validation."""
        # Valid result
        result = EmotionResult(label="joy", score=0.7)
        assert result.label == "joy"
        assert result.score == 0.7
        
        # Invalid score
        with pytest.raises(ValueError):
            EmotionResult(label="joy", score=2.0)
    
    def test_lyrics_analysis_result_defaults(self):
        """Test LyricsAnalysisResult default values."""
        result = LyricsAnalysisResult()
        
        assert result.sentiment is None
        assert result.emotions == []
        assert result.dominant_emotion is None
        assert result.emotional_intensity == 0.0
    
    def test_lyrics_analysis_result_complete(self):
        """Test LyricsAnalysisResult with all fields."""
        sentiment = SentimentResult(label="positive", score=0.9)
        emotions = [
            EmotionResult(label="joy", score=0.8),
            EmotionResult(label="surprise", score=0.6)
        ]
        
        result = LyricsAnalysisResult(
            sentiment=sentiment,
            emotions=emotions,
            dominant_emotion="joy",
            emotional_intensity=0.7
        )
        
        assert result.sentiment == sentiment
        assert result.emotions == emotions
        assert result.dominant_emotion == "joy"
        assert result.emotional_intensity == 0.7