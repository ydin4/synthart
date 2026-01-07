from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid

class BaseResponse(BaseModel):
    """Base response model for all API responses."""
    status: str
    message: Optional[str] = None

class HealthResponse(BaseResponse):
    """Health check response model."""
    service: str
