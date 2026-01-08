import uuid
import json
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse

from app.models.api import GenerateResponse, GenerationOptions, ImageResult, ErrorResponse

router = APIRouter()


@router.post("/generate", response_model=GenerateResponse)
async def generate_cover_art(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    lyrics: Optional[str] = Form(None),
    options: Optional[str] = Form(None)
):
    """
    Generate album cover art from audio file and optional lyrics.
    
    Args:
        file: Audio file (MP3, WAV, FLAC, OGG, AAC)
        lyrics: Optional song lyrics
        options: Optional JSON string with generation parameters
    
    Returns:
        GenerateResponse with generated images
    """
    try:
        # Parse options if provided
        generation_options = GenerationOptions()
        if options:
            try:
                options_dict = json.loads(options)
                generation_options = GenerationOptions(**options_dict)
            except (json.JSONDecodeError, ValueError) as e:
                raise HTTPException(status_code=400, detail=f"Invalid options JSON: {str(e)}")
        
        # Validate file type - only accept explicit audio content types
        allowed_types = [
            'audio/mpeg',     # MP3
            'audio/wav',      # WAV
            'audio/x-wav',    # WAV (alternative)
            'audio/flac',     # FLAC
            'audio/ogg',      # OGG
            'audio/aac',      # AAC
            'audio/mp4',      # AAC (alternative)
        ]
        if not file.content_type or file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type: {file.content_type}. Supported formats: MP3, WAV, FLAC, OGG, AAC"
            )
        
        # For MVP, return mock response immediately
        # TODO: Implement actual audio processing pipeline
        request_id = uuid.uuid4()
        
        # Mock generated images with variation
        mock_colors = ["#2a4b8d", "#8d2a4b", "#4b8d2a"]
        mock_descriptions = [
            "Energetic composition with bold geometric patterns reflecting the song's rhythm",
            "Atmospheric design with flowing elements capturing the melodic essence", 
            "Abstract interpretation emphasizing the emotional tone and instrumentation"
        ]
        
        mock_images = []
        for i in range(generation_options.variations):
            # Create simple colored pixel as base64 (1x1 PNG)
            color_index = i % len(mock_colors)
            mock_images.append(ImageResult(
                id=uuid.uuid4(),
                base64="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
                prompt_summary=mock_descriptions[color_index],
                theme_color_hex=mock_colors[color_index]
            ))
        
        response = GenerateResponse(
            request_id=request_id,
            status="complete",
            images=mock_images
        )
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        # Log the error in production
        print(f"Error generating cover art: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error occurred during generation")
