#!/usr/bin/env bash
# run.sh — Start both the FastAPI backend and Streamlit frontend
# Usage: bash run.sh

set -e

# ── Check .env ─────────────────────────────────────────────────────────────
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
    echo "✏️  Edit .env and add your GROQ_API_KEY, then re-run this script."
    exit 1
fi

# ── Install dependencies ───────────────────────────────────────────────────
echo "📦 Installing dependencies..."
pip install -r requirements.txt -q

# ── Start FastAPI backend in background ────────────────────────────────────
echo "🚀 Starting FastAPI backend on http://localhost:8000 ..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
sleep 2

# ── Start Streamlit frontend ───────────────────────────────────────────────
echo "🎨 Starting Streamlit frontend on http://localhost:8501 ..."
streamlit run app/frontend/ui.py --server.port 8501

# ── Cleanup on exit ────────────────────────────────────────────────────────
trap "kill $BACKEND_PID 2>/dev/null" EXIT
