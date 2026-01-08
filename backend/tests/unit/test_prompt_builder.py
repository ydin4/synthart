import pytest
import uuid

from app.core.prompt_builder import PromptBuilder
from app.models.creative_intent import CreativeIntent, DominantInstrument


@pytest.fixture
def sample_creative_intent():
    """Create a sample CreativeIntent for testing."""
    return CreativeIntent(
        id=uuid.uuid4(),
        tempo_bpm=120.0,
        key="C",
        mode="major",
        energy=0.7,
        spectral_brightness=0.6,
        dominant_instruments=[
            DominantInstrument(name="piano", score=0.8),
            DominantInstrument(name="guitar", score=0.6)
        ],
        mood="happy",
        lyric_keywords=["love", "joy", "celebration"],
        color_theme="warm",
        palette=["#ff6b6b", "#4ecdc4", "#45b7d1"],
        abstraction="stylized",
        prompt_seed=42
    )


@pytest.fixture
def minimal_creative_intent():
    """Create a minimal CreativeIntent for edge case testing."""
    return CreativeIntent(
        id=uuid.uuid4(),
        tempo_bpm=80.0,
        key="Am",
        mode="minor",
        energy=0.3,
        spectral_brightness=0.4,
        dominant_instruments=[],
        mood="melancholic",
        lyric_keywords=[],
        color_theme="cool",
        palette=[],
        abstraction="abstract",
        prompt_seed=123
    )


class TestPromptBuilder:
    """Test cases for prompt building service."""

    def test_init(self):
        """Test prompt builder initialization."""
        builder = PromptBuilder()
        assert builder is not None

    def test_build_prompt_complete_data(self, sample_creative_intent):
        """Test prompt building with complete CreativeIntent data."""
        builder = PromptBuilder()
        prompt = builder.build_prompt(sample_creative_intent)
        
        # Check that prompt contains expected elements
        assert "Album cover art" in prompt
        assert "happy" in prompt
        assert "C major" in prompt
        assert "120 BPM" in prompt
        assert "#ff6b6b" in prompt
        assert "love" in prompt or "joy" in prompt or "celebration" in prompt
        assert len(prompt) > 50  # Should be a substantial prompt

    def test_build_prompt_minimal_data(self, minimal_creative_intent):
        """Test prompt building with minimal CreativeIntent data."""
        builder = PromptBuilder()
        prompt = builder.build_prompt(minimal_creative_intent)
        
        # Check basic structure is maintained
        assert "Album cover art" in prompt
        assert "melancholic" in prompt
        assert "Am minor" in prompt
        assert "80 BPM" in prompt
        assert len(prompt) > 30

    def test_deterministic_prompt_generation(self, sample_creative_intent):
        """Test that same CreativeIntent produces same prompt."""
        builder = PromptBuilder()
        
        # Add prompt_seed for deterministic behavior
        sample_creative_intent.prompt_seed = 42
        
        prompt1 = builder.build_prompt(sample_creative_intent)
        prompt2 = builder.build_prompt(sample_creative_intent)
        
        assert prompt1 == prompt2

    def test_style_descriptors_high_energy(self):
        """Test style descriptors for high energy tracks."""
        builder = PromptBuilder()
        
        high_energy_intent = CreativeIntent(
            id=uuid.uuid4(),
            tempo_bpm=150.0,
            key="E",
            mode="major",
            energy=0.9,
            spectral_brightness=0.8,
            dominant_instruments=[],
            mood="energetic",
            lyric_keywords=[],
            color_theme="bright",
            palette=["#ff0000"],
            abstraction="stylized",
            prompt_seed=42
        )
        
        descriptors = builder._get_style_descriptors(high_energy_intent)
        assert "vibrant" in descriptors or "dynamic" in descriptors or "explosive" in descriptors

    def test_style_descriptors_low_energy(self):
        """Test style descriptors for low energy tracks."""
        builder = PromptBuilder()
        
        low_energy_intent = CreativeIntent(
            id=uuid.uuid4(),
            tempo_bpm=60.0,
            key="Dm",
            mode="minor",
            energy=0.2,
            spectral_brightness=0.3,
            dominant_instruments=[],
            mood="calm",
            lyric_keywords=[],
            color_theme="muted",
            palette=["#888888"],
            abstraction="abstract",
            prompt_seed=42
        )
        
        descriptors = builder._get_style_descriptors(low_energy_intent)
        assert "calm" in descriptors or "serene" in descriptors or "contemplative" in descriptors

    def test_color_description_with_palette(self):
        """Test color description generation with palette."""
        builder = PromptBuilder()
        
        intent_with_colors = CreativeIntent(
            id=uuid.uuid4(),
            tempo_bpm=100.0,
            key="G",
            mode="major",
            energy=0.5,
            spectral_brightness=0.5,
            dominant_instruments=[],
            mood="neutral",
            lyric_keywords=[],
            color_theme="mixed",
            palette=["#ff6b6b", "#4ecdc4", "#45b7d1"],
            abstraction="stylized",
            prompt_seed=42
        )
        
        color_desc = builder._build_color_description(intent_with_colors)
        assert "#ff6b6b" in color_desc
        assert "#4ecdc4" in color_desc or "#45b7d1" in color_desc

    def test_color_description_empty_palette(self):
        """Test color description with empty palette."""
        builder = PromptBuilder()
        
        intent_no_colors = CreativeIntent(
            id=uuid.uuid4(),
            tempo_bpm=100.0,
            key="G",
            mode="major",
            energy=0.5,
            spectral_brightness=0.5,
            dominant_instruments=[],
            mood="neutral",
            lyric_keywords=[],
            color_theme="none",
            palette=[],
            abstraction="literal",
            prompt_seed=42
        )
        
        color_desc = builder._build_color_description(intent_no_colors)
        assert color_desc == "neutral tones"

    def test_instrument_elements_piano(self):
        """Test instrument visual elements for piano."""
        builder = PromptBuilder()
        
        piano_instruments = [DominantInstrument(name="piano", score=0.9)]
        elements = builder._get_instrument_elements(piano_instruments)
        
        assert "flowing" in elements or "curves" in elements or "elegant" in elements

    def test_instrument_elements_empty(self):
        """Test instrument visual elements with no instruments."""
        builder = PromptBuilder()
        
        elements = builder._get_instrument_elements([])
        assert elements == "abstract musical elements"

    def test_composition_style_fast_tempo(self):
        """Test composition style for fast tempo."""
        builder = PromptBuilder()
        
        composition = builder._get_composition_style(160.0)
        assert "fast" in composition or "dynamic" in composition

    def test_composition_style_slow_tempo(self):
        """Test composition style for slow tempo."""
        builder = PromptBuilder()
        
        composition = builder._get_composition_style(60.0)
        assert "slow" in composition or "contemplative" in composition

    def test_thematic_elements_with_keywords(self):
        """Test thematic elements with lyric keywords."""
        builder = PromptBuilder()
        
        keywords = ["love", "freedom", "journey"]
        elements = builder._get_thematic_elements(keywords)
        
        assert "love" in elements or "freedom" in elements or "journey" in elements
        assert "incorporating themes" in elements

    def test_thematic_elements_empty_keywords(self):
        """Test thematic elements with no keywords."""
        builder = PromptBuilder()
        
        elements = builder._get_thematic_elements([])
        assert elements == ""
