# Feature: Core Audio Processing Pipeline

The following plan should be complete, but its important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils types and models. Import from the right files etc.

## Feature Description

Implement the core audio processing pipeline that transforms uploaded audio files into structured musical analysis data. This pipeline consists of 6 stages: input validation/normalization, low-level feature extraction (LibROSA), high-level MIR analysis (Essentia), source separation (Spleeter), instrument tagging (musicnn), and creative intent synthesis. The pipeline outputs a `CreativeIntent` object that serves as the foundation for color mapping and image generation.

## User Story

As a user uploading an audio file
I want the system to deeply analyze my song's musical characteristics
So that the generated cover art accurately reflects the song's tempo, mood, key, and instrumentation

## Problem Statement

The application needs to extract meaningful musical features from raw audio files to create deterministic, music-grounded visual art. Without this pipeline, the system cannot translate audio content into visual elements, making it impossible to generate cover art that truly reflects the song's essence.

## Solution Statement

Build a modular, deterministic audio processing pipeline using industry-standard libraries (LibROSA, Essentia, Spleeter, musicnn) that extracts comprehensive musical features and synthesizes them into a unified `CreativeIntent` data structure. The pipeline will be orchestrated through a central service and designed for testability and reproducibility.

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: High
**Primary Systems Affected**: Backend core processing, data models, API integration
**Dependencies**: LibROSA, Essentia, Spleeter, musicnn, FFmpeg, numpy, scipy

---

## CONTEXT REFERENCES

### Relevant Codebase Files IMPORTANT: YOU MUST READ THESE FILES BEFORE IMPLEMENTING!

- `backend/app/models/base.py` (lines 1-15) - Why: Contains BaseModel pattern and import structure to follow
- `backend/app/main.py` (lines 1-20) - Why: Shows FastAPI app structure and import patterns
- `backend/app/api/health.py` - Why: Shows API router pattern for new endpoints
- `.kiro/steering/processing-pipeline.md` (lines 40-120) - Why: Complete pipeline specification and CreativeIntent schema
- `.kiro/steering/database-design-principles.md` (lines 30-80) - Why: Pydantic model definitions and data structures
- `.kiro/steering/validation-strategy.md` (lines 20-50) - Why: Testing patterns and directory structure

### New Files to Create

- `backend/app/core/__init__.py` - Core processing module init
- `backend/app/core/audio/__init__.py` - Audio processing module init
- `backend/app/core/audio/pipeline.py` - Main pipeline orchestrator
- `backend/app/core/audio/stages.py` - Individual processing stage implementations
- `backend/app/core/audio/utils.py` - Audio processing utilities
- `backend/app/models/audio.py` - Audio-related Pydantic models
- `backend/app/models/creative_intent.py` - CreativeIntent and related models
- `tests/unit/test_audio_stages.py` - Unit tests for processing stages
- `tests/integration/test_audio_pipeline.py` - Integration tests for full pipeline
- `tests/fixtures/audio/` - Test audio files directory

### Relevant Documentation YOU SHOULD READ THESE BEFORE IMPLEMENTING!

- [LibROSA Documentation](https://librosa.org/doc/latest/)
  - Specific section: Feature extraction and audio loading
  - Why: Core library for tempo, MFCC, chroma, spectral features
- [Essentia Documentation](https://essentia.upf.edu/documentation/)
  - Specific section: MusicExtractor and high-level descriptors
  - Why: Required for key/mode detection and mood classification
- [Spleeter GitHub](https://github.com/deezer/spleeter)
  - Specific section: Python API and model usage
  - Why: Source separation for instrument dominance analysis
- [FFmpeg Python Documentation](https://github.com/kkroening/ffmpeg-python)
  - Specific section: Audio conversion and normalization
  - Why: Input validation and format standardization

### Patterns to Follow

**Import Structure** (from `backend/app/models/base.py`):
```python
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid
```

**FastAPI Router Pattern** (from `backend/app/api/health.py`):
```python
from fastapi import APIRouter
router = APIRouter()

@router.get("/endpoint")
async def function_name():
    return {"status": "response"}
```

**Pydantic Model Pattern** (from steering documents):
```python
class ModelName(BaseModel):
    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    field_name: type
```

**Error Handling Pattern**: Use FastAPI HTTPException for API errors, custom exceptions for pipeline errors

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation

Set up the core module structure and data models that will support the entire audio processing pipeline.

**Tasks:**
- Create core module directory structure
- Implement Pydantic models for audio data and CreativeIntent
- Set up basic utilities and constants
- Configure logging for pipeline operations

### Phase 2: Core Processing Stages

Implement each of the 6 processing stages as independent, testable components.

**Tasks:**
- Implement input validation and normalization (FFmpeg integration)
- Create LibROSA feature extraction stage
- Build Essentia MIR analysis stage
- Integrate Spleeter source separation
- Add musicnn instrument tagging
- Implement creative intent synthesis logic

### Phase 3: Pipeline Orchestration

Create the main pipeline orchestrator that coordinates all stages and handles errors.

**Tasks:**
- Build pipeline orchestrator class
- Implement stage coordination and data flow
- Add deterministic seeding and caching
- Create pipeline configuration management

### Phase 4: Testing & Validation

Comprehensive testing suite for all components and integration scenarios.

**Tasks:**
- Create unit tests for each processing stage
- Build integration tests for full pipeline
- Add golden tests for deterministic outputs
- Set up test fixtures and sample audio files

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### CREATE backend/app/core/__init__.py

- **IMPLEMENT**: Empty init file for core module
- **PATTERN**: Follow existing module structure from `backend/app/models/__init__.py`
- **IMPORTS**: None required
- **GOTCHA**: Must be present for Python module recognition
- **VALIDATE**: `python -c "import app.core; print('✅ Core module imports successfully')"`

### CREATE backend/app/core/audio/__init__.py

- **IMPLEMENT**: Empty init file for audio processing module
- **PATTERN**: Follow existing module structure
- **IMPORTS**: None required
- **GOTCHA**: Must be present for Python module recognition
- **VALIDATE**: `python -c "import app.core.audio; print('✅ Audio module imports successfully')"`

### CREATE backend/app/models/creative_intent.py

- **IMPLEMENT**: CreativeIntent and DominantInstrument Pydantic models
- **PATTERN**: Follow BaseModel pattern from `backend/app/models/base.py:1-15`
- **IMPORTS**: `from pydantic import BaseModel, Field; from typing import List; import uuid`
- **GOTCHA**: Use exact schema from steering documents, include default_factory for UUID
- **VALIDATE**: `python -c "from app.models.creative_intent import CreativeIntent; print('✅ CreativeIntent model imports')"`

### CREATE backend/app/models/audio.py

- **IMPLEMENT**: AudioFile, ProcessingStage, and PipelineResult models
- **PATTERN**: Follow BaseModel pattern from `backend/app/models/base.py:1-15`
- **IMPORTS**: `from pydantic import BaseModel, Field; from typing import Optional, Dict, Any; from enum import Enum`
- **GOTCHA**: Include validation for audio file formats and size limits
- **VALIDATE**: `python -c "from app.models.audio import AudioFile; print('✅ Audio models import')"`

### UPDATE backend/requirements.txt

- **IMPLEMENT**: Add audio processing dependencies
- **PATTERN**: Follow existing format in requirements.txt
- **IMPORTS**: Add librosa==0.10.1, essentia==2.1b6.dev1110, spleeter==2.4.0, ffmpeg-python==0.2.0, numpy>=1.24.0, scipy>=1.10.0
- **GOTCHA**: Pin versions for reproducibility, essentia requires specific version
- **VALIDATE**: `pip install -r backend/requirements.txt`

### CREATE backend/app/core/audio/utils.py

- **IMPLEMENT**: Audio utility functions for file validation, hashing, and format detection
- **PATTERN**: Use python-magic for file type detection, hashlib for fingerprinting
- **IMPORTS**: `import hashlib, magic, os; from pathlib import Path; from typing import Tuple, Optional`
- **GOTCHA**: Validate file types by content, not extension; handle binary file reading
- **VALIDATE**: `python -c "from app.core.audio.utils import validate_audio_file; print('✅ Utils import')"`

### CREATE backend/app/core/audio/stages.py

- **IMPLEMENT**: Individual processing stage classes (ValidationStage, LibROSAStage, EssentiaStage, SpleeterStage, MusicnnStage, SynthesisStage)
- **PATTERN**: Each stage as a class with process() method returning structured data
- **IMPORTS**: `import librosa, essentia.standard as es, spleeter, numpy as np; from app.models.creative_intent import CreativeIntent`
- **GOTCHA**: Handle audio loading consistently (44.1kHz, mono), manage memory for large files
- **VALIDATE**: `python -c "from app.core.audio.stages import ValidationStage; print('✅ Stages import')"`

### CREATE backend/app/core/audio/pipeline.py

- **IMPLEMENT**: AudioProcessingPipeline orchestrator class
- **PATTERN**: Pipeline pattern with stage coordination and error handling
- **IMPORTS**: `from app.core.audio.stages import *; from app.models.creative_intent import CreativeIntent; import logging`
- **GOTCHA**: Implement deterministic seeding, proper cleanup of temp files, stage error recovery
- **VALIDATE**: `python -c "from app.core.audio.pipeline import AudioProcessingPipeline; print('✅ Pipeline import')"`

### CREATE tests/unit/test_audio_stages.py

- **IMPLEMENT**: Unit tests for each processing stage with mock data
- **PATTERN**: pytest with fixtures, parametrized tests for different inputs
- **IMPORTS**: `import pytest; from app.core.audio.stages import *; from unittest.mock import Mock, patch`
- **GOTCHA**: Mock external library calls, test edge cases (empty audio, corrupted files)
- **VALIDATE**: `python -m pytest tests/unit/test_audio_stages.py -v`

### CREATE tests/integration/test_audio_pipeline.py

- **IMPLEMENT**: Integration tests for full pipeline with sample audio
- **PATTERN**: End-to-end tests with real audio files, golden test outputs
- **IMPORTS**: `import pytest; from app.core.audio.pipeline import AudioProcessingPipeline; import json`
- **GOTCHA**: Use small test audio files (<1MB), deterministic assertions
- **VALIDATE**: `python -m pytest tests/integration/test_audio_pipeline.py -v`

### CREATE tests/fixtures/audio/

- **IMPLEMENT**: Directory with CC0 licensed test audio files
- **PATTERN**: Small files (10-30 seconds), different genres and characteristics
- **IMPORTS**: None (audio files)
- **GOTCHA**: Include metadata.json with expected analysis results for golden tests
- **VALIDATE**: `ls tests/fixtures/audio/ | grep -E '\.(wav|mp3)$'`

### UPDATE backend/app/main.py

- **IMPLEMENT**: Import and register audio processing modules
- **PATTERN**: Follow existing import pattern from `backend/app/main.py:4`
- **IMPORTS**: Add imports for new audio modules
- **GOTCHA**: Ensure proper module initialization order
- **VALIDATE**: `python -c "import app.main; print('✅ Main app imports with audio modules')"`

---

## TESTING STRATEGY

### Unit Tests

**Scope**: Individual processing stages and utility functions
**Framework**: pytest with fixtures and parametrized tests
**Coverage**: Each stage class, utility functions, model validation
**Mocking**: External library calls (LibROSA, Essentia, Spleeter) for fast, deterministic tests

### Integration Tests

**Scope**: Full pipeline execution with real audio files
**Framework**: pytest with test fixtures
**Coverage**: End-to-end pipeline, error handling, deterministic output
**Data**: Small CC0 licensed audio samples with known characteristics

### Golden Tests

**Scope**: Deterministic output validation for CreativeIntent synthesis
**Framework**: pytest with JSON comparison
**Coverage**: Same input produces identical CreativeIntent objects
**Implementation**: Store expected outputs as JSON, compare with actual results

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: Syntax & Style

```bash
cd backend
python -m black app/ tests/ --check
python -m isort app/ tests/ --check-only
python -m mypy app/
```

### Level 2: Unit Tests

```bash
cd backend
python -m pytest tests/unit/ -v --tb=short
python -m pytest tests/unit/test_audio_stages.py::test_validation_stage -v
python -m pytest tests/unit/test_audio_stages.py::test_librosa_stage -v
```

### Level 3: Integration Tests

```bash
cd backend
python -m pytest tests/integration/ -v --tb=short
python -m pytest tests/integration/test_audio_pipeline.py::test_full_pipeline -v
```

### Level 4: Manual Validation

```bash
cd backend
python -c "from app.core.audio.pipeline import AudioProcessingPipeline; p = AudioProcessingPipeline(); print('✅ Pipeline instantiation')"
python -c "from app.models.creative_intent import CreativeIntent; c = CreativeIntent(tempo_bpm=120.0, key='C', mode='major', energy=0.8, spectral_brightness=0.6, dominant_instruments=[], mood='happy', lyric_keywords=[], color_theme='bright', palette=['#FF0000'], abstraction='stylized', prompt_seed=12345); print('✅ CreativeIntent validation')"
```

### Level 5: Dependency Validation

```bash
cd backend
python -c "import librosa; print(f'✅ LibROSA {librosa.__version__}')"
python -c "import essentia; print('✅ Essentia available')"
python -c "import spleeter; print('✅ Spleeter available')"
ffmpeg -version | head -1
```

---

## ACCEPTANCE CRITERIA

- [ ] All 6 processing stages implemented and functional
- [ ] CreativeIntent model matches steering document specification exactly
- [ ] Pipeline produces deterministic outputs for identical inputs
- [ ] All validation commands pass with zero errors
- [ ] Unit test coverage >80% for all processing stages
- [ ] Integration tests verify end-to-end pipeline functionality
- [ ] Audio file validation handles all supported formats (MP3, WAV, FLAC, OGG, AAC)
- [ ] Pipeline handles edge cases (corrupted files, unsupported formats, size limits)
- [ ] Memory usage optimized for 4-minute audio files
- [ ] Logging captures all pipeline stages and errors
- [ ] Code follows project conventions (Black, isort, mypy)
- [ ] No regressions in existing functionality

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in dependency order
- [ ] Each task validation passed immediately after implementation
- [ ] All validation commands executed successfully
- [ ] Full test suite passes (unit + integration)
- [ ] No linting, formatting, or type checking errors
- [ ] Manual testing confirms pipeline processes sample audio
- [ ] CreativeIntent objects generated with expected structure
- [ ] Pipeline determinism verified with repeated runs
- [ ] Memory cleanup verified (no temp file leaks)
- [ ] Error handling tested with invalid inputs
- [ ] Documentation updated for new modules

---

## NOTES

**Critical Dependencies**: This pipeline is the foundation for the entire application. The CreativeIntent output format must exactly match the steering document specification as it feeds into color mapping and prompt generation stages.

**Performance Considerations**: Audio processing is CPU-intensive. Consider implementing stage-level caching and parallel processing for production deployment.

**Determinism**: The pipeline must be completely deterministic - same audio file must always produce identical CreativeIntent objects. This requires careful seeding of any random operations.

**Error Recovery**: Each stage should handle errors gracefully and provide meaningful error messages. Failed stages should not crash the entire pipeline.

**Memory Management**: Large audio files can consume significant memory. Implement proper cleanup of temporary files and audio buffers.