import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class BaseResponse(BaseModel):
    """Base response model for all API responses."""

    status: str
    message: Optional[str] = None


class HealthResponse(BaseResponse):
    """Health check response model."""

    service: str
