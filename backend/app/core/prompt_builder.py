import logging
import random
from typing import List

from app.models.creative_intent import CreativeIntent, DominantInstrument
from app.core.nlp import SENTIMENT_DESCRIPTORS, EMOTION_DESCRIPTORS

logger = logging.getLogger(__name__)


class PromptBuilder:
    """
    Service for building visual prompts from CreativeIntent data.
    Transforms musical analysis into structured visual descriptions.
    """

    def __init__(self) -> None:
        logger.info("PromptBuilder initialized")

    def build_prompt(self, creative_intent: CreativeIntent) -> str:
        """
        Build a structured visual prompt from CreativeIntent data.
        
        Args:
            creative_intent: Musical analysis data
            
        Returns:
            Structured text prompt for image generation
        """
        # Set random seed for deterministic prompt generation
        random.seed(creative_intent.prompt_seed)
        
        logger.info(f"Building prompt for {creative_intent.key} {creative_intent.mode} track")
        
        # Base style based on mood and energy
        style_descriptors = self._get_style_descriptors(creative_intent)
        
        # Color palette integration
        color_description = self._build_color_description(creative_intent)
        
        # Instrument-based visual elements
        instrument_elements = self._get_instrument_elements(creative_intent.dominant_instruments)
        
        # Tempo-based composition
        composition_style = self._get_composition_style(creative_intent.tempo_bpm)
        
        # Lyric keywords integration
        thematic_elements = self._get_thematic_elements(creative_intent.lyric_keywords)
        
        # Emotional context from sentiment analysis
        emotional_context = self._get_emotional_context(creative_intent)
        
        # Build final prompt
        prompt_parts = [
            "Album cover art in a modern, professional style.",
            f"Musical key: {creative_intent.key} {creative_intent.mode} at {creative_intent.tempo_bpm:.0f} BPM.",
            f"Mood: {creative_intent.mood} with {style_descriptors}.",
            f"Emotional tone: {emotional_context}." if emotional_context else "",
            f"Color palette: {color_description}.",
            f"Musical elements: {instrument_elements}.",
            f"Composition: {composition_style}.",
            f"Thematic elements: {thematic_elements}." if thematic_elements else "",
            "High quality, artistic, suitable for music album cover."
        ]
        
        prompt = " ".join(filter(None, prompt_parts))
        
        logger.info(f"Generated prompt: {prompt[:100]}...")
        return prompt

    def _get_style_descriptors(self, creative_intent: CreativeIntent) -> str:
        """Get visual style descriptors based on mood and energy."""
        energy_level = creative_intent.energy
        mood = creative_intent.mood.lower()
        
        if energy_level > 0.7:
            if "happy" in mood or "energetic" in mood:
                return "vibrant, dynamic, explosive energy"
            else:
                return "intense, powerful, dramatic"
        elif energy_level > 0.4:
            return "balanced, flowing, harmonious"
        else:
            return "calm, serene, contemplative"

    def _build_color_description(self, creative_intent: CreativeIntent) -> str:
        """Build color description from palette."""
        if not creative_intent.palette:
            return "neutral tones"
        
        primary_color = creative_intent.palette[0]
        if len(creative_intent.palette) > 1:
            return f"dominated by {primary_color} with accents of {', '.join(creative_intent.palette[1:])}"
        else:
            return f"centered around {primary_color}"

    def _get_instrument_elements(self, instruments: List[DominantInstrument]) -> str:
        """Get visual elements based on dominant instruments."""
        if not instruments:
            return "abstract musical elements"
        
        instrument_visuals = {
            "piano": "flowing curves, elegant lines",
            "guitar": "sharp angles, string-like patterns",
            "drums": "rhythmic patterns, geometric shapes",
            "bass": "deep foundations, solid forms",
            "synth": "digital patterns, futuristic elements",
            "vocals": "organic flows, human-inspired forms"
        }
        
        top_instrument = instruments[0].name.lower()
        for instrument, visual in instrument_visuals.items():
            if instrument in top_instrument:
                return visual
        
        return "abstract musical elements"

    def _get_composition_style(self, tempo_bpm: float) -> str:
        """Get composition style based on tempo."""
        if tempo_bpm > 140:
            return "fast-moving, dynamic composition with sharp contrasts"
        elif tempo_bpm > 100:
            return "moderate pacing with balanced visual weight"
        else:
            return "slow, contemplative composition with gentle transitions"

    def _get_thematic_elements(self, keywords: List[str]) -> str:
        """Get thematic visual elements from lyric keywords."""
        if not keywords:
            return ""
        
        # Filter and combine meaningful keywords
        meaningful_keywords = [kw for kw in keywords if len(kw) > 2][:3]
        if meaningful_keywords:
            return f"incorporating themes of {', '.join(meaningful_keywords)}"
        
        return ""
    
    def _get_emotional_context(self, creative_intent: CreativeIntent) -> str:
        """Get emotional context from sentiment and emotion analysis."""
        context_parts = []
        
        # Add sentiment if available
        if creative_intent.lyric_sentiment:
            sentiment_desc = SENTIMENT_DESCRIPTORS.get(creative_intent.lyric_sentiment, creative_intent.lyric_sentiment)
            context_parts.append(sentiment_desc)
        
        # Add dominant emotion if available
        if creative_intent.dominant_emotion:
            emotion_desc = EMOTION_DESCRIPTORS.get(creative_intent.dominant_emotion, creative_intent.dominant_emotion)
            context_parts.append(emotion_desc)
        
        # Add emotional intensity modifier
        if creative_intent.emotional_intensity > 0.7:
            context_parts.append('highly expressive')
        elif creative_intent.emotional_intensity > 0.4:
            context_parts.append('moderately expressive')
        elif creative_intent.emotional_intensity > 0:
            context_parts.append('subtly expressive')
        
        return ', '.join(context_parts) if context_parts else ""
