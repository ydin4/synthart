# NLP module for sentiment and emotion analysis

try:
    from .sentiment_analyzer import SentimentAnalyzer
    _SENTIMENT_ANALYZER_AVAILABLE = True
except ImportError:
    _SENTIMENT_ANALYZER_AVAILABLE = False
    SentimentAnalyzer = None

from .models import SentimentResult, EmotionResult, LyricsAnalysisResult
from .constants import SENTIMENT_DESCRIPTORS, EMOTION_DESCRIPTORS, MAX_EMOTIONS_LIMIT

__all__ = [
    'SentimentAnalyzer',
    'SentimentResult',
    'EmotionResult', 
    'LyricsAnalysisResult',
    'SENTIMENT_DESCRIPTORS',
    'EMOTION_DESCRIPTORS',
    'MAX_EMOTIONS_LIMIT'
]