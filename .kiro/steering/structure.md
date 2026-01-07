# Project Structure

## Directory Layout
```
SynthArt/
├── frontend/                    # React + TypeScript frontend
│   ├── src/
│   │   ├── components/         # UI components (upload, progress, gallery)
│   │   ├── hooks/             # Custom React hooks
│   │   ├── lib/               # Utilities and API client
│   │   ├── routes/            # TanStack Router pages
│   │   └── types/             # TypeScript type definitions
│   ├── public/                # Static assets
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
├── backend/                     # Python FastAPI backend
│   ├── app/
│   │   ├── api/               # API endpoints
│   │   ├── core/              # Core business logic
│   │   │   ├── audio/         # Audio processing pipeline
│   │   │   ├── color/         # Synesthesia color mapping
│   │   │   ├── nlp/           # Lyrics analysis
│   │   │   └── prompt/        # Image prompt generation
│   │   ├── models/            # Pydantic models
│   │   └── utils/             # Shared utilities
│   ├── tests/                 # Test suite
│   ├── requirements.txt
│   └── pyproject.toml
├── shared/                      # Shared types and schemas
├── docs/                       # Documentation
├── .kiro/                      # Kiro CLI configuration
└── README.md
```

## File Naming Conventions
- **Python**: snake_case for files and functions
- **TypeScript**: kebab-case for files, camelCase for functions
- **Components**: PascalCase for React components
- **Constants**: UPPER_SNAKE_CASE
- **Types**: PascalCase with descriptive suffixes (AudioFeatures, ColorPalette)

## Module Organization

### Backend Core Modules
- **audio/**: LibROSA, Essentia, Spleeter processing
- **color/**: Synesthesia mapping and palette generation
- **nlp/**: Lyrics analysis and emotion detection
- **prompt/**: Visual prompt construction and refinement
- **models/**: Request/response schemas and data models

### Frontend Components
- **Upload**: File drag-and-drop with validation
- **Progress**: Multi-stage progress indicator
- **Gallery**: Image grid with preview and download
- **Controls**: Optional lyrics input and generation options

## Configuration Files
- **Frontend**: `vite.config.ts`, `tsconfig.json`, `tailwind.config.js`
- **Backend**: `pyproject.toml`, `requirements.txt`, `.env`
- **Development**: `docker-compose.yml`, `.pre-commit-config.yaml`
- **Kiro CLI**: `.kiro/steering/`, `.kiro/prompts/`

## Documentation Structure
- **README.md**: Project overview and setup instructions
- **API.md**: Backend API documentation
- **ARCHITECTURE.md**: Technical architecture details
- **DEVLOG.md**: Development timeline and decisions

## Asset Organization
- **Audio Samples**: `tests/fixtures/audio/` for testing
- **Generated Images**: Temporary storage, not committed
- **UI Assets**: `frontend/public/` for icons and static images
- **Color Palettes**: `backend/app/core/color/palettes/`

## Build Artifacts
- **Frontend**: `frontend/dist/` (Vite build output)
- **Backend**: `backend/dist/` (Python package)
- **Docker**: Container images for deployment
- **Tests**: Coverage reports in `htmlcov/`

## Environment-Specific Files
- **Development**: `.env.development`, `docker-compose.dev.yml`
- **Testing**: `.env.test`, test configuration files
- **Production**: `.env.production` (not committed)
- **CI/CD**: `.github/workflows/` for automated testing
