# Processing Pipeline Steering: Music→Art Cover Generator

**Document Purpose:** This document defines the end-to-end data processing pipeline for the application. It details each stage, the required libraries, and the data flow between components. This is the central logic of the application. Kiro CLI agents must implement the backend services to follow this pipeline precisely.

---

## 1. Pipeline Overview

The core of the application is a multi-stage pipeline that transforms an input audio file and optional lyrics into a set of generated cover art images. The pipeline is designed to be modular, deterministic, and testable. It is orchestrated by a central component (`orchestrator.py`) that calls each specialized module in sequence.

**Orchestration:** For the MVP, the pipeline will be executed as a **FastAPI `BackgroundTask`**. CPU-bound stages (e.g., source separation, feature extraction) must be run in a `concurrent.futures.ProcessPoolExecutor` to prevent blocking the main application thread.

---

## 2. Pipeline Stages

The pipeline consists of 11 distinct stages. The output of stage 7, the `CreativeIntent` object, is the critical handoff point between analysis and generation.

| Stage | Module Name | Key Library/Tool | Description |
| :--- | :--- | :--- | :--- |
| **1** | **Input Validation & Normalization** | `ffmpeg-python`, `python-magic` | Validates file type and size. Normalizes audio to 44.1kHz, 16-bit WAV format. Trims silence and limits duration (max 4 mins). |
| **2** | **Low-Level Feature Extraction** | `LibROSA` | Computes tempo, chroma features, MFCCs, spectral centroid, RMS energy, and other core audio features. |
| **3** | **High-Level MIR Analysis** | `Essentia` | Extracts high-level musical descriptors, including key/mode confirmation, mood (e.g., happy, sad), and danceability. |
| **4** | **Source Separation** | `Spleeter` | Separates the audio into four stems (vocals, drums, bass, other) to estimate the dominance of each component. |
| **5** | **Instrument Tagging** | `musicnn` | Runs a pre-trained tagger on the audio to identify the likelihood of various instruments (piano, guitar, synth, etc.). |
| **6** | **Lyric Analysis** | `spaCy`, `Hugging Face` | If lyrics are provided, extracts keywords, imagery, and emotional sentiment using NLP models. |
| **7** | **Creative Intent Synthesis** | (Custom Logic) | Combines all signals from stages 2-6 into a single, structured `CreativeIntent` JSON object. This is the ground truth for generation. |
| **8** | **Synesthesia Color Mapping** | `colour`, `palettable` | Deterministically maps the `CreativeIntent` object to a primary theme color and a supporting three-color palette. |
| **9** | **Prompt Generation** | `OpenAI SDK` (Text) | Builds a structured text prompt for the image model, incorporating creative intent, color palette, and composition rules. Refines it using an LLM call. |
| **10**| **Image Generation** | `OpenAI SDK` (Image) | Calls the DALL·E / Image API with the final prompt to generate the requested number of cover art variations (1024x1024). |
| **11**| **Post-Processing & Formatting** | (Custom Logic) | Formats the output, including Base64 encoding the images and packaging the response according to the API design. |

---

## 3. Data Flow Diagram

```
[Audio File + Lyrics]
         |
         v
[1. Validate & Normalize] --> (input.wav)
         |
         v
[2. LibROSA Features]--\
         |              \
[3. Essentia MIR]-------> [7. Synthesize Creative Intent] --> (CreativeIntent.json)
         |              /           |
[4. Spleeter Stems]----/            |
         |                          v
[5. musicnn Tags]------/            [8. Map to Colors] --> (Palette.json)
         |                          |
[6. Lyric Analysis]----/            |
                                    v
                       [9. Build & Refine Prompt] --> (Final_Prompt.txt)
                                    |
                                    v
                       [10. Generate Images]
                                    |
                                    v
                       [11. Format Response] --> [API JSON Response]
```

---

## 4. Key Data Object: `CreativeIntent`

This Pydantic schema is the central data structure that connects the analysis and generation phases. It must be strictly adhered to.

```python
class CreativeIntent(BaseModel):
    id: uuid.UUID
    tempo_bpm: float
    key: str
    mode: str
    energy: float
    spectral_brightness: float
    dominant_instruments: List[Dict[str, Any]]
    mood: str
    lyric_keywords: List[str]
    color_theme: str
    palette: List[str]
    abstraction: str
    prompt_seed: int
```

---

## 5. Determinism and Reproducibility

-   **Seeding:** The entire pipeline must be deterministic. A seed for all random operations (e.g., in color mapping) must be derived from a hash of the input audio file's bytes and the lyrics. This ensures that identical inputs produce identical `CreativeIntent` objects and color palettes every time.
-   **Caching:** To optimize performance, feature extraction outputs (from stages 2-6) should be cached. The cache key must be the fingerprint/hash of the input audio file.
-   **Logging:** The generated `CreativeIntent` object and the final `prompt_text` must be logged for each request to allow for debugging and exact regeneration of any image.
