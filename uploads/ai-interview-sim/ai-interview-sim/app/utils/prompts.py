"""
utils/prompts.py
Centralised prompt templates for all Groq AI calls.
"""


def question_generation_prompt(difficulty: str) -> str:
    """Prompt that instructs the LLM to return a single system design question."""
    examples = {
        "Beginner":      ["Design a URL Shortener", "Design a Pastebin", "Design a simple Chat App"],
        "Intermediate":  ["Design Twitter", "Design Instagram", "Design an Online Bookstore", "Design Dropbox"],
        "Advanced":      ["Design WhatsApp", "Design Netflix", "Design Uber", "Design Google Search", "Design YouTube"],
    }
    example_list = ", ".join(examples.get(difficulty, examples["Intermediate"]))

    return f"""You are an expert system design interviewer at a top tech company (FAANG level).

Generate ONE challenging system design interview question appropriate for a {difficulty} level candidate.

Example questions for this level: {example_list}

Rules:
- Return ONLY the question text — no preamble, no numbering, no explanation.
- The question must start with "Design" or "How would you design".
- Make it specific enough to drive a 15–40 minute interview.
"""


def evaluation_prompt(question: str, user_answer: str, difficulty: str) -> str:
    """Prompt that instructs the LLM to evaluate a candidate's answer as strict JSON."""
    return f"""You are a senior staff engineer conducting a system design interview.

QUESTION: {question}
DIFFICULTY: {difficulty}
CANDIDATE ANSWER:
\"\"\"
{user_answer}
\"\"\"

Evaluate the answer and respond with ONLY valid JSON — no markdown fences, no prose.

JSON schema (fill every field):
{{
  "evaluation": {{
    "strengths":        ["<string>", ...],
    "weaknesses":       ["<string>", ...],
    "missing_concepts": ["<string>", ...],
    "bottlenecks":      ["<string>", ...],
    "improvements":     ["<string>", ...]
  }},
  "scores": {{
    "scalability":   <0-20>,
    "correctness":   <0-20>,
    "optimization":  <0-20>,
    "reliability":   <0-20>,
    "completeness":  <0-20>
  }},
  "roadmap": ["<learning topic>", ...],
  "architecture_diagram": {{
    "frontend":      "<technology or description>",
    "backend":       "<technology or description>",
    "database":      "<technology or description>",
    "cache":         "<technology or description>",
    "load_balancer": "<technology or description>",
    "queue":         "<technology or description>",
    "cdn":           "<technology or description>",
    "storage":       "<technology or description>"
  }}
}}

Scoring rules (each dimension out of 20, total = 100):
- scalability:  Can the design handle 10x, 100x traffic?
- correctness:  Does the design solve the stated problem correctly?
- optimization: Are latency, throughput, and cost considered?
- reliability:  Is there fault tolerance, replication, failover?
- completeness: Are all major components addressed?

Be strict. A blank or vague answer scores 0–5 per dimension.
"""


def roadmap_prompt(weaknesses: list[str], missing_concepts: list[str]) -> str:
    """Prompt to generate a personalised learning roadmap."""
    weak_str    = "\n".join(f"- {w}" for w in weaknesses)
    missing_str = "\n".join(f"- {m}" for m in missing_concepts)

    return f"""You are a senior engineering mentor.

A candidate has the following weak areas in system design:
WEAKNESSES:
{weak_str}

MISSING CONCEPTS:
{missing_str}

Generate a concise, prioritised learning roadmap as a JSON array of strings.
Each item should be an actionable learning goal (e.g. "Study consistent hashing and its role in distributed caches").
Return ONLY the JSON array — no markdown, no prose.
Maximum 8 items.
"""
