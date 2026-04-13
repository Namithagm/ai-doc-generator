"""
ui.py — Premium dark SaaS Streamlit UI for the AI Auto Documentation Generator.
Run with: streamlit run app/frontend/ui.py
"""

import sys
import os
import json
import requests
import streamlit as st
from pathlib import Path

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

# ─── Page Config ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="AI Doc Generator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

API_BASE = "http://127.0.0.1:8000"

# ─── Custom CSS ──────────────────────────────────────────────────────────────

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&display=swap');

  /* ── Reset & Base ── */
  html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: #080b14 !important;
    color: #e2e8f0 !important;
  }

  .stApp {
    background: radial-gradient(ellipse at 20% 10%, #0f1e3d 0%, #080b14 50%, #0a0d1a 100%) !important;
  }

  /* ── Hide Streamlit chrome ── */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 1.5rem !important; max-width: 1200px; }

  /* ── Header ── */
  .hero-title {
    font-size: 3rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 50%, #34d399 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.1;
    margin-bottom: 0.25rem;
  }

  .hero-sub {
    font-size: 1.05rem;
    color: #64748b;
    font-weight: 400;
    letter-spacing: 0.01em;
    font-family: 'DM Mono', monospace;
  }

  .badge {
    display: inline-block;
    background: rgba(96, 165, 250, 0.12);
    border: 1px solid rgba(96, 165, 250, 0.3);
    color: #60a5fa;
    font-size: 0.7rem;
    font-family: 'DM Mono', monospace;
    padding: 2px 10px;
    border-radius: 20px;
    margin-right: 6px;
    letter-spacing: 0.05em;
  }

  /* ── Glass Card ── */
  .glass-card {
    background: rgba(15, 23, 42, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 16px;
    padding: 1.5rem 1.75rem;
    margin-bottom: 1.25rem;
    backdrop-filter: blur(12px);
    box-shadow: 0 4px 32px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.05);
  }

  .card-title {
    font-size: 0.75rem;
    font-family: 'DM Mono', monospace;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #475569;
    margin-bottom: 0.75rem;
    display: flex;
    align-items: center;
    gap: 0.4rem;
  }

  .card-title::before {
    content: '';
    display: inline-block;
    width: 6px; height: 6px;
    border-radius: 50%;
    background: linear-gradient(135deg, #60a5fa, #a78bfa);
  }

  /* ── Metric Cards ── */
  .metric-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-bottom: 1.5rem;
  }

  .metric-card {
    background: rgba(15, 23, 42, 0.8);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px;
    padding: 1.1rem 1.25rem;
    text-align: center;
    position: relative;
    overflow: hidden;
  }

  .metric-card::after {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, #60a5fa, #a78bfa);
    border-radius: 2px 2px 0 0;
  }

  .metric-value {
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #60a5fa, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.1;
  }

  .metric-label {
    font-size: 0.68rem;
    color: #475569;
    font-family: 'DM Mono', monospace;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-top: 4px;
  }

  /* ── Tech Pill ── */
  .tech-pills { display: flex; flex-wrap: wrap; gap: 8px; }
  .tech-pill {
    background: rgba(167, 139, 250, 0.1);
    border: 1px solid rgba(167, 139, 250, 0.25);
    color: #c4b5fd;
    font-size: 0.78rem;
    font-family: 'DM Mono', monospace;
    padding: 4px 12px;
    border-radius: 6px;
  }

  /* ── API Route Card ── */
  .route-card {
    background: rgba(10, 13, 26, 0.6);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 8px;
    display: flex;
    align-items: flex-start;
    gap: 12px;
  }

  .method-badge {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    font-weight: 500;
    padding: 3px 8px;
    border-radius: 5px;
    letter-spacing: 0.05em;
    flex-shrink: 0;
    margin-top: 2px;
  }

  .method-GET    { background: rgba(52,211,153,0.15); color: #34d399; border: 1px solid rgba(52,211,153,0.3); }
  .method-POST   { background: rgba(96,165,250,0.15); color: #60a5fa; border: 1px solid rgba(96,165,250,0.3); }
  .method-PUT    { background: rgba(251,191,36,0.12); color: #fbbf24; border: 1px solid rgba(251,191,36,0.25); }
  .method-PATCH  { background: rgba(251,191,36,0.12); color: #fbbf24; border: 1px solid rgba(251,191,36,0.25); }
  .method-DELETE { background: rgba(248,113,113,0.12); color: #f87171; border: 1px solid rgba(248,113,113,0.25); }

  .route-path {
    font-family: 'DM Mono', monospace;
    font-size: 0.85rem;
    color: #e2e8f0;
    font-weight: 500;
  }

  .route-desc { font-size: 0.8rem; color: #64748b; margin-top: 2px; }

  /* ── Improvement Item ── */
  .improvement-item {
    background: rgba(52,211,153,0.05);
    border-left: 3px solid #34d399;
    padding: 0.65rem 1rem;
    margin-bottom: 8px;
    border-radius: 0 8px 8px 0;
    font-size: 0.85rem;
    color: #94a3b8;
  }

  /* ── Folder Row ── */
  .folder-row {
    display: flex;
    gap: 12px;
    padding: 0.55rem 0;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    font-size: 0.83rem;
  }
  .folder-path {
    font-family: 'DM Mono', monospace;
    color: #60a5fa;
    min-width: 180px;
    flex-shrink: 0;
  }
  .folder-purpose { color: #94a3b8; }

  /* ── Input ── */
  .stTextInput > div > div > input {
    background: rgba(15, 23, 42, 0.8) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.9rem !important;
    padding: 0.65rem 1rem !important;
  }

  .stTextInput > div > div > input:focus {
    border-color: rgba(96, 165, 250, 0.5) !important;
    box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.08) !important;
  }

  /* ── Buttons ── */
  .stButton > button {
    background: linear-gradient(135deg, #3b82f6 0%, #7c3aed 100%) !important;
    border: none !important;
    border-radius: 10px !important;
    color: white !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    padding: 0.6rem 2rem !important;
    letter-spacing: 0.01em !important;
    transition: all 0.2s !important;
  }

  .stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 24px rgba(59, 130, 246, 0.35) !important;
  }

  /* ── Download button ── */
  .stDownloadButton > button {
    background: rgba(52, 211, 153, 0.1) !important;
    border: 1px solid rgba(52, 211, 153, 0.3) !important;
    border-radius: 10px !important;
    color: #34d399 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.82rem !important;
  }

  /* ── File uploader ── */
  .stFileUploader > div {
    background: rgba(15, 23, 42, 0.6) !important;
    border: 1px dashed rgba(96, 165, 250, 0.3) !important;
    border-radius: 12px !important;
  }

  /* ── Divider ── */
  .divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.07), transparent);
    margin: 1.5rem 0;
  }

  /* ── Tabs ── */
  .stTabs [data-baseweb="tab-list"] {
    background: rgba(15, 23, 42, 0.5) !important;
    border-radius: 10px !important;
    padding: 4px !important;
    gap: 2px !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
  }

  .stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border-radius: 8px !important;
    color: #475569 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 0.78rem !important;
  }

  .stTabs [aria-selected="true"] {
    background: rgba(59, 130, 246, 0.2) !important;
    color: #60a5fa !important;
  }

  /* ── Complexity bar ── */
  .complexity-bar-bg {
    background: rgba(255,255,255,0.06);
    border-radius: 6px;
    height: 8px;
    margin-top: 8px;
    overflow: hidden;
  }

  .complexity-bar-fill {
    height: 100%;
    border-radius: 6px;
    background: linear-gradient(90deg, #3b82f6, #7c3aed, #34d399);
    transition: width 1s ease;
  }

  /* ── Status pill ── */
  .status-ok {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(52,211,153,0.1);
    border: 1px solid rgba(52,211,153,0.25);
    color: #34d399;
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    padding: 3px 10px;
    border-radius: 20px;
  }

  .status-dot {
    width: 6px; height: 6px; border-radius: 50%;
    background: #34d399;
    animation: pulse 2s infinite;
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.4; }
  }

  /* ── Markdown preview ── */
  .markdown-preview {
    background: rgba(10, 13, 26, 0.8);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 1.5rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.8rem;
    color: #94a3b8;
    max-height: 400px;
    overflow-y: auto;
    white-space: pre-wrap;
    line-height: 1.7;
  }

  /* ── Tree display ── */
  .tree-display {
    background: rgba(10, 13, 26, 0.8);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 10px;
    padding: 1rem 1.25rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.78rem;
    color: #64748b;
    max-height: 280px;
    overflow-y: auto;
    white-space: pre;
    line-height: 1.8;
  }

  /* ── Spinner text ── */
  .stSpinner > div > div { border-top-color: #60a5fa !important; }
</style>
""", unsafe_allow_html=True)


# ─── Helper Renderers ─────────────────────────────────────────────────────────

def render_header():
    col1, col2 = st.columns([5, 1])
    with col1:
        st.markdown("""
        <div style="margin-bottom: 0.25rem;">
          <span class="badge">⚡ GROQ POWERED</span>
          <span class="badge">llama-3.3-70b</span>
        </div>
        <div class="hero-title">AI Auto Documentation<br>Generator</div>
        <div class="hero-sub">Generate complete developer docs in seconds — powered by Groq AI</div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        try:
            r = requests.get(f"{API_BASE}/", timeout=2)
            if r.status_code == 200:
                st.markdown('<div class="status-ok"><span class="status-dot"></span>API online</div>', unsafe_allow_html=True)
        except Exception:
            st.markdown('<div style="color:#f87171;font-size:0.72rem;font-family:\'DM Mono\',monospace;">⚠ API offline</div>', unsafe_allow_html=True)


def render_analytics(analytics: dict):
    score = analytics.get("complexity_score", 0)
    langs = analytics.get("languages", {})
    lang_str = " · ".join(f"{k} ({v})" for k, v in langs.items()) if langs else "—"

    st.markdown(f"""
    <div class="metric-grid">
      <div class="metric-card">
        <div class="metric-value">{analytics.get('total_files', 0)}</div>
        <div class="metric-label">Total Files</div>
      </div>
      <div class="metric-card">
        <div class="metric-value">{analytics.get('total_apis', 0)}</div>
        <div class="metric-label">APIs Found</div>
      </div>
      <div class="metric-card">
        <div class="metric-value">{len(langs)}</div>
        <div class="metric-label">Languages</div>
      </div>
      <div class="metric-card">
        <div class="metric-value">{score}</div>
        <div class="metric-label">Complexity / 100</div>
        <div class="complexity-bar-bg">
          <div class="complexity-bar-fill" style="width:{score}%"></div>
        </div>
      </div>
    </div>
    <div style="font-size:0.75rem;color:#475569;font-family:'DM Mono',monospace;margin-top:-0.75rem;margin-bottom:1.25rem;">
      Languages: {lang_str}
    </div>
    """, unsafe_allow_html=True)


def render_tech_stack(tech: list):
    pills = "".join(f'<span class="tech-pill">{t}</span>' for t in tech)
    st.markdown(f'<div class="glass-card"><div class="card-title">Tech Stack</div><div class="tech-pills">{pills}</div></div>', unsafe_allow_html=True)


def render_overview(overview: str):
    st.markdown(f"""
    <div class="glass-card">
      <div class="card-title">Project Overview</div>
      <div style="font-size:0.92rem;line-height:1.75;color:#cbd5e1;">{overview}</div>
    </div>
    """, unsafe_allow_html=True)


def render_folder_structure(folder_structure: list):
    rows = ""
    for item in folder_structure:
        path = item.get("path", "")
        purpose = item.get("purpose", "")
        rows += f'<div class="folder-row"><span class="folder-path">{path}</span><span class="folder-purpose">{purpose}</span></div>'
    st.markdown(f'<div class="glass-card"><div class="card-title">Folder Structure</div>{rows}</div>', unsafe_allow_html=True)


def render_api_docs(api_docs: list):
    if not api_docs:
        st.markdown('<div class="glass-card"><div class="card-title">API Documentation</div><span style="color:#475569;font-family:\'DM Mono\',monospace;font-size:0.8rem;">No API endpoints detected.</span></div>', unsafe_allow_html=True)
        return

    cards = ""
    for api in api_docs:
        method = api.get("method", "GET").upper()
        path = api.get("path", "/")
        desc = api.get("description", "")
        inputs = api.get("inputs", "")
        output = api.get("output", "")
        method_cls = f"method-{method}" if method in {"GET","POST","PUT","PATCH","DELETE"} else "method-GET"
        cards += f"""
        <div class="route-card">
          <span class="method-badge {method_cls}">{method}</span>
          <div>
            <div class="route-path">{path}</div>
            <div class="route-desc">{desc}</div>
            {"<div style='font-size:0.75rem;color:#475569;margin-top:4px;font-family:DM Mono,monospace;'>IN: "+inputs+"</div>" if inputs else ""}
            {"<div style='font-size:0.75rem;color:#475569;margin-top:2px;font-family:DM Mono,monospace;'>OUT: "+output+"</div>" if output else ""}
          </div>
        </div>
        """
    st.markdown(f'<div class="glass-card"><div class="card-title">API Documentation</div>{cards}</div>', unsafe_allow_html=True)


def render_architecture(architecture: str):
    st.markdown(f"""
    <div class="glass-card">
      <div class="card-title">Architecture</div>
      <div style="font-size:0.88rem;line-height:1.8;color:#94a3b8;">{architecture}</div>
    </div>
    """, unsafe_allow_html=True)


def render_improvements(improvements: list):
    items = "".join(f'<div class="improvement-item">💡 {imp}</div>' for imp in improvements)
    st.markdown(f'<div class="glass-card"><div class="card-title">Improvement Suggestions</div>{items}</div>', unsafe_allow_html=True)


def render_setup(setup: list):
    steps = "".join(
        f'<div style="display:flex;gap:12px;padding:0.5rem 0;border-bottom:1px solid rgba(255,255,255,0.04)">'
        f'<span style="background:rgba(96,165,250,0.15);border:1px solid rgba(96,165,250,0.3);color:#60a5fa;font-family:DM Mono,monospace;font-size:0.7rem;padding:2px 8px;border-radius:5px;flex-shrink:0;height:fit-content;">{i+1:02d}</span>'
        f'<span style="font-size:0.84rem;color:#94a3b8;">{step}</span></div>'
        for i, step in enumerate(setup)
    )
    st.markdown(f'<div class="glass-card"><div class="card-title">Setup & Installation</div>{steps}</div>', unsafe_allow_html=True)


def render_markdown_section(markdown: str):
    st.markdown('<div class="glass-card"><div class="card-title">README Preview</div></div>', unsafe_allow_html=True)
    preview = markdown[:3000] + ("\n\n_...truncated for preview_" if len(markdown) > 3000 else "")
    st.markdown(f'<div class="markdown-preview">{preview}</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "⬇ Download README.md",
            data=markdown,
            file_name="README.md",
            mime="text/markdown",
            use_container_width=True,
        )


# ─── Session State ────────────────────────────────────────────────────────────

if "result" not in st.session_state:
    st.session_state.result = None
if "scan_result" not in st.session_state:
    st.session_state.scan_result = None
if "extracted_path" not in st.session_state:
    st.session_state.extracted_path = None


# ─── Layout ───────────────────────────────────────────────────────────────────

render_header()
st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

# ── Input Section ──────────────────────────────────────────────────────────────
col_input, col_space = st.columns([3, 1])

with col_input:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">Project Source</div>', unsafe_allow_html=True)

    tab_path, tab_zip = st.tabs(["📂 Local Folder Path", "📦 Upload ZIP"])

    with tab_path:
        folder_path = st.text_input(
            "",
            placeholder="/absolute/path/to/your/project",
            label_visibility="collapsed",
            key="folder_input",
        )

    with tab_zip:
        uploaded_zip = st.file_uploader("", type=["zip"], label_visibility="collapsed", key="zip_upload")
        if uploaded_zip:
            with st.spinner("Extracting ZIP..."):
                try:
                    files = {"file": (uploaded_zip.name, uploaded_zip.getvalue(), "application/zip")}
                    r = requests.post(f"{API_BASE}/upload-zip", files=files, timeout=30)
                    if r.status_code == 200:
                        st.session_state.extracted_path = r.json()["extracted_path"]
                        st.success(f"✓ Extracted to: `{st.session_state.extracted_path}`")
                    else:
                        st.error(f"Upload failed: {r.text}")
                except Exception as e:
                    st.error(f"Error: {e}")

    st.markdown("</div>", unsafe_allow_html=True)

    # Determine active path
    active_path = st.session_state.extracted_path if st.session_state.extracted_path else (folder_path or "").strip()

    btn_col1, btn_col2 = st.columns([1, 1])
    with btn_col1:
        scan_clicked = st.button("🔍 Quick Scan", use_container_width=True, help="Scan project structure without AI")
    with btn_col2:
        analyze_clicked = st.button("⚡ Analyze & Generate Docs", use_container_width=True, help="Full AI documentation generation")


# ── Quick Scan ─────────────────────────────────────────────────────────────────
if scan_clicked:
    if not active_path:
        st.warning("Please enter a folder path or upload a ZIP file.")
    else:
        with st.spinner("Scanning project structure..."):
            try:
                r = requests.post(f"{API_BASE}/scan-project", json={"folder_path": active_path}, timeout=30)
                if r.status_code == 200:
                    st.session_state.scan_result = r.json()
                    st.success("✓ Scan complete!")
                else:
                    st.error(f"Scan failed: {r.json().get('detail', r.text)}")
            except Exception as e:
                st.error(f"Could not reach API: {e}. Make sure the FastAPI server is running.")


# ── Show Scan Preview ──────────────────────────────────────────────────────────
if st.session_state.scan_result:
    sr = st.session_state.scan_result
    analytics = sr.get("analytics", {})

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.72rem;color:#475569;font-family:DM Mono,monospace;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:0.75rem;">📊 Project Analytics</div>', unsafe_allow_html=True)
    render_analytics(analytics)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="glass-card"><div class="card-title">File Tree</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="tree-display">{sr.get("tree_string","")}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="glass-card"><div class="card-title">Detected Routes</div>', unsafe_allow_html=True)
        routes = sr.get("routes_preview", [])
        if routes:
            for route in routes:
                method = route.get("method","GET").upper()
                path_r = route.get("path","")
                method_cls = f"method-{method}" if method in {"GET","POST","PUT","PATCH","DELETE"} else "method-GET"
                st.markdown(f'<div style="display:flex;gap:8px;margin-bottom:5px;align-items:center;"><span class="method-badge {method_cls}">{method}</span><span style="font-family:DM Mono,monospace;font-size:0.8rem;color:#e2e8f0;">{path_r}</span></div>', unsafe_allow_html=True)
        else:
            st.markdown('<span style="color:#475569;font-size:0.8rem;font-family:DM Mono,monospace;">No routes detected yet.</span>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


# ── Full AI Generation ─────────────────────────────────────────────────────────
if analyze_clicked:
    if not active_path:
        st.warning("Please enter a folder path or upload a ZIP file.")
    else:
        with st.spinner("⚡ Analyzing codebase... This may take 30-60 seconds."):
            try:
                r = requests.post(
                    f"{API_BASE}/generate-docs",
                    json={"folder_path": active_path},
                    timeout=180,
                )
                if r.status_code == 200:
                    st.session_state.result = r.json()
                    st.session_state.scan_result = {"analytics": r.json().get("analytics", {}), "tree_string": "", "routes_preview": []}
                    st.success("✓ Documentation generated!")
                else:
                    detail = r.json().get("detail", r.text)
                    st.error(f"Generation failed: {detail}")
            except requests.exceptions.Timeout:
                st.error("Request timed out. The project may be too large or the AI service is slow.")
            except Exception as e:
                st.error(f"Error: {e}")


# ── Results ────────────────────────────────────────────────────────────────────
if st.session_state.result:
    res = st.session_state.result
    analytics = res.get("analytics", {})

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.72rem;color:#475569;font-family:DM Mono,monospace;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:0.75rem;">📊 Project Analytics</div>', unsafe_allow_html=True)
    render_analytics(analytics)

    # Overview + Tech
    c1, c2 = st.columns([3, 2])
    with c1:
        render_overview(res.get("project_overview", ""))
    with c2:
        render_tech_stack(res.get("tech_stack", []))

    # Folder + API
    render_folder_structure(res.get("folder_structure", []))
    render_api_docs(res.get("api_docs", []))

    # Architecture + Setup side by side
    c3, c4 = st.columns([3, 2])
    with c3:
        render_architecture(res.get("architecture", ""))
    with c4:
        render_setup(res.get("setup_instructions", []))

    # Improvements
    render_improvements(res.get("improvements", []))

    # Markdown export
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.72rem;color:#475569;font-family:DM Mono,monospace;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:1rem;">📄 Markdown Export</div>', unsafe_allow_html=True)
    render_markdown_section(res.get("markdown_output", ""))


# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-top:3rem;text-align:center;padding:1.5rem 0;border-top:1px solid rgba(255,255,255,0.05);">
  <span style="font-family:'DM Mono',monospace;font-size:0.7rem;color:#1e293b;letter-spacing:0.08em;">
    AI AUTO DOC GENERATOR · POWERED BY GROQ llama-3.3-70b-versatile
  </span>
</div>
""", unsafe_allow_html=True)
