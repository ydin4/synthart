"""
Color conversion utilities and helper functions for synesthesia mapping.
"""
import colorsys
import logging
from typing import Tuple, List

logger = logging.getLogger(__name__)


def hsv_to_hex(h: float, s: float, v: float) -> str:
    """
    Convert HSV color values to hex string.
    
    Args:
        h: Hue (0.0-1.0)
        s: Saturation (0.0-1.0) 
        v: Value/Brightness (0.0-1.0)
        
    Returns:
        Hex color string (e.g., '#FF0000')
    """
    # Normalize values to 0-1 range
    h = max(0.0, min(1.0, h))
    s = max(0.0, min(1.0, s))
    v = max(0.0, min(1.0, v))
    
    # Convert to RGB
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    
    # Convert to 0-255 range and format as hex
    r_int = int(r * 255)
    g_int = int(g * 255)
    b_int = int(b * 255)
    
    return f"#{r_int:02x}{g_int:02x}{b_int:02x}"


def hex_to_hsv(hex_color: str) -> Tuple[float, float, float]:
    """
    Convert hex color string to HSV values.
    
    Args:
        hex_color: Hex color string (e.g., '#FF0000')
        
    Returns:
        Tuple of (hue, saturation, value) in 0.0-1.0 range
    """
    # Remove # if present
    hex_color = hex_color.lstrip('#')
    
    # Convert to RGB
    r = int(hex_color[0:2], 16) / 255.0
    g = int(hex_color[2:4], 16) / 255.0
    b = int(hex_color[4:6], 16) / 255.0
    
    # Convert to HSV
    return colorsys.rgb_to_hsv(r, g, b)


def validate_hex_color(hex_color: str) -> bool:
    """
    Validate that a string is a valid hex color.
    
    Args:
        hex_color: String to validate
        
    Returns:
        True if valid hex color, False otherwise
    """
    if not isinstance(hex_color, str):
        return False
        
    # Remove # if present
    hex_color = hex_color.lstrip('#')
    
    # Check length and characters
    if len(hex_color) != 6:
        return False
        
    try:
        int(hex_color, 16)
        return True
    except ValueError:
        return False


def calculate_color_temperature(hue: float) -> str:
    """
    Calculate color temperature category based on hue.
    
    Args:
        hue: Hue value (0.0-1.0)
        
    Returns:
        Color temperature category ('warm', 'cool', 'neutral')
    """
    # Convert hue to degrees (0-360)
    hue_degrees = hue * 360
    
    # Warm colors: red, orange, yellow (0-60, 300-360)
    if hue_degrees <= 60 or hue_degrees >= 300:
        return "warm"
    # Cool colors: blue, green, purple (120-240)
    elif 120 <= hue_degrees <= 240:
        return "cool"
    # Neutral colors: yellow-green, blue-green (60-120, 240-300)
    else:
        return "neutral"


def blend_colors(color1: str, color2: str, ratio: float = 0.5) -> str:
    """
    Blend two hex colors together.
    
    Args:
        color1: First hex color
        color2: Second hex color
        ratio: Blend ratio (0.0 = all color1, 1.0 = all color2)
        
    Returns:
        Blended hex color
    """
    # Normalize ratio
    ratio = max(0.0, min(1.0, ratio))
    
    # Convert to HSV
    h1, s1, v1 = hex_to_hsv(color1)
    h2, s2, v2 = hex_to_hsv(color2)
    
    # Blend HSV values
    h_blend = h1 + (h2 - h1) * ratio
    s_blend = s1 + (s2 - s1) * ratio
    v_blend = v1 + (v2 - v1) * ratio
    
    return hsv_to_hex(h_blend, s_blend, v_blend)


def generate_analogous_colors(base_color: str, count: int = 3) -> List[str]:
    """
    Generate analogous colors from a base color.
    
    Args:
        base_color: Base hex color
        count: Number of analogous colors to generate
        
    Returns:
        List of hex color strings
    """
    h, s, v = hex_to_hsv(base_color)
    colors = [base_color]
    
    # Generate colors by shifting hue
    hue_shift = 0.08  # ~30 degrees
    
    for i in range(1, count):
        # Alternate between positive and negative shifts
        shift = hue_shift * ((i + 1) // 2) * (1 if i % 2 == 1 else -1)
        new_hue = (h + shift) % 1.0
        
        # Slightly vary saturation and value for interest
        new_s = max(0.3, min(1.0, s + (i * 0.05)))
        new_v = max(0.4, min(1.0, v + (i * 0.03)))
        
        colors.append(hsv_to_hex(new_hue, new_s, new_v))
    
    return colors
