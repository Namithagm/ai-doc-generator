"""
services/diagram_generator.py
Generates Graphviz DOT source and renders PNG architecture diagrams.
"""

import os
import tempfile


def build_dot_source(arch: dict, title: str = "System Architecture") -> str:
    """
    Convert an architecture dict into a Graphviz DOT string.

    Expected arch keys (all optional):
        frontend, backend, database, cache,
        load_balancer, queue, cdn, storage
    """
    node_styles = {
        "cdn":           ('box',    '#1a73e8', '#e8f0fe'),
        "load_balancer": ('diamond','#fbbc04', '#fef9e7'),
        "frontend":      ('box',    '#34a853', '#e6f4ea'),
        "backend":       ('box',    '#4285f4', '#e8f0fe'),
        "cache":         ('box',    '#ff6d00', '#fff3e0'),
        "queue":         ('box',    '#9c27b0', '#f3e5f5'),
        "database":      ('cylinder','#00897b','#e0f2f1'),
        "storage":       ('folder', '#795548', '#efebe9'),
    }

    node_defs = []
    edges     = []

    # Map component name → label (use arch value or fallback to component name)
    labels: dict[str, str] = {}
    for comp in node_styles:
        val = arch.get(comp, "").strip()
        if val:
            labels[comp] = f"{comp.replace('_',' ').title()}\n{val}"
        else:
            labels[comp] = comp.replace('_', ' ').title()

    # Build node definitions
    for comp, (shape, color, bg) in node_styles.items():
        label = labels[comp].replace('"', "'")
        node_defs.append(
            f'  {comp} [label="{label}" shape={shape} '
            f'style="filled,rounded" fillcolor="{bg}" '
            f'color="{color}" fontname="Helvetica" fontsize=10];'
        )

    # Standard traffic flow edges
    edge_list = [
        ("cdn",          "load_balancer", "CDN → LB"),
        ("load_balancer","frontend",      "Route"),
        ("frontend",     "backend",       "API Calls"),
        ("backend",      "cache",         "Read cache"),
        ("backend",      "database",      "Persist"),
        ("backend",      "queue",         "Async tasks"),
        ("backend",      "storage",       "File I/O"),
        ("queue",        "backend",       "Process"),
    ]
    for src, dst, lbl in edge_list:
        edges.append(
            f'  {src} -> {dst} [label="{lbl}" fontsize=9 '
            f'color="#555555" fontcolor="#333333"];'
        )

    dot = (
        f'digraph "{title}" {{\n'
        f'  rankdir=TB;\n'
        f'  graph [fontname="Helvetica" bgcolor="transparent" pad="0.5"];\n'
        f'  node  [fontname="Helvetica"];\n'
        f'  edge  [fontname="Helvetica"];\n\n'
        + "\n".join(node_defs)
        + "\n\n"
        + "\n".join(edges)
        + "\n}\n"
    )
    return dot


def render_diagram(dot_source: str, output_dir: str | None = None) -> str | None:
    """
    Render a DOT string to a PNG file using the graphviz CLI.

    Returns the absolute path to the PNG on success, or None if graphviz
    is not installed (so the UI can fall back gracefully).
    """
    try:
        import graphviz  # type: ignore
    except ImportError:
        return _render_via_cli(dot_source, output_dir)

    try:
        out_dir  = output_dir or tempfile.gettempdir()
        src      = graphviz.Source(dot_source, format="png")
        out_path = src.render(
            filename=os.path.join(out_dir, "architecture"),
            cleanup=True,
        )
        return out_path
    except Exception:
        return _render_via_cli(dot_source, output_dir)


def _render_via_cli(dot_source: str, output_dir: str | None = None) -> str | None:
    """Fallback: write DOT to a temp file and invoke `dot` directly."""
    import subprocess
    out_dir = output_dir or tempfile.gettempdir()
    dot_path = os.path.join(out_dir, "architecture.dot")
    png_path = os.path.join(out_dir, "architecture.png")

    with open(dot_path, "w") as f:
        f.write(dot_source)

    result = subprocess.run(
        ["dot", "-Tpng", dot_path, "-o", png_path],
        capture_output=True,
    )
    if result.returncode == 0 and os.path.exists(png_path):
        return png_path
    return None


def build_mermaid_source(arch: dict) -> str:
    """
    Generate a Mermaid flowchart string as an alternative to Graphviz.
    Useful when graphviz CLI is unavailable.
    """
    lines = [
        "graph TD",
        "    CDN[🌐 CDN] --> LB[⚖️ Load Balancer]",
        "    LB --> FE[🖥️ Frontend]",
        "    FE --> BE[⚙️ Backend]",
        "    BE --> CACHE[⚡ Cache]",
        "    BE --> DB[(🗄️ Database)]",
        "    BE --> QUEUE[📨 Queue]",
        "    BE --> STORAGE[📦 Storage]",
        "    QUEUE --> BE",
    ]

    # Append tech labels from arch
    substitutions = {
        "CDN":     arch.get("cdn",          ""),
        "LB":      arch.get("load_balancer",""),
        "FE":      arch.get("frontend",     ""),
        "BE":      arch.get("backend",      ""),
        "CACHE":   arch.get("cache",        ""),
        "DB":      arch.get("database",     ""),
        "QUEUE":   arch.get("queue",        ""),
        "STORAGE": arch.get("storage",      ""),
    }

    # Re-write node labels to include tech info
    updated = []
    for line in lines:
        for node, tech in substitutions.items():
            if tech and f"[" in line and f"{node}[" in line:
                bracket_start = line.index("[") + 1
                bracket_end   = line.rindex("]")
                original_label = line[bracket_start:bracket_end]
                new_label      = f"{original_label}<br/>{tech}"
                line           = line[:bracket_start] + new_label + line[bracket_end:]
        updated.append(line)

    return "\n".join(updated)
