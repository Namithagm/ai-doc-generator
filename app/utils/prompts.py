"""
prompts.py — All Groq prompt templates for the AI Documentation Generator.
Each function returns a fully-formed prompt string ready for the chat API.
"""


def project_overview_prompt(file_tree: str, sample_code: str) -> str:
    return f"""You are an expert software architect and technical writer.

Analyze the following project structure and code samples, then write a concise but thorough
Project Overview (3-5 sentences). Focus on: what the project does, who it's for, and its
primary value proposition.

FILE TREE:
{file_tree}

CODE SAMPLES:
{sample_code}

Return ONLY the overview text, no markdown headers."""


def tech_stack_prompt(imports: list[str], extensions: list[str], sample_code: str) -> str:
    imports_str = "\n".join(imports[:80])
    return f"""You are a senior developer. Based on the imports, file extensions, and code below,
identify all technologies, frameworks, libraries, and languages used.

DETECTED IMPORTS:
{imports_str}

FILE EXTENSIONS FOUND: {", ".join(set(extensions))}

CODE SAMPLE:
{sample_code[:2000]}

Return a JSON array of strings only, e.g.:
["Python", "FastAPI", "React", "PostgreSQL"]
No explanation, no markdown, ONLY the JSON array."""


def folder_structure_prompt(file_tree: str) -> str:
    return f"""You are a senior software architect.

Explain the purpose of each folder and key file in this project tree. Be concise.

FILE TREE:
{file_tree}

Return a JSON array where each item is an object like:
{{"path": "app/main.py", "purpose": "FastAPI entry point, registers all routers"}}

Return ONLY the JSON array, no markdown, no explanation."""


def api_docs_prompt(routes: list[dict], sample_code: str) -> str:
    routes_str = "\n".join(
        f"- {r.get('method','?')} {r.get('path','?')} (in {r.get('file','?')})"
        for r in routes[:40]
    )
    return f"""You are a senior API documentation writer.

Document each of the following detected API routes/endpoints. For each, describe:
- What it does
- Expected inputs (path params, query params, body)
- Expected output

DETECTED ROUTES:
{routes_str}

SUPPORTING CODE:
{sample_code[:3000]}

Return a JSON array where each item is:
{{
  "method": "POST",
  "path": "/users",
  "description": "Creates a new user",
  "inputs": "JSON body: {{name, email, password}}",
  "output": "201 with created user object"
}}

Return ONLY the JSON array."""


def architecture_prompt(file_tree: str, sample_code: str, tech_stack: str) -> str:
    return f"""You are a world-class software architect.

Based on the project structure, tech stack, and code below, write a rich Architecture Explanation
covering: design patterns used, data flow, component responsibilities, scalability considerations,
and how the major pieces connect.

FILE TREE:
{file_tree}

TECH STACK: {tech_stack}

CODE SAMPLES:
{sample_code[:4000]}

Write 4-6 detailed paragraphs. No markdown headers, plain prose."""


def setup_instructions_prompt(tech_stack: str, file_tree: str) -> str:
    return f"""You are a senior DevOps engineer and technical writer.

Generate step-by-step setup and installation instructions for a project with this tech stack
and structure. Include: prerequisites, environment setup, dependency installation, configuration,
and how to run the project locally.

TECH STACK: {tech_stack}
FILE TREE:
{file_tree}

Return a JSON array of instruction strings, e.g.:
["Install Python 3.11+", "Run: pip install -r requirements.txt", ...]

Return ONLY the JSON array."""


def improvements_prompt(sample_code: str, tech_stack: str, api_count: int) -> str:
    return f"""You are a principal engineer doing a code review.

Based on the code samples and tech stack below, suggest specific, actionable improvements
covering: architecture, security, performance, testing, documentation, and developer experience.

TECH STACK: {tech_stack}
API ENDPOINTS FOUND: {api_count}

CODE SAMPLES:
{sample_code[:4000]}

Return a JSON array of improvement suggestion strings (max 10), e.g.:
["Add input validation with Pydantic models on all POST endpoints", ...]

Return ONLY the JSON array."""


def readme_prompt(doc: dict) -> str:
    overview = doc.get("project_overview", "")
    tech = ", ".join(doc.get("tech_stack", []))
    setup = "\n".join(f"- {s}" for s in doc.get("setup_instructions", []))
    improvements = "\n".join(f"- {i}" for i in doc.get("improvements", []))
    api_count = len(doc.get("api_docs", []))

    return f"""You are a professional technical writer.

Generate a polished, complete README.md for a software project using the information below.
Include sections: Title, Badges, Overview, Tech Stack, Project Structure, API Documentation,
Setup & Installation, Architecture, Contributing, and Improvement Roadmap.
Use real markdown with proper headings, code blocks, and tables where appropriate.

PROJECT OVERVIEW:
{overview}

TECH STACK: {tech}

SETUP INSTRUCTIONS:
{setup}

API ENDPOINTS COUNT: {api_count}

IMPROVEMENTS:
{improvements}

Return ONLY the full markdown text, starting with # ProjectName."""
