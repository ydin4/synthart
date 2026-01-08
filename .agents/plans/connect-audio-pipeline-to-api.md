# Feature: Connect Real Audio Processing Pipeline to API Endpoint

The following plan should be complete, but its important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils types and models. Import from the right files etc.

## Feature Description

Connect the existing AudioProcessingPipeline implementation to the FastAPI `/generate` endpoint to replace mock responses with real audio analysis. This integration will enable end-to-end functionality where uploaded audio files are processed through the 6-stage pipeline (Validation → LibROSA → Essentia → Spleeter → musicnn → Synthesis) and return actual CreativeIntent-based responses instead of hardcoded mock data.

## User Story

As a user uploading an audio file
I want the system to analyze my music's actual audio characteristics (tempo, key, mood, instruments)
So that I receive cover art that genuinely reflects my song's musical content rather than random placeholder images

## Problem Statement

The frontend and backend are architecturally connected but functionally disconnected. The `/generate` endpoint returns mock data while a complete audio processing pipeline exists but is unused. Users cannot get real audio analysis results, making the application non-functional for its core purpose.

## Solution Statement

Integrate the existing `AudioProcessingPipeline` class into the `/generate` endpoint by handling file uploads, processing them through the pipeline, and returning structured responses based on the resulting `CreativeIntent` object. This requires proper file handling, error management, and response formatting.

## Feature Metadata

**Feature Type**: Integration/Enhancement
**Estimated Complexity**: Medium
**Primary Systems Affected**: API layer, Audio processing pipeline, File handling
**Dependencies**: librosa, numpy, python-magic, existing audio processing modules

---

## CONTEXT REFERENCES

### Relevant Codebase Files IMPORTANT: YOU MUST READ THESE FILES BEFORE IMPLEMENTING!

- `backend/app/core/audio/pipeline.py` (lines 1-200) - Why: Contains AudioProcessingPipeline class and process_audio method that we need to integrate
- `backend/app/core/audio/stages.py` (lines 1-50) - Why: Shows BaseStage pattern and error handling approach used throughout pipeline
- `backend/app/core/audio/utils.py` - Why: Contains file validation, temp directory management, and fingerprinting utilities
- `backend/app/api/generate.py` (lines 20-80) - Why: Current mock implementation that needs to be replaced with real pipeline integration
- `backend/app/models/api.py` - Why: Response models (GenerateResponse, ImageResult) that need to be populated with real data
- `backend/app/models/creative_intent.py` - Why: CreativeIntent model structure that pipeline returns and API needs to consume
- `backend/app/models/audio.py` - Why: PipelineResult and ProcessingStage models used by pipeline stages

### New Files to Create

- None - all integration happens in existing files

### Relevant Documentation YOU SHOULD READ THESE BEFORE IMPLEMENTING!

- [FastAPI File Uploads](https://fastapi.tiangolo.com/tutorial/request-files/#file-uploads-with-additional-metadata)
  - Specific section: Handling UploadFile with form data
  - Why: Required for proper file processing and temporary file management
- [Python tempfile module](https://docs.python.org/3/library/tempfile.html#tempfile.NamedTemporaryFile)
  - Specific section: NamedTemporaryFile usage
  - Why: Safe temporary file handling for audio processing
- [Pydantic BaseModel](https://docs.pydantic.dev/latest/concepts/models/)
  - Specific section: Model serialization and dict conversion
  - Why: Converting CreativeIntent to API response format

### Patterns to Follow

**Error Handling Pattern:**
```python
# From backend/app/core/audio/pipeline.py lines 45-55
try:
    # Process stage
    result = stage.process(stage_input)
    if not result.success:
        error_msg = f"Stage {stage.stage_name} failed: {result.error_message}"
        logger.error(error_msg)
        raise Exception(error_msg)
except Exception as e:
    logger.error(f"Pipeline {self.pipeline_id} failed: {e}")
    raise
```

**File Handling Pattern:**
```python
# From backend/app/core/audio/utils.py
temp_dir = create_temp_directory()
try:
    # Process file
    pass
finally:
    if temp_dir and temp_dir.exists():
        cleanup_temp_directory(temp_dir)
```

**API Response Pattern:**
```python
# From backend/app/api/generate.py lines 60-75
response = GenerateResponse(
    request_id=request_id,
    status="complete", 
    images=mock_images
)
return response
```

**Logging Pattern:**
```python
# From backend/app/core/audio/pipeline.py
logger.info(f"Starting audio processing pipeline {self.pipeline_id} for {file_path}")
logger.error(f"Pipeline {self.pipeline_id} failed: {e}")
```

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation

Set up file handling infrastructure and pipeline integration points in the API endpoint.

**Tasks:**
- Import AudioProcessingPipeline and related utilities into generate.py
- Add temporary file handling for UploadFile processing
- Set up proper logging for API-pipeline integration

### Phase 2: Core Implementation

Replace mock implementation with real pipeline processing and response generation.

**Tasks:**
- Implement file saving from UploadFile to temporary location
- Integrate AudioProcessingPipeline.process_audio() call
- Convert CreativeIntent to API response format
- Handle pipeline errors and convert to HTTP exceptions

### Phase 3: Integration

Ensure proper cleanup, error handling, and response formatting.

**Tasks:**
- Add comprehensive error handling for all failure modes
- Implement proper temporary file cleanup
- Add request/response logging for debugging
- Update response generation to use real data

### Phase 4: Testing & Validation

Validate integration with real audio files and error scenarios.

**Tasks:**
- Test with valid audio files from test fixtures
- Test error scenarios (invalid files, processing failures)
- Validate response format matches frontend expectations
- Ensure no resource leaks or temp file accumulation

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### UPDATE backend/app/api/generate.py

- **IMPLEMENT**: Import AudioProcessingPipeline and utilities
- **PATTERN**: Follow existing import structure in pipeline.py
- **IMPORTS**: 
  ```python
  import tempfile
  import logging
  from pathlib import Path
  from app.core.audio.pipeline import AudioProcessingPipeline
  from app.core.audio.utils import cleanup_temp_directory
  ```
- **GOTCHA**: Import after existing imports, maintain alphabetical order
- **VALIDATE**: `python3 -c "from app.api.generate import router; print('Imports working')"`

### UPDATE backend/app/api/generate.py

- **IMPLEMENT**: Add logger configuration at module level
- **PATTERN**: Mirror logging setup from pipeline.py line 12
- **IMPORTS**: `logger = logging.getLogger(__name__)`
- **GOTCHA**: Place after imports, before router definition
- **VALIDATE**: `python3 -c "from app.api.generate import logger; print('Logger configured')"`

### UPDATE backend/app/api/generate.py - generate_cover_art function

- **IMPLEMENT**: Replace mock implementation with real pipeline processing
- **PATTERN**: Follow pipeline.process_audio usage from pipeline.py lines 35-70
- **IMPORTS**: None needed - already imported
- **GOTCHA**: Must handle UploadFile -> Path conversion safely, ensure temp cleanup
- **VALIDATE**: `cd backend && python3 -c "
import sys
sys.path.append('.')
from app.api.generate import generate_cover_art
print('Function updated successfully')
"`

**Detailed Implementation:**
```python
async def generate_cover_art(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    lyrics: Optional[str] = Form(None),
    options: Optional[str] = Form(None)
):
    """Generate album cover art from audio file and optional lyrics."""
    request_id = uuid.uuid4()
    logger.info(f"Starting cover art generation request {request_id}")
    
    try:
        # Parse options if provided
        generation_options = GenerationOptions()
        if options:
            try:
                options_dict = json.loads(options)
                generation_options = GenerationOptions(**options_dict)
            except (json.JSONDecodeError, ValueError) as e:
                raise HTTPException(status_code=400, detail=f"Invalid options JSON: {str(e)}")
        
        # Validate file type
        allowed_types = [
            'audio/mpeg', 'audio/wav', 'audio/x-wav', 'audio/flac', 
            'audio/ogg', 'audio/aac', 'audio/mp4'
        ]
        if not file.content_type or file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type: {file.content_type}. Supported formats: MP3, WAV, FLAC, OGG, AAC"
            )
        
        # Create temporary file for processing
        temp_file = None
        try:
            # Save uploaded file to temporary location
            with tempfile.NamedTemporaryFile(delete=False, suffix='.audio') as temp_file:
                content = await file.read()
                temp_file.write(content)
                temp_file_path = Path(temp_file.name)
            
            logger.info(f"Saved uploaded file to {temp_file_path}")
            
            # Process through audio pipeline
            pipeline = AudioProcessingPipeline()
            creative_intent = pipeline.process_audio(
                file_path=temp_file_path,
                lyrics=lyrics,
                options=generation_options.dict()
            )
            
            logger.info(f"Pipeline processing completed for request {request_id}")
            
            # Convert CreativeIntent to API response format
            # For now, create mock images based on real analysis
            mock_images = []
            for i in range(generation_options.variations):
                mock_images.append(ImageResult(
                    id=uuid.uuid4(),
                    base64="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
                    prompt_summary=f"Generated from {creative_intent.key} {creative_intent.mode} at {creative_intent.tempo_bpm:.0f} BPM with {creative_intent.mood} mood",
                    theme_color_hex=creative_intent.palette[0] if creative_intent.palette else "#2a4b8d"
                ))
            
            response = GenerateResponse(
                request_id=request_id,
                status="complete",
                images=mock_images
            )
            
            logger.info(f"Request {request_id} completed successfully")
            return response
            
        finally:
            # Clean up temporary file
            if temp_file and temp_file_path.exists():
                temp_file_path.unlink()
                logger.info(f"Cleaned up temporary file {temp_file_path}")
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating cover art for request {request_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error occurred during generation")
```

### UPDATE backend/app/api/generate.py

- **IMPLEMENT**: Add comprehensive error handling for pipeline failures
- **PATTERN**: Follow HTTPException usage from existing code lines 25-30
- **IMPORTS**: None needed
- **GOTCHA**: Distinguish between validation errors (400) and processing errors (500)
- **VALIDATE**: `cd backend && python3 -c "
import sys
sys.path.append('.')
from app.api.generate import router
print('Error handling implemented')
"`

### CREATE backend/tests/integration/test_api_integration.py

- **IMPLEMENT**: Integration test for real pipeline-API connection
- **PATTERN**: Follow test structure from test_audio_pipeline.py
- **IMPORTS**: 
  ```python
  import pytest
  from fastapi.testclient import TestClient
  from app.main import app
  ```
- **GOTCHA**: Use test audio files from backend/tests/fixtures/audio/
- **VALIDATE**: `cd backend && python3 -m pytest tests/integration/test_api_integration.py -v`

**Test Implementation:**
```python
import pytest
from fastapi.testclient import TestClient
from pathlib import Path

from app.main import app

client = TestClient(app)

def test_generate_with_real_audio():
    """Test generate endpoint with real audio file."""
    test_audio_path = Path(__file__).parent.parent / "fixtures" / "audio" / "test_sample_1.wav"
    
    with open(test_audio_path, "rb") as audio_file:
        response = client.post(
            "/api/generate",
            files={"file": ("test.wav", audio_file, "audio/wav")},
            data={"lyrics": "test lyrics"}
        )
    
    assert response.status_code == 200
    data = response.json()
    
    # Validate response structure
    assert "request_id" in data
    assert "status" in data
    assert "images" in data
    assert len(data["images"]) == 3  # default variations
    
    # Validate image structure
    for image in data["images"]:
        assert "id" in image
        assert "base64" in image
        assert "prompt_summary" in image
        assert "theme_color_hex" in image
        assert image["theme_color_hex"].startswith("#")

def test_generate_with_invalid_file():
    """Test generate endpoint with invalid file type."""
    response = client.post(
        "/api/generate",
        files={"file": ("test.txt", b"not audio", "text/plain")}
    )
    
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]
```

---

## TESTING STRATEGY

### Unit Tests

Test individual components of the integration:
- File upload handling and validation
- Pipeline instantiation and error handling  
- Response format conversion from CreativeIntent
- Temporary file cleanup

### Integration Tests

Test complete end-to-end workflow:
- Upload valid audio file → process through pipeline → return structured response
- Upload invalid file → return appropriate error
- Pipeline failure → return 500 error with proper cleanup

### Edge Cases

- Large audio files (near 20MB limit)
- Very short audio files (< 1 second)
- Corrupted audio files that pass MIME validation
- Pipeline stage failures at different points
- Concurrent requests with temp file management

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: Syntax & Style

```bash
cd backend && python3 -m black app/api/generate.py --check
cd backend && python3 -m isort app/api/generate.py --check-only
cd backend && python3 -m mypy app/api/generate.py
```

### Level 2: Unit Tests

```bash
cd backend && python3 -m pytest tests/unit/ -v
cd backend && python3 -m pytest tests/integration/test_audio_pipeline.py -v
```

### Level 3: Integration Tests

```bash
cd backend && python3 -m pytest tests/integration/test_api_integration.py -v
cd backend && python3 -m pytest tests/ -v --tb=short
```

### Level 4: Manual Validation

```bash
# Start backend server
cd backend && python3 -m uvicorn app.main:app --reload --port 8000

# Test health endpoint
curl http://localhost:8000/api/health

# Test generate endpoint with real audio file
curl -X POST "http://localhost:8000/api/generate" \
  -F "file=@tests/fixtures/audio/test_sample_1.wav" \
  -F "lyrics=test lyrics"
```

### Level 5: Frontend Integration Test

```bash
# Start both servers
cd backend && python3 -m uvicorn app.main:app --reload --port 8000 &
cd frontend && npm run dev &

# Test in browser at http://localhost:5173
# Upload test audio file and verify real processing occurs
```

---

## ACCEPTANCE CRITERIA

- [ ] `/generate` endpoint processes real audio files through AudioProcessingPipeline
- [ ] Response contains actual audio analysis data (tempo, key, mood) in prompt summaries
- [ ] Response format matches existing GenerateResponse model structure
- [ ] File upload validation works for all supported audio formats
- [ ] Pipeline errors are properly caught and converted to HTTP exceptions
- [ ] Temporary files are cleaned up after processing (no resource leaks)
- [ ] Integration tests pass with real audio files from test fixtures
- [ ] Frontend can successfully call endpoint and receive real data
- [ ] Error scenarios return appropriate HTTP status codes (400/500)
- [ ] Logging provides clear visibility into processing pipeline
- [ ] No regressions in existing health endpoint or other functionality

---

## COMPLETION CHECKLIST

- [ ] AudioProcessingPipeline imported and integrated into generate.py
- [ ] Mock response code replaced with real pipeline processing
- [ ] File upload handling implemented with temporary file management
- [ ] Error handling covers all pipeline failure scenarios
- [ ] Response generation uses real CreativeIntent data
- [ ] Temporary file cleanup implemented in finally blocks
- [ ] Integration tests created and passing
- [ ] All validation commands execute successfully
- [ ] Manual testing confirms end-to-end functionality
- [ ] Frontend integration verified with real backend processing

---

## NOTES

**Current Mock Stages**: Three pipeline stages (Essentia, Spleeter, musicnn) are currently mocked implementations. This integration will work with the mocked stages and can be enhanced later when real implementations are added.

**Image Generation**: This integration still returns mock base64 images. The next logical step after this integration would be to add real OpenAI image generation using the CreativeIntent data.

**Performance**: The pipeline processing is CPU-intensive. Consider adding progress tracking or async processing for production use, but synchronous processing is acceptable for MVP.

**Security**: File validation relies on MIME type checking. The pipeline includes additional validation through librosa loading which provides secondary security validation.
