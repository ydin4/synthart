from typing import Dict

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint to verify API is running."""
    return {"status": "healthy", "service": "synthart-api"}
