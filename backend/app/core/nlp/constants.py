"""Shared constants for NLP sentiment and emotion analysis."""

# Sentiment to visual descriptor mappings
SENTIMENT_DESCRIPTORS = {
    'positive': 'uplifting, optimistic',
    'negative': 'melancholic, introspective', 
    'neutral': 'balanced, contemplative'
}

# Emotion to visual descriptor mappings
EMOTION_DESCRIPTORS = {
    'joy': 'joyful, celebratory',
    'sadness': 'sorrowful, wistful',
    'anger': 'intense, passionate',
    'fear': 'tense, mysterious',
    'surprise': 'dynamic, unexpected',
    'disgust': 'dark, conflicted',
    'neutral': 'balanced, serene'
}

# Maximum number of emotions to consider for analysis
MAX_EMOTIONS_LIMIT = 5