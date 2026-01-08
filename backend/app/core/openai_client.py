import asyncio
import base64
import logging
import os
import uuid
from typing import List

import httpx
from dotenv import load_dotenv
from openai import AsyncOpenAI

from app.models.api import ImageResult
from app.models.creative_intent import CreativeIntent

load_dotenv()

logger = logging.getLogger(__name__)


class OpenAIImageService:
    """
    Service for generating images using OpenAI's DALL-E API.
    Handles async image generation and response formatting.
    """

    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        self.client = AsyncOpenAI(api_key=api_key)
        logger.info("OpenAI client initialized successfully")

    async def generate_images(
        self, 
        prompt: str, 
        creative_intent: CreativeIntent,
        num_variations: int = 3
    ) -> List[ImageResult]:
        """
        Generate images using OpenAI DALL-E API.
        
        Args:
            prompt: Text prompt for image generation
            creative_intent: Musical analysis data for metadata
            num_variations: Number of image variations to generate
            
        Returns:
            List of ImageResult objects with generated images
        """
        try:
            logger.info(f"Generating {num_variations} images with OpenAI DALL-E")
            
            response = await self.client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size="1024x1024",
                quality="standard",
                n=1  # DALL-E 3 only supports n=1
            )
            
            images = []
            for i in range(num_variations):
                # For multiple variations, we need to make multiple API calls
                if i > 0:
                    # Add small delay between requests to avoid rate limiting
                    await asyncio.sleep(0.5)
                    response = await self.client.images.generate(
                        model="dall-e-3",
                        prompt=prompt,
                        size="1024x1024",
                        quality="standard",
                        n=1
                    )
                
                image_url = response.data[0].url
                
                # Download and convert to base64
                async with httpx.AsyncClient() as client:
                    image_response = await client.get(image_url)
                    image_bytes = image_response.content
                    base64_image = base64.b64encode(image_bytes).decode('utf-8')
                
                images.append(
                    ImageResult(
                        id=uuid.uuid4(),
                        base64=f"data:image/png;base64,{base64_image}",
                        prompt_summary=f"Generated from {creative_intent.key} {creative_intent.mode} at {creative_intent.tempo_bpm:.0f} BPM with {creative_intent.mood} mood",
                        theme_color_hex=(
                            creative_intent.palette[0] 
                            if creative_intent.palette 
                            else "#2a4b8d"
                        )
                    )
                )
            
            logger.info(f"Successfully generated {len(images)} images")
            return images
            
        except Exception as e:
            logger.error(f"Error generating images with OpenAI: {str(e)}")
            raise
