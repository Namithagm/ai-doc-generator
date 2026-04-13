"""
services/hint_engine.py
Provides progressive, Socratic hints for a given system design question.
Each call returns the next hint tier (surface → conceptual → architectural).
"""

from app.services.ai_engine import call_groq_json, call_groq


HINT_SYSTEM = "You are a supportive FAANG system design interviewer giving progressive hints."


def get_hint(question: str, user_partial_answer: str, hint_level: int) -> str:
    """
    Return a hint string for the given question and partial answer.

    hint_level:
        1 → gentle nudge (what to think about, no specifics)
        2 → conceptual direction (name a component category)
        3 → architectural guidance (mention specific technology / pattern)
    """
    level_instructions = {
        1: (
            "Give only a brief, vague nudge — point the candidate toward a broad area "
            "they should think about WITHOUT naming any component, technology, or pattern. "
            "1-2 sentences max."
        ),
        2: (
            "Give a clearer conceptual direction — you may name a category of component "
            "(e.g. 'caching layer', 'message queue') but not a specific technology. "
            "2-3 sentences max."
        ),
        3: (
            "Give a direct architectural hint — name a specific technology or design pattern "
            "the candidate should consider (e.g. Redis, Kafka, consistent hashing, sharding). "
            "3-4 sentences max. Also explain WHY it helps."
        ),
    }

    instruction = level_instructions.get(hint_level, level_instructions[1])

    prompt = f"""INTERVIEW QUESTION: {question}

CANDIDATE'S CURRENT ANSWER:
\"\"\"
{user_partial_answer or "(no answer written yet)"}
\"\"\"

HINT LEVEL: {hint_level}/3

{instruction}

Respond with ONLY the hint text — no preamble, no label, no meta-commentary.
"""

    return call_groq(HINT_SYSTEM, prompt, max_tokens=256, temperature=0.7)


def get_clarifying_questions(question: str) -> list[str]:
    """
    Return 3–5 clarifying questions the candidate should ask the interviewer
    before diving into the design.
    """
    prompt = f"""SYSTEM DESIGN QUESTION: {question}

List 4 clarifying questions a strong candidate should ask the interviewer
before starting to design. These should cover: scale, requirements, constraints, and priorities.

Return ONLY a JSON array of strings — no markdown, no prose.
"""
    try:
        result = call_groq_json(HINT_SYSTEM, prompt, max_tokens=512)
        if isinstance(result, list):
            return result
        return result.get("questions", [])
    except Exception:
        return [
            "What is the expected scale (users, requests per second)?",
            "Should I optimize for read-heavy or write-heavy workloads?",
            "Are there geographic distribution requirements?",
            "What is the acceptable latency target?",
        ]


def get_ideal_components(question: str) -> list[dict]:
    """
    Return the key components an ideal answer should include.
    Used for the 'component checklist' feature in the UI.
    """
    prompt = f"""SYSTEM DESIGN QUESTION: {question}

List the 6–8 most important system components a complete answer must address.
Return ONLY a JSON array of objects with keys: "component" and "why_important".
No markdown, no prose.
"""
    try:
        result = call_groq_json(HINT_SYSTEM, prompt, max_tokens=768)
        if isinstance(result, list):
            return result
        return result.get("components", [])
    except Exception:
        return [
            {"component": "Load Balancer",  "why_important": "Distributes traffic across servers"},
            {"component": "Cache",          "why_important": "Reduces database load for hot data"},
            {"component": "Database",       "why_important": "Persistent storage of core data"},
            {"component": "CDN",            "why_important": "Low-latency static content delivery"},
            {"component": "Message Queue",  "why_important": "Decouples async processing"},
        ]
