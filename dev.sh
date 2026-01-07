#!/bin/bash

# SynthArt Development Scripts

case "$1" in
  "backend")
    echo "Starting SynthArt backend..."
    cd backend
    source venv/bin/activate
    python3 -m uvicorn app.main:app --reload --port 8000
    ;;
  "frontend")
    echo "Starting SynthArt frontend..."
    cd frontend
    npm run dev
    ;;
  "install")
    echo "Installing dependencies..."
    echo "Installing backend dependencies..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ..
    echo "Installing frontend dependencies..."
    cd frontend
    npm install
    cd ..
    echo "✅ All dependencies installed!"
    ;;
  "test")
    echo "Running tests..."
    echo "Testing backend..."
    cd backend
    source venv/bin/activate
    python3 -c "import app.main; print('✅ Backend imports successfully')"
    cd ..
    echo "Testing frontend..."
    cd frontend
    npx tsc --noEmit && echo "✅ Frontend TypeScript compilation successful"
    cd ..
    ;;
  *)
    echo "SynthArt Development Helper"
    echo ""
    echo "Usage: ./dev.sh [command]"
    echo ""
    echo "Commands:"
    echo "  backend   - Start the FastAPI backend server"
    echo "  frontend  - Start the React frontend development server"
    echo "  install   - Install all dependencies"
    echo "  test      - Run basic validation tests"
    echo ""
    echo "Manual setup:"
    echo "  Backend:  cd backend && source venv/bin/activate && python3 -m uvicorn app.main:app --reload"
    echo "  Frontend: cd frontend && npm run dev"
    ;;
esac
