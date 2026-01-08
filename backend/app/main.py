from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.generate import router as generate_router

# Import audio processing modules to ensure they're available
# from app.core.audio import pipeline, stages, utils
# from app.models import audio, creative_intent

app = FastAPI(
    title="SynthArt API",
    description="AI-powered album cover art generator",
    version="0.1.0",
)

# Configure CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router, prefix="/api")
app.include_router(generate_router, prefix="/api")
