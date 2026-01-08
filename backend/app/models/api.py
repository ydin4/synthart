import uuid
from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class GenerationOptions(BaseModel):
    """Optional parameters for cover art generation."""
    variations: int = Field(default=3, ge=1, le=5)
    abstraction_level: Literal["literal", "stylized", "abstract"] = Field(default="stylized")
    color_override: Optional[str] = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")


class ImageResult(BaseModel):
    """Generated image result."""
    id: uuid.UUID
    base64: str
    prompt_summary: str
    theme_color_hex: str


class GenerateResponse(BaseModel):
    """Response from the generate endpoint."""
    request_id: uuid.UUID
    status: str
    images: List[ImageResult]


class ErrorResponse(BaseModel):
    """Error response structure."""
    error: dict
