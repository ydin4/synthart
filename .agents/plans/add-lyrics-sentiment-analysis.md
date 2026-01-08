# Feature: Add Lyrics Sentiment Analysis

The following plan should be complete, but its important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils types and models. Import from the right files etc.

## Feature Description

Enhance SynthArt's lyrics processing capabilities by adding sophisticated sentiment and emotion analysis using state-of-the-art NLP models. This feature will analyze the emotional content of song lyrics to provide richer creative intent data for more emotionally-aligned visual art generation. The system will extract both sentiment polarity (positive/negative/neutral) and specific emotions (joy, sadness, anger, fear, surprise, disgust) to influence color mapping and visual prompt generation.

## User Story

As a musician or music enthusiast
I want the AI to understand the emotional content of my song lyrics
So that the generated album cover art reflects not just the musical characteristics but also the emotional narrative and sentiment of the song

## Problem Statement

Currently, SynthArt only performs basic keyword extraction from lyrics using simple text processing (stop word removal and filtering). This approach misses the rich emotional context that lyrics provide, resulting in cover art that may not align with the song's emotional narrative. Advanced sentiment and emotion analysis would enable more nuanced and emotionally-appropriate visual generation.

## Solution Statement

Implement a comprehensive NLP pipeline using Hugging Face transformers to analyze lyrics sentiment and emotions. The system will use two complementary models: `cardiffnlp/twitter-roberta-base-sentiment-latest` for sentiment analysis and `j-hartmann/emotion-english-distilroberta-base` for emotion detection. Results will be integrated into the CreativeIntent model and influence both color mapping and prompt generation for more emotionally-coherent artwork.

## Feature Metadata

**Feature Type**: Enhancement
**Estimated Complexity**: Medium
**Primary Systems Affected**: Audio Pipeline, CreativeIntent Model, Color Mapping, Prompt Generation
**Dependencies**: transformers, torch, scipy (for model inference)

---

## CONTEXT REFERENCES

### Relevant Codebase Files IMPORTANT: YOU MUST READ THESE FILES BEFORE IMPLEMENTING!

- `backend/app/core/audio/pipeline.py` (lines 80-81, 130-180) - Why: Contains current lyrics processing logic that needs enhancement
- `backend/app/models/creative_intent.py` (lines 28) - Why: CreativeIntent model needs new sentiment fields
- `backend/app/core/audio/stages.py` (lines 343-355) - Why: SynthesisStage where lyric_keywords are processed
- `backend/app/core/color/synesthesia_mapper.py` (lines 45-85) - Why: Mood adjustments pattern to extend for sentiment
- `backend/app/core/prompt_builder.py` (lines 46-47, 123) - Why: Thematic elements integration pattern
- `backend/requirements.txt` - Why: Need to add new NLP dependencies
- `backend/tests/unit/test_audio_stages.py` (lines 248-262) - Why: Test pattern for synthesis stage
- `backend/tests/integration/test_audio_pipeline.py` (lines 155-165) - Why: Integration test pattern for lyrics

### New Files to Create

- `backend/app/core/nlp/__init__.py` - NLP module initialization
- `backend/app/core/nlp/sentiment_analyzer.py` - Main sentiment analysis service
- `backend/app/core/nlp/models.py` - Pydantic models for sentiment results
- `backend/tests/unit/test_sentiment_analyzer.py` - Unit tests for sentiment analysis
- `backend/tests/integration/test_nlp_integration.py` - Integration tests for NLP pipeline

### Relevant Documentation YOU SHOULD READ THESE BEFORE IMPLEMENTING!

- [Hugging Face Transformers Documentation](https://huggingface.co/docs/transformers/index)
  - Specific section: Pipeline API for sentiment analysis
  - Why: Required for implementing model inference pipeline
- [CardiffNLP Twitter RoBERTa Sentiment Model](https://huggingface.co/cardiffnlp/twitter-roberta-base-sentiment-latest)
  - Specific section: Usage examples and label mapping
  - Why: Primary sentiment analysis model implementation
- [J-Hartmann Emotion Detection Model](https://huggingface.co/j-hartmann/emotion-english-distilroberta-base)
  - Specific section: Ekman's 6 emotions + neutral classification
  - Why: Emotion detection model for detailed emotional analysis

### Patterns to Follow

**Naming Conventions:**
- Classes: PascalCase (`SentimentAnalyzer`)
- Functions: snake_case (`analyze_sentiment`)
- Files: snake_case (`sentiment_analyzer.py`)
- Constants: UPPER_SNAKE_CASE (`EMOTION_LABELS`)

**Error Handling:**
```python
try:
    result = self._process_impl(input_data)
    return PipelineResult(success=True, data=result)
except Exception as e:
    logger.error(f"Error in {self.stage_name}: {e}")
    return PipelineResult(success=False, error_message=str(e))
```

**Logging Pattern:**
```python
logger = logging.getLogger(__name__)
logger.info(f"Processing sentiment for {len(text)} characters")
```

**Pydantic Model Pattern:**
```python
class SentimentResult(BaseModel):
    """Sentiment analysis result."""
    label: str
    score: float
```

**Stage Processing Pattern:**
```python
def _process_impl(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
    # Extract input
    lyrics = input_data.get("lyrics")
    if not lyrics:
        return {"sentiment": None, "emotions": []}
    
    # Process and return results
    return {"sentiment": result, "emotions": emotions}
```

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation

Set up NLP infrastructure and core sentiment analysis capabilities before integrating with existing pipeline.

**Tasks:**
- Add transformers and torch dependencies to requirements
- Create NLP module structure with proper imports
- Implement core sentiment analysis service with model loading
- Create Pydantic models for sentiment and emotion results

### Phase 2: Core Implementation

Implement the main sentiment analysis functionality with both sentiment and emotion detection models.

**Tasks:**
- Build SentimentAnalyzer class with dual model support
- Implement caching and error handling for model inference
- Add sentiment processing to audio pipeline stages
- Create comprehensive logging for NLP operations

### Phase 3: Integration

Integrate sentiment analysis results into existing CreativeIntent model and downstream systems.

**Tasks:**
- Extend CreativeIntent model with sentiment fields
- Update SynthesisStage to include sentiment processing
- Enhance color mapping to use sentiment data
- Update prompt builder to incorporate emotional context

### Phase 4: Testing & Validation

Ensure robust testing coverage and validate sentiment analysis accuracy.

**Tasks:**
- Implement unit tests for sentiment analyzer
- Create integration tests for full NLP pipeline
- Add edge case tests for various lyrics types
- Validate sentiment influence on color generation

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### UPDATE backend/requirements.txt

- **IMPLEMENT**: Add NLP dependencies for sentiment analysis
- **PATTERN**: Follow existing dependency format with version pinning
- **IMPORTS**: Add transformers>=4.21.0, torch>=1.12.0, scipy>=1.10.0
- **GOTCHA**: Ensure torch compatibility with existing numpy/scipy versions
- **VALIDATE**: `pip install -r backend/requirements.txt`

### CREATE backend/app/core/nlp/__init__.py

- **IMPLEMENT**: Initialize NLP module with proper imports
- **PATTERN**: Mirror `backend/app/core/color/__init__.py` structure
- **IMPORTS**: Export main classes for easy importing
- **GOTCHA**: Keep imports minimal to avoid circular dependencies
- **VALIDATE**: `python -c "from app.core.nlp import SentimentAnalyzer"`

### CREATE backend/app/core/nlp/models.py

- **IMPLEMENT**: Pydantic models for sentiment and emotion results
- **PATTERN**: Mirror `backend/app/models/creative_intent.py` BaseModel pattern
- **IMPORTS**: `from pydantic import BaseModel, Field`
- **GOTCHA**: Use proper type hints and validation
- **VALIDATE**: `python -c "from app.core.nlp.models import SentimentResult"`

### CREATE backend/app/core/nlp/sentiment_analyzer.py

- **IMPLEMENT**: Main sentiment analysis service with dual models
- **PATTERN**: Mirror `backend/app/core/color/synesthesia_mapper.py` class structure
- **IMPORTS**: `from transformers import pipeline`, logging, typing
- **GOTCHA**: Handle model loading errors gracefully, implement caching
- **VALIDATE**: `python -c "from app.core.nlp.sentiment_analyzer import SentimentAnalyzer; s = SentimentAnalyzer()"`

### UPDATE backend/app/models/creative_intent.py

- **IMPLEMENT**: Add sentiment and emotion fields to CreativeIntent model
- **PATTERN**: Follow existing field definitions with proper types
- **IMPORTS**: Import new sentiment models from nlp.models
- **GOTCHA**: Maintain backward compatibility with existing code
- **VALIDATE**: `python -c "from app.models.creative_intent import CreativeIntent"`

### UPDATE backend/app/core/audio/stages.py

- **IMPLEMENT**: Integrate sentiment analysis in SynthesisStage
- **PATTERN**: Mirror existing lyric_keywords processing (lines 343-355)
- **IMPORTS**: Add SentimentAnalyzer import
- **GOTCHA**: Handle cases where lyrics are None or empty
- **VALIDATE**: `python -m pytest backend/tests/unit/test_audio_stages.py::TestSynthesisStage -v`

### UPDATE backend/app/core/color/synesthesia_mapper.py

- **IMPLEMENT**: Extend mood adjustments to include sentiment-based color modifications
- **PATTERN**: Extend MOOD_ADJUSTMENTS dict (lines 45-85)
- **IMPORTS**: Import sentiment models for type hints
- **GOTCHA**: Ensure sentiment adjustments don't conflict with existing mood logic
- **VALIDATE**: `python -c "from app.core.color.synesthesia_mapper import SynesthesiaMapper"`

### UPDATE backend/app/core/prompt_builder.py

- **IMPLEMENT**: Incorporate sentiment and emotion data into prompt generation
- **PATTERN**: Mirror thematic elements integration (lines 46-47, 123)
- **IMPORTS**: Import sentiment models for type hints
- **GOTCHA**: Balance sentiment influence with existing musical features
- **VALIDATE**: `python -c "from app.core.prompt_builder import PromptBuilder"`

### CREATE backend/tests/unit/test_sentiment_analyzer.py

- **IMPLEMENT**: Comprehensive unit tests for sentiment analysis
- **PATTERN**: Mirror `backend/tests/unit/test_color_mapping.py` test structure
- **IMPORTS**: pytest, unittest.mock, sentiment analyzer classes
- **GOTCHA**: Mock transformers models to avoid downloading in tests
- **VALIDATE**: `python -m pytest backend/tests/unit/test_sentiment_analyzer.py -v`

### CREATE backend/tests/integration/test_nlp_integration.py

- **IMPLEMENT**: Integration tests for NLP pipeline with audio processing
- **PATTERN**: Mirror `backend/tests/integration/test_audio_pipeline.py` structure
- **IMPORTS**: pytest, test fixtures, pipeline classes
- **GOTCHA**: Use small test lyrics samples to avoid long processing times
- **VALIDATE**: `python -m pytest backend/tests/integration/test_nlp_integration.py -v`

### UPDATE backend/tests/unit/test_audio_stages.py

- **IMPLEMENT**: Add tests for sentiment processing in SynthesisStage
- **PATTERN**: Extend existing TestSynthesisStage class (lines 248-262)
- **IMPORTS**: Add sentiment model imports for assertions
- **GOTCHA**: Mock sentiment analyzer to control test outputs
- **VALIDATE**: `python -m pytest backend/tests/unit/test_audio_stages.py::TestSynthesisStage -v`

### UPDATE backend/tests/integration/test_audio_pipeline.py

- **IMPLEMENT**: Add sentiment analysis validation to lyrics pipeline test
- **PATTERN**: Extend test_pipeline_with_lyrics method (lines 155-165)
- **IMPORTS**: Add sentiment assertions
- **GOTCHA**: Ensure test lyrics produce predictable sentiment results
- **VALIDATE**: `python -m pytest backend/tests/integration/test_audio_pipeline.py::test_pipeline_with_lyrics -v`

---

## TESTING STRATEGY

### Unit Tests

**Scope**: Individual NLP components and sentiment analysis functions
- SentimentAnalyzer class methods with mocked transformers models
- Sentiment result model validation and serialization
- Error handling for invalid inputs and model failures
- Caching behavior and performance optimization

**Design**: Use pytest fixtures for mock models and test data, follow existing test patterns in `backend/tests/unit/test_color_mapping.py`

### Integration Tests

**Scope**: Full NLP pipeline integration with audio processing
- End-to-end lyrics processing with real sentiment analysis
- CreativeIntent model population with sentiment data
- Color mapping influence from sentiment results
- Prompt generation enhancement with emotional context

**Design**: Use small, controlled lyrics samples with known emotional content for predictable test outcomes

### Edge Cases

**Specific edge cases that must be tested for this feature:**
- Empty or None lyrics input
- Very short lyrics (< 10 characters)
- Non-English lyrics (graceful degradation)
- Lyrics with mixed emotions
- Model loading failures and fallback behavior
- Network timeouts during model download
- Invalid or corrupted model files

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: Syntax & Style

```bash
cd backend && python -m black app/core/nlp/ --check
cd backend && python -m isort app/core/nlp/ --check-only
cd backend && python -m mypy app/core/nlp/
```

### Level 2: Unit Tests

```bash
cd backend && python -m pytest tests/unit/test_sentiment_analyzer.py -v
cd backend && python -m pytest tests/unit/test_audio_stages.py::TestSynthesisStage -v
cd backend && python -m pytest tests/unit/ -k "sentiment" -v
```

### Level 3: Integration Tests

```bash
cd backend && python -m pytest tests/integration/test_nlp_integration.py -v
cd backend && python -m pytest tests/integration/test_audio_pipeline.py::test_pipeline_with_lyrics -v
cd backend && python -m pytest tests/integration/ -k "lyrics" -v
```

### Level 4: Manual Validation

```bash
# Test sentiment analysis directly
cd backend && python -c "
from app.core.nlp.sentiment_analyzer import SentimentAnalyzer
analyzer = SentimentAnalyzer()
result = analyzer.analyze_sentiment('I love this happy song')
print(f'Sentiment: {result.sentiment}, Emotions: {result.emotions}')
"

# Test full pipeline with lyrics
cd backend && python -c "
from app.core.audio.pipeline import AudioProcessingPipeline
from pathlib import Path
pipeline = AudioProcessingPipeline()
# Use test audio file
result = pipeline.process_audio(
    Path('tests/fixtures/audio/test_sample_1.wav'),
    lyrics='This is a joyful celebration of life and love'
)
print(f'Sentiment: {result.sentiment}, Emotions: {result.emotions}')
"
```

### Level 5: Additional Validation (Optional)

```bash
# Performance test with longer lyrics
cd backend && python -c "
import time
from app.core.nlp.sentiment_analyzer import SentimentAnalyzer
analyzer = SentimentAnalyzer()
long_lyrics = 'I love this song ' * 100
start = time.time()
result = analyzer.analyze_sentiment(long_lyrics)
print(f'Processing time: {time.time() - start:.2f}s')
"
```

---

## ACCEPTANCE CRITERIA

- [ ] SentimentAnalyzer successfully loads and runs both sentiment and emotion models
- [ ] CreativeIntent model includes sentiment and emotion fields with proper validation
- [ ] Audio pipeline processes lyrics through sentiment analysis without errors
- [ ] Color mapping incorporates sentiment data to influence color generation
- [ ] Prompt builder uses emotional context to enhance visual prompts
- [ ] All validation commands pass with zero errors
- [ ] Unit test coverage for NLP components exceeds 80%
- [ ] Integration tests verify end-to-end sentiment processing
- [ ] Edge cases (empty lyrics, model failures) are handled gracefully
- [ ] No regressions in existing audio processing functionality
- [ ] Performance impact is minimal (< 2 seconds additional processing time)
- [ ] Memory usage remains reasonable (< 500MB additional for models)

---

## COMPLETION CHECKLIST

- [ ] All dependencies added to requirements.txt
- [ ] NLP module structure created with proper imports
- [ ] SentimentAnalyzer implemented with dual model support
- [ ] CreativeIntent model extended with sentiment fields
- [ ] Audio pipeline stages updated to process sentiment
- [ ] Color mapping enhanced with sentiment-based adjustments
- [ ] Prompt builder incorporates emotional context
- [ ] Comprehensive unit tests implemented and passing
- [ ] Integration tests validate full NLP pipeline
- [ ] All validation commands executed successfully
- [ ] Edge cases tested and handled properly
- [ ] Performance benchmarks meet requirements
- [ ] Code reviewed for quality and maintainability

---

## NOTES

**Design Decisions:**
- Using two complementary models (sentiment + emotion) provides richer emotional context than single model
- Caching model instances reduces initialization overhead for repeated requests
- Graceful degradation ensures system works even if NLP models fail to load
- Sentiment influence on color mapping is additive to existing mood adjustments

**Trade-offs:**
- Additional memory usage (~500MB) for model storage vs. richer emotional analysis
- Slight processing time increase (~1-2 seconds) vs. more accurate emotional representation
- Model download time on first use vs. offline capability after initial setup

**Future Enhancements:**
- Support for multilingual sentiment analysis
- Custom music-specific emotion models
- Real-time sentiment analysis for streaming lyrics
- Sentiment confidence scoring for quality assessment
