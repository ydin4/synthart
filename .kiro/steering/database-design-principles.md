# Database Design Principles: Music→Art Cover Generator

**Document Purpose:** This document outlines the principles regarding data persistence for the project. It clarifies the storage strategy for the MVP and establishes guidelines for any future database integration. Kiro CLI agents must adhere to these principles.

---

## 1. MVP Storage Strategy: Stateless with Local Filesystem

For the Kiro Hackathon MVP, the application is **stateless** and **does not require a database** (e.g., PostgreSQL, Supabase).

-   **Primary Storage:** The local filesystem is the only approved storage medium.
-   **Data Lifecycle:** All data is ephemeral and tied to a single request. Once the request is complete, the data is discarded. No user data, generated images, or analysis results are persisted between sessions.
-   **Implementation:** A temporary directory will be created for each request to store intermediate and final files. This directory should be cleaned up after the request is fulfilled.

#### Temporary File Structure

For each request, a unique directory will be created using a UUID. The structure within this temporary directory must be as follows:

```
/tmp/music2art/{request_id}/
├── input.wav           # Normalized input audio file
├── stems/                # Directory for separated audio stems (vocals, bass, etc.)
│   ├── vocals.wav
│   └── ...
└── images/               # Directory for final generated images
    ├── variation_1.png
    └── ...
```

---

## 2. Core Data Models (In-Memory)

While not persisted in a database for the MVP, the following data models are central to the application logic. They must be implemented using Pydantic schemas for type safety and validation.

### CreativeIntent Schema

This object is the ground truth for the creative direction of a generation request. It is created by the analysis pipeline and consumed by the prompt builder.

```python
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid

class DominantInstrument(BaseModel):
    name: str
    score: float

class CreativeIntent(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    tempo_bpm: float
    key: str
    mode: str
    energy: float
    spectral_brightness: float
    dominant_instruments: List[DominantInstrument]
    mood: str
    lyric_keywords: List[str]
    color_theme: str
    palette: List[str]
    abstraction: str
    prompt_seed: int
```

### ImageResult Schema

This object represents a single generated image to be returned to the client.

```python
from pydantic import BaseModel
import uuid
from datetime import datetime

class ImageResult(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    base64: str
    prompt_text: str
    theme_color: str
    thumbnail_base64: Optional[str] = None
```

---

## 3. Future-State Database Principles (Post-MVP)

Should this project evolve to require a database, the following principles will apply:

-   **Technology:** **PostgreSQL** with **pgvector** would be the preferred choice to allow for potential future similarity searches on creative vectors.
-   **Schema:** The `CreativeIntent` and `ImageResult` Pydantic models would serve as the foundation for the primary database tables.
-   **Data Integrity:** Foreign key constraints would link `ImageResult` records to their parent `CreativeIntent` record.
-   **Reproducibility:** To ensure any generation can be reproduced, the `prompt_text`, `prompt_seed`, and the full `CreativeIntent` object must be stored.
-   **Reproducibility:** To ensure any generation can be reproduced, the `prompt_text`, `prompt_seed`, and the full `CreativeIntent` object must be saved alongside the image metadata.
