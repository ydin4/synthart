# Feature: OpenAI Image Generation Integration

The following plan should be complete, but its important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils types and models. Import from the right files etc.

## Feature Description

Integrate OpenAI's DALL-E image generation API to replace the current mock image generation in the SynthArt backend. This feature will transform the rich musical analysis data (CreativeIntent) into structured visual prompts and generate high-quality album cover art using OpenAI's image generation models.

## User Story

As a musician or content creator
I want to generate actual AI-powered album cover art from my music
So that I can get professional-quality, music-inspired visual artwork instead of placeholder images

## Problem Statement

The current implementation returns mock base64 images with placeholder data. Users cannot generate real album cover art, making the application non-functional for its core purpose. The audio analysis pipeline produces rich CreativeIntent data (tempo, key, mood, instruments, colors) but this valuable information is not being used to create actual visual art.

## Solution Statement

Integrate OpenAI's DALL-E API to generate real images by:
1. Building structured visual prompts from CreativeIntent data
2. Using async OpenAI client for non-blocking image generation
3. Converting OpenAI responses to the existing ImageResult format
4. Maintaining deterministic behavior through prompt seeding
5. Adding proper error handling for API failures and rate limits

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: Medium
**Primary Systems Affected**: API endpoint, Core services, Environment configuration
**Dependencies**: OpenAI Python SDK, API key configuration

---

## CONTEXT REFERENCES

### Relevant Codebase Files IMPORTANT: YOU MUST READ THESE FILES BEFORE IMPLEMENTING!

- `backend/app/api/generate.py` (lines 70-85) - Why: Contains mock image generation that needs replacement
- `backend/app/models/creative_intent.py` (lines 15-30) - Why: Rich data structure for prompt building
- `backend/app/models/api.py` (lines 15-25) - Why: ImageResult and GenerateResponse models to maintain
- `backend/tests/integration/test_api_integration.py` (lines 10-25) - Why: Test patterns for API validation
- `.env.example` - Why: Environment variable patterns to follow

### New Files to Create

- `backend/app/core/openai_client.py` - OpenAI client service with async image generation
- `backend/app/core/prompt_builder.py` - CreativeIntent to visual prompt transformation
- `backend/tests/unit/test_openai_client.py` - Unit tests for OpenAI integration
- `backend/tests/unit/test_prompt_builder.py` - Unit tests for prompt generation

### Relevant Documentation YOU SHOULD READ THESE BEFORE IMPLEMENTING!

- [OpenAI Python SDK - Images](https://platform.openai.com/docs/guides/images/usage)
  - Specific section: Image generation with DALL-E
  - Why: Required for implementing image generation API calls
- [OpenAI Python SDK - Async Usage](https://github.com/openai/openai-python#async-usage)
  - Specific section: AsyncOpenAI client setup
  - Why: Shows proper async patterns for FastAPI integration
- [OpenAI API Reference - Create Image](https://platform.openai.com/docs/api-reference/images/create)
  - Specific section: Request/response parameters
  - Why: Complete parameter documentation and error handling

### Patterns to Follow

**Async Service Pattern:**
```python
# From existing codebase pattern in app/core/audio/pipeline.py
class ServiceClass:
    def __init__(self) -> None:
        self.client = None
    
    async def process_method(self, input_data: Type) -> OutputType:
        try:
            # Process logic
            result = await self.client.method(params)
            return result
        except Exception as e:
            logger.error(f"Error in service: {e}")
            raise
```

**Error Handling Pattern:**
```python
# From app/api/generate.py lines 45-50
try:
    # Main logic
    result = await service.method()
except HTTPException:
    raise
except Exception as e:
    logger.error(f"Error message: {str(e)}")
    raise HTTPException(status_code=500, detail="Internal server error")
```

**Environment Variable Pattern:**
```python
# From existing FastAPI patterns
from dotenv import load_dotenv
import os

load_dotenv()
API_KEY = os.getenv("OPENAI_API_KEY")
if not API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable is required")
```

**Logging Pattern:**
```python
# From app/api/generate.py
import logging
logger = logging.getLogger(__name__)
logger.info(f"Operation started with {param}")
logger.error(f"Error occurred: {error}")
```

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation

Set up OpenAI client infrastructure and environment configuration before implementing core functionality.

**Tasks:**
- Add OpenAI SDK dependency to requirements.txt
- Configure environment variables for API key
- Create async OpenAI client service with proper error handling
- Add basic prompt builder structure

### Phase 2: Core Implementation

Implement the main image generation logic and prompt building system.

**Tasks:**
- Build CreativeIntent to visual prompt transformation
- Implement async image generation with OpenAI API
- Convert OpenAI responses to existing ImageResult format
- Add comprehensive error handling for API failures

### Phase 3: Integration

Connect the new OpenAI services to the existing API endpoint.

**Tasks:**
- Replace mock image generation in generate.py
- Update response handling to use real OpenAI data
- Maintain existing API contract and response format
- Add proper logging and monitoring

### Phase 4: Testing & Validation

Ensure robust testing coverage and validate against acceptance criteria.

**Tasks:**
- Create unit tests for OpenAI client and prompt builder
- Update integration tests to handle real API calls (with mocking)
- Add error scenario testing for API failures
- Validate end-to-end functionality with real audio files

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### CREATE backend/requirements.txt

- **UPDATE**: Add OpenAI SDK dependency
- **PATTERN**: Follow existing dependency format in requirements.txt
- **IMPORTS**: `openai>=1.3.0`
- **GOTCHA**: Use compatible version with async support
- **VALIDATE**: `pip install -r backend/requirements.txt`

### UPDATE .env.example

- **ADD**: OpenAI API key configuration
- **PATTERN**: Follow existing environment variable format
- **IMPORTS**: None
- **GOTCHA**: Use descriptive comment for API key source
- **VALIDATE**: `cat .env.example | grep OPENAI`

### CREATE backend/app/core/openai_client.py

- **IMPLEMENT**: Async OpenAI client service with image generation
- **PATTERN**: Mirror service pattern from app/core/audio/pipeline.py:15-30
- **IMPORTS**: `from openai import AsyncOpenAI`, `import os`, `from dotenv import load_dotenv`
- **GOTCHA**: Handle API key validation at initialization, use proper async context
- **VALIDATE**: `python -c "from app.core.openai_client import OpenAIImageService; print('Import successful')"`

### CREATE backend/app/core/prompt_builder.py

- **IMPLEMENT**: CreativeIntent to visual prompt transformation service
- **PATTERN**: Mirror data transformation pattern from app/core/audio/stages.py:200-220
- **IMPORTS**: `from app.models.creative_intent import CreativeIntent, DominantInstrument`
- **GOTCHA**: Use deterministic prompt building based on prompt_seed from CreativeIntent
- **VALIDATE**: `python -c "from app.core.prompt_builder import PromptBuilder; print('Import successful')"`

### UPDATE backend/app/api/generate.py

- **REPLACE**: Mock image generation with real OpenAI integration (lines 70-85)
- **PATTERN**: Maintain existing async endpoint pattern and error handling
- **IMPORTS**: `from app.core.openai_client import OpenAIImageService`, `from app.core.prompt_builder import PromptBuilder`
- **GOTCHA**: Preserve existing ImageResult format, handle OpenAI API errors gracefully
- **VALIDATE**: `python -m pytest backend/tests/integration/test_api_integration.py::test_generate_with_real_audio -v`

### CREATE backend/tests/unit/test_openai_client.py

- **IMPLEMENT**: Unit tests for OpenAI client with mocked API calls
- **PATTERN**: Follow test structure from backend/tests/unit/test_audio_stages.py
- **IMPORTS**: `import pytest`, `from unittest.mock import AsyncMock, patch`
- **GOTCHA**: Mock AsyncOpenAI client to avoid real API calls in tests
- **VALIDATE**: `python -m pytest backend/tests/unit/test_openai_client.py -v`

### CREATE backend/tests/unit/test_prompt_builder.py

- **IMPLEMENT**: Unit tests for prompt generation from CreativeIntent
- **PATTERN**: Follow test structure from backend/tests/unit/test_color_mapping.py
- **IMPORTS**: `import pytest`, `from app.models.creative_intent import CreativeIntent, DominantInstrument`
- **GOTCHA**: Test deterministic prompt generation with same CreativeIntent input
- **VALIDATE**: `python -m pytest backend/tests/unit/test_prompt_builder.py -v`

### UPDATE backend/tests/integration/test_api_integration.py

- **ADD**: Mock OpenAI API calls in integration tests
- **PATTERN**: Use existing test client pattern from lines 10-15
- **IMPORTS**: `from unittest.mock import patch, AsyncMock`
- **GOTCHA**: Mock OpenAI responses to avoid API costs and ensure deterministic tests
- **VALIDATE**: `python -m pytest backend/tests/integration/test_api_integration.py -v`

---

## TESTING STRATEGY

### Unit Tests

**Scope**: Individual components (OpenAI client, prompt builder) with mocked dependencies

Design unit tests with fixtures for CreativeIntent objects and mocked OpenAI responses following existing pytest patterns in the project.

**Key Test Cases**:
- Prompt generation from various CreativeIntent configurations
- OpenAI client error handling (API failures, rate limits, authentication)
- Response format conversion from OpenAI to ImageResult
- Deterministic behavior with same inputs

### Integration Tests

**Scope**: Full API endpoint testing with mocked OpenAI calls

Update existing integration tests to mock OpenAI API while testing the complete request/response flow.

**Key Test Cases**:
- End-to-end generation with real audio files (mocked OpenAI)
- Error propagation from OpenAI failures to API responses
- Options parameter handling with OpenAI integration
- Response format validation

### Edge Cases

**Specific edge cases that must be tested for this feature**:
- OpenAI API rate limit handling
- Invalid API key scenarios
- Network timeout handling
- Malformed OpenAI responses
- Empty or minimal CreativeIntent data
- Maximum prompt length handling

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: Syntax & Style

```bash
cd backend && python -m black app/ tests/ --check
cd backend && python -m isort app/ tests/ --check-only
cd backend && python -m mypy app/
```

### Level 2: Unit Tests

```bash
cd backend && python -m pytest tests/unit/test_openai_client.py -v
cd backend && python -m pytest tests/unit/test_prompt_builder.py -v
cd backend && python -m pytest tests/unit/ -v --cov=app/core
```

### Level 3: Integration Tests

```bash
cd backend && python -m pytest tests/integration/test_api_integration.py -v
cd backend && python -m pytest tests/integration/ -v
```

### Level 4: Manual Validation

```bash
# Start backend server
cd backend && python -m uvicorn app.main:app --reload --port 8000

# Test health endpoint
curl http://localhost:8000/api/health

# Test generate endpoint with sample audio (requires OPENAI_API_KEY in .env)
curl -X POST http://localhost:8000/api/generate \
  -F "file=@tests/fixtures/audio/test_sample_1.wav" \
  -F "lyrics=test lyrics for validation"
```

### Level 5: Additional Validation (Optional)

```bash
# Validate OpenAI API key configuration
python -c "from app.core.openai_client import OpenAIImageService; service = OpenAIImageService(); print('OpenAI client initialized successfully')"

# Test prompt generation
python -c "from app.core.prompt_builder import PromptBuilder; from app.models.creative_intent import CreativeIntent, DominantInstrument; builder = PromptBuilder(); print('Prompt builder working')"
```

---

## ACCEPTANCE CRITERIA

- [ ] OpenAI DALL-E integration generates real images instead of mock data
- [ ] CreativeIntent data (tempo, key, mood, instruments, colors) influences image generation
- [ ] API maintains existing response format (GenerateResponse with ImageResult array)
- [ ] Error handling gracefully manages OpenAI API failures and rate limits
- [ ] Environment variable configuration for OPENAI_API_KEY
- [ ] Async implementation doesn't block FastAPI server
- [ ] All validation commands pass with zero errors
- [ ] Unit test coverage >80% for new OpenAI components
- [ ] Integration tests verify end-to-end functionality with mocked OpenAI
- [ ] No regressions in existing audio processing pipeline
- [ ] Deterministic prompt generation from same CreativeIntent input
- [ ] Proper logging for OpenAI API interactions and errors

---

## COMPLETION CHECKLIST

- [ ] OpenAI SDK added to requirements.txt and installed
- [ ] Environment configuration updated with OPENAI_API_KEY
- [ ] OpenAI client service implemented with async support
- [ ] Prompt builder transforms CreativeIntent to visual prompts
- [ ] Mock image generation replaced with real OpenAI integration
- [ ] Unit tests created for OpenAI client and prompt builder
- [ ] Integration tests updated with OpenAI mocking
- [ ] All validation commands executed successfully
- [ ] Full test suite passes (unit + integration)
- [ ] No linting or type checking errors
- [ ] Manual testing confirms real image generation works
- [ ] Acceptance criteria all met
- [ ] Error handling tested for API failure scenarios

---

## NOTES

**Design Decisions**:
- Using DALL-E 3 for highest quality output (1024x1024 images)
- Async OpenAI client to prevent blocking FastAPI server
- Deterministic prompt building using CreativeIntent.prompt_seed
- Graceful degradation: log errors but don't crash on OpenAI failures

**Trade-offs**:
- Real API calls add latency vs mock responses (acceptable for quality)
- OpenAI API costs vs free mock data (necessary for functional product)
- Complex prompt building vs simple prompts (better results justify complexity)

**Security Considerations**:
- API key stored in environment variables, not code
- Input validation prevents prompt injection attacks
- Error messages don't expose sensitive OpenAI details

**Performance Implications**:
- OpenAI API calls add 3-10 seconds to generation time
- Async implementation prevents server blocking
- Consider adding timeout handling for very slow API responses
