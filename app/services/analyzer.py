"""
analyzer.py — Higher-level analysis utilities that derive insights
from raw scanner output without making AI calls.
"""

from collections import Counter
from pathlib import Path


def compute_complexity_score(scan: dict) -> int:
    """
    Heuristic complexity score 0-100 based on:
    - Number of files
    - Number of routes
    - Number of classes/functions
    - Number of unique imports
    - Number of languages
    """
    stats = scan.get("stats", {})
    files = min(stats.get("total_files", 0), 100)
    routes = min(stats.get("total_routes", 0) * 3, 30)
    classes = min(len(scan.get("all_classes", [])) * 2, 20)
    imports = min(len(scan.get("all_imports", [])), 30)
    langs = min(len(stats.get("languages", [])) * 5, 20)

    raw = files * 0.3 + routes + classes + imports * 0.3 + langs
    return min(int(raw), 100)


def detect_language_breakdown(extensions: list[str]) -> dict[str, int]:
    """Return a count of files per language."""
    mapping = {
        ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript",
        ".html": "HTML", ".css": "CSS", ".json": "JSON",
    }
    counts: Counter = Counter()
    for ext in extensions:
        lang = mapping.get(ext, ext.lstrip(".").upper())
        counts[lang] += 1
    return dict(counts.most_common())


def summarize_routes(routes: list[dict]) -> dict:
    """Group routes by HTTP method for quick stats."""
    by_method: Counter = Counter()
    for r in routes:
        by_method[r.get("method", "UNKNOWN")] += 1
    return dict(by_method)


def build_analytics(scan: dict) -> dict:
    """Return an analytics summary dict for the UI panel."""
    stats = scan.get("stats", {})
    return {
        "total_files": stats.get("total_files", 0),
        "total_apis": stats.get("total_routes", 0),
        "languages": detect_language_breakdown(scan.get("extensions", [])),
        "complexity_score": compute_complexity_score(scan),
        "routes_by_method": summarize_routes(scan.get("all_routes", [])),
        "total_classes": len(scan.get("all_classes", [])),
        "total_functions": len(scan.get("all_functions", [])),
        "unique_imports": len(scan.get("all_imports", [])),
    }
