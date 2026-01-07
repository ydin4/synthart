# SynthArt - AI Album Cover Generator

🎵 **AI-powered album cover art generator** - Transform your music into stunning visual art using advanced audio analysis and synesthesia-inspired color mapping.

SynthArt analyzes your song's audio content (tempo, key, mood, instrumentation) and optionally its lyrics to generate deterministic, album-quality cover art that truly reflects the essence of your music.

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- FFmpeg (system dependency)

### Development Setup

1. **Clone and navigate to project**
```bash
git clone <repository-url>
cd SynthArt
```

2. **Backend setup**
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

3. **Frontend setup** (in new terminal)
```bash
cd frontend
npm install
npm run dev
```

4. **Verify setup**
- Backend: http://localhost:8000/api/health
- Frontend: http://localhost:5173

## Architecture

### Technology Stack
- **Frontend**: React + TypeScript, Vite, TanStack Query, Tailwind CSS
- **Backend**: Python 3.11+, FastAPI, Uvicorn
- **Audio Processing**: LibROSA, Essentia, Spleeter, musicnn
- **AI Integration**: OpenAI API for image generation

### Project Structure
```
SynthArt/
├── frontend/          # React + TypeScript frontend
├── backend/           # Python FastAPI backend
├── shared/            # Shared types and schemas
├── docs/              # Documentation
└── .kiro/             # Kiro CLI configuration
```

## Features

- **Deep Audio Analysis**: Extract tempo, key, mood, and instrument dominance
- **Synesthesia Color Mapping**: Deterministic color palettes based on musical characteristics
- **Lyrics Integration**: Optional lyrical analysis for thematic visual elements
- **Multiple Variations**: Generate consistent artistic variations per song
- **Professional Quality**: Album-ready artwork suitable for commercial use

## Development

### Running Tests
```bash
# Backend tests
cd backend && python -m pytest

# Frontend tests
cd frontend && npm test
```

### API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

MIT License - see LICENSE file for details
