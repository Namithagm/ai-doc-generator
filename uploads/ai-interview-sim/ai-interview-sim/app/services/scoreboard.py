"""
services/scoreboard.py
Helpers to compute, grade, and retrieve scoreboard data.
"""

from app.database.db import fetch_scoreboard, fetch_history


GRADE_MAP = [
    (90, "S", "🏆 Outstanding"),
    (75, "A", "⭐ Excellent"),
    (60, "B", "✅ Good"),
    (45, "C", "📘 Average"),
    (30, "D", "⚠️  Below Average"),
    (0,  "F", "❌ Needs Work"),
]


def compute_grade(score: int) -> tuple[str, str]:
    """Return (letter_grade, description) for a score 0–100."""
    for threshold, grade, desc in GRADE_MAP:
        if score >= threshold:
            return grade, desc
    return "F", "❌ Needs Work"


def get_scoreboard() -> list[dict]:
    """Fetch top scores and enrich with grade info."""
    rows = fetch_scoreboard()
    for row in rows:
        grade, desc = compute_grade(row["score"])
        row["grade"]       = grade
        row["grade_desc"]  = desc
    return rows


def get_history() -> list[dict]:
    """Fetch recent history sessions."""
    rows = fetch_history()
    for row in rows:
        grade, desc = compute_grade(row["score"])
        row["grade"]      = grade
        row["grade_desc"] = desc
        # Parse stored list strings back into Python lists for display
        for field in ("strengths", "weaknesses", "improvements", "roadmap"):
            val = row.get(field, "[]")
            try:
                import ast
                row[field] = ast.literal_eval(val) if val else []
            except Exception:
                row[field] = []
    return rows


def compute_percentile(score: int, all_scores: list[int]) -> float:
    """Return the percentile rank of this score among all_scores."""
    if not all_scores:
        return 100.0
    below = sum(1 for s in all_scores if s < score)
    return round(below / len(all_scores) * 100, 1)
