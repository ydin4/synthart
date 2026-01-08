# Synesthesia Color Mapping Research

## Overview
This document contains research on synesthesia color mapping algorithms, chromesthesia principles, and Python libraries for implementing musical feature to color mappings.

---

## 1. Chromesthesia Principles

### What is Chromesthesia?
**Chromesthesia** (sound-to-color synesthesia) is a type of synesthesia where sound involuntarily evokes an experience of color, shape, and movement. Key characteristics:

- **Highly Individual**: Color associations are idiosyncratic but consistent over time for each person
- **Common Patterns**: Both synesthetes and non-synesthetes associate:
  - High-pitched sounds → Lighter/brighter colors
  - Low-pitched sounds → Darker colors
- **Emotional Mediation**: Music-to-color associations are strongly mediated by emotion

### Musical Features That Influence Color Perception

1. **Pitch/Frequency**
   - Higher pitches → Brighter, lighter colors
   - Lower pitches → Darker, deeper colors

2. **Tempo**
   - Fast tempo → Warmer colors (reds, oranges, yellows)
   - Slow tempo → Cooler colors (blues, purples)

3. **Mode/Key**
   - Major keys → Brighter, more saturated colors
   - Minor keys → Darker, less saturated colors

4. **Timbre**
   - Different instruments evoke different color qualities
   - Voice pitch, accent, and prosody influence synesthetic color

5. **Rhythm/Note Density**
   - Dense rhythms → More complex color patterns
   - Sparse rhythms → Simpler color schemes

6. **Emotional Content**
   - Happy/energetic music → Warm, bright colors
   - Sad/calm music → Cool, muted colors

---

## 2. Historical Color-Music Mappings

### Alexander Scriabin's Circle of Fifths Mapping
Scriabin's sound-to-color associations (arranged by circle of fifths):

| Note | Color |
|------|-------|
| C | Red |
| G | Orange |
| D | Yellow |
| A | Green |
| E | Sky blue |
| B | Blue |
| F♯/G♭ | Bright blue or violet |
| D♭ | Violet or purple |
| A♭ | Violet or lilac |
| E♭ | Flesh or steel |
| B♭ | Rose |
| F | Deep red |

**Note**: This follows a spectral pattern, suggesting it may be more associative than true synesthesia.

---

## 3. Python Libraries for Color Theory

### 3.1 Colour Science (`colour-science/colour`)

**Installation**: `pip install colour-science`

**Key Features**:
- Comprehensive color space conversions
- Perceptually uniform color spaces (CIE L*a*b*, Oklab)
- RGB, XYZ, HSL, HSV conversions

**Example Usage**:
```python
import colour

# Convert between color spaces
Lab = [50.0, 20.0, -30.0]
XYZ = colour.Lab_to_XYZ(Lab)
RGB = colour.XYZ_to_RGB(XYZ)

# Convert RGB to different color spaces
rgb_colour = [0.8, 0.2, 0.1]
xyz_colour = colour.RGB_to_XYZ(rgb_colour)
lab_colour = colour.XYZ_to_Lab(xyz_colour)

# Polar transformations (useful for hue manipulation)
lchab = colour.Lab_to_LCHab(lab_colour)  # Lightness, Chroma, Hue
```

**Relevant for Synesthesia**:
- `Lab_to_LCHab()` - Convert to cylindrical coordinates (useful for hue mapping)
- `Oklab_to_XYZ()` - Modern perceptually uniform color space
- Perceptual uniformity helps create smooth color transitions

### 3.2 Palettable

**Installation**: `pip install palettable`

**Key Features**:
- Pre-defined color palettes
- Cubehelix algorithm for perceptual color maps
- Easy matplotlib integration

**Example Usage**:
```python
from palettable.cubehelix import Cubehelix

# Create custom cubehelix palette
custom = Cubehelix.make(
    start_hue=240.,      # Starting hue (0-360)
    end_hue=-300.,       # Ending hue
    min_sat=1.0,         # Minimum saturation
    max_sat=2.5,         # Maximum saturation
    min_light=0.3,       # Minimum lightness (0-1)
    max_light=0.8,       # Maximum lightness
    gamma=0.9,           # Gamma correction
    n=20                 # Number of colors
)

# Access colors
colors = custom.colors  # List of RGB tuples
cmap = custom.mpl_colormap  # Matplotlib colormap

# Use in visualization
import matplotlib.pyplot as plt
import numpy as np

data = np.random.rand(50, 50)
plt.imshow(data, cmap=custom.mpl_colormap)
plt.colorbar()
plt.show()
```

**Relevant for Synesthesia**:
- Cubehelix creates perceptually uniform color progressions
- Can map musical features to smooth color transitions
- Customizable hue rotation matches musical scales

### 3.3 Python Built-in: colorsys

**No installation needed** (part of Python standard library)

**Key Features**:
- Simple HSV, HLS, RGB conversions
- Lightweight and fast

**Example Usage**:
```python
import colorsys

# Convert RGB to HSV
r, g, b = 0.8, 0.2, 0.1
h, s, v = colorsys.rgb_to_hsv(r, g, b)

# Convert HSV back to RGB
r, g, b = colorsys.hsv_to_rgb(h, s, v)

# Convert RGB to HLS
h, l, s = colorsys.rgb_to_hls(r, g, b)
```

**Relevant for Synesthesia**:
- HSV model intuitive for musical mappings:
  - Hue → Pitch/Key
  - Saturation → Intensity/Dynamics
  - Value → Brightness/Tempo

---

## 4. Mapping Algorithms: Musical Features to Colors

### 4.1 Pitch to Hue Mapping

**Linear Mapping**:
```python
def pitch_to_hue(midi_note, min_note=21, max_note=108):
    """Map MIDI note to hue (0-360 degrees)"""
    # Normalize to 0-1
    normalized = (midi_note - min_note) / (max_note - min_note)
    # Map to hue (0-360)
    hue = normalized * 360
    return hue
```

**Chromatic Circle Mapping** (like Scriabin):
```python
def pitch_to_hue_chromatic(midi_note):
    """Map pitch to hue using circle of fifths"""
    # Get pitch class (0-11)
    pitch_class = midi_note % 12
    
    # Circle of fifths order: C, G, D, A, E, B, F#, Db, Ab, Eb, Bb, F
    circle_of_fifths = [0, 7, 2, 9, 4, 11, 6, 1, 8, 3, 10, 5]
    position = circle_of_fifths.index(pitch_class)
    
    # Map to hue (0-360)
    hue = (position / 12) * 360
    return hue
```

### 4.2 Tempo to Color Temperature

```python
def tempo_to_color_temp(bpm, min_bpm=40, max_bpm=200):
    """Map tempo to color temperature (warm to cool)"""
    # Normalize tempo
    normalized = (bpm - min_bpm) / (max_bpm - min_bpm)
    normalized = max(0, min(1, normalized))
    
    # Fast tempo → warm colors (red-orange: 0-60°)
    # Slow tempo → cool colors (blue-purple: 180-270°)
    if normalized > 0.5:
        # Fast: interpolate from yellow (60°) to red (0°)
        hue = 60 * (1 - (normalized - 0.5) * 2)
    else:
        # Slow: interpolate from cyan (180°) to blue (240°)
        hue = 180 + (60 * normalized * 2)
    
    return hue
```

### 4.3 Mode/Key to Saturation & Lightness

```python
def mode_to_color_properties(is_major, intensity=1.0):
    """Map musical mode to color saturation and lightness"""
    if is_major:
        saturation = 0.7 + (0.3 * intensity)  # Bright, saturated
        lightness = 0.6 + (0.2 * intensity)   # Lighter
    else:
        saturation = 0.4 + (0.3 * intensity)  # Less saturated
        lightness = 0.3 + (0.3 * intensity)   # Darker
    
    return saturation, lightness
```

### 4.4 Dynamics to Brightness

```python
def dynamics_to_brightness(velocity, min_vel=0, max_vel=127):
    """Map MIDI velocity to color brightness"""
    normalized = (velocity - min_vel) / (max_vel - min_vel)
    
    # Map to lightness/value (0-1)
    brightness = 0.2 + (0.8 * normalized)  # Range: 0.2 to 1.0
    return brightness
```

### 4.5 Comprehensive Mapping Function

```python
import colorsys

def musical_features_to_color(
    midi_note,
    velocity,
    tempo,
    is_major=True,
    use_chromatic_circle=False
):
    """
    Convert musical features to RGB color
    
    Args:
        midi_note: MIDI note number (0-127)
        velocity: MIDI velocity (0-127)
        tempo: Beats per minute
        is_major: True for major key, False for minor
        use_chromatic_circle: Use circle of fifths mapping
    
    Returns:
        (r, g, b) tuple with values 0-1
    """
    # 1. Pitch → Hue
    if use_chromatic_circle:
        hue = pitch_to_hue_chromatic(midi_note) / 360
    else:
        hue = pitch_to_hue(midi_note) / 360
    
    # 2. Tempo influence on hue (shift towards warm/cool)
    tempo_shift = (tempo - 120) / 160  # Normalize around 120 BPM
    hue = (hue + tempo_shift * 0.1) % 1.0  # Slight shift
    
    # 3. Mode → Saturation
    base_saturation, base_lightness = mode_to_color_properties(is_major)
    
    # 4. Dynamics → Brightness
    brightness = dynamics_to_brightness(velocity)
    
    # 5. Combine into HSV
    saturation = base_saturation
    value = brightness * base_lightness
    
    # 6. Convert to RGB
    r, g, b = colorsys.hsv_to_rgb(hue, saturation, value)
    
    return (r, g, b)
```

---

## 5. Research-Based Approaches

### Emotion-Mediated Mapping (Palmer et al., 2016)

Research shows music-to-color associations are strongly mediated by emotion:

**Emotional Dimensions**:
- **Valence** (positive/negative) → Hue (warm/cool)
- **Arousal** (high/low) → Saturation & Brightness

**Implementation**:
```python
def emotion_to_color(valence, arousal):
    """
    Map emotional dimensions to color
    
    Args:
        valence: -1 (negative) to 1 (positive)
        arousal: 0 (low) to 1 (high)
    
    Returns:
        (h, s, v) tuple
    """
    # Valence → Hue
    # Positive: warm colors (yellow-red: 0-60°)
    # Negative: cool colors (blue-purple: 180-270°)
    if valence >= 0:
        hue = 30 + (valence * 30)  # 30-60° (yellow-orange)
    else:
        hue = 210 + (valence * 30)  # 180-210° (cyan-blue)
    
    # Arousal → Saturation & Value
    saturation = 0.3 + (arousal * 0.7)  # Higher arousal = more saturated
    value = 0.4 + (arousal * 0.6)       # Higher arousal = brighter
    
    return (hue / 360, saturation, value)
```

### Timbre-Based Mapping

Different instruments can map to different color qualities:

```python
INSTRUMENT_COLOR_PROFILES = {
    'piano': {'hue_base': 200, 'sat_range': (0.3, 0.7)},
    'violin': {'hue_base': 30, 'sat_range': (0.5, 0.9)},
    'flute': {'hue_base': 180, 'sat_range': (0.4, 0.8)},
    'trumpet': {'hue_base': 15, 'sat_range': (0.7, 1.0)},
    'cello': {'hue_base': 280, 'sat_range': (0.4, 0.7)},
}

def timbre_to_color_modifier(instrument, base_hue):
    """Modify base hue based on instrument timbre"""
    profile = INSTRUMENT_COLOR_PROFILES.get(instrument, 
                                            {'hue_base': 0, 'sat_range': (0.5, 0.8)})
    
    # Blend instrument's characteristic hue with note-based hue
    modified_hue = (base_hue + profile['hue_base']) / 2
    
    return modified_hue % 360, profile['sat_range']
```

---

## 6. Advanced Techniques

### 6.1 Perceptually Uniform Color Spaces

Use CIE L*a*b* or Oklab for smooth transitions:

```python
import colour

def create_perceptual_gradient(start_rgb, end_rgb, steps=10):
    """Create perceptually uniform color gradient"""
    # Convert to Lab
    start_lab = colour.XYZ_to_Lab(colour.sRGB_to_XYZ(start_rgb))
    end_lab = colour.XYZ_to_Lab(colour.sRGB_to_XYZ(end_rgb))
    
    # Interpolate in Lab space
    gradient = []
    for i in range(steps):
        t = i / (steps - 1)
        lab = start_lab + t * (end_lab - start_lab)
        xyz = colour.Lab_to_XYZ(lab)
        rgb = colour.XYZ_to_sRGB(xyz)
        gradient.append(rgb)
    
    return gradient
```

### 6.2 Harmonic Color Relationships

Map musical harmony to color harmony:

```python
def harmonic_colors(root_hue, chord_type='major'):
    """Generate harmonious colors based on chord type"""
    colors = [root_hue]
    
    if chord_type == 'major':
        # Major third (4 semitones) and perfect fifth (7 semitones)
        colors.append((root_hue + 120) % 360)  # Triadic
        colors.append((root_hue + 240) % 360)
    elif chord_type == 'minor':
        # Use analogous colors for minor
        colors.append((root_hue + 30) % 360)
        colors.append((root_hue - 30) % 360)
    elif chord_type == 'diminished':
        # Use split-complementary
        colors.append((root_hue + 150) % 360)
        colors.append((root_hue + 210) % 360)
    
    return colors
```

---

## 7. Practical Implementation Tips

### Real-time Audio Analysis

For live color mapping, extract these features:

```python
import librosa
import numpy as np

def analyze_audio_features(audio_file):
    """Extract musical features from audio"""
    # Load audio
    y, sr = librosa.load(audio_file)
    
    # Tempo
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    
    # Pitch (chroma features)
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    dominant_pitch = np.argmax(np.mean(chroma, axis=1))
    
    # Spectral centroid (brightness)
    spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
    brightness = np.mean(spectral_centroid)
    
    # RMS energy (dynamics)
    rms = librosa.feature.rms(y=y)
    energy = np.mean(rms)
    
    return {
        'tempo': tempo,
        'dominant_pitch': dominant_pitch,
        'brightness': brightness,
        'energy': energy
    }
```

### Color Smoothing

Avoid jarring transitions:

```python
class ColorSmoother:
    def __init__(self, smoothing_factor=0.3):
        self.smoothing_factor = smoothing_factor
        self.current_color = None
    
    def smooth(self, new_color):
        """Apply exponential smoothing to color transitions"""
        if self.current_color is None:
            self.current_color = new_color
            return new_color
        
        # Smooth each channel
        smoothed = tuple(
            self.current_color[i] * (1 - self.smoothing_factor) + 
            new_color[i] * self.smoothing_factor
            for i in range(3)
        )
        
        self.current_color = smoothed
        return smoothed
```

---

## 8. Key Research Papers

1. **"Art of musical color: A synesthesia-based mechanism of color art"** (Hu, 2020)
   - Algorithms for converting music elements to color
   - Saturation and lightness mapping for each note

2. **"Music-to-color associations of single-line piano melodies in non-synesthetes"** (Palmer et al., 2016)
   - Emotion-mediated associations
   - Tempo and mode influence on color choices

3. **"The color of music: Emotion-mediated associations to Bach's Well-tempered Clavier"** (Isbilen & Krumhansl, 2016)
   - Color choices grouped by tempo
   - Clustering algorithms for music-color relationships

4. **"Interactive musical visualization based on emotional and color theory"** (Bowens, 2009)
   - Color palettes reflecting musical mood
   - Tempo and brightness mapping

---

## 9. Summary: Best Practices

### For Synesthesia-Inspired Color Mapping:

1. **Use HSV/HSL color space** for intuitive musical mappings
2. **Map pitch to hue** (consider chromatic circle for musical coherence)
3. **Map tempo to color temperature** (fast=warm, slow=cool)
4. **Map mode to saturation** (major=bright, minor=muted)
5. **Map dynamics to brightness/value**
6. **Consider emotion** as a mediating factor
7. **Use perceptually uniform color spaces** (Lab, Oklab) for smooth transitions
8. **Apply smoothing** to avoid jarring color changes
9. **Test with real music** to validate mappings feel natural

### Recommended Python Stack:

- **colour-science**: For advanced color space conversions
- **colorsys**: For simple, fast HSV/RGB conversions
- **palettable**: For pre-designed perceptual color palettes
- **librosa**: For audio feature extraction
- **numpy**: For numerical operations

---

## 10. Example Complete System

```python
import colorsys
import numpy as np

class SynesthesiaColorMapper:
    def __init__(self):
        self.smoother = ColorSmoother(smoothing_factor=0.2)
    
    def map_note_to_color(self, midi_note, velocity, tempo, is_major=True):
        """Main mapping function"""
        # Pitch → Hue (chromatic circle)
        pitch_class = midi_note % 12
        hue = (pitch_class / 12) * 360
        
        # Tempo influence
        tempo_factor = (tempo - 120) / 80  # Normalize around 120 BPM
        if tempo_factor > 0:
            # Fast: shift towards warm (red-orange)
            hue = (hue - tempo_factor * 30) % 360
        else:
            # Slow: shift towards cool (blue)
            hue = (hue - tempo_factor * 30) % 360
        
        # Mode → Saturation & Lightness
        if is_major:
            saturation = 0.8
            lightness = 0.6
        else:
            saturation = 0.5
            lightness = 0.4
        
        # Velocity → Brightness
        velocity_norm = velocity / 127
        value = lightness + (velocity_norm * 0.3)
        
        # Convert to RGB
        r, g, b = colorsys.hsv_to_rgb(hue / 360, saturation, value)
        
        # Apply smoothing
        smoothed = self.smoother.smooth((r, g, b))
        
        return smoothed
    
    def get_rgb_int(self, color):
        """Convert 0-1 RGB to 0-255 integers"""
        return tuple(int(c * 255) for c in color)
```

---

## Resources

- **Colour Science Documentation**: https://colour.readthedocs.io/
- **Palettable Gallery**: https://jiffyclub.github.io/palettable/
- **Librosa Documentation**: https://librosa.org/
- **Chromesthesia Wikipedia**: https://en.wikipedia.org/wiki/Chromesthesia
- **Color Theory Basics**: https://www.interaction-design.org/literature/topics/color-theory
