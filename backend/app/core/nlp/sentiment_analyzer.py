"""Sentiment and emotion analysis using Hugging Face transformers."""

import logging
import time
from typing import Optional, List
from transformers import pipeline

from .models import SentimentResult, EmotionResult, LyricsAnalysisResult
from .constants import MAX_EMOTIONS_LIMIT

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """
    Sentiment and emotion analyzer using dual Hugging Face models.
    
    Uses:
    - cardiffnlp/twitter-roberta-base-sentiment-latest for sentiment
    - j-hartmann/emotion-english-distilroberta-base for emotions
    """
    
    def __init__(self):
        self._sentiment_pipeline = None
        self._emotion_pipeline = None
        self._initialize_models()
    
    def _initialize_models(self) -> None:
        """Initialize the sentiment and emotion analysis models with retry logic."""
        max_retries = 3
        base_delay = 1.0
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Loading sentiment analysis model (attempt {attempt + 1}/{max_retries})...")
                self._sentiment_pipeline = pipeline(
                    "sentiment-analysis",
                    model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                    return_all_scores=True
                )
                
                logger.info(f"Loading emotion detection model (attempt {attempt + 1}/{max_retries})...")
                self._emotion_pipeline = pipeline(
                    "text-classification",
                    model="j-hartmann/emotion-english-distilroberta-base",
                    return_all_scores=True
                )
                
                logger.info("NLP models loaded successfully")
                return
                
            except Exception as e:
                logger.warning(f"Failed to load NLP models (attempt {attempt + 1}/{max_retries}): {e}")
                
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)  # Exponential backoff
                    logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    logger.error(f"Failed to load NLP models after {max_retries} attempts")
                    self._sentiment_pipeline = None
                    self._emotion_pipeline = None
    
    def analyze_sentiment(self, text: str) -> Optional[SentimentResult]:
        """
        Analyze sentiment of text.
        
        Args:
            text: Input text to analyze
            
        Returns:
            SentimentResult or None if analysis fails
        """
        if not text or not text.strip():
            return None
            
        if not self._sentiment_pipeline:
            logger.warning("Sentiment model not available")
            return None
        
        try:
            logger.info(f"Processing sentiment for {len(text)} characters")
            results = self._sentiment_pipeline(text)
            
            # Get the highest scoring sentiment
            best_result = max(results[0], key=lambda x: x['score'])
            
            return SentimentResult(
                label=best_result['label'].lower(),
                score=best_result['score']
            )
            
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return None
    
    def analyze_emotions(self, text: str) -> List[EmotionResult]:
        """
        Analyze emotions in text.
        
        Args:
            text: Input text to analyze
            
        Returns:
            List of EmotionResult objects
        """
        if not text or not text.strip():
            return []
            
        if not self._emotion_pipeline:
            logger.warning("Emotion model not available")
            return []
        
        try:
            logger.info(f"Processing emotions for {len(text)} characters")
            results = self._emotion_pipeline(text)
            
            # Convert all results to EmotionResult objects
            emotions = []
            for result in results[0]:
                emotions.append(EmotionResult(
                    label=result['label'].lower(),
                    score=result['score']
                ))
            
            # Sort by confidence score (highest first)
            emotions.sort(key=lambda x: x.score, reverse=True)
            
            return emotions
            
        except Exception as e:
            logger.error(f"Emotion analysis failed: {e}")
            return []
    
    def analyze_lyrics(self, lyrics: str) -> LyricsAnalysisResult:
        """
        Perform complete lyrics analysis including sentiment and emotions.
        
        Args:
            lyrics: Song lyrics text
            
        Returns:
            LyricsAnalysisResult with complete analysis
        """
        if not lyrics or not lyrics.strip():
            return LyricsAnalysisResult()
        
        # Analyze sentiment
        sentiment = self.analyze_sentiment(lyrics)
        
        # Analyze emotions
        emotions = self.analyze_emotions(lyrics)
        
        # Determine dominant emotion
        dominant_emotion = emotions[0].label if emotions else None
        
        # Calculate emotional intensity (average of top emotions)
        top_emotions = emotions[:MAX_EMOTIONS_LIMIT]
        emotional_intensity = sum(e.score for e in top_emotions) / len(top_emotions) if top_emotions else 0.0
        
        return LyricsAnalysisResult(
            sentiment=sentiment,
            emotions=emotions,
            dominant_emotion=dominant_emotion,
            emotional_intensity=emotional_intensity
        )