# Feature: Initial Project Setup - Frontend, Backend & Basic Connectivity

The following plan should be complete, but its important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils types and models. Import from the right files etc.

## Feature Description

Set up the foundational project structure for SynthArt with a working React frontend, FastAPI backend, and basic connectivity between them. This includes initial folder structure, basic routing, a simple health check endpoint, and verification that all components can communicate.

## User Story

As a developer
I want to have a working full-stack foundation for SynthArt
So that I can build features on a solid, tested foundation with confirmed frontend-backend connectivity

## Problem Statement

Currently, SynthArt exists only as documentation and steering files. We need a working codebase foundation with proper project structure, build tools, and basic connectivity to start implementing the audio processing features.

## Solution Statement

Create a minimal but complete full-stack setup with React/TypeScript frontend using Vite, FastAPI backend with Python, and basic API connectivity. Include development tooling, basic routing, and a simple test endpoint to verify everything works together.

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: Medium
**Primary Systems Affected**: Entire project foundation
**Dependencies**: Node.js, Python 3.11+, npm/yarn, pip

---

## CONTEXT REFERENCES

### Relevant Codebase Files IMPORTANT: YOU MUST READ THESE FILES BEFORE IMPLEMENTING!

- `PRD.md` - Complete product requirements and tech stack specifications
- `.kiro/steering/tech.md` - Technical architecture and exact technology choices
- `.kiro/steering/structure.md` - Detailed project structure requirements
- `.kiro/steering/product.md` - Product context and user requirements

### New Files to Create

**Frontend Structure:**
- `frontend/package.json` - React/TypeScript project configuration
- `frontend/vite.config.ts` - Vite build configuration
- `frontend/tsconfig.json` - TypeScript configuration
- `frontend/tailwind.config.js` - Tailwind CSS configuration
- `frontend/src/main.tsx` - React application entry point
- `frontend/src/App.tsx` - Main application component
- `frontend/src/lib/api.ts` - API client for backend communication
- `frontend/src/types/index.ts` - TypeScript type definitions

**Backend Structure:**
- `backend/app/main.py` - FastAPI application entry point
- `backend/app/api/health.py` - Health check endpoint
- `backend/app/models/base.py` - Base Pydantic models
- `backend/requirements.txt` - Python dependencies
- `backend/pyproject.toml` - Python project configuration

**Root Files:**
- `docker-compose.yml` - Development environment setup
- `.env.example` - Environment variables template
- `.gitignore` - Git ignore patterns

### Relevant Documentation YOU SHOULD READ THESE BEFORE IMPLEMENTING!

- [FastAPI Documentation](https://fastapi.tiangolo.com/tutorial/first-steps/)
  - Specific section: First Steps and Path Operations
  - Why: Required for basic API setup patterns
- [Vite React TypeScript Guide](https://vitejs.dev/guide/features.html#typescript)
  - Specific section: TypeScript setup
  - Why: Shows proper Vite + React + TypeScript configuration
- [TanStack Query Documentation](https://tanstack.com/query/latest/docs/framework/react/quick-start)
  - Specific section: Quick Start
  - Why: Required for API state management setup

### Patterns to Follow

**Project Structure Pattern:**
- Separate frontend/ and backend/ directories
- Clear separation of concerns within each
- Shared types in appropriate locations

**API Pattern:**
- RESTful endpoints with proper HTTP methods
- Consistent JSON responses
- CORS configuration for development

**Frontend Pattern:**
- TypeScript strict mode
- Component-based architecture
- Centralized API client

---

## IMPLEMENTATION PLAN

### Phase 1: Backend Foundation

Set up FastAPI backend with basic structure and health endpoint.

**Tasks:**
- Create backend directory structure
- Configure Python dependencies and project settings
- Implement basic FastAPI application with CORS
- Add health check endpoint

### Phase 2: Frontend Foundation

Set up React/TypeScript frontend with Vite and basic routing.

**Tasks:**
- Create frontend directory structure
- Configure Vite, TypeScript, and Tailwind
- Implement basic React application
- Add API client for backend communication

### Phase 3: Integration & Connectivity

Connect frontend and backend with working API calls.

**Tasks:**
- Configure CORS for cross-origin requests
- Implement API connectivity test
- Add development environment setup
- Verify end-to-end connectivity

### Phase 4: Development Tooling

Add development tools and validation.

**Tasks:**
- Configure development environment
- Add basic testing setup
- Create development scripts
- Document setup process

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### CREATE backend/requirements.txt

- **IMPLEMENT**: Python dependencies for FastAPI, CORS, and development
- **PATTERN**: Standard Python requirements format
- **IMPORTS**: fastapi, uvicorn, python-multipart, python-dotenv
- **VALIDATE**: `pip install -r backend/requirements.txt`

### CREATE backend/pyproject.toml

- **IMPLEMENT**: Python project configuration with build system
- **PATTERN**: Modern Python project structure
- **IMPORTS**: Standard pyproject.toml format
- **VALIDATE**: `python -m pip install -e backend/`

### CREATE backend/app/__init__.py

- **IMPLEMENT**: Empty init file for Python package
- **PATTERN**: Standard Python package structure
- **VALIDATE**: `python -c "import backend.app"`

### CREATE backend/app/main.py

- **IMPLEMENT**: FastAPI application with CORS middleware
- **PATTERN**: FastAPI application factory pattern
- **IMPORTS**: FastAPI, CORSMiddleware from fastapi.middleware.cors
- **GOTCHA**: Configure CORS origins for development (localhost:5173)
- **VALIDATE**: `cd backend && python -m uvicorn app.main:app --reload --port 8000`

### CREATE backend/app/api/__init__.py

- **IMPLEMENT**: Empty init file for API package
- **PATTERN**: Standard Python package structure
- **VALIDATE**: `python -c "import backend.app.api"`

### CREATE backend/app/api/health.py

- **IMPLEMENT**: Health check router with GET endpoint
- **PATTERN**: FastAPI APIRouter pattern
- **IMPORTS**: APIRouter from fastapi
- **VALIDATE**: `curl http://localhost:8000/health`

### CREATE backend/app/models/__init__.py

- **IMPLEMENT**: Empty init file for models package
- **PATTERN**: Standard Python package structure
- **VALIDATE**: `python -c "import backend.app.models"`

### CREATE backend/app/models/base.py

- **IMPLEMENT**: Base Pydantic models and common types
- **PATTERN**: Pydantic BaseModel inheritance
- **IMPORTS**: BaseModel from pydantic
- **VALIDATE**: `python -c "from backend.app.models.base import *"`

### CREATE frontend/package.json

- **IMPLEMENT**: React/TypeScript project with Vite and required dependencies
- **PATTERN**: Standard npm package.json structure
- **IMPORTS**: react, typescript, vite, tailwindcss, @tanstack/react-query
- **VALIDATE**: `cd frontend && npm install`

### CREATE frontend/vite.config.ts

- **IMPLEMENT**: Vite configuration for React with TypeScript
- **PATTERN**: Standard Vite React configuration
- **IMPORTS**: @vitejs/plugin-react
- **GOTCHA**: Configure proxy for backend API calls
- **VALIDATE**: `cd frontend && npm run build`

### CREATE frontend/tsconfig.json

- **IMPLEMENT**: TypeScript configuration with strict mode
- **PATTERN**: React TypeScript strict configuration
- **IMPORTS**: Standard TypeScript compiler options
- **VALIDATE**: `cd frontend && npx tsc --noEmit`

### CREATE frontend/tailwind.config.js

- **IMPLEMENT**: Tailwind CSS configuration
- **PATTERN**: Standard Tailwind configuration
- **IMPORTS**: Tailwind CSS defaults
- **VALIDATE**: `cd frontend && npx tailwindcss -i src/index.css -o dist/output.css`

### CREATE frontend/src/index.css

- **IMPLEMENT**: Tailwind CSS imports and base styles
- **PATTERN**: Standard Tailwind CSS setup
- **IMPORTS**: @tailwind directives
- **VALIDATE**: Visual inspection after build

### CREATE frontend/src/main.tsx

- **IMPLEMENT**: React application entry point with QueryClient
- **PATTERN**: React 18 createRoot pattern
- **IMPORTS**: React, ReactDOM, QueryClient, QueryClientProvider
- **VALIDATE**: `cd frontend && npm run dev`

### CREATE frontend/src/App.tsx

- **IMPLEMENT**: Main application component with basic layout
- **PATTERN**: Functional React component with TypeScript
- **IMPORTS**: React hooks, API client
- **VALIDATE**: Visual inspection in browser

### CREATE frontend/src/lib/api.ts

- **IMPLEMENT**: API client with health check function
- **PATTERN**: Centralized API client pattern
- **IMPORTS**: fetch API or axios
- **GOTCHA**: Handle CORS and base URL configuration
- **VALIDATE**: `curl http://localhost:5173` and check network tab

### CREATE frontend/src/types/index.ts

- **IMPLEMENT**: TypeScript type definitions for API responses
- **PATTERN**: Centralized type definitions
- **IMPORTS**: Standard TypeScript types
- **VALIDATE**: `cd frontend && npx tsc --noEmit`

### CREATE docker-compose.yml

- **IMPLEMENT**: Development environment with frontend and backend services
- **PATTERN**: Multi-service Docker Compose
- **IMPORTS**: Standard Docker Compose v3 format
- **VALIDATE**: `docker-compose up -d`

### CREATE .env.example

- **IMPLEMENT**: Environment variables template
- **PATTERN**: Standard .env format
- **IMPORTS**: Common environment variables
- **VALIDATE**: Copy to .env and verify loading

### UPDATE .gitignore

- **IMPLEMENT**: Add node_modules, __pycache__, .env, dist directories
- **PATTERN**: Standard gitignore for Python/Node.js projects
- **VALIDATE**: `git status` should not show ignored files

### CREATE README.md

- **IMPLEMENT**: Update with setup instructions and development commands
- **PATTERN**: Standard project README structure
- **IMPORTS**: Setup, development, and API documentation
- **VALIDATE**: Follow README instructions on fresh clone

---

## TESTING STRATEGY

### Unit Tests

Not required for initial setup, but structure should support future testing.

### Integration Tests

Basic connectivity test between frontend and backend via health endpoint.

### Manual Validation

- Frontend loads at http://localhost:5173
- Backend responds at http://localhost:8000
- Health endpoint returns 200 OK
- Frontend can call backend API successfully

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: Syntax & Style

```bash
# Backend validation
cd backend && python -m py_compile app/main.py
cd backend && python -c "import app.main"

# Frontend validation
cd frontend && npx tsc --noEmit
cd frontend && npm run build
```

### Level 2: Service Startup

```bash
# Backend startup
cd backend && python -m uvicorn app.main:app --reload --port 8000 &
sleep 3
curl -f http://localhost:8000/health
pkill -f uvicorn

# Frontend startup
cd frontend && npm run dev &
sleep 5
curl -f http://localhost:5173
pkill -f vite
```

### Level 3: Integration Tests

```bash
# Full stack integration
docker-compose up -d
sleep 10
curl -f http://localhost:8000/health
curl -f http://localhost:5173
docker-compose down
```

### Level 4: Manual Validation

1. Start backend: `cd backend && python -m uvicorn app.main:app --reload`
2. Start frontend: `cd frontend && npm run dev`
3. Open http://localhost:5173 in browser
4. Verify frontend loads without errors
5. Check browser network tab for successful API calls
6. Verify health endpoint returns JSON response

---

## ACCEPTANCE CRITERIA

- [ ] Backend FastAPI server starts without errors on port 8000
- [ ] Frontend React app starts without errors on port 5173
- [ ] Health endpoint returns 200 OK with JSON response
- [ ] Frontend can successfully call backend API
- [ ] CORS is properly configured for development
- [ ] TypeScript compilation passes without errors
- [ ] All validation commands pass with zero errors
- [ ] Docker Compose setup works for development
- [ ] Project structure matches PRD specifications
- [ ] README contains clear setup instructions

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in order
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] Full stack runs without errors
- [ ] API connectivity confirmed
- [ ] No TypeScript or Python syntax errors
- [ ] Docker Compose environment works
- [ ] Documentation updated with setup instructions
- [ ] Git ignore properly configured

---

## NOTES

This setup creates the minimal foundation for SynthArt development. The structure follows the PRD specifications exactly and provides a solid base for implementing the audio processing pipeline, file upload functionality, and image generation features.

Key architectural decisions:
- Separate frontend/backend directories for clear separation
- FastAPI with CORS for API development
- Vite for fast frontend development
- TanStack Query for API state management
- Docker Compose for consistent development environment

The health endpoint serves as both a connectivity test and a template for future API endpoints.
