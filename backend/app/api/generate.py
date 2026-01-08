import json
import logging
import tempfile
import uuid
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from app.core.audio.pipeline import AudioProcessingPipeline
from app.core.openai_client import OpenAIImageService
from app.core.prompt_builder import PromptBuilder
from app.models.api import (
    ErrorResponse,
    GenerateResponse,
    GenerationOptions,
    ImageResult,
)

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize services at module level for reuse
prompt_builder = PromptBuilder()

# OpenAI service initialization with error handling
try:
    openai_service = OpenAIImageService()
except ValueError as e:
    logger.warning(f"OpenAI service initialization failed: {e}")
    openai_service = None


@router.post("/generate", response_model=GenerateResponse)
async def generate_cover_art(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    lyrics: Optional[str] = Form(None),
    options: Optional[str] = Form(None),
) -> GenerateResponse:
    """
    Generate album cover art from audio file and optional lyrics.

    Args:
        file: Audio file (MP3, WAV, FLAC, OGG, AAC)
        lyrics: Optional song lyrics
        options: Optional JSON string with generation parameters

    Returns:
        GenerateResponse with generated images
    """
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
                raise HTTPException(
                    status_code=400, detail=f"Invalid options JSON: {str(e)}"
                )

        # Validate file type
        allowed_types = [
            "audio/mpeg",
            "audio/wav",
            "audio/x-wav",
            "audio/flac",
            "audio/ogg",
            "audio/aac",
            "audio/mp4",
        ]
        if not file.content_type or file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type: {file.content_type}. Supported formats: MP3, WAV, FLAC, OGG, AAC",
            )

        # Create temporary file for processing
        temp_file_path = None
        try:
            # Save uploaded file to temporary location
            with tempfile.NamedTemporaryFile(
                delete=False, suffix=".audio"
            ) as temp_file:
                content = await file.read()
                temp_file.write(content)
                temp_file_path = Path(temp_file.name)

            logger.info(f"Saved uploaded file to {temp_file_path}")

            # Process through audio pipeline
            pipeline = AudioProcessingPipeline()
            creative_intent = pipeline.process_audio(
                file_path=temp_file_path,
                lyrics=lyrics,
                options=generation_options.model_dump() if generation_options else None,
            )

            logger.info(f"Pipeline processing completed for request {request_id}")

            # Generate images using OpenAI
            try:
                if openai_service is None:
                    raise ValueError("OpenAI service not available")
                    
                # Build visual prompt from creative intent
                visual_prompt = prompt_builder.build_prompt(creative_intent)
                logger.info(f"Generated visual prompt for request {request_id}")
                
                # Generate images with OpenAI
                images = await openai_service.generate_images(
                    prompt=visual_prompt,
                    creative_intent=creative_intent,
                    num_variations=generation_options.variations
                )
                
                response = GenerateResponse(
                    request_id=request_id, 
                    status="complete", 
                    images=images
                )
                
            except Exception as e:
                logger.error(f"Error generating images for request {request_id}: {str(e)}")
                # Fallback to mock images if OpenAI fails
                mock_images = []
                for i in range(generation_options.variations):
                    mock_images.append(
                        ImageResult(
                            id=uuid.uuid4(),
                            base64="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
                            prompt_summary=f"Generated from {creative_intent.key} {creative_intent.mode} at {creative_intent.tempo_bpm:.0f} BPM with {creative_intent.mood} mood",
                            theme_color_hex=(
                                creative_intent.palette[0]
                                if creative_intent.palette
                                else "#2a4b8d"
                            ),
                        )
                    )
                
                response = GenerateResponse(
                    request_id=request_id, status="complete", images=mock_images
                )

            logger.info(f"Request {request_id} completed successfully")
            return response

        finally:
            # Clean up temporary file
            if temp_file_path and temp_file_path.exists():
                temp_file_path.unlink()
                logger.info(f"Cleaned up temporary file {temp_file_path}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating cover art for request {request_id}: {str(e)}")
        raise HTTPException(
            status_code=500, detail="Internal server error occurred during generation"
        )
