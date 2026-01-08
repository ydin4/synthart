"""
Unit tests for color mapping functionality.
"""
import pytest
from unittest.mock import patch
import uuid

from app.core.color import SynesthesiaMapper, PaletteGenerator
from app.core.color.utils import hsv_to_hex, hex_to_hsv, validate_hex_color
from app.models.creative_intent import CreativeIntent, DominantInstrument


class TestColorUtils:
    """Test color utility functions."""
    
    def test_hsv_to_hex_conversion(self):
        """Test HSV to hex conversion."""
        # Test pure red
        assert hsv_to_hex(0.0, 1.0, 1.0) == "#ff0000"
        
        # Test pure green
        assert hsv_to_hex(0.333, 1.0, 1.0) == "#00ff00"
        
        # Test pure blue
        assert hsv_to_hex(0.667, 1.0, 1.0) == "#0000ff"
        
        # Test white
        assert hsv_to_hex(0.0, 0.0, 1.0) == "#ffffff"
        
        # Test black
        assert hsv_to_hex(0.0, 0.0, 0.0) == "#000000"
    
    def test_hex_to_hsv_conversion(self):
        """Test hex to HSV conversion."""
        # Test pure red
        h, s, v = hex_to_hsv("#ff0000")
        assert abs(h - 0.0) < 0.01
        assert abs(s - 1.0) < 0.01
        assert abs(v - 1.0) < 0.01
        
        # Test white
        h, s, v = hex_to_hsv("#ffffff")
        assert abs(s - 0.0) < 0.01
        assert abs(v - 1.0) < 0.01
    
    def test_validate_hex_color(self):
        """Test hex color validation."""
        # Valid colors
        assert validate_hex_color("#ff0000") == True
        assert validate_hex_color("ff0000") == True
        assert validate_hex_color("#FFFFFF") == True
        
        # Invalid colors
        assert validate_hex_color("#gg0000") == False
        assert validate_hex_color("#ff00") == False
        assert validate_hex_color("not_a_color") == False
        assert validate_hex_color(None) == False


class TestSynesthesiaMapper:
    """Test synesthesia mapping functionality."""
    
    def create_test_creative_intent(self, **kwargs) -> CreativeIntent:
        """Create a test CreativeIntent object with default values."""
        defaults = {
            'tempo_bpm': 120.0,
            'key': 'C',
            'mode': 'major',
            'energy': 0.5,
            'spectral_brightness': 0.5,
            'dominant_instruments': [DominantInstrument(name='piano', score=0.8)],
            'mood': 'happy',
            'lyric_keywords': ['love', 'joy'],
            'color_theme': '',
            'palette': [],
            'abstraction': 'stylized',
            'prompt_seed': 12345
        }
        defaults.update(kwargs)
        return CreativeIntent(**defaults)
    
    def test_key_to_hue_mapping(self):
        """Test that different keys map to different hues."""
        mapper = SynesthesiaMapper()
        
        # Test C major
        intent_c = self.create_test_creative_intent(key='C', prompt_seed=12345)
        theme_c, color_c = mapper.map_musical_features_to_color(intent_c)
        
        # Test G major
        intent_g = self.create_test_creative_intent(key='G', prompt_seed=12345)
        theme_g, color_g = mapper.map_musical_features_to_color(intent_g)
        
        # Colors should be different for different keys
        assert color_c != color_g
        assert validate_hex_color(color_c)
        assert validate_hex_color(color_g)
    
    def test_mode_affects_color(self):
        """Test that major/minor modes affect color output."""
        mapper = SynesthesiaMapper()
        
        # Test major mode
        intent_major = self.create_test_creative_intent(key='C', mode='major', prompt_seed=12345)
        theme_major, color_major = mapper.map_musical_features_to_color(intent_major)
        
        # Test minor mode
        intent_minor = self.create_test_creative_intent(key='C', mode='minor', prompt_seed=12345)
        theme_minor, color_minor = mapper.map_musical_features_to_color(intent_minor)
        
        # Colors should be different for different modes
        assert color_major != color_minor
    
    def test_deterministic_output(self):
        """Test that same input produces same output."""
        mapper = SynesthesiaMapper()
        
        intent = self.create_test_creative_intent(prompt_seed=12345)
        
        # Generate color twice
        theme1, color1 = mapper.map_musical_features_to_color(intent)
        theme2, color2 = mapper.map_musical_features_to_color(intent)
        
        # Should be identical
        assert theme1 == theme2
        assert color1 == color2
    
    def test_energy_affects_saturation(self):
        """Test that energy level affects color saturation."""
        mapper = SynesthesiaMapper()
        
        # Low energy
        intent_low = self.create_test_creative_intent(energy=0.1, prompt_seed=12345)
        _, color_low = mapper.map_musical_features_to_color(intent_low)
        
        # High energy
        intent_high = self.create_test_creative_intent(energy=0.9, prompt_seed=12345)
        _, color_high = mapper.map_musical_features_to_color(intent_high)
        
        # Extract saturation values
        _, s_low, _ = hex_to_hsv(color_low)
        _, s_high, _ = hex_to_hsv(color_high)
        
        # High energy should have higher saturation
        assert s_high > s_low
    
    def test_mood_adjustments(self):
        """Test that different moods produce different colors."""
        mapper = SynesthesiaMapper()
        
        # Happy mood
        intent_happy = self.create_test_creative_intent(mood='happy', prompt_seed=12345)
        theme_happy, color_happy = mapper.map_musical_features_to_color(intent_happy)
        
        # Sad mood
        intent_sad = self.create_test_creative_intent(mood='sad', prompt_seed=12345)
        theme_sad, color_sad = mapper.map_musical_features_to_color(intent_sad)
        
        # Should produce different colors
        assert color_happy != color_sad
        
        # Happy should be brighter/more saturated
        _, s_happy, v_happy = hex_to_hsv(color_happy)
        _, s_sad, v_sad = hex_to_hsv(color_sad)
        
        assert v_happy >= v_sad  # Happy should be brighter or equal
    
    def test_instrument_adjustments(self):
        """Test that different dominant instruments affect colors."""
        mapper = SynesthesiaMapper()
        
        # Piano dominant
        intent_piano = self.create_test_creative_intent(
            dominant_instruments=[DominantInstrument(name='piano', score=0.9)],
            prompt_seed=12345
        )
        _, color_piano = mapper.map_musical_features_to_color(intent_piano)
        
        # Drums dominant
        intent_drums = self.create_test_creative_intent(
            dominant_instruments=[DominantInstrument(name='drums', score=0.9)],
            prompt_seed=12345
        )
        _, color_drums = mapper.map_musical_features_to_color(intent_drums)
        
        # Should produce different colors
        assert color_piano != color_drums


class TestPaletteGenerator:
    """Test palette generation functionality."""
    
    def test_generate_palette_size(self):
        """Test that palette generation respects size parameter."""
        primary_color = "#ff0000"
        
        # Test different sizes
        for size in [3, 4, 5]:
            palette = PaletteGenerator.generate_palette("warm", primary_color, size)
            assert len(palette) == size
            
            # All colors should be valid hex
            for color in palette:
                assert validate_hex_color(color)
    
    def test_palette_contains_primary_color(self):
        """Test that generated palette contains the primary color."""
        primary_color = "#ff0000"
        palette = PaletteGenerator.generate_palette("warm", primary_color, 4)
        
        # Primary color should be in the palette (usually first)
        assert primary_color in palette
    
    def test_different_themes_produce_different_palettes(self):
        """Test that different themes produce different palettes."""
        primary_color = "#ff0000"
        
        palette_warm = PaletteGenerator.generate_palette("warm", primary_color, 4)
        palette_cool = PaletteGenerator.generate_palette("cool", primary_color, 4)
        palette_vibrant = PaletteGenerator.generate_palette("vibrant", primary_color, 4)
        
        # Palettes should be different
        assert palette_warm != palette_cool
        assert palette_warm != palette_vibrant
        assert palette_cool != palette_vibrant
    
    def test_complementary_palette(self):
        """Test complementary palette generation."""
        primary_color = "#ff0000"  # Red
        palette = PaletteGenerator.generate_complementary_palette(primary_color, 4)
        
        assert len(palette) == 4
        assert primary_color in palette
        
        # Should contain complementary color (cyan-ish)
        # We can't test exact color due to rounding, but should be different from primary
        complementary_colors = [color for color in palette if color != primary_color]
        assert len(complementary_colors) > 0
    
    def test_triadic_palette(self):
        """Test triadic palette generation."""
        primary_color = "#ff0000"  # Red
        palette = PaletteGenerator.generate_triadic_palette(primary_color, 4)
        
        assert len(palette) == 4
        assert primary_color in palette
        
        # All colors should be valid
        for color in palette:
            assert validate_hex_color(color)
    
    @pytest.mark.skipif(True, reason="Palettable may not be available in test environment")
    def test_palettable_integration(self):
        """Test palettable library integration if available."""
        try:
            import palettable
            primary_color = "#ff0000"
            palette = PaletteGenerator.generate_palette("warm", primary_color, 4)
            
            # Should generate valid palette
            assert len(palette) == 4
            for color in palette:
                assert validate_hex_color(color)
        except ImportError:
            pytest.skip("Palettable not available")


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_extreme_tempo_values(self):
        """Test handling of extreme tempo values."""
        mapper = SynesthesiaMapper()
        
        # Very slow tempo
        intent_slow = CreativeIntent(
            tempo_bpm=30.0,
            key='C',
            mode='major',
            energy=0.5,
            spectral_brightness=0.5,
            dominant_instruments=[],
            mood='calm',
            lyric_keywords=[],
            color_theme='',
            palette=[],
            abstraction='stylized',
            prompt_seed=12345
        )
        
        # Very fast tempo
        intent_fast = CreativeIntent(
            tempo_bpm=300.0,
            key='C',
            mode='major',
            energy=0.5,
            spectral_brightness=0.5,
            dominant_instruments=[],
            mood='energetic',
            lyric_keywords=[],
            color_theme='',
            palette=[],
            abstraction='stylized',
            prompt_seed=12345
        )
        
        # Should handle both without errors
        theme_slow, color_slow = mapper.map_musical_features_to_color(intent_slow)
        theme_fast, color_fast = mapper.map_musical_features_to_color(intent_fast)
        
        assert validate_hex_color(color_slow)
        assert validate_hex_color(color_fast)
    
    def test_empty_instruments_list(self):
        """Test handling of empty instruments list."""
        mapper = SynesthesiaMapper()
        
        intent = CreativeIntent(
            tempo_bpm=120.0,
            key='C',
            mode='major',
            energy=0.5,
            spectral_brightness=0.5,
            dominant_instruments=[],  # Empty list
            mood='neutral',
            lyric_keywords=[],
            color_theme='',
            palette=[],
            abstraction='stylized',
            prompt_seed=12345
        )
        
        # Should handle empty instruments without error
        theme, color = mapper.map_musical_features_to_color(intent)
        assert validate_hex_color(color)
    
    def test_unknown_key(self):
        """Test handling of unknown musical keys."""
        mapper = SynesthesiaMapper()
        
        intent = CreativeIntent(
            tempo_bpm=120.0,
            key='X',  # Unknown key
            mode='major',
            energy=0.5,
            spectral_brightness=0.5,
            dominant_instruments=[],
            mood='neutral',
            lyric_keywords=[],
            color_theme='',
            palette=[],
            abstraction='stylized',
            prompt_seed=12345
        )
        
        # Should handle unknown key gracefully (fallback to C)
        theme, color = mapper.map_musical_features_to_color(intent)
        assert validate_hex_color(color)
