# Product Requirements Document (PRD)

## Product Overview
This product is an AI-powered application that generates album or single cover art by deeply analyzing a song’s audio content and optionally its lyrics. The app translates musical structure, instrumentation dominance, mood, and emotional intent into visually coherent, synesthesia-inspired artwork using OpenAI image generation. The MVP is strictly focused on the core pipeline: input (song + optional lyrics) → analysis → image output. No authentication, no payments, no deployment concerns.

The primary differentiator is that visual output is deterministically grounded in the song itself, not random prompts.

---

## Goals
- Generate album-quality cover art that feels intrinsically connected to the song
- Analyze audio for structure, mood, and instrument dominance
- Apply synesthesia-inspired color logic based on sound characteristics
- Produce consistent, explainable outputs for the same input
- Keep the system modular, testable, and extensible

Non-goals:
- No user accounts
- No payments
- No social features
- No deployment or scaling infrastructure

---

## Tech Stack (Final, No Alternatives)

### Frontend
- React + TypeScript
- Vite
- TanStack Router
- TanStack Query
- shadcn/ui
- Tailwind CSS

### Backend
- Python 3.11+
- FastAPI
- Uvicorn (local dev)

### Audio Processing
- FFmpeg (via ffmpeg-python)
- LibROSA
- Essentia (Python bindings)
- Spleeter (4-stem model)
- musicnn (pretrained music tagging)

### NLP / Lyrics Analysis
- Hugging Face Transformers
- sentence-transformers
- spaCy

### Color & Synesthesia Logic
- colour (python-colour / colormath)
- palettable

### Image Generation
- OpenAI Python SDK (Image API)
- OpenAI Text Model (for prompt refinement)

### Utilities & Tooling
- numpy, scipy
- soundfile
- pydub
- python-magic
- pytest
- black, isort, mypy
- pre-commit

---

## Core User Flow
1. User uploads a song file (MP3, WAV, FLAC, OGG, AAC)
2. User optionally pastes lyrics
3. User clicks "Generate Cover"
4. UI shows progress states (uploading → analyzing → generating)
5. App displays 3 image variations
6. User previews and downloads selected image

Optional controls:
- Regenerate variations
- Override theme color

---

## Backend API

### POST /generate
**Request (multipart/form-data):**
- file: audio binary (required)
- lyrics: string (optional)
- options (JSON, optional):
  - variations: number (default 3)
  - abstraction_level: literal | stylized | abstract (default stylized)
  - color_override: hex string (optional)

**Response:**
```json
{
  "request_id": "uuid",
  "images": [
    {
      "id": "uuid",
      "image_base64": "...",
      "theme_color": "#2A4B8D",
      "prompt_summary": "..."
    }
  ]
}
```

---

## Processing Pipeline

### 1. Input Validation & Normalization
- Validate file type and size (≤20MB)
- Convert to WAV 44.1kHz via FFmpeg
- Trim silence
- Enforce max duration (4 minutes)

### 2. Low-Level Audio Features (LibROSA)
- Tempo (BPM)
- RMS energy curve
- MFCCs
- Spectral centroid & rolloff
- Chroma features
- Onset density

### 3. High-Level MIR (Essentia)
- Key & mode
- Mood classification (happy, sad, relaxed, aggressive)
- Tonal descriptors
- Structural segmentation

### 4. Instrument Separation (Spleeter)
- Generate stems: vocals, drums, bass, other
- Compute RMS per stem
- Estimate dominance ratios

### 5. Instrument Tagging (musicnn)
- Detect presence of piano, guitar, synth, strings, brass, percussion, bass
- Generate instrument prominence vector

### 6. Lyrics Analysis (Optional)
- Clean and normalize text
- spaCy POS extraction for imagery (nouns, adjectives)
- Sentence embeddings via sentence-transformers
- Emotion classification via Hugging Face model
- Detect emotional arc

### 7. Creative Intent Synthesis
Unified JSON object:
```json
{
  "tempo": 78,
  "key": "D",
  "mode": "minor",
  "energy": 0.42,
  "dominant_instruments": [{"name":"piano","score":0.61}],
  "mood": "nostalgic",
  "lyric_themes": ["memory","water"],
  "spectral_brightness": 0.31
}
```

This object is the single source of truth for all downstream steps.

---

## Synesthesia Color Mapping

Deterministic mapping from Creative Intent → color palette:
- Dominant instrument(s) influence hue family
- Mood influences saturation
- Energy influences brightness
- Minor keys slightly desaturate
- Major keys slightly saturate

Mapping output:
- Primary color (hex)
- Secondary accent
- Background color

Palette validated for contrast using WCAG rules.
Seed derived from audio fingerprint to ensure repeatability.

---

## Prompt Generation

### Prompt Builder
- Input: Creative Intent + color palette
- Output: structured visual prompt

Prompt components:
- Visual metaphors (from lyrics)
- Art style (photorealistic, painterly, digital, etc.)
- Composition rules (square, focal point, negative space)
- Color palette (explicit hex codes)
- Abstraction level

Prompt is refined via OpenAI text model before image generation.

---

## Image Generation
- OpenAI Image API
- Aspect ratio: 1:1
- Resolution: 1024×1024
- Variations: default 3

Images returned as base64 with prompt metadata.

---

## Frontend Requirements

### UI Components
- File upload (drag & drop)
- Lyrics textarea
- Generate button
- Progress indicator
- Image grid
- Preview modal
- Download button

### UX Constraints
- Minimal controls
- Clear progress feedback
- Accessibility (keyboard navigation, alt text)

---

## Quality & Best Practices
- Modular pipeline components
- Deterministic outputs (seeded randomness)
- Prompt versioning
- Unit tests per module
- Integration tests for full pipeline
- Clear error handling

---

## Testing
- Unit tests for audio features, color mapping, prompt builder
- Integration tests with short sample audio
- Golden tests for deterministic outputs

---

## Deliverables
- React frontend with working UI
- FastAPI backend with /generate endpoint
- Fully implemented analysis → image pipeline
- Test suite
- README + API documentation

---

## Success Criteria
- Same song generates stylistically consistent art
- Visual output clearly reflects song mood and instrumentation
- No random or unrelated imagery
- End-to-end generation works locally

---

This PRD is the authoritative source of truth for building the MVP.
