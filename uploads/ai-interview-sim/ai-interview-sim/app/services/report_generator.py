"""
services/report_generator.py
Generates a self-contained HTML interview report that can be printed to PDF
from the browser (File → Print → Save as PDF).

This avoids a heavy weasyprint/reportlab dependency while still producing
a polished, shareable artefact.
"""

import ast
from datetime import datetime


def _safe_list(raw) -> list:
    """Parse a stored list string back to a Python list safely."""
    if isinstance(raw, list):
        return raw
    try:
        result = ast.literal_eval(str(raw))
        return result if isinstance(result, list) else []
    except Exception:
        return []


def _score_color(score: int) -> str:
    if score >= 80: return "#4ade80"
    if score >= 60: return "#facc15"
    if score >= 40: return "#fb923c"
    return "#f87171"


def _grade_label(score: int) -> str:
    if score >= 90: return "S — Outstanding"
    if score >= 75: return "A — Excellent"
    if score >= 60: return "B — Good"
    if score >= 45: return "C — Average"
    if score >= 30: return "D — Below Average"
    return "F — Needs Work"


def build_html_report(session: dict) -> str:
    """
    Generate a complete standalone HTML report from a session dict.
    The session dict may come straight from the DB (lists stored as strings)
    or from a live API response (already lists).
    """
    score      = session.get("score", 0)
    sc_color   = _score_color(score)
    grade      = _grade_label(score)
    question   = session.get("question", "")
    difficulty = session.get("difficulty", "")
    created_at = session.get("created_at", "")[:10]

    dim_scores = {
        "Scalability":   session.get("score_scalability",   0),
        "Correctness":   session.get("score_correctness",   0),
        "Optimization":  session.get("score_optimization",  0),
        "Reliability":   session.get("score_reliability",   0),
        "Completeness":  session.get("score_completeness",  0),
    }

    strengths        = _safe_list(session.get("strengths",        []))
    weaknesses       = _safe_list(session.get("weaknesses",       []))
    missing_concepts = _safe_list(session.get("missing_concepts", []))
    bottlenecks      = _safe_list(session.get("bottlenecks",      []))
    improvements     = _safe_list(session.get("improvements",     []))
    roadmap          = _safe_list(session.get("roadmap",          []))
    diagram_dot      = session.get("diagram_dot", "")

    def _chips(items: list, color: str) -> str:
        if not items:
            return "<p style='color:#64748b;font-size:.85rem'>None identified</p>"
        return "".join(
            f"<span style='display:inline-block;padding:4px 12px;border-radius:999px;"
            f"background:{color}18;color:{color};border:1px solid {color}44;"
            f"font-size:.8rem;margin:3px;font-family:monospace'>{i}</span>"
            for i in items
        )

    def _bar(val: int, max_val: int = 20) -> str:
        pct = int(val / max_val * 100)
        return (
            f"<div style='background:#1e293b;border-radius:4px;height:8px;margin:6px 0'>"
            f"<div style='width:{pct}%;background:linear-gradient(90deg,#38bdf8,#818cf8);"
            f"height:8px;border-radius:4px'></div></div>"
        )

    dims_html = "".join(
        f"""<div style='margin-bottom:14px'>
            <div style='display:flex;justify-content:space-between;font-size:.85rem'>
                <span style='color:#94a3b8'>{dim}</span>
                <span style='font-family:monospace;color:#e2e8f0'>{val}/20</span>
            </div>
            {_bar(val)}
        </div>"""
        for dim, val in dim_scores.items()
    )

    roadmap_html = "".join(
        f"""<div style='display:flex;gap:12px;padding:10px 14px;
                        background:rgba(129,140,248,.07);
                        border-left:3px solid #818cf8;
                        border-radius:0 8px 8px 0;margin-bottom:8px'>
            <span style='font-family:monospace;color:#818cf8;font-weight:700;min-width:24px'>{i:02d}</span>
            <span style='font-size:.88rem;color:#c7d2fe'>{item}</span>
        </div>"""
        for i, item in enumerate(roadmap, 1)
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Interview Report — {question[:50]}</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Syne', sans-serif;
    background: #050a14;
    color: #e2e8f0;
    padding: 40px;
    max-width: 900px;
    margin: 0 auto;
  }}
  .card {{
    background: rgba(15,23,42,.75);
    border: 1px solid rgba(148,163,184,.12);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 20px;
  }}
  h1 {{ font-size: 1.8rem; font-weight: 800; letter-spacing: -.03em;
        background: linear-gradient(135deg,#38bdf8,#818cf8,#c084fc);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
  h2 {{ font-size: 1.1rem; font-weight: 700; color: #e2e8f0; margin-bottom: 14px; }}
  .meta {{ color: #64748b; font-size: .82rem; font-family: 'Space Mono', monospace; margin-top: 6px; }}
  .score {{ font-size: 4rem; font-weight: 800; font-family: 'Space Mono', monospace; color: {sc_color}; }}
  .grade {{ font-size: 1rem; color: {sc_color}; font-weight: 700; margin-top: 4px; }}
  .question-box {{
    background: linear-gradient(135deg,rgba(56,189,248,.08),rgba(129,140,248,.08));
    border: 1px solid rgba(56,189,248,.25);
    border-radius: 12px;
    padding: 18px 22px;
    font-size: 1.1rem;
    font-weight: 700;
    color: #e0f2fe;
    margin-bottom: 20px;
  }}
  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  .dot-code {{
    background: #0f172a;
    border: 1px solid rgba(148,163,184,.1);
    border-radius: 10px;
    padding: 16px;
    font-family: 'Space Mono', monospace;
    font-size: .75rem;
    color: #94a3b8;
    white-space: pre;
    overflow-x: auto;
  }}
  footer {{ color: #334155; font-size: .75rem; text-align: center; margin-top: 32px; font-family: monospace; }}
  @media print {{
    body {{ background: #050a14 !important; -webkit-print-color-adjust: exact; }}
    .card {{ break-inside: avoid; }}
  }}
</style>
</head>
<body>

<!-- Header -->
<div class="card" style="margin-bottom:28px">
  <h1>🏗️ System Design Interview Report</h1>
  <div class="meta">Generated {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')} &nbsp;·&nbsp; Session date: {created_at}</div>
</div>

<!-- Question -->
<div class="question-box">🎯 {question}</div>

<!-- Score + Dims -->
<div class="grid-2" style="margin-bottom:20px">
  <div class="card" style="text-align:center">
    <div class="score">{score}</div>
    <div class="meta">/100 total score</div>
    <div class="grade">{grade}</div>
    <div style="margin-top:12px;color:#64748b;font-size:.82rem">
      Difficulty: <strong style="color:#e2e8f0">{difficulty}</strong>
    </div>
  </div>
  <div class="card">
    <h2>📊 Dimension Scores</h2>
    {dims_html}
  </div>
</div>

<!-- Strengths + Weaknesses -->
<div class="grid-2">
  <div class="card">
    <h2>💪 Strengths</h2>
    {_chips(strengths, '#4ade80')}
  </div>
  <div class="card">
    <h2>⚠️ Weaknesses</h2>
    {_chips(weaknesses, '#f87171')}
  </div>
</div>

<!-- Missing + Bottlenecks -->
<div class="grid-2" style="margin-top:16px">
  <div class="card">
    <h2>🔍 Missing Concepts</h2>
    {_chips(missing_concepts, '#facc15')}
  </div>
  <div class="card">
    <h2>🚧 Bottlenecks</h2>
    {_chips(bottlenecks, '#f87171')}
  </div>
</div>

<!-- Improvements -->
<div class="card" style="margin-top:16px">
  <h2>🛠️ Suggested Improvements</h2>
  {_chips(improvements, '#38bdf8')}
</div>

<!-- Roadmap -->
<div class="card" style="margin-top:16px">
  <h2>🗺️ Learning Roadmap</h2>
  {roadmap_html if roadmap else "<p style='color:#64748b;font-size:.85rem'>No roadmap generated.</p>"}
</div>

<!-- Diagram DOT source -->
{'<div class="card" style="margin-top:16px"><h2>🏗️ Architecture Diagram (DOT Source)</h2><div class="dot-code">' + diagram_dot.replace('<','&lt;').replace('>','&gt;') + '</div><p style="color:#475569;font-size:.78rem;margin-top:10px">Paste into <a href="https://dreampuf.github.io/GraphvizOnline/" style="color:#38bdf8">GraphvizOnline</a> or run <code>dot -Tpng architecture.dot -o architecture.png</code></p></div>' if diagram_dot else ''}

<footer>AI System Design Interview Simulator &nbsp;·&nbsp; Powered by Groq llama-3.3-70b-versatile</footer>
</body>
</html>"""
