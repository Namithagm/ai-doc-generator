#!/usr/bin/env bash
# run.sh — Start both the FastAPI backend and Streamlit frontend.
# Usage: bash run.sh

set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ⚡  AI Auto Documentation Generator"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check for .env
if [ ! -f .env ]; then
  echo "⚠  .env not found — copying from .env.example"
  cp .env.example .env
  echo "   Edit .env and add your GROQ_API_KEY, then re-run."
  exit 1
fi

# Install dependencies if needed
if ! python -c "import fastapi" 2>/dev/null; then
  echo "📦 Installing dependencies..."
  pip install -r requirements.txt -q
fi

echo "🚀 Starting FastAPI backend on http://127.0.0.1:8000"
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload &
BACKEND_PID=$!

sleep 2

echo "🎨 Starting Streamlit UI on http://localhost:8501"
streamlit run app/frontend/ui.py &
FRONTEND_PID=$!

echo ""
echo "✓ Both services are running!"
echo "  Backend API:  http://127.0.0.1:8000/docs"
echo "  Frontend UI:  http://localhost:8501"
echo ""
echo "  Press Ctrl+C to stop both."

# Wait and clean up on exit
trap "echo ''; echo 'Shutting down...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT
wait
