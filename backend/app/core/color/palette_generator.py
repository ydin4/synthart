"""
Palette generation using palettable and custom algorithms.
Creates harmonious color palettes based on primary theme colors.
"""
import colorsys
import logging
import random
from typing import List, Optional

try:
    import palettable.colorbrewer as cb
    import palettable.cubehelix as ch
    PALETTABLE_AVAILABLE = True
except ImportError:
    PALETTABLE_AVAILABLE = False
    logging.warning("Palettable not available, using fallback palette generation")

from .utils import hsv_to_hex, hex_to_hsv, generate_analogous_colors

logger = logging.getLogger(__name__)


class PaletteGenerator:
    """
    Generates color palettes based on primary theme colors.
    Uses palettable for scientifically-designed palettes when available.
    """
    
    @staticmethod
    def generate_palette(color_theme: str, primary_color: str, size: int = 4) -> List[str]:
        """
        Generate a harmonious color palette based on theme and primary color.
        
        Args:
            color_theme: Color theme name (e.g., 'warm', 'cool', 'vibrant_warm')
            primary_color: Primary hex color
            size: Number of colors in palette (3-5)
            
        Returns:
            List of hex color strings
        """
        size = max(3, min(5, size))  # Ensure size is 3-5
        
        # Try palettable first if available
        if PALETTABLE_AVAILABLE:
            palette = PaletteGenerator._generate_palettable_palette(color_theme, primary_color, size)
            if palette:
                return palette
        
        # Fallback to custom palette generation
        return PaletteGenerator._generate_custom_palette(color_theme, primary_color, size)
    
    @staticmethod
    def _generate_palettable_palette(color_theme: str, primary_color: str, size: int) -> Optional[List[str]]:
        """Generate palette using palettable library."""
        try:
            # Select appropriate palettable palette based on theme
            if 'warm' in color_theme:
                if size <= 3:
                    palette_colors = cb.Oranges_3.hex_colors
                elif size == 4:
                    palette_colors = cb.Oranges_4.hex_colors
                else:
                    palette_colors = cb.Oranges_5.hex_colors
            elif 'cool' in color_theme:
                if size <= 3:
                    palette_colors = cb.Blues_3.hex_colors
                elif size == 4:
                    palette_colors = cb.Blues_4.hex_colors
                else:
                    palette_colors = cb.Blues_5.hex_colors
            elif 'vibrant' in color_theme:
                if size <= 3:
                    palette_colors = cb.Set1_3.hex_colors
                elif size == 4:
                    palette_colors = cb.Set1_4.hex_colors
                else:
                    palette_colors = cb.Set1_5.hex_colors
            elif 'muted' in color_theme:
                if size <= 3:
                    palette_colors = cb.Pastel1_3.hex_colors
                elif size == 4:
                    palette_colors = cb.Pastel1_4.hex_colors
                else:
                    palette_colors = cb.Pastel1_5.hex_colors
            else:
                # Default to cubehelix for balanced themes
                cubehelix = ch.cubehelix1_16.hex_colors
                step = len(cubehelix) // size
                palette_colors = [cubehelix[i * step] for i in range(size)]
            
            # Adjust first color to match primary color better
            adjusted_palette = [primary_color] + list(palette_colors[1:size])
            return adjusted_palette[:size]
            
        except Exception as e:
            logger.warning(f"Failed to generate palettable palette: {e}")
            return None
    
    @staticmethod
    def _generate_custom_palette(color_theme: str, primary_color: str, size: int) -> List[str]:
        """Generate palette using custom algorithms."""
        h, s, v = hex_to_hsv(primary_color)
        palette = [primary_color]
        
        if 'warm' in color_theme:
            palette.extend(PaletteGenerator._generate_warm_palette(h, s, v, size - 1))
        elif 'cool' in color_theme:
            palette.extend(PaletteGenerator._generate_cool_palette(h, s, v, size - 1))
        elif 'vibrant' in color_theme:
            palette.extend(PaletteGenerator._generate_vibrant_palette(h, s, v, size - 1))
        elif 'muted' in color_theme:
            palette.extend(PaletteGenerator._generate_muted_palette(h, s, v, size - 1))
        else:
            # Default analogous palette
            palette = generate_analogous_colors(primary_color, size)
        
        return palette[:size]
    
    @staticmethod
    def _generate_warm_palette(h: float, s: float, v: float, count: int) -> List[str]:
        """Generate warm color palette."""
        colors = []
        
        # Warm hue range: reds, oranges, yellows
        warm_hues = [0.0, 0.08, 0.17]  # Red, orange, yellow
        
        for i in range(count):
            # Pick warm hues and adjust saturation/value
            hue_idx = i % len(warm_hues)
            new_h = warm_hues[hue_idx]
            
            # Vary saturation and value for interest
            new_s = max(0.4, min(1.0, s + (i * 0.1) - 0.2))
            new_v = max(0.5, min(1.0, v + (i * 0.05) - 0.1))
            
            colors.append(hsv_to_hex(new_h, new_s, new_v))
        
        return colors
    
    @staticmethod
    def _generate_cool_palette(h: float, s: float, v: float, count: int) -> List[str]:
        """Generate cool color palette."""
        colors = []
        
        # Cool hue range: blues, greens, purples
        cool_hues = [0.58, 0.42, 0.75]  # Blue, blue-green, purple
        
        for i in range(count):
            hue_idx = i % len(cool_hues)
            new_h = cool_hues[hue_idx]
            
            # Vary saturation and value
            new_s = max(0.3, min(0.9, s + (i * 0.08) - 0.15))
            new_v = max(0.4, min(0.9, v + (i * 0.06) - 0.12))
            
            colors.append(hsv_to_hex(new_h, new_s, new_v))
        
        return colors
    
    @staticmethod
    def _generate_vibrant_palette(h: float, s: float, v: float, count: int) -> List[str]:
        """Generate vibrant color palette."""
        colors = []
        
        for i in range(count):
            # Shift hue for variety
            new_h = (h + (i * 0.2)) % 1.0
            
            # Keep high saturation and value for vibrancy
            new_s = max(0.7, min(1.0, s + (i * 0.05)))
            new_v = max(0.7, min(1.0, v + (i * 0.03)))
            
            colors.append(hsv_to_hex(new_h, new_s, new_v))
        
        return colors
    
    @staticmethod
    def _generate_muted_palette(h: float, s: float, v: float, count: int) -> List[str]:
        """Generate muted color palette."""
        colors = []
        
        for i in range(count):
            # Slight hue variations
            new_h = (h + (i * 0.1)) % 1.0
            
            # Lower saturation and value for muted effect
            new_s = max(0.2, min(0.6, s - (i * 0.05)))
            new_v = max(0.3, min(0.7, v - (i * 0.03)))
            
            colors.append(hsv_to_hex(new_h, new_s, new_v))
        
        return colors
    
    @staticmethod
    def generate_complementary_palette(primary_color: str, size: int = 4) -> List[str]:
        """
        Generate complementary color palette.
        
        Args:
            primary_color: Primary hex color
            size: Number of colors in palette
            
        Returns:
            List of hex color strings
        """
        h, s, v = hex_to_hsv(primary_color)
        palette = [primary_color]
        
        # Add complementary color (opposite on color wheel)
        comp_h = (h + 0.5) % 1.0
        palette.append(hsv_to_hex(comp_h, s, v))
        
        # Add split complementary colors if needed
        if size > 2:
            split1_h = (comp_h + 0.08) % 1.0  # ~30 degrees
            split2_h = (comp_h - 0.08) % 1.0  # ~30 degrees
            
            palette.append(hsv_to_hex(split1_h, s * 0.8, v * 0.9))
            
            if size > 3:
                palette.append(hsv_to_hex(split2_h, s * 0.8, v * 0.9))
        
        # Add neutral if size is 5
        if size == 5:
            neutral_s = s * 0.3
            neutral_v = v * 0.8
            palette.append(hsv_to_hex(h, neutral_s, neutral_v))
        
        return palette[:size]
    
    @staticmethod
    def generate_triadic_palette(primary_color: str, size: int = 4) -> List[str]:
        """
        Generate triadic color palette (120-degree spacing).
        
        Args:
            primary_color: Primary hex color
            size: Number of colors in palette
            
        Returns:
            List of hex color strings
        """
        h, s, v = hex_to_hsv(primary_color)
        palette = [primary_color]
        
        # Add triadic colors (120 degrees apart)
        triad1_h = (h + 0.333) % 1.0
        triad2_h = (h + 0.667) % 1.0
        
        palette.append(hsv_to_hex(triad1_h, s, v))
        
        if size > 2:
            palette.append(hsv_to_hex(triad2_h, s, v))
        
        # Add variations if more colors needed
        if size > 3:
            # Lighter version of primary
            palette.append(hsv_to_hex(h, s * 0.7, min(1.0, v * 1.2)))
        
        if size == 5:
            # Darker version of triadic color
            palette.append(hsv_to_hex(triad1_h, min(1.0, s * 1.2), v * 0.8))
        
        return palette[:size]
