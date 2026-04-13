"""
main.py
FastAPI application — all REST endpoints for the AI Interview Simulator.
"""

import sys
import os

# Ensure the project root is on sys.path so imports resolve correctly
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from typing import Optional

from app.database.db import (
    init_db, save_session,
    fetch_session_by_id, fetch_analytics, delete_session,
)
from app.services.evaluator import generate_question, evaluate_answer
from app.services.diagram_generator import build_dot_source, build_mermaid_source
from app.services.scoreboard import get_scoreboard, get_history
from app.services.report_generator import build_html_report
from app.services.hint_engine import get_hint, get_clarifying_questions, get_ideal_components

# ---------------------------------------------------------------------------
# App initialisation
# ---------------------------------------------------------------------------

app = FastAPI(
    title="AI System Design Interview Simulator",
    description="Practice system design interviews with Groq-powered AI feedback.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    """Create DB tables on first run."""
    init_db()


# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------

class GenerateQuestionRequest(BaseModel):
    difficulty: str = Field("Intermediate", pattern="^(Beginner|Intermediate|Advanced)$")


class GenerateQuestionResponse(BaseModel):
    question:   str
    difficulty: str
    timer_seconds: int


class SubmitAnswerRequest(BaseModel):
    question:    str
    difficulty:  str
    user_answer: str


class SubmitAnswerResponse(BaseModel):
    session_id:  int
    total_score: int
    grade:       str
    scores:      dict
    evaluation:  dict
    roadmap:     list
    diagram_dot: str
    diagram_mermaid: str


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

TIMER_MAP = {
    "Beginner":     15 * 60,
    "Intermediate": 25 * 60,
    "Advanced":     40 * 60,
}


@app.post("/generate-question", response_model=GenerateQuestionResponse)
def api_generate_question(body: GenerateQuestionRequest):
    """Generate a system design interview question for the given difficulty."""
    try:
        question = generate_question(body.difficulty)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    return GenerateQuestionResponse(
        question=question,
        difficulty=body.difficulty,
        timer_seconds=TIMER_MAP[body.difficulty],
    )


@app.post("/submit-answer", response_model=SubmitAnswerResponse)
def api_submit_answer(body: SubmitAnswerRequest):
    """Evaluate the candidate's answer and persist the session."""
    if not body.user_answer.strip():
        raise HTTPException(status_code=400, detail="Answer cannot be empty.")

    try:
        result = evaluate_answer(body.question, body.user_answer, body.difficulty)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))

    arch        = result.get("architecture_diagram", {})
    dot_source  = build_dot_source(arch, title=body.question[:60])
    mermaid_src = build_mermaid_source(arch)
    evaluation  = result.get("evaluation", {})
    scores      = result.get("scores", {})
    total_score = result.get("total_score", 0)

    from app.services.scoreboard import compute_grade
    grade, _ = compute_grade(total_score)

    # Persist to DB
    session_id = save_session({
        "question":           body.question,
        "difficulty":         body.difficulty,
        "user_answer":        body.user_answer,
        "score":              total_score,
        "score_scalability":  scores.get("scalability",  0),
        "score_correctness":  scores.get("correctness",  0),
        "score_optimization": scores.get("optimization", 0),
        "score_reliability":  scores.get("reliability",  0),
        "score_completeness": scores.get("completeness", 0),
        "strengths":          evaluation.get("strengths",        []),
        "weaknesses":         evaluation.get("weaknesses",       []),
        "missing_concepts":   evaluation.get("missing_concepts", []),
        "bottlenecks":        evaluation.get("bottlenecks",      []),
        "improvements":       evaluation.get("improvements",     []),
        "roadmap":            result.get("roadmap", []),
        "diagram_dot":        dot_source,
    })

    return SubmitAnswerResponse(
        session_id=session_id,
        total_score=total_score,
        grade=grade,
        scores=scores,
        evaluation=evaluation,
        roadmap=result.get("roadmap", []),
        diagram_dot=dot_source,
        diagram_mermaid=mermaid_src,
    )


@app.get("/scoreboard")
def api_scoreboard():
    """Return top-scoring sessions."""
    return {"scoreboard": get_scoreboard()}


@app.get("/history")
def api_history():
    """Return recent interview history."""
    return {"history": get_history()}


@app.get("/analytics")
def api_analytics():
    """Return aggregate statistics for the analytics dashboard."""
    return fetch_analytics()


@app.get("/session/{session_id}")
def api_get_session(session_id: int):
    """Return full details for a single session."""
    row = fetch_session_by_id(session_id)
    if not row:
        raise HTTPException(status_code=404, detail="Session not found.")
    return row


@app.delete("/session/{session_id}")
def api_delete_session(session_id: int):
    """Delete a session by id."""
    ok = delete_session(session_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Session not found.")
    return {"deleted": session_id}


@app.get("/session/{session_id}/report", response_class=HTMLResponse)
def api_session_report(session_id: int):
    """Return a self-contained HTML report for a session (print to PDF)."""
    row = fetch_session_by_id(session_id)
    if not row:
        raise HTTPException(status_code=404, detail="Session not found.")
    html = build_html_report(dict(row))
    return HTMLResponse(content=html)


# ── Hint / Practice endpoints ──────────────────────────────────────────────

class HintRequest(BaseModel):
    question:            str
    user_partial_answer: str = ""
    hint_level:          int = Field(1, ge=1, le=3)


@app.post("/hint")
def api_get_hint(body: HintRequest):
    """Return a progressive hint for the given question and partial answer."""
    try:
        hint = get_hint(body.question, body.user_partial_answer, body.hint_level)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return {"hint": hint, "hint_level": body.hint_level}


@app.post("/clarifying-questions")
def api_clarifying_questions(body: GenerateQuestionRequest):
    """Return 4 clarifying questions a candidate should ask for a given question."""
    # Reuse GenerateQuestionRequest — we only need 'difficulty' to gen a question
    # but here we accept the question directly in query param style
    raise HTTPException(status_code=400, detail="Use /clarifying-questions-for-question instead.")


class QuestionBody(BaseModel):
    question: str


@app.post("/clarifying-questions-for-question")
def api_clarifying_for_question(body: QuestionBody):
    try:
        questions = get_clarifying_questions(body.question)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return {"clarifying_questions": questions}


@app.post("/ideal-components")
def api_ideal_components(body: QuestionBody):
    """Return the key components an ideal answer must address."""
    try:
        components = get_ideal_components(body.question)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    return {"components": components}


@app.get("/health")
def health():
    return {"status": "ok"}
