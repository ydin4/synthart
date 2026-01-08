# Feature: Implement Frontend Components for Audio-to-Art Generation

The following plan should be complete, but its important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils types and models. Import from the right files etc.

## Feature Description

Build a complete React TypeScript frontend that integrates with the existing SynthArt backend to provide users with an intuitive interface for uploading audio files, viewing processing progress, and displaying generated album cover art. The frontend will include drag-and-drop file upload, real-time progress tracking, and an image gallery with download functionality.

## User Story

As a musician or music enthusiast
I want to upload my audio file and optionally add lyrics through a web interface
So that I can generate AI-powered album cover art and download the results

## Problem Statement

The current frontend only has a basic health check display. Users need a complete interface to:
- Upload audio files with drag-and-drop functionality
- Input optional lyrics for enhanced generation
- Monitor processing progress through the 6-stage pipeline
- View and download generated cover art variations
- Handle errors gracefully with clear feedback

## Solution Statement

Implement a modern React TypeScript frontend with:
- File upload component with drag-and-drop and validation
- Progress indicator showing pipeline stages
- Image gallery displaying generated variations
- Download functionality for cover art
- Error handling and loading states
- Responsive design with Tailwind CSS

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: Medium
**Primary Systems Affected**: Frontend (React), API Integration
**Dependencies**: TanStack Query, React hooks, File API, Blob API

---

## CONTEXT REFERENCES

### Relevant Codebase Files IMPORTANT: YOU MUST READ THESE FILES BEFORE IMPLEMENTING!

- `frontend/src/App.tsx` (lines 1-40) - Why: Current app structure and TanStack Query setup pattern
- `frontend/src/lib/api.ts` (lines 1-15) - Why: API client pattern and base URL configuration
- `frontend/src/types/index.ts` (lines 1-10) - Why: Existing type definitions pattern
- `frontend/package.json` (lines 1-30) - Why: Available dependencies and scripts
- `frontend/vite.config.ts` (lines 1-15) - Why: Proxy configuration for API calls
- `backend/app/models/creative_intent.py` (lines 1-30) - Why: Data structures for API responses
- `backend/app/models/audio.py` (lines 1-20) - Why: Audio file validation patterns

### New Files to Create

- `frontend/src/components/FileUpload.tsx` - Drag-and-drop file upload component
- `frontend/src/components/ProgressIndicator.tsx` - Multi-stage progress display
- `frontend/src/components/ImageGallery.tsx` - Generated art display and download
- `frontend/src/components/LyricsInput.tsx` - Optional lyrics text area
- `frontend/src/hooks/useFileUpload.ts` - File upload logic and validation
- `frontend/src/hooks/useImageDownload.ts` - Image download functionality
- `frontend/src/lib/fileUtils.ts` - File validation and processing utilities
- `frontend/src/types/api.ts` - API request/response type definitions

### Relevant Documentation YOU SHOULD READ THESE BEFORE IMPLEMENTING!

- [React Dropzone Documentation](https://react-dropzone.js.org/)
  - Specific section: Basic usage and TypeScript integration
  - Why: Industry standard for file upload components
- [TanStack Query Mutations](https://tanstack.com/query/latest/docs/framework/react/guides/mutations)
  - Specific section: File upload mutations and progress tracking
  - Why: Required for handling file upload state and progress
- [File API Documentation](https://developer.mozilla.org/en-US/docs/Web/API/File)
  - Specific section: File validation and reading
  - Why: Needed for client-side file validation
- [Blob API for Downloads](https://developer.mozilla.org/en-US/docs/Web/API/Blob)
  - Specific section: Creating download links
  - Why: Required for image download functionality

### Patterns to Follow

**Component Structure Pattern:**
```typescript
// From existing App.tsx
interface ComponentProps {
  // Props definition
}

function Component({ prop }: ComponentProps) {
  const { data, isLoading, error } = useQuery({
    queryKey: ['key'],
    queryFn: apiFunction,
  })
  
  return (
    <div className="tailwind-classes">
      {/* JSX content */}
    </div>
  )
}
```

**API Client Pattern:**
```typescript
// From existing api.ts
const API_BASE_URL = 'http://localhost:8000/api'

export async function apiFunction(): Promise<ResponseType> {
  const response = await fetch(`${API_BASE_URL}/endpoint`)
  
  if (!response.ok) {
    throw new Error(`Operation failed: ${response.status}`)
  }
  
  return response.json()
}
```

**Type Definition Pattern:**
```typescript
// From existing types/index.ts
export interface ResponseType {
  field: string
  optional?: number
}
```

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation

Set up core types, utilities, and API client extensions to support file upload and image generation workflows.

**Tasks:**
- Define TypeScript interfaces for all API requests/responses
- Create file validation utilities with size/type checking
- Extend API client with file upload and generation endpoints
- Set up custom hooks for file operations

### Phase 2: Core Components

Implement the main UI components for file upload, progress tracking, and image display.

**Tasks:**
- Build drag-and-drop file upload component with validation
- Create multi-stage progress indicator component
- Implement image gallery with preview and download
- Add optional lyrics input component

### Phase 3: Integration

Connect components with API endpoints and implement state management for the complete user workflow.

**Tasks:**
- Integrate file upload with backend processing
- Implement progress tracking through pipeline stages
- Connect image gallery to generation results
- Add error handling and loading states

### Phase 4: Testing & Validation

Ensure all components work correctly with proper error handling and user feedback.

**Tasks:**
- Test file upload with various audio formats
- Validate progress tracking and error states
- Test image download functionality
- Verify responsive design and accessibility

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### CREATE frontend/src/types/api.ts

- **IMPLEMENT**: Complete TypeScript interfaces for all API interactions
- **PATTERN**: Follow existing types/index.ts structure
- **IMPORTS**: No external imports needed
- **GOTCHA**: Match backend Pydantic models exactly for type safety
- **VALIDATE**: `cd frontend && npm run build` (should compile without errors)

### CREATE frontend/src/lib/fileUtils.ts

- **IMPLEMENT**: File validation utilities (size, type, duration checking)
- **PATTERN**: Pure functions with clear error messages
- **IMPORTS**: No external dependencies
- **GOTCHA**: Audio duration detection requires File API, may not work in all browsers
- **VALIDATE**: `cd frontend && npm run build`

### UPDATE frontend/src/lib/api.ts

- **IMPLEMENT**: Add file upload and generation API functions
- **PATTERN**: Mirror existing healthCheck function structure
- **IMPORTS**: Import new types from api.ts
- **GOTCHA**: Use FormData for file uploads, handle multipart/form-data correctly
- **VALIDATE**: `cd frontend && npm run build`

### CREATE frontend/src/hooks/useFileUpload.ts

- **IMPLEMENT**: Custom hook for file upload state and validation
- **PATTERN**: Use TanStack Query useMutation for file operations
- **IMPORTS**: Import from @tanstack/react-query, fileUtils, api
- **GOTCHA**: Handle file validation before upload, clear state on new uploads
- **VALIDATE**: `cd frontend && npm run build`

### CREATE frontend/src/hooks/useImageDownload.ts

- **IMPLEMENT**: Custom hook for downloading base64 images as files
- **PATTERN**: Use Blob API and URL.createObjectURL pattern
- **IMPORTS**: React hooks only
- **GOTCHA**: Clean up object URLs to prevent memory leaks
- **VALIDATE**: `cd frontend && npm run build`

### CREATE frontend/src/components/FileUpload.tsx

- **IMPLEMENT**: Drag-and-drop file upload component with validation feedback
- **PATTERN**: Follow App.tsx component structure and Tailwind classes
- **IMPORTS**: React, useFileUpload hook, fileUtils
- **GOTCHA**: Handle both drag-and-drop and click-to-upload, show file preview
- **VALIDATE**: `cd frontend && npm run dev` (component should render without errors)

### CREATE frontend/src/components/LyricsInput.tsx

- **IMPLEMENT**: Optional textarea for lyrics input with character limit
- **PATTERN**: Controlled component with validation feedback
- **IMPORTS**: React hooks only
- **GOTCHA**: Debounce input to avoid excessive re-renders
- **VALIDATE**: `cd frontend && npm run dev`

### CREATE frontend/src/components/ProgressIndicator.tsx

- **IMPLEMENT**: Multi-stage progress display showing pipeline stages
- **PATTERN**: Use Tailwind for progress bars and stage indicators
- **IMPORTS**: React only
- **GOTCHA**: Handle both active processing and error states visually
- **VALIDATE**: `cd frontend && npm run dev`

### CREATE frontend/src/components/ImageGallery.tsx

- **IMPLEMENT**: Grid display of generated images with download buttons
- **PATTERN**: Responsive grid with Tailwind, use useImageDownload hook
- **IMPORTS**: React, useImageDownload hook
- **GOTCHA**: Handle base64 image display and provide meaningful filenames
- **VALIDATE**: `cd frontend && npm run dev`

### UPDATE frontend/src/App.tsx

- **IMPLEMENT**: Replace health check with complete upload workflow
- **PATTERN**: Keep existing TanStack Query setup, add new components
- **IMPORTS**: Import all new components and hooks
- **GOTCHA**: Manage state flow between upload, processing, and results
- **VALIDATE**: `cd frontend && npm run dev` (full app should work)

### UPDATE frontend/src/types/index.ts

- **IMPLEMENT**: Re-export types from api.ts for convenience
- **PATTERN**: Simple re-export statements
- **IMPORTS**: Export from ./api
- **GOTCHA**: Avoid circular imports
- **VALIDATE**: `cd frontend && npm run build`

---

## TESTING STRATEGY

### Unit Tests

Test individual components and hooks in isolation using React Testing Library patterns.

Design unit tests with fixtures and assertions following existing testing approaches:
- FileUpload component with mock file drops
- ProgressIndicator with different stage states
- ImageGallery with mock image data
- Custom hooks with mock API responses

### Integration Tests

Test complete user workflows from file upload to image download.

### Edge Cases

- Invalid file types (non-audio files)
- Files exceeding size limits (>20MB)
- Network failures during upload
- Malformed API responses
- Empty or corrupted audio files
- Base64 image decoding failures

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: Syntax & Style

```bash
cd frontend && npm run lint
cd frontend && npm run build
```

### Level 2: Unit Tests

```bash
cd frontend && npm test
```

### Level 3: Integration Tests

```bash
cd frontend && npm run dev
# Manual testing: upload audio file, verify processing, download images
```

### Level 4: Manual Validation

**File Upload Testing:**
```bash
# Test with various audio formats
curl -X POST http://localhost:8000/api/health
# Verify backend is running before frontend testing
```

**Cross-browser Testing:**
- Test drag-and-drop in Chrome, Firefox, Safari
- Verify file download works in all browsers
- Check responsive design on mobile devices

### Level 5: Additional Validation (Optional)

```bash
# Check bundle size
cd frontend && npm run build && ls -la dist/
# Verify no console errors in browser dev tools
```

---

## ACCEPTANCE CRITERIA

- [ ] Users can drag-and-drop audio files (MP3, WAV, FLAC, OGG, AAC) for upload
- [ ] File validation prevents invalid files with clear error messages
- [ ] Optional lyrics input accepts text with reasonable character limits
- [ ] Progress indicator shows all 6 pipeline stages with current status
- [ ] Generated images display in a responsive grid layout
- [ ] Users can download individual images with meaningful filenames
- [ ] Error states provide clear feedback for all failure scenarios
- [ ] Loading states prevent user confusion during processing
- [ ] All validation commands pass with zero errors
- [ ] Component renders correctly on desktop and mobile devices
- [ ] No console errors or warnings in browser dev tools
- [ ] TypeScript compilation succeeds without errors
- [ ] File uploads work with backend API integration

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in order
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] Full test suite passes (unit + integration)
- [ ] No linting or type checking errors
- [ ] Manual testing confirms feature works
- [ ] Acceptance criteria all met
- [ ] Code reviewed for quality and maintainability

---

## NOTES

**Design Decisions:**
- Using native File API instead of external libraries for better control
- TanStack Query for consistent state management with existing patterns
- Tailwind CSS for styling consistency with current setup
- Base64 image handling for simplicity in MVP (can optimize later)

**Trade-offs:**
- Client-side file validation may not catch all edge cases
- Base64 images increase memory usage but simplify backend integration
- No real-time progress updates from backend (polling-based instead)

**Future Enhancements:**
- WebSocket integration for real-time progress updates
- Image optimization and thumbnail generation
- Batch processing for multiple files
- Advanced error recovery and retry mechanisms