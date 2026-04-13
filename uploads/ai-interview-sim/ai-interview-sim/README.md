# 🏗️ AI System Design Interview Simulator

A production-grade platform for practising FAANG-style system design interviews with real-time AI evaluation, architecture diagram generation, scoring, and personalised improvement roadmaps — all powered by **Groq** (`llama-3.3-70b-versatile`).

---

## ✨ Features

| Feature | Details |
|---|---|
| **AI Question Generator** | Groq generates unique questions per difficulty |
| **Live Countdown Timer** | 15 / 25 / 40 min with auto-submit |
| **AI Evaluation Engine** | Strengths, weaknesses, missing concepts, bottlenecks |
| **5-Dimension Scoring** | Scalability · Correctness · Optimization · Reliability · Completeness |
| **Architecture Diagrams** | Graphviz DOT + Mermaid source generated automatically |
| **Improvement Roadmap** | Personalised next-step learning topics |
| **Scoreboard** | SQLite-backed leaderboard with score distribution chart |
| **History Tracker** | Browse all past sessions with full feedback |
| **Premium Dark UI** | Glassmorphism · animated timer · gradient accents |

---

## 🚀 Quick Start

### 1. Clone / download the project

```bash
git clone <repo-url>
cd ai-interview-sim
```

### 2. Get a free Groq API key

Sign up at https://console.groq.com and create an API key.

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env and set:  GROQ_API_KEY=gsk_...
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

**Terminal 1 — Backend:**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 — Frontend:**
```bash
streamlit run app/frontend/ui.py --server.port 8501
```

Or use the convenience script:
```bash
bash run.sh
```

Open **http://localhost:8501** in your browser.

---

## 📁 Project Structure

```
ai-interview-sim/
├── .env.example
├── requirements.txt
├── run.sh
└── app/
    ├── main.py                  # FastAPI app + all endpoints
    ├── database/
    │   └── db.py                # SQLite schema & helpers
    ├── services/
    │   ├── ai_engine.py         # Groq API client (all LLM calls)
    │   ├── evaluator.py         # Question gen + answer evaluation
    │   ├── diagram_generator.py # Graphviz DOT + Mermaid generation
    │   └── scoreboard.py        # Score grading + DB queries
    ├── utils/
    │   └── prompts.py           # All LLM prompt templates
    └── frontend/
        └── ui.py                # Streamlit premium dark UI
```

---

## 🔌 API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/generate-question` | Generate a question for the given difficulty |
| `POST` | `/submit-answer` | Evaluate answer, persist session, return results |
| `GET`  | `/scoreboard` | Top 20 sessions by score |
| `GET`  | `/history` | Last 50 sessions (newest first) |
| `GET`  | `/health` | Health check |

### POST /generate-question

```json
{ "difficulty": "Advanced" }
```

Response:
```json
{
  "question": "Design a real-time video streaming platform like YouTube",
  "difficulty": "Advanced",
  "timer_seconds": 2400
}
```

### POST /submit-answer

```json
{
  "question": "Design a URL Shortener",
  "difficulty": "Beginner",
  "user_answer": "I would use a hash function..."
}
```

Response includes: `total_score`, `grade`, `scores`, `evaluation`, `roadmap`, `diagram_dot`, `diagram_mermaid`.

---

## 🎨 Architecture Diagram

The backend generates both **Graphviz DOT** and **Mermaid** sources for every evaluated answer.

**Render Graphviz locally** (requires graphviz CLI):
```bash
# Install graphviz
# macOS:   brew install graphviz
# Ubuntu:  sudo apt install graphviz

dot -Tpng architecture.dot -o architecture.png
```

**Render Mermaid online:**
Paste the Mermaid source at https://mermaid.live

---

## 🗄️ Database Schema

```sql
CREATE TABLE sessions (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    question            TEXT    NOT NULL,
    difficulty          TEXT    NOT NULL,
    user_answer         TEXT    NOT NULL,
    score               INTEGER NOT NULL DEFAULT 0,
    score_scalability   INTEGER DEFAULT 0,
    score_correctness   INTEGER DEFAULT 0,
    score_optimization  INTEGER DEFAULT 0,
    score_reliability   INTEGER DEFAULT 0,
    score_completeness  INTEGER DEFAULT 0,
    strengths           TEXT,
    weaknesses          TEXT,
    missing_concepts    TEXT,
    bottlenecks         TEXT,
    improvements        TEXT,
    roadmap             TEXT,
    diagram_dot         TEXT,
    created_at          TEXT    NOT NULL
);
```

---

## 🔧 Scoring Rubric

Each of 5 dimensions is scored 0–20 (total = 100):

| Dimension | What's evaluated |
|---|---|
| **Scalability** | Can it handle 10×, 100× traffic growth? |
| **Correctness** | Does it actually solve the problem? |
| **Optimization** | Latency, throughput, cost efficiency |
| **Reliability** | Fault tolerance, replication, failover |
| **Completeness** | All major components addressed |

| Score | Grade |
|---|---|
| 90–100 | S 🏆 Outstanding |
| 75–89  | A ⭐ Excellent |
| 60–74  | B ✅ Good |
| 45–59  | C 📘 Average |
| 30–44  | D ⚠️  Below Average |
| 0–29   | F ❌ Needs Work |

---

## 🛠️ Tech Stack

- **Backend:** FastAPI + Uvicorn
- **Frontend:** Streamlit (glassmorphism dark theme)
- **Database:** SQLite (via sqlite3)
- **AI Engine:** Groq API · `llama-3.3-70b-versatile`
- **Diagrams:** Graphviz + Mermaid
- **Charts:** Plotly
