"""
services/evaluator.py
Orchestrates question generation and answer evaluation via the AI engine.
"""

from app.services.ai_engine import call_groq, call_groq_json
from app.utils.prompts import (
    question_generation_prompt,
    evaluation_prompt,
    roadmap_prompt,
)


def generate_question(difficulty: str) -> str:
    """
    Use Groq to generate one system design interview question.

    Args:
        difficulty: "Beginner" | "Intermediate" | "Advanced"

    Returns:
        Question string.
    """
    system = "You are an expert FAANG-level system design interviewer."
    user   = question_generation_prompt(difficulty)
    question = call_groq(system, user, max_tokens=256, temperature=0.9)
    # Sanitise: strip stray leading characters like "Q:" or numbers
    for prefix in ("Q:", "Question:", "1.", "1)"):
        if question.startswith(prefix):
            question = question[len(prefix):].strip()
    return question.strip()


def evaluate_answer(question: str, user_answer: str, difficulty: str) -> dict:
    """
    Send the candidate's answer to Groq for evaluation.

    Returns a dict with keys:
        evaluation  – {strengths, weaknesses, missing_concepts, bottlenecks, improvements}
        scores      – {scalability, correctness, optimization, reliability, completeness}
        total_score – int (0–100)
        roadmap     – list[str]
        architecture_diagram – dict
    """
    system = "You are a strict FAANG staff engineer evaluating a system design interview."
    user   = evaluation_prompt(question, user_answer, difficulty)

    result = call_groq_json(system, user, max_tokens=2048)

    scores     = result.get("scores", {})
    total      = sum(scores.values())   # Each dimension 0–20, max = 100

    # If roadmap missing from evaluation response, generate it separately
    roadmap = result.get("roadmap", [])
    if not roadmap:
        weaknesses       = result.get("evaluation", {}).get("weaknesses", [])
        missing_concepts = result.get("evaluation", {}).get("missing_concepts", [])
        roadmap = _generate_roadmap(weaknesses, missing_concepts)

    return {
        "evaluation":           result.get("evaluation", {}),
        "scores":               scores,
        "total_score":          total,
        "roadmap":              roadmap,
        "architecture_diagram": result.get("architecture_diagram", {}),
    }


def _generate_roadmap(weaknesses: list[str], missing_concepts: list[str]) -> list[str]:
    """Fallback: call Groq separately to generate a personalised roadmap."""
    system = "You are a senior engineering mentor providing learning guidance."
    user   = roadmap_prompt(weaknesses, missing_concepts)
    try:
        result = call_groq_json(system, user, max_tokens=512)
        if isinstance(result, list):
            return result
        # Sometimes wrapped in {"roadmap": [...]}
        return result.get("roadmap", [])
    except Exception:
        return ["Study distributed systems fundamentals",
                "Practice designing scalable databases",
                "Learn caching strategies (Redis, Memcached)",
                "Explore message queues (Kafka, RabbitMQ)"]
