"""
parser.py — Scans project folders, extracts file metadata, imports,
API routes, classes, and functions using os, pathlib, ast, and regex.
"""

import os
import ast
import re
from pathlib import Path
from typing import Optional


# Extensions we care about
SUPPORTED_EXTENSIONS = {".py", ".js", ".ts", ".html", ".css", ".json"}

# Regex patterns for non-Python route detection
ROUTE_PATTERNS = [
    # Express/Node: app.get('/path', ...), router.post('/path', ...)
    re.compile(r"""(?:app|router)\.(get|post|put|patch|delete|options)\s*\(\s*['"]([^'"]+)['"]""", re.I),
    # FastAPI / Flask decorators: @app.get("/path"), @router.post("/path")
    re.compile(r"""@(?:app|router)\.(get|post|put|patch|delete|options)\s*\(\s*['"]([^'"]+)['"]""", re.I),
    # Next.js API routes / generic fetch: fetch('/api/...')
    re.compile(r"""fetch\s*\(\s*['"]([^'"]+)['"]""", re.I),
]

MAX_FILE_SIZE_BYTES = 200_000  # Skip files larger than 200 KB


def build_file_tree(root: str) -> list[dict]:
    """
    Walk the project root and return a list of file metadata dicts.
    Each dict: {path, relative_path, extension, size_bytes, is_dir}
    """
    root_path = Path(root).resolve()
    tree = []

    for dirpath, dirnames, filenames in os.walk(root_path):
        # Skip hidden dirs and common noise
        dirnames[:] = [
            d for d in dirnames
            if not d.startswith(".") and d not in {"node_modules", "__pycache__", ".git", "venv", ".venv", "dist", "build", ".next"}
        ]

        rel_dir = Path(dirpath).relative_to(root_path)
        tree.append({
            "path": str(dirpath),
            "relative_path": str(rel_dir),
            "extension": "",
            "size_bytes": 0,
            "is_dir": True,
        })

        for fname in filenames:
            ext = Path(fname).suffix.lower()
            if ext not in SUPPORTED_EXTENSIONS:
                continue
            fpath = Path(dirpath) / fname
            try:
                size = fpath.stat().st_size
            except OSError:
                size = 0
            tree.append({
                "path": str(fpath),
                "relative_path": str(rel_dir / fname),
                "extension": ext,
                "size_bytes": size,
                "is_dir": False,
            })

    return tree


def render_tree_string(tree: list[dict], root: str) -> str:
    """Render a human-readable folder tree string."""
    lines = [Path(root).name + "/"]
    indent_map: dict[str, int] = {}

    for entry in tree:
        rel = entry["relative_path"]
        depth = len(Path(rel).parts)
        indent = "    " * depth
        icon = "📁 " if entry["is_dir"] else "📄 "
        name = Path(rel).name or rel
        lines.append(f"{indent}{icon}{name}")

    return "\n".join(lines)


def read_file_safe(path: str) -> Optional[str]:
    """Read a file, return None if binary/too large/unreadable."""
    fpath = Path(path)
    try:
        if fpath.stat().st_size > MAX_FILE_SIZE_BYTES:
            return None
        return fpath.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None


def extract_python_metadata(source: str, filepath: str) -> dict:
    """
    Parse Python source with AST to extract:
    - imports
    - class names
    - function names
    - FastAPI/Flask route decorators
    """
    imports = []
    classes = []
    functions = []
    routes = []

    try:
        tree = ast.parse(source)
    except SyntaxError:
        return {"imports": imports, "classes": classes, "functions": functions, "routes": routes}

    for node in ast.walk(tree):
        # Imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for alias in node.names:
                imports.append(f"{module}.{alias.name}")

        # Classes
        elif isinstance(node, ast.ClassDef):
            classes.append(node.name)

        # Functions / methods
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(node.name)

            # Check decorators for route patterns
            for dec in node.decorator_list:
                dec_str = ast.unparse(dec) if hasattr(ast, "unparse") else ""
                m = re.search(r'\.(get|post|put|patch|delete|options)\s*\(["\']([^"\']+)', dec_str, re.I)
                if m:
                    routes.append({
                        "method": m.group(1).upper(),
                        "path": m.group(2),
                        "file": filepath,
                        "handler": node.name,
                    })

    return {"imports": imports, "classes": classes, "functions": functions, "routes": routes}


def extract_js_ts_routes(source: str, filepath: str) -> list[dict]:
    """Extract route definitions from JS/TS files using regex."""
    routes = []
    for pattern in ROUTE_PATTERNS[:2]:  # Only use app.method() patterns
        for match in pattern.finditer(source):
            routes.append({
                "method": match.group(1).upper(),
                "path": match.group(2),
                "file": filepath,
                "handler": "",
            })
    return routes


def collect_sample_code(tree: list[dict], max_chars: int = 8000) -> str:
    """
    Collect representative code snippets from the project.
    Prioritizes entry points and smaller files.
    """
    priority_names = {"main.py", "app.py", "index.py", "server.py", "index.js", "index.ts", "app.js"}
    snippets = []
    total = 0
    files = [e for e in tree if not e["is_dir"]]

    # Sort: priority files first, then by size ascending
    files.sort(key=lambda e: (Path(e["relative_path"]).name not in priority_names, e["size_bytes"]))

    for entry in files:
        if total >= max_chars:
            break
        content = read_file_safe(entry["path"])
        if not content:
            continue
        chunk = f"\n# --- {entry['relative_path']} ---\n" + content[:2000]
        snippets.append(chunk)
        total += len(chunk)

    return "\n".join(snippets)[:max_chars]


def scan_project(root: str) -> dict:
    """
    Main scanner entry point. Returns a complete scan result dict with:
    tree, file_tree_string, all_imports, all_routes, extensions,
    classes, functions, sample_code, stats
    """
    tree = build_file_tree(root)
    tree_string = render_tree_string(tree, root)

    all_imports: list[str] = []
    all_routes: list[dict] = []
    all_classes: list[str] = []
    all_functions: list[str] = []
    extensions: list[str] = []
    file_count = 0

    for entry in tree:
        if entry["is_dir"]:
            continue
        ext = entry["extension"]
        extensions.append(ext)
        file_count += 1

        content = read_file_safe(entry["path"])
        if not content:
            continue

        if ext == ".py":
            meta = extract_python_metadata(content, entry["relative_path"])
            all_imports.extend(meta["imports"])
            all_routes.extend(meta["routes"])
            all_classes.extend(meta["classes"])
            all_functions.extend(meta["functions"])
        elif ext in {".js", ".ts"}:
            all_routes.extend(extract_js_ts_routes(content, entry["relative_path"]))

    sample_code = collect_sample_code(tree)

    return {
        "tree": tree,
        "tree_string": tree_string,
        "all_imports": list(set(all_imports)),
        "all_routes": all_routes,
        "all_classes": list(set(all_classes)),
        "all_functions": list(set(all_functions)),
        "extensions": extensions,
        "sample_code": sample_code,
        "stats": {
            "total_files": file_count,
            "total_dirs": sum(1 for e in tree if e["is_dir"]),
            "total_routes": len(all_routes),
            "languages": list(set(ext.lstrip(".").upper() for ext in extensions if ext)),
        },
    }
