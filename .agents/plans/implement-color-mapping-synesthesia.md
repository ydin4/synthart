# Feature: Color Mapping and Synesthesia Visualization

The following plan should be complete, but its important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils types and models. Import from the right files etc.

## Feature Description

Implement a synesthesia-inspired color mapping system that deterministically converts musical features from the CreativeIntent object into visual color themes and palettes. This system will bridge the gap between audio analysis and visual generation by translating tempo, key, mood, energy, and spectral characteristics into coherent color schemes that reflect the musical essence.

## User Story

As a music artist using SynthArt
I want the generated cover art colors to authentically reflect my song's musical characteristics
So that the visual output has a meaningful connection to the audio content rather than random colors

## Problem Statement

Currently, the audio processing pipeline generates a CreativeIntent object with rich musical features (tempo, key, mood, energy, spectral_brightness, dominant_instruments) but the `color_theme` and `palette` fields are empty placeholders. There's no systematic way to translate these musical characteristics into visual colors, creating a disconnect between the sophisticated audio analysis and the visual generation phase.

## Solution Statement

Create a dedicated color mapping module that uses synesthesia research principles to deterministically map musical features to colors. The system will use established chromesthesia patterns (pitch→hue, tempo→color temperature, mode→saturation) combined with Python color science libraries to generate perceptually coherent color palettes that authentically represent the musical content.

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: Medium
**Primary Systems Affected**: Audio processing pipeline, CreativeIntent model, Color mapping module
**Dependencies**: palettable, colorsys (built-in), colour-science (optional)

---

## CONTEXT REFERENCES

### Relevant Codebase Files IMPORTANT: YOU MUST READ THESE FILES BEFORE IMPLEMENTING!

- `backend/app/models/creative_intent.py` (lines 29-30) - Why: Contains color_theme and palette fields that need to be populated
- `backend/app/core/audio/stages.py` (lines 355-356) - Why: Shows where color mapping stage should integrate in SynthesisStage
- `backend/app/core/audio/stages.py` (lines 300-380) - Why: SynthesisStage pattern for creating CreativeIntent object
- `backend/app/core/audio/pipeline.py` (lines 1-50) - Why: Pipeline orchestration pattern for adding new processing stage
- `backend/tests/unit/test_audio_stages.py` (lines 1-50) - Why: Test pattern for new stage implementation
- `backend/tests/integration/test_audio_pipeline.py` (lines 350-351) - Why: Shows expected color output format in tests
- `backend/requirements.txt` - Why: Need to add new color science dependencies

### New Files to Create

- `backend/app/core/color/__init__.py` - Color module initialization
- `backend/app/core/color/synesthesia_mapper.py` - Core synesthesia mapping algorithms
- `backend/app/core/color/palette_generator.py` - Color palette generation utilities
- `backend/app/core/color/utils.py` - Color conversion and utility functions
- `backend/tests/unit/test_color_mapping.py` - Unit tests for color mapping
- `backend/tests/integration/test_color_integration.py` - Integration tests with audio pipeline

### Relevant Documentation YOU SHOULD READ THESE BEFORE IMPLEMENTING!

- [Palettable Documentation](https://jiffyclub.github.io/palettable/)
  - Specific section: Installation and Palette Interface
  - Why: Required for generating perceptually uniform color palettes
- [Python colorsys Documentation](https://docs.python.org/3/library/colorsys.html)
  - Specific section: HSV/RGB conversions
  - Why: Core color space conversions for musical feature mapping
- [Chromesthesia Research](https://en.wikipedia.org/wiki/Chromesthesia)
  - Specific section: Musical feature to color associations
  - Why: Scientific basis for synesthesia-inspired mappings

### Patterns to Follow

**Module Structure Pattern:**
```python
# From backend/app/core/audio/stages.py
class BaseStage:
    def __init__(self, stage_name: ProcessingStage):
        self.stage_name = stage_name
    
    def process(self, input_data: Dict[str, Any]) -> PipelineResult:
        # Pattern for processing stages
```

**Error Handling Pattern:**
```python
# From backend/app/core/audio/stages.py lines 50-70
try:
    result = self._process_impl(input_data)
    return PipelineResult(
        success=True,
        stage=self.stage_name,
        data=result,
        processing_time_ms=processing_time,
    )
except Exception as e:
    logger.error(f"Stage {self.stage_name} failed: {e}")
    return PipelineResult(
        success=False,
        stage=self.stage_name,
        error_message=str(e),
        processing_time_ms=processing_time,
    )
```

**Logging Pattern:**
```python
# From backend/app/core/audio/pipeline.py
import logging
logger = logging.getLogger(__name__)
logger.info(f"Stage {stage.stage_name} completed in {result.processing_time_ms:.1f}ms")
```

**Deterministic Seeding Pattern:**
```python
# From backend/app/core/audio/stages.py lines 320-340
# Use prompt_seed from CreativeIntent for deterministic color generation
import random
random.seed(creative_intent.prompt_seed)
```

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation

Set up the color mapping module structure and core dependencies to establish the foundation for synesthesia-based color generation.

**Tasks:**
- Create color module directory structure
- Add required dependencies to requirements.txt
- Implement core color conversion utilities
- Set up logging and error handling patterns

### Phase 2: Core Implementation

Implement the synesthesia mapping algorithms that translate musical features into color properties using established chromesthesia research.

**Tasks:**
- Implement musical feature to color property mappings
- Create palette generation algorithms
- Build the main SynesthesiaMapper class
- Integrate deterministic seeding for reproducible results

### Phase 3: Integration

Connect the color mapping system to the existing audio processing pipeline and update the CreativeIntent object population.

**Tasks:**
- Modify SynthesisStage to call color mapping
- Update CreativeIntent object creation with color data
- Ensure proper error handling and logging integration
- Validate color output format matches API expectations

### Phase 4: Testing & Validation

Create comprehensive tests to ensure color mapping works correctly and integrates properly with the audio pipeline.

**Tasks:**
- Implement unit tests for color mapping functions
- Create integration tests with audio pipeline
- Add golden tests for deterministic color output
- Validate color accessibility and perceptual quality

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### CREATE backend/app/core/color/__init__.py

- **IMPLEMENT**: Empty module initialization file
- **PATTERN**: Standard Python package initialization
- **IMPORTS**: None required
- **GOTCHA**: Keep empty for now, will add exports later
- **VALIDATE**: `python -c "import backend.app.core.color"`

### UPDATE backend/requirements.txt

- **IMPLEMENT**: Add color science dependencies
- **PATTERN**: Existing dependency format in requirements.txt
- **IMPORTS**: Add `palettable>=3.3.0` and `colour-science>=0.4.0` (optional)
- **GOTCHA**: Use specific versions to avoid compatibility issues
- **VALIDATE**: `pip install -r backend/requirements.txt`

### CREATE backend/app/core/color/utils.py

- **IMPLEMENT**: Color conversion utilities and helper functions
- **PATTERN**: Utility module pattern from backend/app/core/audio/utils.py
- **IMPORTS**: `colorsys`, `typing`, `logging`
- **GOTCHA**: Ensure all color values are normalized to 0-1 range for consistency
- **VALIDATE**: `python -c "from backend.app.core.color.utils import *"`

### CREATE backend/app/core/color/synesthesia_mapper.py

- **IMPLEMENT**: Core synesthesia mapping class with musical feature to color algorithms
- **PATTERN**: Stage class pattern from backend/app/core/audio/stages.py
- **IMPORTS**: `colorsys`, `math`, `random`, `logging`, `typing`, `app.models.creative_intent`
- **GOTCHA**: Use CreativeIntent.prompt_seed for deterministic randomness
- **VALIDATE**: `python -c "from backend.app.core.color.synesthesia_mapper import SynesthesiaMapper"`

### CREATE backend/app/core/color/palette_generator.py

- **IMPLEMENT**: Palette generation using palettable and custom algorithms
- **PATTERN**: Utility class pattern with static methods
- **IMPORTS**: `palettable.colorbrewer`, `palettable.cubehelix`, `colorsys`, `typing`
- **GOTCHA**: Return hex colors as strings (e.g., '#FF0000') to match API format
- **VALIDATE**: `python -c "from backend.app.core.color.palette_generator import PaletteGenerator"`

### UPDATE backend/app/core/color/__init__.py

- **IMPLEMENT**: Export main classes for easy importing
- **PATTERN**: Module exports pattern
- **IMPORTS**: Export SynesthesiaMapper and PaletteGenerator
- **GOTCHA**: Use relative imports within the color module
- **VALIDATE**: `python -c "from backend.app.core.color import SynesthesiaMapper, PaletteGenerator"`

### UPDATE backend/app/core/audio/stages.py

- **IMPLEMENT**: Integrate color mapping in SynthesisStage._process_impl method
- **PATTERN**: Existing stage processing pattern from lines 300-380
- **IMPORTS**: Add `from app.core.color import SynesthesiaMapper`
- **GOTCHA**: Call color mapping before creating CreativeIntent object, populate color_theme and palette fields
- **VALIDATE**: `python -c "from backend.app.core.audio.stages import SynthesisStage"`

### CREATE backend/tests/unit/test_color_mapping.py

- **IMPLEMENT**: Unit tests for synesthesia mapper and palette generator
- **PATTERN**: Test class pattern from backend/tests/unit/test_audio_stages.py
- **IMPORTS**: `pytest`, `unittest.mock`, color mapping classes
- **GOTCHA**: Test deterministic behavior with fixed seeds, test edge cases for invalid inputs
- **VALIDATE**: `python -m pytest backend/tests/unit/test_color_mapping.py -v`

### CREATE backend/tests/integration/test_color_integration.py

- **IMPLEMENT**: Integration tests with audio pipeline to ensure color mapping works end-to-end
- **PATTERN**: Integration test pattern from backend/tests/integration/test_audio_pipeline.py
- **IMPORTS**: `pytest`, pipeline classes, test fixtures
- **GOTCHA**: Use existing test audio files, verify color output format matches API expectations
- **VALIDATE**: `python -m pytest backend/tests/integration/test_color_integration.py -v`

### UPDATE backend/tests/integration/test_audio_pipeline.py

- **IMPLEMENT**: Update existing tests to expect populated color_theme and palette fields
- **PATTERN**: Existing test assertion pattern
- **IMPORTS**: No new imports needed
- **GOTCHA**: Update assertions to check for non-empty color fields, maintain backward compatibility
- **VALIDATE**: `python -m pytest backend/tests/integration/test_audio_pipeline.py -v`

---

## TESTING STRATEGY

### Unit Tests

**Scope**: Individual color mapping functions and palette generation algorithms
**Requirements**: Test deterministic behavior, color format validation, edge cases

Design unit tests with fixtures for CreativeIntent objects and assertions for:
- Color format validation (hex strings, RGB ranges)
- Deterministic output with same seed
- Musical feature boundary conditions
- Error handling for invalid inputs

### Integration Tests

**Scope**: Color mapping integration with audio processing pipeline
**Requirements**: End-to-end pipeline testing with color output validation

Test complete pipeline flow from audio file to CreativeIntent with populated colors:
- Use existing test audio files from backend/tests/fixtures/audio/
- Verify color_theme is non-empty string
- Verify palette contains 3-5 hex color strings
- Test consistency across multiple runs with same input

### Edge Cases

**Specific edge cases that must be tested for this feature:**
- Extreme tempo values (very slow <60 BPM, very fast >200 BPM)
- Unusual keys (microtonal, atonal music)
- Missing or invalid musical features in CreativeIntent
- Seed values at integer boundaries (0, max int)
- Empty or minimal dominant_instruments list

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: Syntax & Style

```bash
cd backend && python -m black app/core/color/ --check
cd backend && python -m isort app/core/color/ --check-only
cd backend && python -m mypy app/core/color/
```

### Level 2: Unit Tests

```bash
cd backend && python -m pytest tests/unit/test_color_mapping.py -v
cd backend && python -m pytest tests/unit/ -k "color" -v
```

### Level 3: Integration Tests

```bash
cd backend && python -m pytest tests/integration/test_color_integration.py -v
cd backend && python -m pytest tests/integration/test_audio_pipeline.py -v
```

### Level 4: Manual Validation

```bash
# Test color mapping with sample audio
cd backend && python -c "
from app.core.audio.pipeline import AudioProcessingPipeline
from pathlib import Path
pipeline = AudioProcessingPipeline()
result = pipeline.process_audio(Path('tests/fixtures/audio/test_sample_1.wav'))
print(f'Color theme: {result.color_theme}')
print(f'Palette: {result.palette}')
assert result.color_theme != ''
assert len(result.palette) >= 3
print('✓ Color mapping working correctly')
"
```

### Level 5: Additional Validation (Optional)

```bash
# Validate color accessibility and perceptual quality
cd backend && python -c "
from app.core.color.utils import validate_color_contrast
from app.core.color.palette_generator import PaletteGenerator
palette = PaletteGenerator.generate_palette('warm', 4)
print(f'Generated palette: {palette}')
print('✓ Palette generation working')
"
```

---

## ACCEPTANCE CRITERIA

- [ ] SynesthesiaMapper class converts musical features to color properties deterministically
- [ ] PaletteGenerator creates 3-5 color palettes based on color themes
- [ ] CreativeIntent objects have populated color_theme and palette fields after processing
- [ ] Color mapping integrates seamlessly with existing audio processing pipeline
- [ ] All validation commands pass with zero errors
- [ ] Unit test coverage >80% for color mapping modules
- [ ] Integration tests verify end-to-end color generation workflow
- [ ] Color output format matches API specification (hex strings)
- [ ] Deterministic behavior: same audio produces same colors
- [ ] No regressions in existing audio processing functionality
- [ ] Color accessibility considerations (contrast, colorblind-friendly options)

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in order
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] Full test suite passes (unit + integration)
- [ ] No linting or type checking errors
- [ ] Manual testing confirms color mapping works
- [ ] Acceptance criteria all met
- [ ] Code reviewed for quality and maintainability
- [ ] Color output visually inspected for quality
- [ ] Documentation updated for new color mapping features

---

## NOTES

**Design Decisions:**
- Using palettable for scientifically-designed color palettes over custom RGB generation
- Implementing deterministic seeding to ensure reproducible color output
- Following chromesthesia research for musical feature to color mappings
- Separating color mapping into dedicated module for maintainability

**Trade-offs:**
- Chose simplicity over advanced color science (no Lab/Oklab color spaces) for MVP
- Using built-in colorsys over colour-science library to minimize dependencies
- Prioritizing perceptual coherence over mathematical precision in color mappings

**Performance Considerations:**
- Color mapping is computationally lightweight compared to audio processing
- Palette generation happens once per audio file, minimal performance impact
- Using pre-computed palettes from palettable for efficiency

**Security Considerations:**
- No user input directly affects color generation (all based on audio analysis)
- Deterministic seeding prevents unpredictable color output
- Color values are validated to prevent injection attacks in downstream systems
