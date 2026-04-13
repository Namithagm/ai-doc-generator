"""
frontend/ui.py  (v2 — Enhanced)
Premium dark-themed Streamlit UI for the AI System Design Interview Simulator.
New in v2:
  • Analytics dashboard tab with radar chart, timeline, dimension heatmap
  • Progressive hint system (3 levels, Socratic)
  • Clarifying questions panel before answering
  • Component checklist (ideal components tracker)
  • Inline Mermaid diagram preview (via iframe)
  • HTML report download per session
  • Session delete from history
Run with: streamlit run app/frontend/ui.py
"""

import os
import sys
import time
import ast
import requests
import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from dotenv import load_dotenv
load_dotenv()

BACKEND = os.getenv("BACKEND_URL", "http://localhost:8000")

# ══════════════════════════════════════════════════════════════════════════════
# Page config
# ══════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="AI System Design Simulator",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ══════════════════════════════════════════════════════════════════════════════
# Global CSS
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

html, body, [class*="css"] { font-family:'Syne',sans-serif; background:#050a14; color:#e2e8f0; }

.stApp {
    background:
        radial-gradient(ellipse 80% 50% at 20% 10%, rgba(56,189,248,0.07) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 80%, rgba(168,85,247,0.06) 0%, transparent 60%),
        #050a14;
}

.glass { background:rgba(15,23,42,.75); border:1px solid rgba(148,163,184,.12);
         border-radius:16px; padding:24px 28px; backdrop-filter:blur(12px);
         margin-bottom:18px; box-shadow:0 8px 32px rgba(0,0,0,.4); }

.hero { font-size:2.4rem; font-weight:800;
        background:linear-gradient(135deg,#38bdf8,#818cf8,#c084fc);
        -webkit-background-clip:text; -webkit-text-fill-color:transparent;
        background-clip:text; letter-spacing:-.03em; }

.sub { color:#64748b; font-size:.9rem; margin-top:4px; font-family:'Space Mono',monospace; }

.q-box { background:linear-gradient(135deg,rgba(56,189,248,.08),rgba(129,140,248,.08));
         border:1px solid rgba(56,189,248,.25); border-radius:12px;
         padding:18px 22px; font-size:1.1rem; font-weight:700; color:#e0f2fe;
         margin-bottom:16px; }

.score-num { font-family:'Space Mono',monospace; font-size:3.2rem; font-weight:700;
             background:linear-gradient(135deg,#38bdf8,#818cf8);
             -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }

.timer { font-family:'Space Mono',monospace; font-size:2.2rem; font-weight:700;
         text-align:center; padding:10px; border-radius:10px;
         background:rgba(0,0,0,.3); border:1px solid rgba(148,163,184,.1); }
.t-green  { color:#4ade80; }
.t-yellow { color:#facc15; }
.t-red    { color:#f87171; animation:pulse 1s infinite; }
@keyframes pulse { 0%,100%{opacity:1}50%{opacity:.45} }

.chip { display:inline-block; padding:3px 11px; border-radius:999px; font-size:.78rem;
        margin:3px; font-family:'Space Mono',monospace; }
.c-g { background:rgba(74,222,128,.12); color:#4ade80; border:1px solid rgba(74,222,128,.25); }
.c-r { background:rgba(248,113,113,.12); color:#f87171; border:1px solid rgba(248,113,113,.25); }
.c-y { background:rgba(250,204,21,.12);  color:#facc15; border:1px solid rgba(250,204,21,.25); }
.c-b { background:rgba(56,189,248,.12);  color:#38bdf8; border:1px solid rgba(56,189,248,.25); }
.c-p { background:rgba(192,132,252,.12); color:#c084fc; border:1px solid rgba(192,132,252,.25); }

.dim-row { display:flex; justify-content:space-between; padding:7px 12px;
           background:rgba(255,255,255,.025); border-radius:8px; margin-bottom:7px;
           border:1px solid rgba(255,255,255,.05); }
.dim-l { font-size:.82rem; color:#94a3b8; }
.dim-v { font-family:'Space Mono',monospace; font-size:.88rem; }

.roadmap-item { display:flex; gap:12px; align-items:flex-start; padding:10px 14px;
                background:rgba(129,140,248,.07); border-left:3px solid #818cf8;
                border-radius:0 8px 8px 0; margin-bottom:8px;
                font-size:.88rem; color:#c7d2fe; }
.rm-num { font-family:'Space Mono',monospace; color:#818cf8; font-weight:700; min-width:22px; }

.hint-box { background:rgba(56,189,248,.07); border:1px solid rgba(56,189,248,.2);
            border-radius:10px; padding:14px 18px; margin:8px 0;
            font-size:.9rem; color:#bae6fd; line-height:1.6; }

.cq-item { padding:8px 14px; background:rgba(192,132,252,.07);
           border-left:3px solid #c084fc; border-radius:0 8px 8px 0;
           margin-bottom:8px; font-size:.88rem; color:#e9d5ff; }

.comp-check { display:flex; align-items:flex-start; gap:10px; padding:9px 14px;
              background:rgba(255,255,255,.02); border:1px solid rgba(255,255,255,.05);
              border-radius:9px; margin-bottom:7px; font-size:.85rem; }
.comp-name { color:#e2e8f0; font-weight:700; margin-bottom:2px; }
.comp-why  { color:#64748b; font-size:.78rem; }

.sb-row { display:flex; align-items:center; gap:14px; padding:11px 15px;
          border-radius:10px; background:rgba(255,255,255,.025);
          border:1px solid rgba(255,255,255,.05); margin-bottom:8px; }
.sb-rank { font-family:'Space Mono',monospace; color:#64748b; width:26px; text-align:center; }
.sb-rank-top { color:#facc15!important; }
.sb-q { flex:1; font-size:.86rem; color:#cbd5e1; }
.sb-score { font-family:'Space Mono',monospace; font-size:1.05rem; font-weight:700; }

.stat-card { text-align:center; }
.stat-num  { font-family:'Space Mono',monospace; font-size:2rem; font-weight:700;
             background:linear-gradient(135deg,#38bdf8,#818cf8);
             -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; }
.stat-lbl  { color:#64748b; font-size:.78rem; margin-top:2px; }

/* Streamlit overrides */
.stButton>button { background:linear-gradient(135deg,#38bdf8,#818cf8)!important;
                   color:#050a14!important; border:none!important; border-radius:10px!important;
                   font-weight:700!important; font-family:'Syne',sans-serif!important;
                   padding:9px 22px!important; transition:opacity .2s!important; }
.stButton>button:hover { opacity:.82!important; }
div[data-testid="stTextArea"] textarea {
    background:rgba(15,23,42,.8)!important; border:1px solid rgba(148,163,184,.18)!important;
    border-radius:10px!important; color:#e2e8f0!important;
    font-family:'Space Mono',monospace!important; font-size:.88rem!important; }
div[data-testid="stSelectbox"]>div {
    background:rgba(15,23,42,.8)!important; border:1px solid rgba(148,163,184,.18)!important;
    border-radius:10px!important; color:#e2e8f0!important; }
.stProgress>div>div { background:linear-gradient(90deg,#38bdf8,#818cf8)!important; }
.stTabs [data-baseweb="tab"] { color:#64748b!important; font-family:'Syne',sans-serif!important; }
.stTabs [aria-selected="true"] { color:#38bdf8!important; border-bottom-color:#38bdf8!important; }
div[data-testid="metric-container"] {
    background:rgba(15,23,42,.6)!important; border:1px solid rgba(148,163,184,.1)!important;
    border-radius:10px!important; padding:12px!important; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# Session state
# ══════════════════════════════════════════════════════════════════════════════

_DEFAULTS = {
    "question": None, "difficulty": "Intermediate",
    "timer_seconds": 0, "timer_start": None,
    "interview_active": False, "result": None, "submitted": False,
    "hint_level": 0, "current_hint": None,
    "clarifying_questions": None, "ideal_components": None,
    "show_clarifying": False, "show_components": False,
}
for k, v in _DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ══════════════════════════════════════════════════════════════════════════════
# Helpers
# ══════════════════════════════════════════════════════════════════════════════

def api_post(endpoint: str, payload: dict) -> dict:
    try:
        r = requests.post(f"{BACKEND}{endpoint}", json=payload, timeout=90)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot reach backend. Start: `uvicorn app.main:app --reload`")
        return {}
    except requests.exceptions.HTTPError as exc:
        detail = ""
        try: detail = exc.response.json().get("detail", "")
        except Exception: pass
        st.error(f"❌ Backend error: {detail or exc}")
        return {}

def api_get(endpoint: str) -> dict:
    try:
        r = requests.get(f"{BACKEND}{endpoint}", timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as exc:
        st.error(f"❌ {exc}")
        return {}

def api_delete(endpoint: str) -> dict:
    try:
        r = requests.delete(f"{BACKEND}{endpoint}", timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as exc:
        st.error(f"❌ {exc}")
        return {}

def fmt_time(s: int) -> str:
    m, sec = divmod(max(0, s), 60)
    return f"{m:02d}:{sec:02d}"

def score_color(s) -> str:
    s = int(s or 0)
    if s >= 80: return "#4ade80"
    if s >= 60: return "#facc15"
    if s >= 40: return "#fb923c"
    return "#f87171"

def chips(items: list, cls: str) -> str:
    if not items: return "<span style='color:#64748b;font-size:.8rem'>None</span>"
    return "".join(f'<span class="chip {cls}">{i}</span>' for i in items)

def safe_list(raw) -> list:
    if isinstance(raw, list): return raw
    try:
        r = ast.literal_eval(str(raw))
        return r if isinstance(r, list) else []
    except Exception:
        return []

def mermaid_iframe(mermaid_src: str) -> str:
    return f"""
    <div id="mm-wrap" style="background:#0f172a;border-radius:12px;padding:20px;
         border:1px solid rgba(148,163,184,.12);min-height:260px">
      <div class="mermaid">{mermaid_src}</div>
    </div>
    <script type="module">
      import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
      mermaid.initialize({{startOnLoad:true,theme:'dark',
        themeVariables:{{primaryColor:'#1e3a5f',edgeLabelBackground:'#0f172a',
        tertiaryColor:'#1e293b'}}}});
    </script>
    """

def reset_interview():
    for k, v in _DEFAULTS.items():
        st.session_state[k] = v

# ══════════════════════════════════════════════════════════════════════════════
# Header
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""
<div class="glass" style="margin-bottom:24px;display:flex;justify-content:space-between;align-items:center">
  <div>
    <div class="hero">🏗️ AI System Design Simulator</div>
    <div class="sub">Groq · llama-3.3-70b-versatile · FAANG-level evaluation</div>
  </div>
  <div style="text-align:right;color:#475569;font-size:.75rem;font-family:'Space Mono',monospace">
    v2.0 · FastAPI + Streamlit
  </div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# Tabs
# ══════════════════════════════════════════════════════════════════════════════

tab_iv, tab_sb, tab_hist, tab_analytics = st.tabs([
    "🎯  Interview", "🏆  Scoreboard", "📜  History", "📊  Analytics",
])

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 ── INTERVIEW
# ─────────────────────────────────────────────────────────────────────────────
with tab_iv:

    if not st.session_state.question:
        st.markdown("""
        <div class="glass" style="text-align:center;padding:44px">
          <div style="font-size:3.5rem;margin-bottom:12px">🏗️</div>
          <h2 style="font-weight:800;color:#e2e8f0;margin-bottom:8px">Ready to practise?</h2>
          <p style="color:#64748b;max-width:460px;margin:0 auto">
            Select a difficulty, click <strong>Generate Question</strong>, then answer within
            the time limit. Get AI-powered evaluation, a score out of 100, and a personalised
            improvement roadmap.
          </p>
        </div>
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:14px">
          <div class="glass" style="text-align:center">
            <div style="font-size:1.8rem">🟢</div>
            <h3 style="color:#4ade80;margin:6px 0">Beginner</h3>
            <p style="color:#64748b;font-size:.82rem">15 min · URL Shortener, Pastebin, Chat</p>
          </div>
          <div class="glass" style="text-align:center">
            <div style="font-size:1.8rem">🟡</div>
            <h3 style="color:#facc15;margin:6px 0">Intermediate</h3>
            <p style="color:#64748b;font-size:.82rem">25 min · Twitter, Dropbox, Instagram</p>
          </div>
          <div class="glass" style="text-align:center">
            <div style="font-size:1.8rem">🔴</div>
            <h3 style="color:#f87171;margin:6px 0">Advanced</h3>
            <p style="color:#64748b;font-size:.82rem">40 min · Uber, Netflix, WhatsApp, YouTube</p>
          </div>
        </div>
        """, unsafe_allow_html=True)

    col_d, col_b, _ = st.columns([2, 2, 4])
    with col_d:
        difficulty = st.selectbox(
            "Difficulty",
            ["Beginner", "Intermediate", "Advanced"],
            index=["Beginner","Intermediate","Advanced"].index(st.session_state.difficulty),
        )
        st.session_state.difficulty = difficulty

    with col_b:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("⚡ Generate Question", use_container_width=True):
            with st.spinner("Generating via Groq..."):
                data = api_post("/generate-question", {"difficulty": difficulty})
            if data:
                st.session_state.question         = data["question"]
                st.session_state.timer_seconds    = data["timer_seconds"]
                st.session_state.timer_start      = time.time()
                st.session_state.interview_active = True
                st.session_state.result           = None
                st.session_state.submitted        = False
                st.session_state.hint_level       = 0
                st.session_state.current_hint     = None
                st.session_state.clarifying_questions = None
                st.session_state.ideal_components = None
                st.session_state.show_clarifying  = False
                st.session_state.show_components  = False
                st.rerun()

    # ── Active interview ───────────────────────────────────────────────────────
    if st.session_state.question and not st.session_state.submitted:
        st.markdown(
            f'<div class="q-box">🎯 {st.session_state.question}</div>',
            unsafe_allow_html=True,
        )

        # Tool row
        tc1, tc2, tc3, _ = st.columns([1, 1, 1, 3])
        with tc1:
            if st.button("❓ Clarifying Qs", use_container_width=True):
                if not st.session_state.clarifying_questions:
                    with st.spinner("Fetching..."):
                        d = api_post("/clarifying-questions-for-question",
                                     {"question": st.session_state.question})
                    st.session_state.clarifying_questions = d.get("clarifying_questions", [])
                st.session_state.show_clarifying = not st.session_state.show_clarifying
        with tc2:
            if st.button("📋 Components", use_container_width=True):
                if not st.session_state.ideal_components:
                    with st.spinner("Fetching..."):
                        d = api_post("/ideal-components",
                                     {"question": st.session_state.question})
                    st.session_state.ideal_components = d.get("components", [])
                st.session_state.show_components = not st.session_state.show_components
        with tc3:
            h_lvl = st.session_state.hint_level
            if st.button(f"💡 Hint ({h_lvl}/3)", use_container_width=True, disabled=h_lvl >= 3):
                next_lvl = h_lvl + 1
                partial  = st.session_state.get("_partial_answer", "")
                with st.spinner(f"Generating level-{next_lvl} hint..."):
                    d = api_post("/hint", {
                        "question": st.session_state.question,
                        "user_partial_answer": partial,
                        "hint_level": next_lvl,
                    })
                if d:
                    st.session_state.hint_level   = next_lvl
                    st.session_state.current_hint = d.get("hint", "")

        if st.session_state.show_clarifying and st.session_state.clarifying_questions:
            st.markdown('<div class="glass" style="margin-bottom:10px">', unsafe_allow_html=True)
            st.markdown("**❓ Ask your interviewer these first:**")
            for cq in st.session_state.clarifying_questions:
                st.markdown(f'<div class="cq-item">→ {cq}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        if st.session_state.show_components and st.session_state.ideal_components:
            st.markdown('<div class="glass" style="margin-bottom:10px">', unsafe_allow_html=True)
            st.markdown("**📋 Components to address:**")
            for comp in st.session_state.ideal_components:
                if isinstance(comp, dict):
                    n = comp.get("component",""); w = comp.get("why_important","")
                    st.markdown(
                        f'<div class="comp-check"><span style="color:#818cf8">◇</span>'
                        f'<div><div class="comp-name">{n}</div>'
                        f'<div class="comp-why">{w}</div></div></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(f'<div class="comp-check">◇ {comp}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        if st.session_state.current_hint:
            lvl_labels = {1:"🟢 Nudge","2":"🟡 Direction","3":"🔴 Guidance"}
            lbl = lvl_labels.get(st.session_state.hint_level, "Hint")
            st.markdown(
                f'<div class="hint-box"><strong>{lbl}</strong><br>'
                f'{st.session_state.current_hint}</div>',
                unsafe_allow_html=True,
            )

        col_ans, col_side = st.columns([3, 1])

        with col_side:
            elapsed   = int(time.time() - (st.session_state.timer_start or time.time()))
            remaining = st.session_state.timer_seconds - elapsed
            cls = "t-red" if remaining <= 60 else ("t-yellow" if remaining <= st.session_state.timer_seconds * 0.33 else "t-green")
            st.markdown(f'<div class="glass"><div class="timer {cls}">{fmt_time(remaining)}</div>', unsafe_allow_html=True)
            st.progress(max(0.0, remaining / max(1, st.session_state.timer_seconds)))
            diff_col = {"Beginner":"#4ade80","Intermediate":"#facc15","Advanced":"#f87171"}
            dc = diff_col.get(st.session_state.difficulty,"#e2e8f0")
            st.markdown(f"<p style='text-align:center;color:{dc};font-weight:700;margin:6px 0 0'>"
                        f"{st.session_state.difficulty}</p></div>", unsafe_allow_html=True)

            st.markdown("""
            <div class="glass" style="font-size:.78rem">
              <p style="color:#64748b;margin-bottom:8px;font-weight:700">SCORING</p>
              <div style="color:#94a3b8;line-height:2.1">
                ⚡ Scalability /20<br>
                ✅ Correctness /20<br>
                🔧 Optimization /20<br>
                🛡️ Reliability /20<br>
                📦 Completeness /20
              </div>
            </div>""", unsafe_allow_html=True)

        with col_ans:
            user_answer = st.text_area(
                "Your Architecture Design",
                height=360,
                placeholder="Describe your system design...\n\nInclude: load balancing, caching, DB choice, message queues, CDN, fault tolerance, scalability...",
                key="ua_box",
            )
            st.session_state["_partial_answer"] = user_answer

            cs, cr = st.columns([3, 1])
            with cs:
                if st.button("🚀 Submit Answer" if remaining > 0 else "⛔ Auto-Submit", use_container_width=True):
                    if not user_answer.strip():
                        st.warning("Write something before submitting.")
                    else:
                        with st.spinner("🤖 AI evaluating..."):
                            result = api_post("/submit-answer", {
                                "question":    st.session_state.question,
                                "difficulty":  st.session_state.difficulty,
                                "user_answer": user_answer,
                            })
                        if result:
                            st.session_state.result    = result
                            st.session_state.submitted = True
                            st.rerun()
            with cr:
                if st.button("🔄 Reset", use_container_width=True):
                    reset_interview()
                    st.rerun()

        time.sleep(1)
        st.rerun()

    # ── Results ───────────────────────────────────────────────────────────────
    elif st.session_state.submitted and st.session_state.result:
        r = st.session_state.result
        st.markdown("---")
        st.markdown("## 📊 Evaluation Results")

        c1, c2, c3 = st.columns([1, 1, 2])
        with c1:
            sc = r["total_score"]
            sc_col = score_color(sc)
            gmap = {"S":"🏆 Outstanding","A":"⭐ Excellent","B":"✅ Good",
                    "C":"📘 Average","D":"⚠️ Below Avg","F":"❌ Needs Work"}
            gdesc = gmap.get(r.get("grade","F"),"")
            st.markdown(f"""
            <div class="glass" style="text-align:center">
              <p style="color:#64748b;margin:0;font-size:.8rem">TOTAL SCORE</p>
              <div class="score-num" style="color:{sc_col}">{sc}</div>
              <p style="color:#64748b;font-size:.75rem">/100</p>
              <p style="color:{sc_col};font-weight:700;margin-top:4px">{r.get('grade','F')} — {gdesc}</p>
            </div>""", unsafe_allow_html=True)

        with c2:
            try:
                import plotly.graph_objects as go
                scores = r.get("scores", {})
                cats = ["Scalability","Correctness","Optimization","Reliability","Completeness"]
                vals_pct = [scores.get(k.lower(),0)/20*100 for k in cats]
                fig = go.Figure(go.Scatterpolar(
                    r=vals_pct+[vals_pct[0]], theta=cats+[cats[0]],
                    fill='toself', fillcolor='rgba(56,189,248,0.15)',
                    line=dict(color='#38bdf8',width=2),
                    marker=dict(color='#818cf8',size=7),
                ))
                fig.update_layout(
                    polar=dict(bgcolor='rgba(0,0,0,0)',
                               radialaxis=dict(visible=True,range=[0,100],color='#475569',
                                               gridcolor='#1e293b',tickfont=dict(size=8,color='#64748b')),
                               angularaxis=dict(color='#94a3b8',gridcolor='#1e293b')),
                    paper_bgcolor='rgba(0,0,0,0)',
                    margin=dict(l=30,r=30,t=20,b=20), height=230, showlegend=False,
                )
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
            except ImportError:
                st.info("Install plotly for radar chart.")

        with c3:
            scores = r.get("scores", {})
            dim_map = {"scalability":"⚡ Scalability","correctness":"✅ Correctness",
                       "optimization":"🔧 Optimization","reliability":"🛡️ Reliability",
                       "completeness":"📦 Completeness"}
            st.markdown('<div class="glass">', unsafe_allow_html=True)
            for key, label in dim_map.items():
                val = scores.get(key, 0)
                st.markdown(
                    f'<div class="dim-row"><span class="dim-l">{label}</span>'
                    f'<span class="dim-v" style="color:{score_color(val*5)}">{val}/20</span></div>',
                    unsafe_allow_html=True,
                )
                st.progress(val / 20)
            st.markdown('</div>', unsafe_allow_html=True)

        ev = r.get("evaluation", {})
        e1, e2 = st.columns(2)
        with e1:
            st.markdown('<div class="glass"><b>💪 Strengths</b><br>', unsafe_allow_html=True)
            st.markdown(chips(ev.get("strengths",[]), "c-g"), unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with e2:
            st.markdown('<div class="glass"><b>⚠️ Weaknesses</b><br>', unsafe_allow_html=True)
            st.markdown(chips(ev.get("weaknesses",[]), "c-r"), unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        e3, e4 = st.columns(2)
        with e3:
            st.markdown('<div class="glass"><b>🔍 Missing Concepts</b><br>', unsafe_allow_html=True)
            st.markdown(chips(ev.get("missing_concepts",[]), "c-y"), unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with e4:
            st.markdown('<div class="glass"><b>🚧 Bottlenecks</b><br>', unsafe_allow_html=True)
            st.markdown(chips(ev.get("bottlenecks",[]), "c-r"), unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        if ev.get("improvements"):
            st.markdown('<div class="glass"><b>🛠️ Suggested Improvements</b><br>', unsafe_allow_html=True)
            st.markdown(chips(ev.get("improvements",[]), "c-b"), unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        roadmap = r.get("roadmap", [])
        if roadmap:
            st.markdown("### 🗺️ Personalised Learning Roadmap")
            st.markdown('<div class="glass">', unsafe_allow_html=True)
            for i, item in enumerate(roadmap, 1):
                st.markdown(
                    f'<div class="roadmap-item"><span class="rm-num">{i:02d}</span>{item}</div>',
                    unsafe_allow_html=True,
                )
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("### 🏗️ Architecture Diagram")
        dtab1, dtab2 = st.tabs(["🌐 Live Preview", "📄 Source"])
        with dtab1:
            mermaid_src = r.get("diagram_mermaid", "")
            if mermaid_src:
                st.components.v1.html(mermaid_iframe(mermaid_src), height=340, scrolling=False)
            else:
                st.info("No Mermaid source available.")
        with dtab2:
            dc1, dc2 = st.columns(2)
            with dc1:
                st.markdown("**Graphviz DOT**")
                st.code(r.get("diagram_dot",""), language="dot")
                st.caption("Run: `dot -Tpng architecture.dot -o out.png`")
            with dc2:
                st.markdown("**Mermaid**")
                st.code(r.get("diagram_mermaid",""), language="text")
                st.caption("Paste at mermaid.live")

        session_id = r.get("session_id")
        cn, cr2 = st.columns([2,1])
        with cn:
            if st.button("🎯 Start New Interview", use_container_width=True):
                reset_interview()
                st.rerun()
        with cr2:
            if session_id:
                st.markdown(
                    f"<a href='{BACKEND}/session/{session_id}/report' target='_blank'>"
                    f"<button style='width:100%;background:rgba(51,65,85,.8);"
                    f"color:#e2e8f0;border:1px solid rgba(148,163,184,.2);border-radius:10px;"
                    f"padding:9px 22px;font-family:Syne,sans-serif;font-weight:700;cursor:pointer'>"
                    f"📄 Download Report</button></a>",
                    unsafe_allow_html=True,
                )

# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 ── SCOREBOARD
# ─────────────────────────────────────────────────────────────────────────────
with tab_sb:
    st.markdown("## 🏆 Leaderboard")
    if st.button("🔄 Refresh", key="sb_ref"): st.rerun()

    data = api_get("/scoreboard")
    rows = data.get("scoreboard", [])

    if not rows:
        st.markdown('<div class="glass" style="text-align:center;padding:40px;color:#64748b">No sessions yet.</div>', unsafe_allow_html=True)
    else:
        medals = {1:"🥇",2:"🥈",3:"🥉"}
        dchip  = {"Beginner":"c-g","Intermediate":"c-y","Advanced":"c-r"}
        for i, row in enumerate(rows, 1):
            rank = medals.get(i, f"#{i}")
            rcls = "sb-rank-top" if i <= 3 else ""
            q_s  = (row["question"][:65]+"…") if len(row["question"])>65 else row["question"]
            sc   = row["score"]
            dcls = dchip.get(row.get("difficulty",""),"c-b")
            st.markdown(f"""
            <div class="sb-row">
              <div class="sb-rank {rcls}">{rank}</div>
              <div class="sb-q">{q_s}</div>
              <span class="chip {dcls}" style="font-size:.72rem">{row.get('difficulty','')}</span>
              <div class="sb-score" style="color:{score_color(sc)}">{sc}/100</div>
              <div style="color:#475569;font-size:.72rem;font-family:'Space Mono',monospace">
                {row.get('created_at','')[:10]}
              </div>
            </div>""", unsafe_allow_html=True)

        try:
            import plotly.graph_objects as go
            sl = [r["score"] for r in rows]
            fig = go.Figure(go.Histogram(x=sl, nbinsx=10, marker_color="#818cf8", opacity=0.8))
            fig.update_layout(
                title="Score Distribution",
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#94a3b8",
                xaxis=dict(title="Score",gridcolor="#1e293b"),
                yaxis=dict(title="Count",gridcolor="#1e293b"),
                margin=dict(l=20,r=20,t=40,b=20), height=260,
            )
            st.plotly_chart(fig, use_container_width=True)
        except ImportError:
            pass

# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 ── HISTORY
# ─────────────────────────────────────────────────────────────────────────────
with tab_hist:
    st.markdown("## 📜 Interview History")
    if st.button("🔄 Refresh", key="h_ref"): st.rerun()

    data = api_get("/history")
    rows = data.get("history", [])

    if not rows:
        st.markdown('<div class="glass" style="text-align:center;padding:40px;color:#64748b">No history yet.</div>', unsafe_allow_html=True)
    else:
        for row in rows:
            sc  = row["score"]
            sid = row["id"]
            qt  = row.get("question","")[:75]
            with st.expander(f"🎯 {qt}  —  {sc}/100  [{row.get('difficulty','')}]  {row.get('created_at','')[:10]}"):
                cl, cr = st.columns([1,2])
                with cl:
                    st.markdown(f"""
                    <div class="glass">
                      <div class="score-num" style="font-size:2rem;color:{score_color(sc)}">{sc}</div>
                      <div style="color:#64748b;font-size:.75rem">/100 · {row.get('difficulty','')}</div>
                      <div style="color:#475569;font-size:.72rem;font-family:'Space Mono',monospace;margin-top:8px">
                        {row.get('created_at','')[:10]}
                      </div>
                      <div style="margin-top:14px">
                        <a href="{BACKEND}/session/{sid}/report" target="_blank"
                           style="color:#38bdf8;font-size:.78rem;text-decoration:none">📄 Open Report ↗</a>
                      </div>
                    </div>""", unsafe_allow_html=True)
                with cr:
                    sl_s = safe_list(row.get("strengths",[]))
                    sl_w = safe_list(row.get("weaknesses",[]))
                    sl_i = safe_list(row.get("improvements",[]))
                    sl_r = safe_list(row.get("roadmap",[]))
                    if sl_s:
                        st.markdown("**💪 Strengths**")
                        st.markdown(chips(sl_s,"c-g"), unsafe_allow_html=True)
                    if sl_w:
                        st.markdown("**⚠️ Weaknesses**")
                        st.markdown(chips(sl_w,"c-r"), unsafe_allow_html=True)
                    if sl_i:
                        st.markdown("**🛠️ Improvements**")
                        st.markdown(chips(sl_i,"c-b"), unsafe_allow_html=True)
                    if sl_r:
                        st.markdown("**🗺️ Roadmap (top 4)**")
                        for i, item in enumerate(sl_r[:4], 1):
                            st.markdown(
                                f'<div class="roadmap-item"><span class="rm-num">{i:02d}</span>{item}</div>',
                                unsafe_allow_html=True,
                            )
                if st.button(f"🗑️ Delete #{sid}", key=f"del_{sid}"):
                    api_delete(f"/session/{sid}")
                    st.success(f"Session #{sid} deleted.")
                    time.sleep(0.5)
                    st.rerun()

# ─────────────────────────────────────────────────────────────────────────────
# TAB 4 ── ANALYTICS
# ─────────────────────────────────────────────────────────────────────────────
with tab_analytics:
    st.markdown("## 📊 Analytics Dashboard")
    if st.button("🔄 Refresh", key="a_ref"): st.rerun()

    analytics = api_get("/analytics")
    if not analytics or not analytics.get("overall", {}).get("total_sessions"):
        st.info("Complete some interviews first to see analytics.")
    else:
        overall  = analytics.get("overall", {})
        by_diff  = analytics.get("by_difficulty", [])
        dims     = analytics.get("dimensions", {})
        timeline = analytics.get("score_timeline", [])

        # KPIs
        k1, k2, k3, k4 = st.columns(4)
        for col, label, val, icon in [
            (k1,"Total Sessions", overall.get("total_sessions",0), "🎯"),
            (k2,"Avg Score",      overall.get("avg_score",0),      "📈"),
            (k3,"Best Score",     overall.get("best_score",0),     "🏆"),
            (k4,"Worst Score",    overall.get("worst_score",0),    "📉"),
        ]:
            with col:
                st.markdown(f"""
                <div class="glass stat-card">
                  <div style="font-size:1.5rem">{icon}</div>
                  <div class="stat-num">{val}</div>
                  <div class="stat-lbl">{label}</div>
                </div>""", unsafe_allow_html=True)

        # Score timeline
        if timeline:
            try:
                import plotly.graph_objects as go, statistics
                dates  = [t["created_at"][:10] for t in timeline]
                scores = [t["score"] for t in timeline]
                diffs  = [t.get("difficulty","") for t in timeline]
                cmap   = {"Beginner":"#4ade80","Intermediate":"#facc15","Advanced":"#f87171"}
                mcolors = [cmap.get(d,"#818cf8") for d in diffs]

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=list(range(len(dates))), y=scores,
                    mode='lines+markers',
                    line=dict(color='#38bdf8',width=2),
                    marker=dict(color=mcolors,size=9,line=dict(color='#050a14',width=1)),
                    hovertext=[f"{d}: {s}/100 ({df})" for d,s,df in zip(dates,scores,diffs)],
                    hoverinfo='text',
                ))
                if len(scores) >= 3:
                    w=3
                    rolling=[statistics.mean(scores[max(0,i-w+1):i+1]) for i in range(len(scores))]
                    fig.add_trace(go.Scatter(
                        x=list(range(len(dates))), y=rolling,
                        mode='lines', line=dict(color='#c084fc',width=1.5,dash='dot'),
                        name='Rolling avg',
                    ))
                fig.update_layout(
                    title="Score Progression (last 30 sessions)",
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                    font_color='#94a3b8',
                    xaxis=dict(gridcolor='#1e293b',showticklabels=False,title='Session'),
                    yaxis=dict(gridcolor='#1e293b',title='Score',range=[0,105]),
                    margin=dict(l=20,r=20,t=40,b=20), height=280, showlegend=False,
                )
                st.plotly_chart(fig, use_container_width=True)
            except ImportError:
                st.info("Install plotly for charts.")

        # Radar + Bar side by side
        ca, cb = st.columns(2)
        with ca:
            st.markdown("**📡 Avg Dimension Scores**")
            if dims:
                try:
                    import plotly.graph_objects as go
                    cats = ["Scalability","Correctness","Optimization","Reliability","Completeness"]
                    vals = [(dims.get(k.lower(),0) or 0)/20*100 for k in cats]
                    fig = go.Figure(go.Scatterpolar(
                        r=vals+[vals[0]], theta=cats+[cats[0]],
                        fill='toself', fillcolor='rgba(192,132,252,0.15)',
                        line=dict(color='#c084fc',width=2),
                        marker=dict(color='#818cf8',size=7),
                    ))
                    fig.update_layout(
                        polar=dict(bgcolor='rgba(0,0,0,0)',
                                   radialaxis=dict(visible=True,range=[0,100],color='#475569',
                                                   gridcolor='#1e293b',tickfont=dict(size=8,color='#64748b')),
                                   angularaxis=dict(color='#94a3b8',gridcolor='#1e293b')),
                        paper_bgcolor='rgba(0,0,0,0)',
                        margin=dict(l=40,r=40,t=20,b=20), height=300, showlegend=False,
                    )
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
                except ImportError:
                    for k,v in dims.items():
                        st.progress((v or 0)/20, text=f"{k}: {v}/20")

        with cb:
            st.markdown("**🎯 Avg Score by Difficulty**")
            if by_diff:
                try:
                    import plotly.graph_objects as go
                    dlabels  = [d["difficulty"] for d in by_diff]
                    avg_sc   = [d["avg_score"] or 0 for d in by_diff]
                    cnts     = [d["count"] for d in by_diff]
                    bcolors  = {"Beginner":"#4ade80","Intermediate":"#facc15","Advanced":"#f87171"}
                    bcs      = [bcolors.get(d,"#818cf8") for d in dlabels]
                    fig = go.Figure(go.Bar(
                        x=dlabels, y=avg_sc, marker_color=bcs, opacity=0.85,
                        text=[f"{s:.0f}" for s in avg_sc], textposition='outside',
                        textfont=dict(color='#e2e8f0',size=11),
                        customdata=cnts,
                        hovertemplate='%{x}<br>Avg: %{y:.1f}/100<br>Sessions: %{customdata}<extra></extra>',
                    ))
                    fig.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                        font_color='#94a3b8',
                        xaxis=dict(gridcolor='#1e293b'),
                        yaxis=dict(gridcolor='#1e293b',range=[0,115]),
                        margin=dict(l=20,r=20,t=20,b=20), height=300,
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except ImportError:
                    for d in by_diff:
                        st.markdown(f"**{d['difficulty']}**: {d['avg_score']}/100 ({d['count']} sessions)")

        # Weakness word cloud
        all_w = analytics.get("all_weaknesses", [])
        if all_w:
            st.markdown("**🔍 Most Frequent Weak Areas**")
            from collections import Counter
            import re
            wc: Counter = Counter()
            stop = {"a","an","the","is","in","of","to","and","or","for","with","that",
                    "are","not","this","it","its","by","at","be","on","from","as","was","has"}
            for raw in all_w:
                try:
                    items = ast.literal_eval(raw) if isinstance(raw, str) else raw
                    for item in (items if isinstance(items, list) else []):
                        words = re.findall(r'\b[a-zA-Z]{4,}\b', str(item).lower())
                        wc.update(w for w in words if w not in stop)
                except Exception:
                    pass
            top = wc.most_common(15)
            if top:
                mx = top[0][1]
                st.markdown('<div class="glass" style="line-height:2.5">', unsafe_allow_html=True)
                for word, cnt in top:
                    sz = 0.75 + (cnt/mx)*0.95
                    op = 0.45 + (cnt/mx)*0.55
                    st.markdown(
                        f'<span style="font-size:{sz:.2f}rem;opacity:{op:.2f};'
                        f'color:#f87171;margin:0 8px;font-family:Space Mono,monospace">'
                        f'{word}<sup style="font-size:.55em;color:#64748b;margin-left:2px">{cnt}</sup></span>',
                        unsafe_allow_html=True,
                    )
                st.markdown('</div>', unsafe_allow_html=True)
