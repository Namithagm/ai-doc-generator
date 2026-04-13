# ⚡ AI Auto Documentation Generator

> **Generate complete, professional developer documentation for any codebase in seconds — powered by Groq AI (llama-3.3-70b-versatile)**

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔍 **Smart Scanner** | Parses `.py`, `.js`, `.ts`, `.html`, `.css`, `.json` files |
| 🤖 **AI Documentation** | Uses Groq `llama-3.3-70b-versatile` for all generation |
| 📡 **API Detection** | Auto-detects FastAPI, Flask, Express routes |
| 🏗️ **Architecture Explain** | Explains design patterns and component relationships |
| 📦 **ZIP Upload** | Upload project ZIPs directly from the browser |
| 📄 **Markdown Export** | Downloads `README.md` and `docs.md` |
| 👁️ **Auto-Watch Mode** | Re-generates docs when code changes (bonus) |
| 📊 **Analytics Panel** | Files, APIs, languages, complexity score |

---

## 🗂️ Project Structure

```
ai-doc-generator/
├── app/
│   ├── main.py                    # FastAPI app + all endpoints
│   ├── services/
│   │   ├── ai_engine.py           # All Groq API calls + orchestration
│   │   ├── parser.py              # File scanner + AST/regex analysis
│   │   ├── analyzer.py            # Analytics + complexity scoring
│   │   ├── markdown_generator.py  # Markdown/docs.md generation
│   │   └── watcher.py             # Auto-watch mode (bonus)
│   ├── utils/
│   │   └── prompts.py             # All AI prompt templates
│   └── frontend/
│       └── ui.py                  # Streamlit premium dark UI
├── uploads/                       # Extracted ZIP uploads land here
├── output/                        # README.md, docs.md, JSON saved here
├── .env.example                   # Environment variable template
├── requirements.txt
└── run.sh                         # One-command launcher
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone <your-repo>
cd ai-doc-generator
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

Get your free Groq API key at: https://console.groq.com

### 3. Run

```bash
bash run.sh
```

Or manually in two terminals:

```bash
# Terminal 1 — Backend
uvicorn app.main:app --reload --port 8000

# Terminal 2 — Frontend
streamlit run app/frontend/ui.py
```

Open **http://localhost:8501** in your browser.

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/upload-zip` | Upload and extract a ZIP project |
| `POST` | `/scan-project` | Scan folder structure (no AI) |
| `POST` | `/generate-docs` | Full AI documentation pipeline |
| `GET` | `/download-readme` | Download latest README.md |
| `GET` | `/download-docs` | Download latest docs.md |

Interactive API docs: http://127.0.0.1:8000/docs

---

## 🤖 AI Pipeline

```
Project Folder
      │
      ▼
[parser.py] ─── File tree, imports, routes, code samples
      │
      ▼
[ai_engine.py] calls Groq API 8 times:
  1. Project Overview
  2. Tech Stack detection
  3. Folder Structure explanation
  4. API Documentation
  5. Architecture explanation
  6. Setup Instructions
  7. Improvement Suggestions
  8. README.md generation
      │
      ▼
[markdown_generator.py] ─── README.md + docs.md + JSON
```

---

## 👁️ Auto-Watch Mode (Bonus)

Monitor your project and auto-regenerate docs on every save:

```bash
python -m app.services.watcher /path/to/your/project
```

---

## 📊 Output Format

```json
{
  "project_overview": "...",
  "tech_stack": ["Python", "FastAPI", ...],
  "folder_structure": [{"path": "...", "purpose": "..."}],
  "api_docs": [{"method": "POST", "path": "/users", ...}],
  "architecture": "...",
  "setup_instructions": ["...", "..."],
  "improvements": ["...", "..."],
  "markdown_output": "# Full README markdown..."
}
```

---

## 🛠️ Tech Stack

- **Backend**: Python · FastAPI · Uvicorn
- **Frontend**: Streamlit (dark SaaS theme)
- **AI**: Groq API · llama-3.3-70b-versatile
- **Parsing**: `ast` · `pathlib` · `re` · `os`
- **Storage**: Local Markdown / JSON files
- **Bonus**: Watchdog file monitoring
