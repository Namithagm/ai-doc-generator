"""
database/db.py
SQLite database initialization and query helpers.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "interview_sim.db")


def get_connection():
    """Return a SQLite connection with row_factory for dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database schema if tables don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # Sessions table — one row per completed interview attempt
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            question        TEXT    NOT NULL,
            difficulty      TEXT    NOT NULL,
            user_answer     TEXT    NOT NULL,
            score           INTEGER NOT NULL DEFAULT 0,
            score_scalability   INTEGER DEFAULT 0,
            score_correctness   INTEGER DEFAULT 0,
            score_optimization  INTEGER DEFAULT 0,
            score_reliability   INTEGER DEFAULT 0,
            score_completeness  INTEGER DEFAULT 0,
            strengths       TEXT,
            weaknesses      TEXT,
            missing_concepts TEXT,
            bottlenecks     TEXT,
            improvements    TEXT,
            roadmap         TEXT,
            diagram_dot     TEXT,
            created_at      TEXT    NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_session(data: dict) -> int:
    """
    Persist a completed interview session and return the new row id.

    Expected keys in data:
        question, difficulty, user_answer, score,
        score_scalability, score_correctness, score_optimization,
        score_reliability, score_completeness,
        strengths, weaknesses, missing_concepts, bottlenecks,
        improvements, roadmap, diagram_dot
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO sessions (
            question, difficulty, user_answer, score,
            score_scalability, score_correctness, score_optimization,
            score_reliability, score_completeness,
            strengths, weaknesses, missing_concepts, bottlenecks,
            improvements, roadmap, diagram_dot, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data.get("question", ""),
        data.get("difficulty", ""),
        data.get("user_answer", ""),
        data.get("score", 0),
        data.get("score_scalability", 0),
        data.get("score_correctness", 0),
        data.get("score_optimization", 0),
        data.get("score_reliability", 0),
        data.get("score_completeness", 0),
        str(data.get("strengths", [])),
        str(data.get("weaknesses", [])),
        str(data.get("missing_concepts", [])),
        str(data.get("bottlenecks", [])),
        str(data.get("improvements", [])),
        str(data.get("roadmap", [])),
        data.get("diagram_dot", ""),
        datetime.utcnow().isoformat(),
    ))

    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def fetch_scoreboard(limit: int = 20) -> list[dict]:
    """Return top sessions ordered by score descending."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, question, difficulty, score, created_at
        FROM sessions
        ORDER BY score DESC
        LIMIT ?
    """, (limit,))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def fetch_history(limit: int = 50) -> list[dict]:
    """Return recent sessions ordered by newest first."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, question, difficulty, score,
               strengths, weaknesses, improvements,
               roadmap, created_at
        FROM sessions
        ORDER BY created_at DESC
        LIMIT ?
    """, (limit,))
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def fetch_session_by_id(session_id: int) -> dict | None:
    """Return full details for a single session."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def fetch_analytics() -> dict:
    """
    Return aggregate statistics for the analytics dashboard.
    Includes: total sessions, avg score per difficulty, score over time,
    dimension averages, and top recurring weak areas.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Overall stats
    cursor.execute("""
        SELECT
            COUNT(*)                        AS total_sessions,
            ROUND(AVG(score), 1)            AS avg_score,
            MAX(score)                      AS best_score,
            MIN(score)                      AS worst_score
        FROM sessions
    """)
    overall = dict(cursor.fetchone() or {})

    # Per-difficulty breakdown
    cursor.execute("""
        SELECT difficulty,
               COUNT(*)              AS count,
               ROUND(AVG(score), 1)  AS avg_score,
               MAX(score)            AS best_score
        FROM sessions
        GROUP BY difficulty
        ORDER BY difficulty
    """)
    by_difficulty = [dict(r) for r in cursor.fetchall()]

    # Average dimension scores
    cursor.execute("""
        SELECT
            ROUND(AVG(score_scalability),  1) AS scalability,
            ROUND(AVG(score_correctness),  1) AS correctness,
            ROUND(AVG(score_optimization), 1) AS optimization,
            ROUND(AVG(score_reliability),  1) AS reliability,
            ROUND(AVG(score_completeness), 1) AS completeness
        FROM sessions
    """)
    dimensions = dict(cursor.fetchone() or {})

    # Score over time (last 30 sessions)
    cursor.execute("""
        SELECT created_at, score, difficulty
        FROM sessions
        ORDER BY created_at DESC
        LIMIT 30
    """)
    score_timeline = [dict(r) for r in cursor.fetchall()]
    score_timeline.reverse()

    # All weaknesses text (for word-frequency analysis)
    cursor.execute("SELECT weaknesses FROM sessions WHERE weaknesses IS NOT NULL")
    all_weaknesses = [r["weaknesses"] for r in cursor.fetchall()]

    conn.close()

    return {
        "overall":        overall,
        "by_difficulty":  by_difficulty,
        "dimensions":     dimensions,
        "score_timeline": score_timeline,
        "all_weaknesses": all_weaknesses,
    }


def delete_session(session_id: int) -> bool:
    """Delete a session by id. Returns True if a row was deleted."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted
