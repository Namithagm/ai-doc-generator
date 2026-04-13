"""
markdown_generator.py — Converts documentation dicts to polished Markdown files.
Handles both README.md (AI-generated) and docs.md (structured fallback).
"""

import json
from pathlib import Path
from datetime import datetime


def _section(title: str, content: str, level: int = 2) -> str:
    prefix = "#" * level
    return f"\n{prefix} {title}\n\n{content}\n"


def generate_docs_md(doc: dict, analytics: dict) -> str:
    """
    Generate a detailed docs.md from the structured documentation dict.
    This is a deterministic, non-AI version that always works.
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "---",
        f"generated: {now}",
        "tool: AI Auto Documentation Generator",
        "---",
        "",
        "# 📖 Project Documentation",
        "",
    ]

    # Overview
    lines.append("## 🔍 Project Overview\n")
    lines.append(doc.get("project_overview", "_No overview generated._") + "\n")

    # Tech Stack
    lines.append("## 🛠️ Tech Stack\n")
    tech = doc.get("tech_stack", [])
    if tech:
        lines.extend(f"- {t}" for t in tech)
    else:
        lines.append("_Not detected._")
    lines.append("")

    # Folder Structure
    lines.append("## 📁 Folder Structure\n")
    folder = doc.get("folder_structure", [])
    if folder:
        lines.append("| Path | Purpose |")
        lines.append("|------|---------|")
        for item in folder:
            path = item.get("path", "")
            purpose = item.get("purpose", "")
            lines.append(f"| `{path}` | {purpose} |")
    else:
        lines.append("_Not analyzed._")
    lines.append("")

    # API Documentation
    lines.append("## 🔗 API Documentation\n")
    apis = doc.get("api_docs", [])
    if apis:
        for api in apis:
            method = api.get("method", "?")
            path = api.get("path", "?")
            desc = api.get("description", "")
            inputs = api.get("inputs", "")
            output = api.get("output", "")
            lines.append(f"### `{method} {path}`\n")
            lines.append(f"**Description:** {desc}\n")
            if inputs:
                lines.append(f"**Inputs:** {inputs}\n")
            if output:
                lines.append(f"**Output:** {output}\n")
    else:
        lines.append("_No API endpoints detected._\n")

    # Architecture
    lines.append("## 🏗️ Architecture\n")
    lines.append(doc.get("architecture", "_Not analyzed._") + "\n")

    # Setup Instructions
    lines.append("## ⚙️ Setup & Installation\n")
    setup = doc.get("setup_instructions", [])
    if setup:
        for i, step in enumerate(setup, 1):
            lines.append(f"{i}. {step}")
    else:
        lines.append("_No setup instructions generated._")
    lines.append("")

    # Improvements
    lines.append("## 💡 Improvement Suggestions\n")
    improvements = doc.get("improvements", [])
    if improvements:
        for imp in improvements:
            lines.append(f"- {imp}")
    else:
        lines.append("_No suggestions generated._")
    lines.append("")

    # Analytics
    lines.append("## 📊 Project Analytics\n")
    lines.append(f"| Metric | Value |")
    lines.append(f"|--------|-------|")
    lines.append(f"| Total Files | {analytics.get('total_files', 0)} |")
    lines.append(f"| API Endpoints | {analytics.get('total_apis', 0)} |")
    lines.append(f"| Complexity Score | {analytics.get('complexity_score', 0)}/100 |")
    lines.append(f"| Total Classes | {analytics.get('total_classes', 0)} |")
    lines.append(f"| Total Functions | {analytics.get('total_functions', 0)} |")
    langs = analytics.get("languages", {})
    if langs:
        lines.append(f"| Languages | {', '.join(langs.keys())} |")
    lines.append("")

    return "\n".join(lines)


def save_readme(doc: dict, output_dir: str) -> str:
    """Save the AI-generated README.md to output_dir. Returns file path."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    readme_content = doc.get("markdown_output", "# README\n\n_No content generated._")
    path = Path(output_dir) / "README.md"
    path.write_text(readme_content, encoding="utf-8")
    return str(path)


def save_docs_md(doc: dict, analytics: dict, output_dir: str) -> str:
    """Save the structured docs.md to output_dir. Returns file path."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    content = generate_docs_md(doc, analytics)
    path = Path(output_dir) / "docs.md"
    path.write_text(content, encoding="utf-8")
    return str(path)


def save_json_doc(doc: dict, output_dir: str) -> str:
    """Save the raw documentation JSON for debugging/integration."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    path = Path(output_dir) / "documentation.json"
    path.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return str(path)
