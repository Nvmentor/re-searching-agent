"""
WsCube Tech — Content Intelligence Agent
Streamlit Web App — Premium UI
Run: streamlit run app.py
"""

import os, sys, zipfile, io
from pathlib import Path
from datetime import datetime

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
from wscube_agent import (
    ContentIntelligenceAgent, FRAMEWORKS, GOAL_FRAMEWORKS,
    VIDEO_LENGTHS, web_search, slugify, SYSTEM_PROMPT,
)

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="WsCube AI Studio",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* ── Base ── */
html, body, .stApp {
    background: #07070f !important;
    font-family: 'Inter', sans-serif !important;
    color: #e2e8f0 !important;
}
#MainMenu, footer, header, .stDeployButton { visibility: hidden; display: none; }
.block-container { padding: 1.5rem 2.5rem 4rem !important; max-width: 1400px; }

/* ── Animated mesh background ── */
.stApp::before {
    content: '';
    position: fixed; top: 0; left: 0; width: 100%; height: 100%;
    background:
        radial-gradient(ellipse 80% 60% at 10% 20%, rgba(109,40,217,.18) 0%, transparent 60%),
        radial-gradient(ellipse 60% 50% at 90% 80%, rgba(236,72,153,.13) 0%, transparent 60%),
        radial-gradient(ellipse 50% 40% at 50% 50%, rgba(16,185,129,.07) 0%, transparent 60%);
    pointer-events: none; z-index: 0;
    animation: meshPulse 12s ease-in-out infinite alternate;
}
@keyframes meshPulse {
    0%   { opacity: .7; }
    100% { opacity: 1; }
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(15,15,30,.95) !important;
    border-right: 1px solid rgba(109,40,217,.3) !important;
    backdrop-filter: blur(20px);
}
[data-testid="stSidebar"] * { color: #c4b5fd !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stTextInput label,
[data-testid="stSidebar"] .stMultiSelect label { color: #a78bfa !important; font-size:.8rem; font-weight:600; letter-spacing:.08em; text-transform:uppercase; }

/* Sidebar inputs */
[data-testid="stSidebar"] .stTextInput input,
[data-testid="stSidebar"] .stSelectbox > div > div,
[data-testid="stSidebar"] .stMultiSelect > div > div {
    background: rgba(109,40,217,.15) !important;
    border: 1px solid rgba(109,40,217,.4) !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
}
[data-testid="stSidebar"] .stTextInput input:focus {
    border-color: #7c3aed !important;
    box-shadow: 0 0 0 2px rgba(124,58,237,.3) !important;
}

/* ── Hero section ── */
.hero-wrap {
    position: relative;
    text-align: center;
    padding: 3.5rem 2rem 2.5rem;
    margin-bottom: 2rem;
    border-radius: 20px;
    overflow: hidden;
    background: linear-gradient(135deg, rgba(109,40,217,.25) 0%, rgba(236,72,153,.15) 50%, rgba(16,185,129,.12) 100%);
    border: 1px solid rgba(109,40,217,.35);
    box-shadow: 0 0 60px rgba(109,40,217,.15), inset 0 1px 0 rgba(255,255,255,.06);
}
.hero-wrap::before {
    content: '';
    position: absolute; inset: 0;
    background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%239C92AC' fill-opacity='0.03'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
    pointer-events: none;
}
.hero-badge {
    display: inline-block;
    background: linear-gradient(90deg, rgba(109,40,217,.4), rgba(236,72,153,.4));
    border: 1px solid rgba(109,40,217,.5);
    color: #c4b5fd;
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .15em;
    text-transform: uppercase;
    padding: .35rem 1.1rem;
    border-radius: 100px;
    margin-bottom: 1.2rem;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3.2rem;
    font-weight: 800;
    line-height: 1.1;
    background: linear-gradient(135deg, #fff 30%, #a78bfa 60%, #f472b6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 .8rem;
}
.hero-sub {
    color: #94a3b8;
    font-size: 1.05rem;
    font-weight: 400;
    margin: 0;
    letter-spacing: .01em;
}
.hero-pills {
    display: flex; gap: .6rem; justify-content: center; flex-wrap: wrap;
    margin-top: 1.5rem;
}
.hero-pill {
    background: rgba(255,255,255,.06);
    border: 1px solid rgba(255,255,255,.1);
    color: #94a3b8;
    font-size: .78rem;
    padding: .3rem .9rem;
    border-radius: 100px;
}

/* ── Input card ── */
.input-card {
    background: rgba(15,15,30,.7);
    border: 1px solid rgba(109,40,217,.3);
    border-radius: 16px;
    padding: 1.8rem 2rem;
    backdrop-filter: blur(12px);
    box-shadow: 0 4px 40px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.05);
    margin-bottom: 1.5rem;
}

/* ── Main text inputs ── */
.stTextInput input {
    background: rgba(109,40,217,.1) !important;
    border: 1.5px solid rgba(109,40,217,.4) !important;
    border-radius: 12px !important;
    color: #f1f5f9 !important;
    font-size: 1rem !important;
    padding: .8rem 1.1rem !important;
    height: auto !important;
    transition: all .2s ease;
}
.stTextInput input:focus {
    border-color: #7c3aed !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,.2), 0 0 20px rgba(124,58,237,.15) !important;
}
.stTextInput input::placeholder { color: #475569 !important; }

/* ── Generate button ── */
.stButton > button {
    background: linear-gradient(135deg, #7c3aed 0%, #a855f7 50%, #ec4899 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    letter-spacing: .02em !important;
    padding: .75rem 2rem !important;
    width: 100% !important;
    transition: all .25s ease !important;
    box-shadow: 0 4px 20px rgba(124,58,237,.4), 0 0 40px rgba(124,58,237,.15) !important;
    position: relative; overflow: hidden;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 30px rgba(124,58,237,.6), 0 0 60px rgba(124,58,237,.25) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Quick topic pills ── */
.quick-btn > .stButton > button {
    background: rgba(255,255,255,.04) !important;
    border: 1px solid rgba(255,255,255,.1) !important;
    color: #94a3b8 !important;
    font-size: .82rem !important;
    font-weight: 500 !important;
    padding: .5rem .8rem !important;
    border-radius: 100px !important;
    box-shadow: none !important;
    width: auto !important;
    white-space: nowrap;
}
.quick-btn > .stButton > button:hover {
    background: rgba(109,40,217,.2) !important;
    border-color: rgba(109,40,217,.5) !important;
    color: #c4b5fd !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px rgba(109,40,217,.2) !important;
}

/* ── Step progress ── */
.steps-row {
    display: flex; align-items: center; gap: 0;
    margin: 2rem 0 1.5rem; padding: 1.5rem 2rem;
    background: rgba(15,15,30,.6);
    border: 1px solid rgba(109,40,217,.2);
    border-radius: 16px;
    backdrop-filter: blur(8px);
}
.step-item {
    display: flex; flex-direction: column; align-items: center; flex: 1;
    position: relative;
}
.step-item:not(:last-child)::after {
    content: ''; position: absolute;
    top: 20px; left: calc(50% + 24px);
    width: calc(100% - 48px); height: 2px;
    background: linear-gradient(90deg, rgba(109,40,217,.5), rgba(236,72,153,.3));
}
.step-dot {
    width: 40px; height: 40px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem; font-weight: 700; margin-bottom: .5rem;
    position: relative; z-index: 1;
}
.step-dot.active {
    background: linear-gradient(135deg, #7c3aed, #a855f7);
    box-shadow: 0 0 20px rgba(124,58,237,.6);
    color: #fff;
    animation: stepPulse 2s ease-in-out infinite;
}
.step-dot.done {
    background: linear-gradient(135deg, #059669, #10b981);
    box-shadow: 0 0 16px rgba(16,185,129,.4);
    color: #fff;
}
.step-dot.idle {
    background: rgba(255,255,255,.05);
    border: 1px solid rgba(255,255,255,.1);
    color: #475569;
}
@keyframes stepPulse {
    0%, 100% { box-shadow: 0 0 20px rgba(124,58,237,.6); }
    50%       { box-shadow: 0 0 35px rgba(124,58,237,.9), 0 0 60px rgba(124,58,237,.3); }
}
.step-label { font-size: .72rem; color: #64748b; font-weight: 500; text-align: center; max-width: 80px; }
.step-label.active-label { color: #a78bfa; }
.step-label.done-label   { color: #34d399; }

/* ── 3D Script cards ── */
.script-outer {
    perspective: 1200px;
    margin: 1.5rem 0;
}
.script-card {
    background: rgba(15,15,30,.8);
    border: 1px solid rgba(109,40,217,.25);
    border-radius: 18px;
    padding: 2rem;
    position: relative; overflow: hidden;
    transition: transform .4s ease, box-shadow .4s ease;
    transform-style: preserve-3d;
    backdrop-filter: blur(12px);
    box-shadow: 0 8px 32px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.05);
}
.script-card:hover {
    transform: rotateY(-3deg) rotateX(1.5deg) translateY(-6px);
    box-shadow: 12px 20px 60px rgba(0,0,0,.6), 0 0 40px rgba(109,40,217,.2);
    border-color: rgba(109,40,217,.5);
}
.script-card::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 3px;
    border-radius: 18px 18px 0 0;
}
.script-card-1::before { background: linear-gradient(90deg, #7c3aed, #a855f7); }
.script-card-2::before { background: linear-gradient(90deg, #ec4899, #f97316); }
.script-card-3::before { background: linear-gradient(90deg, #06b6d4, #10b981); }

.script-card-num {
    position: absolute; top: 1.2rem; right: 1.5rem;
    font-size: 4rem; font-weight: 900; opacity: .04;
    font-family: 'Space Grotesk', sans-serif;
    color: #fff; line-height: 1;
    pointer-events: none;
}
.script-tag {
    display: inline-flex; align-items: center; gap: .4rem;
    font-size: .72rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase;
    padding: .3rem .9rem; border-radius: 100px; margin-bottom: 1rem;
}
.tag-1 { background: rgba(124,58,237,.2); color: #a78bfa; border: 1px solid rgba(124,58,237,.35); }
.tag-2 { background: rgba(236,72,153,.2); color: #f9a8d4; border: 1px solid rgba(236,72,153,.35); }
.tag-3 { background: rgba(6,182,212,.2);  color: #67e8f9; border: 1px solid rgba(6,182,212,.35); }

.script-card h3 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.15rem; font-weight: 700;
    color: #f1f5f9; margin: 0 0 .3rem;
}
.hook-preview {
    background: rgba(109,40,217,.12);
    border-left: 3px solid #7c3aed;
    border-radius: 0 8px 8px 0;
    padding: .7rem 1rem;
    font-size: .92rem; color: #c4b5fd;
    font-style: italic; margin: 1rem 0;
}
.cta-preview {
    background: rgba(236,72,153,.1);
    border-left: 3px solid #ec4899;
    border-radius: 0 8px 8px 0;
    padding: .6rem 1rem;
    font-size: .85rem; color: #f9a8d4;
    margin-bottom: 1rem;
}
.meta-row {
    display: flex; gap: .6rem; flex-wrap: wrap; margin: .8rem 0;
}
.meta-chip {
    background: rgba(255,255,255,.05);
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 100px;
    font-size: .74rem; color: #64748b;
    padding: .25rem .7rem;
}

/* ── Stat bar ── */
.stat-bar {
    display: flex; gap: 1.5rem; flex-wrap: wrap;
    padding: 1.5rem 2rem;
    background: rgba(15,15,30,.6);
    border: 1px solid rgba(255,255,255,.06);
    border-radius: 16px; margin: 1.5rem 0;
}
.stat-item { display: flex; flex-direction: column; }
.stat-val {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.6rem; font-weight: 700;
    background: linear-gradient(135deg, #a78bfa, #f472b6);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.stat-lbl { font-size: .72rem; color: #475569; text-transform: uppercase; letter-spacing: .08em; margin-top: .1rem; }

/* ── Section heading ── */
.section-head {
    display: flex; align-items: center; gap: .75rem;
    margin: 2.5rem 0 1.2rem;
}
.section-head-line {
    flex: 1; height: 1px;
    background: linear-gradient(90deg, rgba(109,40,217,.4), transparent);
}
.section-head h2 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.1rem; font-weight: 700;
    color: #a78bfa; margin: 0;
    white-space: nowrap;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(15,15,30,.8) !important;
    border: 1px solid rgba(109,40,217,.25) !important;
    border-radius: 12px !important;
    padding: .4rem !important;
    gap: .3rem !important;
    backdrop-filter: blur(8px);
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #64748b !important;
    border-radius: 8px !important;
    font-size: .88rem !important;
    font-weight: 600 !important;
    padding: .6rem 1.2rem !important;
    border: none !important;
    transition: all .2s !important;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(124,58,237,.5), rgba(168,85,247,.4)) !important;
    color: #e2e8f0 !important;
    box-shadow: 0 2px 12px rgba(124,58,237,.3) !important;
}
.stTabs [data-baseweb="tab-panel"] {
    background: rgba(15,15,30,.5) !important;
    border: 1px solid rgba(109,40,217,.15) !important;
    border-radius: 12px !important;
    padding: 2rem !important;
    margin-top: .5rem !important;
    backdrop-filter: blur(8px);
}

/* ── Expander ── */
.stExpander {
    background: rgba(15,15,30,.7) !important;
    border: 1px solid rgba(109,40,217,.2) !important;
    border-radius: 12px !important;
    margin-bottom: .8rem !important;
}
.stExpander > details > summary {
    color: #c4b5fd !important;
    font-weight: 600 !important;
    font-size: .95rem !important;
    padding: 1rem 1.2rem !important;
}
.stExpander > details > summary:hover { color: #e2e8f0 !important; }

/* ── Download buttons ── */
.stDownloadButton > button {
    background: rgba(16,185,129,.12) !important;
    border: 1px solid rgba(16,185,129,.35) !important;
    color: #34d399 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: .85rem !important;
    transition: all .2s !important;
}
.stDownloadButton > button:hover {
    background: rgba(16,185,129,.25) !important;
    box-shadow: 0 0 20px rgba(16,185,129,.2) !important;
    transform: translateY(-1px) !important;
}

/* ── Status / spinner ── */
.stStatus {
    background: rgba(15,15,30,.8) !important;
    border: 1px solid rgba(109,40,217,.25) !important;
    border-radius: 12px !important;
    color: #a78bfa !important;
    backdrop-filter: blur(8px);
}

/* ── Calendar table ── */
table {
    width: 100%; border-collapse: collapse;
    font-size: .88rem;
}
th {
    background: rgba(109,40,217,.25) !important;
    color: #a78bfa !important;
    font-weight: 700; font-size: .78rem;
    text-transform: uppercase; letter-spacing: .08em;
    padding: .8rem 1rem !important;
    border-bottom: 1px solid rgba(109,40,217,.3);
}
td {
    padding: .75rem 1rem !important;
    border-bottom: 1px solid rgba(255,255,255,.04) !important;
    color: #94a3b8 !important;
}
tr:hover td { background: rgba(109,40,217,.07) !important; color: #e2e8f0 !important; }

/* ── Research report ── */
.research-box {
    background: rgba(15,15,30,.6);
    border: 1px solid rgba(255,255,255,.07);
    border-radius: 12px; padding: 2rem;
}
.research-box h2 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem; font-weight: 700;
    color: #a78bfa; text-transform: uppercase;
    letter-spacing: .1em; margin: 1.5rem 0 .6rem;
}
.research-box h2:first-child { margin-top: 0; }
.research-box p, .research-box li {
    color: #94a3b8 !important; font-size: .9rem; line-height: 1.7;
}

/* ── Download zip section ── */
.zip-card {
    background: linear-gradient(135deg, rgba(124,58,237,.15), rgba(236,72,153,.1));
    border: 1px solid rgba(124,58,237,.35);
    border-radius: 18px; padding: 2.5rem 2rem;
    text-align: center;
    box-shadow: 0 0 60px rgba(124,58,237,.1);
}
.zip-card h3 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.5rem; font-weight: 700;
    color: #f1f5f9; margin: 0 0 .5rem;
}
.zip-card p { color: #64748b; font-size: .9rem; margin: 0 0 1.5rem; }

/* ── Success banner ── */
.success-banner {
    background: linear-gradient(135deg, rgba(5,150,105,.2), rgba(16,185,129,.1));
    border: 1px solid rgba(16,185,129,.35);
    border-radius: 14px; padding: 1.2rem 1.8rem;
    display: flex; align-items: center; gap: 1rem;
    margin: 1.5rem 0;
}
.success-banner span { font-size: 1.5rem; }
.success-banner p { margin: 0; color: #6ee7b7; font-weight: 600; font-size: .95rem; }
.success-banner small { color: #4ade80; font-size: .82rem; }

/* ── Divider ── */
hr {
    border: none !important;
    border-top: 1px solid rgba(255,255,255,.06) !important;
    margin: 2rem 0 !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #07070f; }
::-webkit-scrollbar-thumb { background: rgba(109,40,217,.5); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(109,40,217,.8); }
</style>
""", unsafe_allow_html=True)


# ─── Hero ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-wrap">
    <div class="hero-badge">⚡ Powered by GPT-4o + Live Web Research</div>
    <h1 class="hero-title">WsCube AI Content Studio</h1>
    <p class="hero-sub">Research → Trends → Psychology → Viral Hinglish Instagram Scripts — fully automated</p>
    <div class="hero-pills">
        <span class="hero-pill">🔍 8 Live Web Searches</span>
        <span class="hero-pill">📊 Trend Analysis</span>
        <span class="hero-pill">📱 3 Hinglish Scripts</span>
        <span class="hero-pill">📅 7-Day Calendar</span>
        <span class="hero-pill">⬇️ Instant Download</span>
    </div>
</div>
""", unsafe_allow_html=True)


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding:1.2rem 0 1rem;">
        <div style="font-family:'Space Grotesk',sans-serif; font-size:1.3rem; font-weight:800;
                    background:linear-gradient(135deg,#a78bfa,#f472b6);
                    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                    background-clip:text;">
            ⚡ WsCube Studio
        </div>
        <div style="font-size:.72rem; color:#475569; margin-top:.3rem; letter-spacing:.08em; text-transform:uppercase;">
            Content Intelligence Agent
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div style="font-size:.72rem;color:#6d28d9;font-weight:700;letter-spacing:.1em;text-transform:uppercase;margin-bottom:.5rem;">🔑 API Configuration</div>', unsafe_allow_html=True)

    api_key = st.text_input("OpenAI API Key", value=os.environ.get("OPENAI_API_KEY",""), type="password", label_visibility="collapsed", placeholder="sk-proj-...")
    st.caption("platform.openai.com → API Keys")

    tavily_key = st.text_input("Tavily Key (optional)", value=os.environ.get("TAVILY_API_KEY",""), type="password", label_visibility="collapsed", placeholder="tvly-... (richer search)")
    st.caption("Free at tavily.com — better research quality")

    st.markdown("---")
    st.markdown('<div style="font-size:.72rem;color:#6d28d9;font-weight:700;letter-spacing:.1em;text-transform:uppercase;margin-bottom:.5rem;">🎯 Content Settings</div>', unsafe_allow_html=True)

    goal = st.selectbox("Goal", ["authority","leads","reach","trending"],
        format_func=lambda x: {"authority":"🏆 Authority Building","leads":"🎯 Lead Generation","reach":"📣 Max Reach","trending":"🔥 Trending Hook"}[x])

    video_length = st.selectbox("Video Length", ["short","medium","long"],
        format_func=lambda x: {"short":"⚡ Short (15–30s)","medium":"▶️ Medium (45–60s)","long":"🎬 Long (90s+)"}[x])

    st.markdown("---")
    st.markdown('<div style="font-size:.72rem;color:#6d28d9;font-weight:700;letter-spacing:.1em;text-transform:uppercase;margin-bottom:.5rem;">📐 Frameworks (pick 3)</div>', unsafe_allow_html=True)

    default_keys = GOAL_FRAMEWORKS[goal]
    selected_fws = st.multiselect("Frameworks", list(FRAMEWORKS.keys()), default=default_keys,
        format_func=lambda k: FRAMEWORKS[k]["name"], max_selections=3, label_visibility="collapsed")

    if len(selected_fws) < 3:
        st.warning(f"Select {3-len(selected_fws)} more framework(s)")

    st.markdown("---")
    st.markdown("""
    <div style="font-size:.75rem; color:#334155; line-height:1.6; padding:.5rem 0;">
        <b style="color:#6d28d9;">How it works:</b><br>
        1. Enter any topic<br>
        2. Agent runs 8 web searches<br>
        3. GPT-4o synthesizes trends<br>
        4. 3 scripts generated per framework<br>
        5. Download all as ZIP
    </div>
    """, unsafe_allow_html=True)


# ─── Input Section ────────────────────────────────────────────────────────────
st.markdown("""
<div class="section-head">
    <h2>Enter Your Topic</h2>
    <div class="section-head-line"></div>
</div>
""", unsafe_allow_html=True)

col_inp, col_btn = st.columns([4, 1], gap="medium")
with col_inp:
    topic = st.text_input("topic", placeholder="e.g.  Google Ads Career 2025  |  Meta Ads Freelancing  |  AI Tools for Marketing", label_visibility="collapsed")
with col_btn:
    st.markdown("<div style='height:1.9rem'></div>", unsafe_allow_html=True)
    run_btn = st.button("⚡ Generate", disabled=(not topic or len(selected_fws)<3))

# Quick topics
st.markdown('<div style="display:flex;gap:.6rem;flex-wrap:wrap;margin-top:.6rem;margin-bottom:1.5rem;">', unsafe_allow_html=True)
qt_cols = st.columns(4, gap="small")
QUICK = ["Google Ads Career 2025", "Meta Ads Freelancing", "AI Tools Marketing", "SEO Career India"]
chosen_quick = None
for i, qt in enumerate(QUICK):
    with qt_cols[i]:
        st.markdown('<div class="quick-btn">', unsafe_allow_html=True)
        if st.button(qt, key=f"q{i}"):
            chosen_quick = qt
        st.markdown('</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

if chosen_quick:
    topic = chosen_quick
    run_btn = True


# ─── Pipeline ────────────────────────────────────────────────────────────────

def extract_hook_cta(script_text: str):
    hook, cta = "", ""
    lines = script_text.split("\n")
    in_hook, in_cta = False, False
    for ln in lines:
        s = ln.strip()
        if "[HOOK" in s.upper(): in_hook, in_cta = True, False; continue
        if "[BODY" in s.upper() or "[LOOP" in s.upper(): in_hook = False
        if "[CTA" in s.upper(): in_cta, in_hook = True, False; continue
        if "━━━ SCRIPT END" in s: in_cta = False
        if in_hook and s and not hook: hook = s
        if in_cta and s and not cta: cta = s
    return hook or "—", cta or "—"


def run_pipeline(topic, api_key, tavily_key, goal, video_length, frameworks):
    if api_key:   os.environ["OPENAI_API_KEY"]  = api_key
    if tavily_key: os.environ["TAVILY_API_KEY"] = tavily_key

    import openai
    client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])

    results = {}

    # Step 1 — Research
    with st.status("🔍  **Step 1 of 4** — Running 8 live web searches...", expanded=True) as s1:
        queries = [
            f"{topic} trending 2025 India",
            f"{topic} viral reels Instagram India",
            f"{topic} latest news 2025",
            f"{topic} common myths misconceptions",
            f"{topic} beginner mistakes India",
            f"{topic} tips tricks shortcuts",
            f"{topic} vs alternative comparison",
            f"{topic} salary jobs career India 2025",
        ]
        all_results = {}
        for i, q in enumerate(queries, 1):
            st.write(f"`[{i}/8]` {q}")
            all_results[q] = web_search(q, max_results=4)
        hits = sum(len(v) for v in all_results.values())
        s1.update(label=f"✅  **Step 1 Complete** — {hits} results collected", state="complete")

    research_context = "\n".join(
        f"\n### {q}\n" + "\n".join(f"- **{h['title']}**: {h['snippet']}" for h in hits_list if h.get("snippet"))
        for q, hits_list in all_results.items()
    )
    results["research_context"] = research_context

    # Step 2 — Analysis
    with st.status("📊  **Step 2 of 4** — Synthesizing trends & building topic analysis...", expanded=False) as s2:
        msg = client.chat.completions.create(model="gpt-4o", max_tokens=2500, messages=[
            {"role":"system","content":SYSTEM_PROMPT},
            {"role":"user","content":f"""Topic: {topic}\nGoal: {goal}\n\nResearch:\n{research_context}\n\nProduce:
## TOP 5 TRENDING ANGLES (India-specific, 2025)
## 3 SURPRISING / COUNTERINTUITIVE FACTS
## MOST ASKED QUESTIONS (Reddit/Quora/YouTube style)
## PAIN POINTS (20-30yr Indian job seekers)
## CURRENT NEWS HOOKS (2025)
## COMPETITOR CONTENT GAPS

Then:
📊 TOPIC ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Topic:         {topic}
Niche:         [education/career/tech/finance/motivation]
Target Person: [specific]
Viral Angle:   [best hook angle]
Emotion Hook:  [fear/curiosity/aspiration/relatability/shock]
Trending Peg:  [current event or trend]
Content Type:  [educational/storytelling/myth-busting/list/case study]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""}
        ])
        research_report = msg.choices[0].message.content
        results["research_report"] = research_report
        s2.update(label="✅  **Step 2 Complete** — Trend analysis done", state="complete")

    # Step 3 — Scripts
    scripts = []
    fw_tag_cls = ["tag-1","tag-2","tag-3"]
    fw_card_cls = ["script-card-1","script-card-2","script-card-3"]
    target_length = VIDEO_LENGTHS[video_length]

    for i, fw_key in enumerate(frameworks[:3], 1):
        fw = FRAMEWORKS[fw_key]
        with st.status(f"📱  **Step 3.{i} of 4** — Writing Script {i}/3: {fw['name']}...", expanded=False) as s3:
            msg = client.chat.completions.create(model="gpt-4o", max_tokens=2500, messages=[
                {"role":"system","content":SYSTEM_PROMPT},
                {"role":"user","content":f"""Topic: {topic}\nScript {i}/3 | Framework: {fw['name']} | Length: {target_length} | Goal: {goal}

Research:
{research_report}

Framework:
{fw['instructions']}

Output in EXACT format:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📱 SCRIPT {i} — {fw['name']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 VIRAL ANGLE:    [one punchy line]
😮 EMOTION TARGET: [emotion]
⏱️  IDEAL LENGTH:   {target_length}
🎬 VISUAL NOTE:    [what to show on screen]
🎵 AUDIO VIBE:     [audio style]

━━━ SCRIPT START ━━━

[HOOK - 0:00–0:03]
[Exact Hinglish words]

[BODY - 0:03–end]
[Line by line Hinglish dialogue]

[CTA - Last 5 sec]
[Exact CTA line]

━━━ SCRIPT END ━━━

📝 CAPTION (100–150 words, Hinglish):
[caption with emojis and line breaks]

#️⃣  HASHTAGS (20–25):
[8 niche + 8 medium + 4 trending + 5 WsCube brand]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""}
            ])
            txt = msg.choices[0].message.content
            scripts.append((fw_key, fw["name"], txt, fw_tag_cls[i-1], fw_card_cls[i-1]))
            s3.update(label=f"✅  Script {i} Done — {fw['name']}", state="complete")

    results["scripts"] = scripts

    # Step 4 — Calendar
    with st.status("📅  **Step 4 of 4** — Building 7-day content calendar...", expanded=False) as s4:
        msg = client.chat.completions.create(model="gpt-4o", max_tokens=1500, messages=[
            {"role":"system","content":SYSTEM_PROMPT},
            {"role":"user","content":f"""Topic: {topic}. We have 3 Reels scripts.
7-day Instagram content calendar:
- Reels on Tue/Thu/Sat (best days for India)
- Stories/Carousels Mon/Wed/Fri/Sun
- Optimal IST post times
- YouTube Shorts repurpose suggestions
- 3 Story ideas (poll/quiz/swipe-up)

Markdown table: | Day | Content Type | Topic / Angle | Framework | Post Time (IST) | Notes |

Then: WEEKLY THEME, 3 STORY IDEAS, CROSS-PLATFORM NOTE. English, specific."""}
        ])
        calendar = msg.choices[0].message.content
        results["calendar"] = calendar
        s4.update(label="✅  **Step 4 Complete** — Calendar ready", state="complete")

    # Save files
    slug = slugify(topic)
    out = Path("outputs") / slug
    scr = out / "scripts"
    scr.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    (out/"research-report.md").write_text(f"# Research Report: {topic}\n_{ts}_\n\n{research_context}\n", encoding="utf-8")
    (out/"trend-analysis.md").write_text(f"# Trend Analysis: {topic}\n_{ts}_\n\n{research_report}\n", encoding="utf-8")
    for i,(fw_key,_,txt,_,_) in enumerate(scripts,1):
        (scr/f"script-0{i}-{fw_key.replace('_','-')}.md").write_text(f"# Script {i}: {topic}\n_{ts}_\n\n{txt}\n", encoding="utf-8")
    (out/"content-calendar-suggestions.md").write_text(f"# Content Calendar: {topic}\n_{ts}_\n\n{calendar}\n", encoding="utf-8")
    results["output_dir"] = out

    return results


def make_zip(out_dir):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(out_dir.rglob("*.md")):
            zf.write(f, f.relative_to(out_dir.parent))
    return buf.getvalue()


# ─── Run ──────────────────────────────────────────────────────────────────────
if run_btn and topic:
    if not api_key and not os.environ.get("OPENAI_API_KEY"):
        st.error("Please enter your OpenAI API key in the sidebar."); st.stop()
    if len(selected_fws) < 3:
        st.error("Please select exactly 3 frameworks in the sidebar."); st.stop()

    st.markdown("---")
    st.markdown(f"""
    <div class="section-head">
        <h2>🚀 Running Pipeline</h2>
        <div class="section-head-line"></div>
    </div>
    <div style="color:#64748b; font-size:.88rem; margin-bottom:1.5rem;">
        Topic: <span style="color:#a78bfa; font-weight:600;">{topic}</span> &nbsp;·&nbsp;
        Goal: <span style="color:#f472b6; font-weight:600;">{goal.title()}</span> &nbsp;·&nbsp;
        Length: <span style="color:#34d399; font-weight:600;">{VIDEO_LENGTHS[video_length]}</span>
    </div>
    """, unsafe_allow_html=True)

    try:
        results = run_pipeline(topic, api_key, tavily_key, goal, video_length, selected_fws)
    except Exception as e:
        st.error(f"Pipeline error: {e}"); st.stop()

    # Success banner
    st.markdown(f"""
    <div class="success-banner">
        <span>✅</span>
        <div>
            <p>Pipeline complete! All 5 files saved.</p>
            <small>Saved to: outputs/{slugify(topic)}/</small>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Stats
    n_hits = len(results["research_context"].split("\n- "))
    st.markdown(f"""
    <div class="stat-bar">
        <div class="stat-item"><div class="stat-val">8</div><div class="stat-lbl">Web Searches</div></div>
        <div class="stat-item"><div class="stat-val">{n_hits}</div><div class="stat-lbl">Research Hits</div></div>
        <div class="stat-item"><div class="stat-val">3</div><div class="stat-lbl">Scripts Generated</div></div>
        <div class="stat-item"><div class="stat-val">7</div><div class="stat-lbl">Days Planned</div></div>
        <div class="stat-item"><div class="stat-val">5</div><div class="stat-lbl">Files Saved</div></div>
    </div>
    """, unsafe_allow_html=True)

    # Tabs
    st.markdown("---")
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Trend Analysis", "📱 3 Scripts", "📅 Content Calendar", "⬇️ Download"])

    # ── Tab 1: Research ──
    with tab1:
        st.markdown('<div class="research-box">', unsafe_allow_html=True)
        st.markdown(results["research_report"])
        st.markdown('</div>', unsafe_allow_html=True)
        st.download_button("⬇️ Download Trend Analysis", results["research_report"].encode("utf-8"),
            "trend-analysis.md", "text/markdown", key="dl_trend")

    # ── Tab 2: Scripts ──
    with tab2:
        for i, (fw_key, fw_name, script_text, tag_cls, card_cls) in enumerate(results["scripts"], 1):
            hook, cta = extract_hook_cta(script_text)
            fw_icon = {"hook_loop":"🎣","pas":"🎯","story_arc":"📖","myth_buster":"💥","list_format":"📋","trending_news":"🔥"}.get(fw_key,"📱")

            st.markdown(f"""
            <div class="script-outer">
              <div class="script-card {card_cls}">
                <div class="script-card-num">{i}</div>
                <div class="script-tag {tag_cls}">{fw_icon} Script {i} &nbsp;·&nbsp; {fw_name}</div>
                <h3>{topic}</h3>
                <div class="meta-row">
                  <span class="meta-chip">⏱ {VIDEO_LENGTHS[video_length]}</span>
                  <span class="meta-chip">🎯 {goal.title()}</span>
                </div>
                <div style="font-size:.75rem;color:#475569;font-weight:600;text-transform:uppercase;letter-spacing:.08em;margin:.8rem 0 .3rem;">Hook (0:00 – 0:03)</div>
                <div class="hook-preview">"{hook}"</div>
                <div style="font-size:.75rem;color:#475569;font-weight:600;text-transform:uppercase;letter-spacing:.08em;margin:.8rem 0 .3rem;">CTA</div>
                <div class="cta-preview">"{cta}"</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander(f"📄 View Full Script {i} — {fw_name}", expanded=False):
                st.markdown(script_text)
            st.download_button(f"⬇️ Download Script {i}", script_text.encode("utf-8"),
                f"script-0{i}-{fw_key.replace('_','-')}.md", "text/markdown", key=f"dl_s{i}")

    # ── Tab 3: Calendar ──
    with tab3:
        st.markdown(results["calendar"])
        st.download_button("⬇️ Download Content Calendar", results["calendar"].encode("utf-8"),
            "content-calendar-suggestions.md", "text/markdown", key="dl_cal")

    # ── Tab 4: Download ──
    with tab4:
        out_dir = results["output_dir"]
        zip_bytes = make_zip(out_dir)
        st.markdown(f"""
        <div class="zip-card">
            <h3>⬇️ Download Everything</h3>
            <p>All 5 files bundled in one ZIP — ready to use</p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
        st.download_button("⬇️ Download ZIP — All Files", zip_bytes,
            f"wscube-{slugify(topic)}.zip", "application/zip", key="dl_zip",
            use_container_width=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Files included in ZIP:**")
        for f in sorted(out_dir.rglob("*.md")):
            st.markdown(f"- `{f.relative_to(out_dir.parent)}`")
        st.markdown(f"\n**Saved on disk at:** `{out_dir.resolve()}`")


# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; margin-top:4rem; padding:2rem 0 1rem;
            border-top:1px solid rgba(255,255,255,.05);">
    <div style="font-family:'Space Grotesk',sans-serif; font-size:.95rem; font-weight:700;
                background:linear-gradient(135deg,#a78bfa,#f472b6);
                -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;">
        WsCube Tech — Content Intelligence Agent
    </div>
    <div style="color:#334155; font-size:.78rem; margin-top:.4rem;">
        Powered by GPT-4o · DuckDuckGo Search · Built for WsCube Tech Content Team
    </div>
</div>
""", unsafe_allow_html=True)
