"""
Core synesthesia mapping class that converts musical features to color properties.
Based on chromesthesia research and established pitch-to-color associations.
"""
import colorsys
import logging
import math
import random
from typing import Dict, Any, Tuple

from app.models.creative_intent import CreativeIntent, DominantInstrument
from .utils import hsv_to_hex, calculate_color_temperature

logger = logging.getLogger(__name__)


class SynesthesiaMapper:
    """
    Maps musical features to color properties using synesthesia research.
    
    Based on established chromesthesia patterns:
    - Pitch/Key → Hue (C=red, D=orange, E=yellow, etc.)
    - Tempo → Color temperature and saturation
    - Mode → Brightness/value
    - Energy → Saturation intensity
    - Spectral brightness → Value/lightness
    """
    
    # Key to hue mapping based on chromesthesia research
    KEY_TO_HUE = {
        'C': 0.0,      # Red
        'C#': 0.05,    # Red-orange
        'Db': 0.05,    # Red-orange
        'D': 0.08,     # Orange
        'D#': 0.12,    # Orange-yellow
        'Eb': 0.12,    # Orange-yellow
        'E': 0.17,     # Yellow
        'F': 0.25,     # Yellow-green
        'F#': 0.33,    # Green
        'Gb': 0.33,    # Green
        'G': 0.42,     # Blue-green
        'G#': 0.50,    # Cyan
        'Ab': 0.50,    # Cyan
        'A': 0.58,     # Blue
        'A#': 0.67,    # Blue-purple
        'Bb': 0.67,    # Blue-purple
        'B': 0.75,     # Purple
    }
    
    # Mood to color adjustments
    MOOD_ADJUSTMENTS = {
        'happy': {'saturation_boost': 0.2, 'value_boost': 0.1},
        'sad': {'saturation_reduce': 0.3, 'value_reduce': 0.2},
        'energetic': {'saturation_boost': 0.3, 'value_boost': 0.2},
        'calm': {'saturation_reduce': 0.2, 'value_reduce': 0.1},
        'aggressive': {'saturation_boost': 0.4, 'hue_shift': 0.0},  # Towards red
        'melancholic': {'hue_shift': 0.58, 'saturation_reduce': 0.2},  # Towards blue
        'uplifting': {'hue_shift': 0.17, 'saturation_boost': 0.1},  # Towards yellow
        'dark': {'value_reduce': 0.4, 'saturation_boost': 0.1},
        'bright': {'value_boost': 0.3, 'saturation_boost': 0.2},
    }
    
    # Sentiment-based color adjustments
    SENTIMENT_ADJUSTMENTS = {
        'positive': {'saturation_boost': 0.15, 'value_boost': 0.1},
        'negative': {'saturation_reduce': 0.2, 'value_reduce': 0.15, 'hue_shift': 0.58},  # Towards blue
        'neutral': {},  # No adjustments
    }
    
    # Emotion-based color adjustments
    EMOTION_ADJUSTMENTS = {
        'joy': {'hue_shift': 0.17, 'saturation_boost': 0.2, 'value_boost': 0.15},  # Towards yellow
        'sadness': {'hue_shift': 0.58, 'saturation_reduce': 0.25, 'value_reduce': 0.2},  # Towards blue
        'anger': {'hue_shift': 0.0, 'saturation_boost': 0.3, 'value_boost': 0.1},  # Towards red
        'fear': {'saturation_reduce': 0.3, 'value_reduce': 0.25},  # Desaturated, darker
        'surprise': {'saturation_boost': 0.2, 'value_boost': 0.2},  # Bright and saturated
        'disgust': {'hue_shift': 0.25, 'saturation_reduce': 0.2},  # Towards green, less saturated
        'neutral': {},  # No adjustments
    }
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def map_musical_features_to_color(self, creative_intent: CreativeIntent) -> Tuple[str, str]:
        """
        Map musical features from CreativeIntent to primary color theme.
        
        Args:
            creative_intent: CreativeIntent object with musical features
            
        Returns:
            Tuple of (color_theme_name, primary_hex_color)
        """
        # Set deterministic seed for reproducible colors
        random.seed(creative_intent.prompt_seed)
        
        # Start with key-based hue
        base_hue = self._get_hue_from_key(creative_intent.key)
        
        # Adjust based on mode (major/minor)
        hue = self._adjust_hue_for_mode(base_hue, creative_intent.mode)
        
        # Calculate saturation from energy and tempo
        saturation = self._calculate_saturation(
            creative_intent.energy, 
            creative_intent.tempo_bpm
        )
        
        # Calculate value from spectral brightness and mode
        value = self._calculate_value(
            creative_intent.spectral_brightness,
            creative_intent.mode
        )
        
        # Apply mood adjustments
        hue, saturation, value = self._apply_mood_adjustments(
            hue, saturation, value, creative_intent.mood
        )
        
        # Apply instrument-based adjustments
        hue, saturation, value = self._apply_instrument_adjustments(
            hue, saturation, value, creative_intent.dominant_instruments
        )
        
        # Apply sentiment-based adjustments
        hue, saturation, value = self._apply_sentiment_adjustments(
            hue, saturation, value, creative_intent.lyric_sentiment, creative_intent.emotional_intensity
        )
        
        # Apply emotion-based adjustments
        hue, saturation, value = self._apply_emotion_adjustments(
            hue, saturation, value, creative_intent.dominant_emotion
        )
        
        # Ensure values are in valid range
        hue = hue % 1.0
        saturation = max(0.2, min(1.0, saturation))  # Keep minimum saturation
        value = max(0.3, min(1.0, value))  # Keep minimum brightness
        
        # Convert to hex
        primary_color = hsv_to_hex(hue, saturation, value)
        
        # Determine color theme name
        color_theme = self._determine_color_theme(hue, saturation, value)
        
        self.logger.info(
            f"Mapped musical features to color: {color_theme} ({primary_color}) "
            f"from key={creative_intent.key}, mode={creative_intent.mode}, "
            f"energy={creative_intent.energy:.2f}, mood={creative_intent.mood}"
        )
        
        return color_theme, primary_color
    
    def _get_hue_from_key(self, key: str) -> float:
        """Get base hue from musical key."""
        # Extract root note (remove major/minor indicators)
        root_note = key.split()[0] if ' ' in key else key
        return self.KEY_TO_HUE.get(root_note, 0.0)
    
    def _adjust_hue_for_mode(self, hue: float, mode: str) -> float:
        """Adjust hue based on major/minor mode."""
        if 'minor' in mode.lower():
            # Shift minor keys slightly towards cooler colors
            return (hue + 0.1) % 1.0
        return hue
    
    def _calculate_saturation(self, energy: float, tempo_bpm: float) -> float:
        """Calculate saturation from energy and tempo."""
        # Base saturation from energy (0.0-1.0)
        base_saturation = 0.4 + (energy * 0.5)
        
        # Tempo adjustment (faster = more saturated)
        tempo_factor = self._normalize_tempo(tempo_bpm)
        tempo_boost = tempo_factor * 0.3
        
        return base_saturation + tempo_boost
    
    def _calculate_value(self, spectral_brightness: float, mode: str) -> float:
        """Calculate value/brightness from spectral characteristics."""
        # Base value from spectral brightness
        base_value = 0.5 + (spectral_brightness * 0.4)
        
        # Mode adjustment (major = brighter)
        if 'major' in mode.lower():
            base_value += 0.1
        elif 'minor' in mode.lower():
            base_value -= 0.1
            
        return base_value
    
    def _normalize_tempo(self, tempo_bpm: float) -> float:
        """Normalize tempo to 0.0-1.0 range."""
        # Typical range: 60-180 BPM
        min_tempo, max_tempo = 60.0, 180.0
        normalized = (tempo_bpm - min_tempo) / (max_tempo - min_tempo)
        return max(0.0, min(1.0, normalized))
    
    def _apply_mood_adjustments(self, hue: float, saturation: float, value: float, mood: str) -> Tuple[float, float, float]:
        """Apply mood-based color adjustments."""
        mood_lower = mood.lower()
        
        for mood_key, adjustments in self.MOOD_ADJUSTMENTS.items():
            if mood_key in mood_lower:
                # Apply hue shift
                if 'hue_shift' in adjustments:
                    hue = (hue + adjustments['hue_shift']) % 1.0
                
                # Apply saturation adjustments
                if 'saturation_boost' in adjustments:
                    saturation += adjustments['saturation_boost']
                elif 'saturation_reduce' in adjustments:
                    saturation -= adjustments['saturation_reduce']
                
                # Apply value adjustments
                if 'value_boost' in adjustments:
                    value += adjustments['value_boost']
                elif 'value_reduce' in adjustments:
                    value -= adjustments['value_reduce']
                
                break
        
        return hue, saturation, value
    
    def _apply_sentiment_adjustments(self, hue: float, saturation: float, value: float, 
                                   sentiment: str, emotional_intensity: float) -> Tuple[float, float, float]:
        """Apply sentiment-based color adjustments."""
        if not sentiment:
            return hue, saturation, value
        
        adjustments = self.SENTIMENT_ADJUSTMENTS.get(sentiment, {})
        if not adjustments:
            return hue, saturation, value
        
        # Scale adjustments by emotional intensity
        intensity_factor = max(0.1, emotional_intensity) if emotional_intensity > 0 else 0.5
        
        # Apply hue shift
        if 'hue_shift' in adjustments:
            hue = (hue + adjustments['hue_shift'] * intensity_factor) % 1.0
        
        # Apply saturation adjustments
        if 'saturation_boost' in adjustments:
            saturation += adjustments['saturation_boost'] * intensity_factor
        elif 'saturation_reduce' in adjustments:
            saturation -= adjustments['saturation_reduce'] * intensity_factor
        
        # Apply value adjustments
        if 'value_boost' in adjustments:
            value += adjustments['value_boost'] * intensity_factor
        elif 'value_reduce' in adjustments:
            value -= adjustments['value_reduce'] * intensity_factor
        
        return hue, saturation, value
    
    def _apply_emotion_adjustments(self, hue: float, saturation: float, value: float, 
                                 dominant_emotion: str) -> Tuple[float, float, float]:
        """Apply emotion-based color adjustments."""
        if not dominant_emotion:
            return hue, saturation, value
        
        adjustments = self.EMOTION_ADJUSTMENTS.get(dominant_emotion, {})
        if not adjustments:
            return hue, saturation, value
        
        # Apply hue shift
        if 'hue_shift' in adjustments:
            hue = (hue + adjustments['hue_shift']) % 1.0
        
        # Apply saturation adjustments
        if 'saturation_boost' in adjustments:
            saturation += adjustments['saturation_boost']
        elif 'saturation_reduce' in adjustments:
            saturation -= adjustments['saturation_reduce']
        
        # Apply value adjustments
        if 'value_boost' in adjustments:
            value += adjustments['value_boost']
        elif 'value_reduce' in adjustments:
            value -= adjustments['value_reduce']
        
        return hue, saturation, value
    
    def _apply_instrument_adjustments(self, hue: float, saturation: float, value: float, instruments: list) -> Tuple[float, float, float]:
        """Apply instrument-based color adjustments."""
        if not instruments:
            return hue, saturation, value
        
        # Get the most dominant instrument
        dominant_instrument = max(instruments, key=lambda x: x.score if hasattr(x, 'score') else x.get('score', 0))
        instrument_name = dominant_instrument.name if hasattr(dominant_instrument, 'name') else dominant_instrument.get('name', '')
        
        # Instrument-specific adjustments
        instrument_adjustments = {
            'piano': {'value_boost': 0.1},
            'guitar': {'saturation_boost': 0.1, 'hue_shift': 0.02},
            'violin': {'value_boost': 0.15, 'saturation_boost': 0.1},
            'drums': {'saturation_boost': 0.2, 'value_reduce': 0.1},
            'bass': {'value_reduce': 0.2, 'saturation_boost': 0.1},
            'synthesizer': {'saturation_boost': 0.3, 'hue_shift': 0.05},
            'vocals': {'value_boost': 0.1, 'saturation_reduce': 0.05},
        }
        
        for instrument, adjustments in instrument_adjustments.items():
            if instrument in instrument_name.lower():
                if 'hue_shift' in adjustments:
                    hue = (hue + adjustments['hue_shift']) % 1.0
                if 'saturation_boost' in adjustments:
                    saturation += adjustments['saturation_boost']
                elif 'saturation_reduce' in adjustments:
                    saturation -= adjustments['saturation_reduce']
                if 'value_boost' in adjustments:
                    value += adjustments['value_boost']
                elif 'value_reduce' in adjustments:
                    value -= adjustments['value_reduce']
                break
        
        return hue, saturation, value
    
    def _determine_color_theme(self, hue: float, saturation: float, value: float) -> str:
        """Determine color theme name from HSV values."""
        # Calculate color temperature
        temperature = calculate_color_temperature(hue)
        
        # Determine intensity
        if saturation > 0.7 and value > 0.7:
            intensity = "vibrant"
        elif saturation < 0.4 or value < 0.4:
            intensity = "muted"
        else:
            intensity = "balanced"
        
        # Combine temperature and intensity
        if intensity == "vibrant":
            return f"vibrant_{temperature}"
        elif intensity == "muted":
            return f"muted_{temperature}"
        else:
            return temperature
