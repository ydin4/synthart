# Technical Architecture

## Technology Stack

### Frontend
- **React + TypeScript**: Modern UI with type safety
- **Vite**: Fast build tool and dev server
- **TanStack Router**: Type-safe routing
- **TanStack Query**: Server state management
- **shadcn/ui**: Accessible component library
- **Tailwind CSS**: Utility-first styling

### Backend
- **Python 3.11+**: Core backend language
- **FastAPI**: High-performance async API framework
- **Uvicorn**: ASGI server for local development

### Audio Processing
- **FFmpeg**: Audio format conversion and normalization
- **LibROSA**: Low-level audio feature extraction
- **Essentia**: High-level music information retrieval
- **Spleeter**: AI-powered source separation (4-stem model)
- **musicnn**: Pretrained music tagging models

### NLP & Lyrics Analysis
- **Hugging Face Transformers**: Emotion classification models
- **sentence-transformers**: Semantic text embeddings
- **spaCy**: Natural language processing pipeline

### Color & Visual Processing
- **colour (python-colour)**: Color space conversions and analysis
- **palettable**: Curated color palettes

### AI Integration
- **OpenAI Python SDK**: Image generation API
- **OpenAI Text Models**: Prompt refinement

## Architecture Overview

### Processing Pipeline
1. **Input Validation**: File type, size, duration validation
2. **Audio Normalization**: FFmpeg conversion to standard format
3. **Feature Extraction**: Parallel analysis using LibROSA, Essentia, Spleeter
4. **Creative Intent Synthesis**: Unified feature representation
5. **Color Mapping**: Synesthesia-inspired palette generation
6. **Prompt Generation**: Structured visual prompt creation
7. **Image Generation**: OpenAI API with variations

### API Design
- **Single Endpoint**: `POST /generate` with multipart form data
- **Async Processing**: Non-blocking audio analysis
- **Deterministic Output**: Seeded randomness for consistency

## Development Environment
- **Python 3.11+** with virtual environment
- **Node.js 18+** for frontend development
- **FFmpeg** system dependency
- **Pre-commit hooks** for code quality
- **pytest** for testing

## Code Standards
- **Python**: Black formatting, isort imports, mypy type checking
- **TypeScript**: Strict mode, ESLint, Prettier
- **API**: OpenAPI/Swagger documentation
- **Git**: Conventional commits, feature branches

## Testing Strategy
- **Unit Tests**: Individual pipeline components
- **Integration Tests**: Full audio processing pipeline
- **Golden Tests**: Deterministic output validation
- **Frontend Tests**: Component and user interaction testing
- **API Tests**: Endpoint validation with sample audio

## Deployment Process
- **Local Development**: Docker Compose for full stack
- **Environment Variables**: Configuration management
- **Build Process**: Vite for frontend, Python packaging for backend

## Performance Requirements
- **File Size Limit**: 20MB maximum upload
- **Duration Limit**: 4 minutes maximum audio length
- **Processing Time**: Target <60 seconds end-to-end
- **Memory Usage**: Efficient audio processing with cleanup

## Security Considerations
- **Input Validation**: File type and size restrictions
- **API Rate Limiting**: Prevent abuse
- **Error Handling**: No sensitive information in responses
- **File Cleanup**: Temporary file management
- **CORS Configuration**: Frontend-backend communication
