"""
app.py — AI Interview Trainer Agent
Streamlit UI  •  Premium IBM Carbon Glassmorphism Design
"""

import random
import streamlit as st

from config import (
    APP_TITLE, APP_ICON, IBM_COLORS, JOB_ROLES,
    EXPERIENCE_LEVELS, INTERVIEW_TYPES,
    SAMPLE_QUESTIONS, SCORE_CATEGORIES,
)
from resume_parser import parse_resume
from interview_agent import (
    summarize_resume,
    extract_skills,
    generate_interview_questions,
    evaluate_answers,
)

# ──────────────────────────────────────────────────────────────────────────────
# Page config  (must be first Streamlit call)
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────────────────────────────────────
# Global CSS — Premium IBM Carbon Glassmorphism
# ──────────────────────────────────────────────────────────────────────────────
def inject_css() -> None:
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

/* ═══════════════════════════════════════════════
   BASE & RESET
═══════════════════════════════════════════════ */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stAppViewBlockContainer"] {
    background: #0a0f1e !important;
    font-family: 'IBM Plex Sans', 'Segoe UI', system-ui, sans-serif !important;
    color: #e8eaf0 !important;
}

[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed;
    inset: 0;
    background:
        radial-gradient(ellipse 80% 60% at 20% 10%, rgba(15,98,254,0.18) 0%, transparent 60%),
        radial-gradient(ellipse 60% 50% at 80% 80%, rgba(138,63,252,0.12) 0%, transparent 55%),
        radial-gradient(ellipse 50% 40% at 50% 50%, rgba(8,189,186,0.06) 0%, transparent 60%);
    pointer-events: none;
    z-index: 0;
}

[data-testid="block-container"] {
    position: relative;
    z-index: 1;
    padding-top: 0 !important;
    padding-bottom: 3rem !important;
}

/* ═══════════════════════════════════════════════
   SIDEBAR — glassmorphism panel
═══════════════════════════════════════════════ */
[data-testid="stSidebar"] {
    background: rgba(15, 20, 40, 0.85) !important;
    backdrop-filter: blur(20px) saturate(160%) !important;
    -webkit-backdrop-filter: blur(20px) saturate(160%) !important;
    border-right: 1px solid rgba(255,255,255,0.08) !important;
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.5rem !important; }
[data-testid="stSidebar"] .block-container { padding-top: 0 !important; }

/* Sidebar brand */
.sb-brand {
    display: flex; align-items: center; gap: 0.65rem;
    padding: 0 0.5rem 1.4rem;
    border-bottom: 1px solid rgba(255,255,255,0.07);
    margin-bottom: 1.2rem;
}
.sb-brand-icon {
    width: 38px; height: 38px; border-radius: 10px;
    background: linear-gradient(135deg, #0f62fe 0%, #8a3ffc 100%);
    display: flex; align-items: center; justify-content: center;
    font-size: 1.2rem; flex-shrink: 0;
    box-shadow: 0 4px 16px rgba(15,98,254,0.35);
}
.sb-brand-text { line-height: 1.2; }
.sb-brand-title { font-size: 0.82rem; font-weight: 700; color: #e8eaf0; letter-spacing: 0.02em; }
.sb-brand-sub   { font-size: 0.65rem; color: rgba(255,255,255,0.4); text-transform: uppercase; letter-spacing: 0.1em; }

/* Sidebar nav section label */
.sb-section {
    font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.14em; color: rgba(255,255,255,0.3);
    padding: 0 0.5rem; margin-bottom: 0.5rem;
}

/* Override Streamlit button in sidebar */
[data-testid="stSidebar"] div.stButton > button {
    background: transparent !important;
    border: 1px solid transparent !important;
    color: rgba(255,255,255,0.65) !important;
    border-radius: 10px !important;
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    padding: 0.55rem 0.9rem !important;
    text-align: left !important;
    width: 100% !important;
    transition: all 0.2s ease !important;
    letter-spacing: 0.01em !important;
}
[data-testid="stSidebar"] div.stButton > button:hover {
    background: rgba(15,98,254,0.15) !important;
    border-color: rgba(15,98,254,0.3) !important;
    color: #ffffff !important;
}
[data-testid="stSidebar"] div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, rgba(15,98,254,0.25), rgba(138,63,252,0.18)) !important;
    border-color: rgba(15,98,254,0.5) !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    box-shadow: 0 2px 12px rgba(15,98,254,0.2) !important;
}

/* Sidebar status card */
.sb-status {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 0.9rem 1rem;
    margin: 0 0 0.8rem;
}
.sb-status-title {
    font-size: 0.62rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.12em; color: #0f62fe; margin-bottom: 0.7rem;
}
.sb-status-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 0.28rem 0; border-bottom: 1px solid rgba(255,255,255,0.05);
    font-size: 0.78rem;
}
.sb-status-row:last-child { border-bottom: none; }
.sb-status-key { color: rgba(255,255,255,0.4); }
.sb-status-val { font-weight: 600; color: #e8eaf0; font-size: 0.75rem; max-width: 110px; text-align: right; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

/* Sidebar divider */
.sb-divider {
    border: none; border-top: 1px solid rgba(255,255,255,0.07);
    margin: 1rem 0;
}

/* ═══════════════════════════════════════════════
   HERO HEADER
═══════════════════════════════════════════════ */
.hero {
    background: linear-gradient(135deg, #0f1b3d 0%, #0d3380 35%, #1a1060 70%, #0a0f1e 100%);
    border: 1px solid rgba(15,98,254,0.25);
    border-radius: 20px;
    padding: 2rem 2.4rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
    box-shadow: 0 8px 40px rgba(15,98,254,0.2), inset 0 1px 0 rgba(255,255,255,0.08);
}
.hero::before {
    content: '';
    position: absolute; top: -60px; right: -60px;
    width: 280px; height: 280px; border-radius: 50%;
    background: radial-gradient(circle, rgba(15,98,254,0.2) 0%, transparent 70%);
    pointer-events: none;
}
.hero::after {
    content: '';
    position: absolute; bottom: -40px; left: 30%;
    width: 200px; height: 200px; border-radius: 50%;
    background: radial-gradient(circle, rgba(138,63,252,0.12) 0%, transparent 70%);
    pointer-events: none;
}
.hero-inner {
    display: flex; align-items: center; gap: 1.2rem; position: relative; z-index: 1;
}
.hero-icon {
    width: 52px; height: 52px; border-radius: 14px; flex-shrink: 0;
    background: linear-gradient(135deg, #0f62fe, #8a3ffc);
    display: flex; align-items: center; justify-content: center;
    font-size: 1.6rem;
    box-shadow: 0 6px 24px rgba(15,98,254,0.4);
}
.hero-title { font-size: 1.5rem; font-weight: 700; color: #ffffff; letter-spacing: -0.01em; line-height: 1.2; }
.hero-sub   { font-size: 0.82rem; color: rgba(255,255,255,0.55); margin-top: 0.2rem; letter-spacing: 0.01em; }
.hero-badge {
    margin-left: auto; background: rgba(15,98,254,0.25);
    border: 1px solid rgba(15,98,254,0.5); border-radius: 20px;
    padding: 0.25rem 0.8rem; font-size: 0.68rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 0.1em; color: #7eb3ff;
    flex-shrink: 0;
}

/* ═══════════════════════════════════════════════
   STEP TIMELINE
═══════════════════════════════════════════════ */
.timeline {
    display: flex; align-items: center; gap: 0;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px; padding: 0.9rem 1.4rem;
    margin-bottom: 2rem; overflow-x: auto;
}
.tl-step { display: flex; align-items: center; gap: 0.55rem; flex-shrink: 0; }
.tl-dot {
    width: 30px; height: 30px; border-radius: 50%; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.72rem; font-weight: 700; transition: all 0.3s ease;
}
.tl-dot-pending  { background: rgba(255,255,255,0.07); color: rgba(255,255,255,0.3); border: 1.5px solid rgba(255,255,255,0.1); }
.tl-dot-done     { background: linear-gradient(135deg,#08bdba,#0f9d8f); color: #fff; border: none; box-shadow: 0 2px 10px rgba(8,189,186,0.4); }
.tl-dot-active   { background: linear-gradient(135deg,#0f62fe,#8a3ffc); color: #fff; border: none; box-shadow: 0 2px 14px rgba(15,98,254,0.5); }
.tl-label        { font-size: 0.75rem; white-space: nowrap; }
.tl-label-pending  { color: rgba(255,255,255,0.3); }
.tl-label-done     { color: rgba(255,255,255,0.55); }
.tl-label-active   { color: #ffffff; font-weight: 600; }
.tl-line {
    height: 2px; width: 28px; flex-shrink: 0; border-radius: 2px;
    background: rgba(255,255,255,0.08); margin: 0 0.3rem;
}
.tl-line-done { background: linear-gradient(90deg,#08bdba,rgba(8,189,186,0.3)); }

/* ═══════════════════════════════════════════════
   SECTION HEADINGS
═══════════════════════════════════════════════ */
.sec-eyebrow {
    font-size: 0.68rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.14em; color: #4d8eff; margin-bottom: 0.35rem;
}
.sec-title {
    font-size: 1.7rem; font-weight: 700; color: #ffffff;
    letter-spacing: -0.02em; line-height: 1.2; margin-bottom: 0.35rem;
}
.sec-sub { font-size: 0.9rem; color: rgba(255,255,255,0.5); line-height: 1.6; margin-bottom: 1.6rem; }

/* ═══════════════════════════════════════════════
   GLASS CARDS
═══════════════════════════════════════════════ */
.g-card {
    background: rgba(255,255,255,0.05);
    backdrop-filter: blur(12px) saturate(140%);
    -webkit-backdrop-filter: blur(12px) saturate(140%);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 16px;
    padding: 1.5rem 1.6rem;
    margin-bottom: 1rem;
    transition: border-color 0.25s ease, box-shadow 0.25s ease;
    box-shadow: 0 4px 24px rgba(0,0,0,0.25);
}
.g-card:hover { border-color: rgba(15,98,254,0.3); box-shadow: 0 8px 32px rgba(15,98,254,0.12); }
.g-card-blue  { border-left: 3px solid #0f62fe; }
.g-card-teal  { border-left: 3px solid #08bdba; }
.g-card-purple{ border-left: 3px solid #8a3ffc; }
.g-card-amber { border-left: 3px solid #f1c21b; }
.g-card-green { border-left: 3px solid #42be65; }
.g-card-red   { border-left: 3px solid #fa4d56; }

.g-card-icon {
    width: 42px; height: 42px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.2rem; margin-bottom: 0.9rem;
}
.g-card-icon-blue   { background: rgba(15,98,254,0.15); }
.g-card-icon-teal   { background: rgba(8,189,186,0.15); }
.g-card-icon-purple { background: rgba(138,63,252,0.15); }
.g-card h3 { font-size: 0.95rem; font-weight: 700; color: #ffffff; margin-bottom: 0.4rem; }
.g-card p  { font-size: 0.83rem; color: rgba(255,255,255,0.5); line-height: 1.65; margin: 0; }

/* Feature card — home page */
.feat-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px; padding: 1.6rem 1.5rem;
    transition: all 0.3s cubic-bezier(.4,0,.2,1);
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
    height: 100%;
}
.feat-card:hover {
    transform: translateY(-4px);
    border-color: rgba(15,98,254,0.35);
    box-shadow: 0 12px 40px rgba(15,98,254,0.15);
}

/* ═══════════════════════════════════════════════
   HOW-IT-WORKS STEPS
═══════════════════════════════════════════════ */
.how-step {
    display: flex; gap: 1rem; align-items: flex-start; margin-bottom: 1.3rem;
}
.how-num {
    width: 36px; height: 36px; border-radius: 50%; flex-shrink: 0;
    background: linear-gradient(135deg, #0f62fe, #8a3ffc);
    color: #fff; font-size: 0.8rem; font-weight: 700;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 4px 16px rgba(15,98,254,0.35);
}
.how-body strong { display: block; font-size: 0.88rem; font-weight: 600; color: #ffffff; margin-bottom: 0.2rem; }
.how-body span   { font-size: 0.81rem; color: rgba(255,255,255,0.45); line-height: 1.5; }

/* ═══════════════════════════════════════════════
   BUTTONS
═══════════════════════════════════════════════ */
/* Primary */
div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #0f62fe 0%, #5b35d5 100%) !important;
    border: none !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    letter-spacing: 0.03em !important;
    border-radius: 10px !important;
    padding: 0.65rem 1.6rem !important;
    transition: all 0.25s cubic-bezier(.4,0,.2,1) !important;
    box-shadow: 0 4px 20px rgba(15,98,254,0.35) !important;
}
div.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #0353e9 0%, #4e2ec1 100%) !important;
    box-shadow: 0 6px 28px rgba(15,98,254,0.5) !important;
    transform: translateY(-1px) !important;
}
div.stButton > button[kind="primary"]:active { transform: translateY(0) !important; }

/* Secondary */
div.stButton > button:not([kind="primary"]) {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    color: rgba(255,255,255,0.8) !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
    border-radius: 10px !important;
    padding: 0.65rem 1.6rem !important;
    transition: all 0.2s ease !important;
}
div.stButton > button:not([kind="primary"]):hover {
    background: rgba(255,255,255,0.1) !important;
    border-color: rgba(255,255,255,0.22) !important;
    color: #ffffff !important;
}

/* ═══════════════════════════════════════════════
   FORM ELEMENTS
═══════════════════════════════════════════════ */
[data-testid="stSelectbox"] > div > div,
[data-testid="stSlider"] {
    background: rgba(255,255,255,0.05) !important;
    border-radius: 10px !important;
}
[data-testid="stSelectbox"] label,
[data-testid="stSlider"] label,
[data-testid="stTextArea"] label,
[data-testid="stFileUploader"] label {
    color: rgba(255,255,255,0.7) !important;
    font-size: 0.83rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.02em !important;
}
[data-testid="stSelectbox"] > div > div > div {
    color: #e8eaf0 !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 10px !important;
    background: rgba(255,255,255,0.06) !important;
}
[data-testid="stTextArea"] textarea {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 12px !important;
    color: #e8eaf0 !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-size: 0.88rem !important;
    line-height: 1.65 !important;
    resize: vertical !important;
}
[data-testid="stTextArea"] textarea:focus {
    border-color: rgba(15,98,254,0.6) !important;
    box-shadow: 0 0 0 3px rgba(15,98,254,0.12) !important;
}
[data-testid="stTextArea"] textarea::placeholder { color: rgba(255,255,255,0.25) !important; }

/* File uploader */
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.04) !important;
    border: 2px dashed rgba(15,98,254,0.3) !important;
    border-radius: 14px !important;
    padding: 1.2rem !important;
    transition: border-color 0.2s ease !important;
}
[data-testid="stFileUploader"]:hover { border-color: rgba(15,98,254,0.6) !important; }

/* Slider track */
[data-testid="stSlider"] [role="slider"] { background: #0f62fe !important; }

/* Expander */
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}
[data-testid="stExpander"] summary {
    color: rgba(255,255,255,0.7) !important;
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    padding: 0.7rem 1rem !important;
}
[data-testid="stExpander"] summary:hover { color: #ffffff !important; }

/* Alert / info boxes */
[data-testid="stAlert"] {
    border-radius: 12px !important;
    border: none !important;
}
.stSuccess { background: rgba(66,190,101,0.12) !important; color: #6ee49a !important; }
.stWarning { background: rgba(241,194,27,0.12)  !important; color: #f5d657 !important; }
.stInfo    { background: rgba(15,98,254,0.12)   !important; color: #7eb3ff !important; }

/* Code block */
[data-testid="stCode"] {
    background: rgba(0,0,0,0.35) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 10px !important;
}

/* ═══════════════════════════════════════════════
   PROGRESS BAR (interview)
═══════════════════════════════════════════════ */
.prog-track {
    background: rgba(255,255,255,0.07); border-radius: 8px;
    height: 8px; overflow: hidden;
    box-shadow: inset 0 1px 3px rgba(0,0,0,0.3);
}
.prog-fill {
    background: linear-gradient(90deg, #0f62fe, #8a3ffc);
    height: 100%; border-radius: 8px;
    box-shadow: 0 0 10px rgba(15,98,254,0.5);
    transition: width 0.5s cubic-bezier(.4,0,.2,1);
}

/* ═══════════════════════════════════════════════
   Q CHIP & TAGS
═══════════════════════════════════════════════ */
.q-chip {
    display: inline-flex; align-items: center; gap: 0.4rem;
    background: rgba(15,98,254,0.15);
    border: 1px solid rgba(15,98,254,0.35);
    color: #7eb3ff; font-size: 0.7rem; font-weight: 700;
    padding: 0.22rem 0.75rem; border-radius: 20px;
    text-transform: uppercase; letter-spacing: 0.08em;
    margin-bottom: 0.8rem;
}
.tag {
    display: inline-block;
    background: rgba(255,255,255,0.07);
    border: 1px solid rgba(255,255,255,0.1);
    color: rgba(255,255,255,0.6); border-radius: 6px;
    font-size: 0.72rem; padding: 0.2rem 0.6rem; margin-right: 0.35rem;
}

/* ═══════════════════════════════════════════════
   CIRCULAR SCORE INDICATOR (SVG-based)
═══════════════════════════════════════════════ */
.score-ring-wrap {
    display: flex; flex-direction: column; align-items: center; gap: 0.5rem;
}
.score-ring-label {
    font-size: 0.7rem; font-weight: 600; text-transform: uppercase;
    letter-spacing: 0.08em; color: rgba(255,255,255,0.45); text-align: center;
}

/* ═══════════════════════════════════════════════
   RESULTS OVERALL BANNER
═══════════════════════════════════════════════ */
.result-banner {
    background: linear-gradient(135deg, rgba(15,30,70,0.9), rgba(25,15,60,0.9));
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 20px; padding: 2rem 2.4rem;
    display: flex; align-items: center; gap: 2.5rem;
    margin-bottom: 1.8rem;
    box-shadow: 0 8px 40px rgba(0,0,0,0.35);
    position: relative; overflow: hidden;
}
.result-banner::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; bottom: 0;
    background: linear-gradient(135deg, rgba(15,98,254,0.08) 0%, rgba(138,63,252,0.05) 100%);
    pointer-events: none;
}
.rb-score-num {
    font-size: 4.5rem; font-weight: 800; line-height: 1;
    letter-spacing: -0.04em; position: relative; z-index: 1;
}
.rb-details { position: relative; z-index: 1; }
.rb-title  { font-size: 1.25rem; font-weight: 700; color: #ffffff; margin-bottom: 0.2rem; }
.rb-grade  { font-size: 0.95rem; font-weight: 600; margin-bottom: 0.4rem; }
.rb-meta   { font-size: 0.8rem; color: rgba(255,255,255,0.4); }

/* ═══════════════════════════════════════════════
   BAR CHART (results)
═══════════════════════════════════════════════ */
.bar-row { margin-bottom: 1rem; }
.bar-header { display: flex; justify-content: space-between; margin-bottom: 0.35rem; }
.bar-cat   { font-size: 0.83rem; color: rgba(255,255,255,0.75); font-weight: 500; }
.bar-score { font-size: 0.83rem; font-weight: 700; }
.bar-track { background: rgba(255,255,255,0.07); border-radius: 8px; height: 10px; overflow: hidden; }
.bar-fill  { height: 100%; border-radius: 8px; transition: width 0.8s cubic-bezier(.4,0,.2,1); }

/* ═══════════════════════════════════════════════
   INSIGHT ITEMS
═══════════════════════════════════════════════ */
.insight-row {
    display: flex; gap: 0.6rem; align-items: flex-start; margin-bottom: 0.55rem;
}
.insight-check { color: #42be65; font-weight: 800; font-size: 0.9rem; margin-top: 0.05rem; flex-shrink: 0; }
.insight-text  { font-size: 0.85rem; color: rgba(255,255,255,0.7); }

/* ═══════════════════════════════════════════════
   DIVIDER
═══════════════════════════════════════════════ */
.g-divider {
    border: none; border-top: 1px solid rgba(255,255,255,0.07); margin: 1.5rem 0;
}

/* ═══════════════════════════════════════════════
   FOOTER
═══════════════════════════════════════════════ */
.g-footer {
    text-align: center; font-size: 0.72rem; color: rgba(255,255,255,0.25);
    border-top: 1px solid rgba(255,255,255,0.06);
    padding-top: 1rem; margin-top: 3rem; letter-spacing: 0.05em;
}

/* ═══════════════════════════════════════════════
   MISC OVERRIDES
═══════════════════════════════════════════════ */
/* Hide default streamlit menu / footer */
#MainMenu, footer { visibility: hidden; }
/* Scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: rgba(255,255,255,0.03); }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.15); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.25); }

/* Metric tiles on results page */
.metric-glass {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.09);
    border-radius: 16px; padding: 1.2rem 0.8rem; text-align: center;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
    transition: all 0.25s ease;
}
.metric-glass:hover { border-color: rgba(15,98,254,0.3); transform: translateY(-2px); }
.metric-val   { font-size: 2.2rem; font-weight: 800; line-height: 1.1; letter-spacing: -0.03em; }
.metric-label { font-size: 0.68rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: rgba(255,255,255,0.4); margin-top: 0.25rem; }

/* Upload zone message text */
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] span { color: rgba(255,255,255,0.5) !important; }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# Colour helpers
# ──────────────────────────────────────────────────────────────────────────────
def _score_colour(val: int) -> str:
    if val >= 75: return "#42be65"
    if val >= 50: return "#f1c21b"
    return "#fa4d56"

def _score_gradient(val: int) -> str:
    if val >= 75: return "linear-gradient(135deg,#42be65,#0bba6a)"
    if val >= 50: return "linear-gradient(135deg,#f1c21b,#e8a800)"
    return "linear-gradient(135deg,#fa4d56,#d9252e)"

def _grade_label(val: int) -> str:
    if val >= 85: return "Outstanding"
    if val >= 75: return "Excellent"
    if val >= 65: return "Good"
    if val >= 50: return "Fair"
    return "Needs Practice"


# ──────────────────────────────────────────────────────────────────────────────
# Reusable UI components
# ──────────────────────────────────────────────────────────────────────────────
def hero(subtitle: str = "") -> None:
    sub_html = f'<div class="hero-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f'<div class="hero"><div class="hero-inner">'
        f'<div class="hero-icon">🎯</div>'
        f'<div><div class="hero-title">{APP_TITLE}</div>{sub_html}</div>'
        f'<span class="hero-badge">IBM watsonx · Beta</span>'
        f'</div></div>',
        unsafe_allow_html=True,
    )


def section_heading(eyebrow: str, title: str, sub: str = "") -> None:
    st.markdown(f'<p class="sec-eyebrow">{eyebrow}</p>', unsafe_allow_html=True)
    st.markdown(f'<h2 class="sec-title">{title}</h2>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<p class="sec-sub">{sub}</p>', unsafe_allow_html=True)


def divider() -> None:
    st.markdown('<hr class="g-divider">', unsafe_allow_html=True)


def footer() -> None:
    st.markdown(
        '<div class="g-footer">AI Interview Trainer Agent &nbsp;·&nbsp; '
        'IBM Carbon Design &nbsp;·&nbsp; Powered by watsonx.ai &nbsp;·&nbsp; v1.0.0</div>',
        unsafe_allow_html=True,
    )


def render_timeline(current: int) -> None:
    steps = ["Home", "Resume", "Configure", "Interview", "Results"]
    parts = ['<div class="timeline">']
    for i, label in enumerate(steps, 1):
        if i < current:
            dot_cls, lbl_cls, icon = "tl-dot tl-dot-done",    "tl-label tl-label-done",    "✓"
        elif i == current:
            dot_cls, lbl_cls, icon = "tl-dot tl-dot-active",  "tl-label tl-label-active",  str(i)
        else:
            dot_cls, lbl_cls, icon = "tl-dot tl-dot-pending", "tl-label tl-label-pending", str(i)
        parts.append(
            f'<div class="tl-step">'
            f'<div class="{dot_cls}">{icon}</div>'
            f'<span class="{lbl_cls}">{label}</span>'
            f'</div>'
        )
        if i < len(steps):
            line_cls = "tl-line tl-line-done" if i < current else "tl-line"
            parts.append(f'<div class="{line_cls}"></div>')
    parts.append('</div>')
    st.markdown("".join(parts), unsafe_allow_html=True)


def circular_score(score: int, label: str, size: int = 90) -> str:
    """Return an SVG circular ring score indicator as HTML."""
    r = (size - 14) // 2
    circ = 2 * 3.14159 * r
    filled = circ * score / 100
    colour = _score_colour(score)
    return (
        f'<div class="score-ring-wrap">'
        f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
        f'<circle cx="{size//2}" cy="{size//2}" r="{r}" fill="none" '
        f'stroke="rgba(255,255,255,0.07)" stroke-width="7"/>'
        f'<circle cx="{size//2}" cy="{size//2}" r="{r}" fill="none" '
        f'stroke="{colour}" stroke-width="7" stroke-linecap="round" '
        f'stroke-dasharray="{filled:.1f} {circ:.1f}" '
        f'transform="rotate(-90 {size//2} {size//2})" '
        f'style="filter:drop-shadow(0 0 6px {colour}88)"/>'
        f'<text x="{size//2}" y="{size//2 + 1}" text-anchor="middle" dominant-baseline="middle" '
        f'fill="{colour}" font-size="16" font-weight="800" font-family="IBM Plex Sans,sans-serif">{score}</text>'
        f'</svg>'
        f'<div class="score-ring-label">{label}</div>'
        f'</div>'
    )


# ──────────────────────────────────────────────────────────────────────────────
# Session state bootstrap
# ──────────────────────────────────────────────────────────────────────────────
def init_state() -> None:
    defaults = {
        "page":                "home",
        "resume_name":         None,
        "resume_text":         None,
        "resume_summary":      "",
        "resume_skills":       [],
        "job_role":            JOB_ROLES[0],
        "experience":          EXPERIENCE_LEVELS[0],
        "interview_type":      INTERVIEW_TYPES[0],
        "questions":           [],
        "answers":             {},
        "current_q":           0,
        "interview_done":      False,
        "scores":              {},
        "overall_score":       0,
        "ai_feedback":         {},
        "evaluation":          {},    # full rich evaluation dict from evaluate_answers()
        # ── Workflow gates ──────────────────────────────
        # configure_unlocked: True once a resume is successfully uploaded
        # interview_unlocked: True once "Start Interview" is clicked in Configure
        # results_unlocked:   True once the interview is finished
        "configure_unlocked":  False,
        "interview_unlocked":  False,
        "results_unlocked":    False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ──────────────────────────────────────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────────────────────────────────────
def sidebar() -> None:
    with st.sidebar:
        # Brand
        st.markdown(
            '<div class="sb-brand">'
            '<div class="sb-brand-icon">🎯</div>'
            '<div class="sb-brand-text">'
            '<div class="sb-brand-title">Interview Trainer</div>'
            '<div class="sb-brand-sub">IBM watsonx · AI Agent</div>'
            '</div></div>',
            unsafe_allow_html=True,
        )

        st.markdown('<div class="sb-section">Navigation</div>', unsafe_allow_html=True)

        # Which pages are currently reachable
        nav_locked = {
            "configure": not st.session_state.configure_unlocked,
            "interview": not st.session_state.interview_unlocked,
            "results":   not st.session_state.results_unlocked,
        }

        nav = {
            "home":      ("🏠", "Home"),
            "upload":    ("📄", "Resume Upload"),
            "configure": ("⚙️", "Configure"),
            "interview": ("💬", "Interview"),
            "results":   ("📊", "Results"),
        }
        for key, (icon, label) in nav.items():
            active  = st.session_state.page == key
            locked  = nav_locked.get(key, False)
            # Show a lock indicator on gated items
            display = f"🔒  {label}" if locked else f"{icon}  {label}"
            if st.button(
                display,
                key=f"nav_{key}",
                use_container_width=True,
                type="primary" if active else "secondary",
                disabled=locked,
            ):
                st.session_state.page = key
                st.rerun()

        st.markdown('<hr class="sb-divider">', unsafe_allow_html=True)
        st.markdown('<div class="sb-section">Session Status</div>', unsafe_allow_html=True)

        progress_text = (
            f"{st.session_state.current_q}/{len(st.session_state.questions)} Qs"
            if st.session_state.questions else "Not started"
        )
        rows = {
            "Resume":   st.session_state.resume_name or "—",
            "Role":     st.session_state.job_role,
            "Type":     st.session_state.interview_type,
            "Progress": progress_text,
        }
        status_html = '<div class="sb-status">'
        for k, v in rows.items():
            status_html += (
                f'<div class="sb-status-row">'
                f'<span class="sb-status-key">{k}</span>'
                f'<span class="sb-status-val">{v}</span></div>'
            )
        status_html += '</div>'
        st.markdown(status_html, unsafe_allow_html=True)

        st.markdown('<hr class="sb-divider">', unsafe_allow_html=True)
        if st.button("🔄  Reset Session", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()


# ──────────────────────────────────────────────────────────────────────────────
# Page 1 — Home
# ──────────────────────────────────────────────────────────────────────────────
def page_home() -> None:
    hero("AI-powered mock interviews · IBM Granite & Llama 3 · Instant feedback")
    render_timeline(1)

    section_heading(
        "Welcome",
        "Master Your Next Interview",
        "Practice role-specific questions generated by IBM watsonx.ai, get real-time "
        "evaluation, and receive a detailed performance scorecard.",
    )

    c1, c2, c3 = st.columns(3)
    features = [
        ("📄", "g-card-icon-blue",  "g-card-blue",
         "Smart Resume Parsing",
         "Upload your PDF resume. IBM watsonx extracts skills and tailors every question to your background."),
        ("🎯", "g-card-icon-teal",  "g-card-teal",
         "Role-specific Questions",
         "15+ tech roles across 4 experience levels. Questions generated live by Llama 3 on watsonx.ai."),
        ("📊", "g-card-icon-purple","g-card-purple",
         "AI-scored Feedback",
         "Receive a 5-dimension scorecard with circular indicators, bar charts, and improvement roadmap."),
    ]
    for col, (ico, ico_cls, card_cls, title, body) in zip([c1, c2, c3], features):
        with col:
            st.markdown(
                f'<div class="feat-card {card_cls}">'
                f'<div class="g-card-icon {ico_cls}">{ico}</div>'
                f'<h3 style="font-size:0.95rem;font-weight:700;color:#fff;margin-bottom:0.45rem">{title}</h3>'
                f'<p style="font-size:0.82rem;color:rgba(255,255,255,0.48);line-height:1.65">{body}</p>'
                f'</div>',
                unsafe_allow_html=True,
            )

    divider()
    section_heading("Process", "How It Works")

    left, right = st.columns(2)
    steps_l = [
        ("Upload Resume",    "Drag & drop your PDF or .txt resume — watsonx extracts skills automatically."),
        ("Select Role",      "Choose target role, experience level, and interview style."),
    ]
    steps_r = [
        ("Answer Questions", "Respond in your own words — no time pressure, no judgment."),
        ("Review Results",   "Receive AI scores, strengths, and a personalised improvement plan."),
    ]
    with left:
        for n, (t, d) in enumerate(steps_l, 1):
            st.markdown(
                f'<div class="how-step">'
                f'<div class="how-num">{n}</div>'
                f'<div class="how-body"><strong>{t}</strong><span>{d}</span></div>'
                f'</div>', unsafe_allow_html=True)
    with right:
        for n, (t, d) in enumerate(steps_r, 3):
            st.markdown(
                f'<div class="how-step">'
                f'<div class="how-num">{n}</div>'
                f'<div class="how-body"><strong>{t}</strong><span>{d}</span></div>'
                f'</div>', unsafe_allow_html=True)

    divider()
    _, cta, _ = st.columns([1, 2, 1])
    with cta:
        if st.button("Get Started  →", type="primary", use_container_width=True):
            st.session_state.page = "upload"
            st.rerun()
    footer()


# ──────────────────────────────────────────────────────────────────────────────
# Page 2 — Resume Upload
# ──────────────────────────────────────────────────────────────────────────────
def page_upload() -> None:
    hero("Step 1 of 4  ·  Upload your resume for AI-powered skill extraction")
    render_timeline(2)
    section_heading("Step 1 of 4", "Upload Your Resume",
                    "Supported formats: PDF and plain text (.txt). Max 5 MB.")

    col_left, col_right = st.columns([3, 2])

    with col_left:
        uploaded = st.file_uploader(
            "Drag & drop your resume here or click to browse",
            type=["pdf", "txt"],
            help="Processed in-session only — nothing persisted.",
        )

        if uploaded:
            # If the user swapped to a different file, reset downstream gates
            if st.session_state.resume_name != uploaded.name:
                st.session_state.configure_unlocked = False
                st.session_state.interview_unlocked  = False
                st.session_state.results_unlocked    = False
                st.session_state.questions           = []
                st.session_state.answers             = {}
                st.session_state.current_q           = 0
                st.session_state.interview_done      = False
                st.session_state.scores              = {}
                st.session_state.overall_score       = 0

            st.session_state.resume_name = uploaded.name

            with st.spinner("Extracting resume text…"):
                try:
                    extracted = parse_resume(uploaded)
                    st.session_state.resume_text = extracted
                except Exception as exc:
                    st.session_state.resume_text = ""
                    st.warning(f"Could not extract text: {exc}")

            if st.session_state.resume_text:
                with st.spinner("Analysing resume with IBM watsonx.ai…"):
                    st.session_state.resume_summary = summarize_resume(
                        st.session_state.resume_text
                    )
                    st.session_state.resume_skills = extract_skills(
                        st.session_state.resume_text
                    )
                # ── Unlock Configure once text is successfully extracted ──
                st.session_state.configure_unlocked = True

            st.success(f"✅  **{uploaded.name}** uploaded ({uploaded.size / 1024:.1f} KB)")

            if st.session_state.resume_summary:
                st.markdown(
                    f'<div class="g-card g-card-teal">'
                    f'<h3>🤖 AI Resume Summary</h3>'
                    f'<p>{st.session_state.resume_summary}</p></div>',
                    unsafe_allow_html=True,
                )

            if st.session_state.resume_skills:
                chips = "".join(f'<span class="tag">{s}</span>' for s in st.session_state.resume_skills)
                st.markdown(
                    f'<div style="margin-bottom:1rem">'
                    f'<p style="font-size:0.78rem;font-weight:600;color:rgba(255,255,255,0.5);'
                    f'text-transform:uppercase;letter-spacing:.08em;margin-bottom:.5rem">Detected Skills</p>'
                    f'<div>{chips}</div></div>',
                    unsafe_allow_html=True,
                )

            with st.expander("Preview raw resume text"):
                preview = (
                    st.session_state.resume_text[:800] + "…"
                    if len(st.session_state.resume_text or "") > 800
                    else st.session_state.resume_text or "(No readable text found)"
                )
                st.code(preview, language=None)

        divider()
        ca, cb = st.columns(2)
        with ca:
            if st.button("← Back to Home", use_container_width=True):
                st.session_state.page = "home"; st.rerun()
        with cb:
            if st.button("Continue →", type="primary", use_container_width=True,
                         disabled=not st.session_state.resume_name):
                st.session_state.page = "configure"; st.rerun()

    with col_right:
        st.markdown(
            '<div class="g-card g-card-teal">'
            '<h3>💡 Tips for best results</h3>'
            '<p>• Use a clean, single-column layout<br>'
            '• Include measurable achievements<br>'
            '• List skills, tools, and technologies clearly<br>'
            '• Keep it to 1–2 pages<br>'
            '• Avoid tables or complex formatting in PDFs</p></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="g-card g-card-amber">'
            '<h3>🔒 Privacy Note</h3>'
            '<p>Your resume is used only during this browser session. '
            'No data is saved to any server or database.</p></div>',
            unsafe_allow_html=True,
        )
    footer()


# ──────────────────────────────────────────────────────────────────────────────
# Page 3 — Configure
# ──────────────────────────────────────────────────────────────────────────────
def page_configure() -> None:
    hero("Step 2 of 4  ·  Customise your interview session")
    render_timeline(3)
    section_heading("Step 2 of 4", "Configure Your Interview",
                    "Select your target role, experience level, and interview style.")

    col_form, col_preview = st.columns([3, 2])

    with col_form:
        st.session_state.job_role = st.selectbox(
            "Target Job Role", JOB_ROLES,
            index=JOB_ROLES.index(st.session_state.job_role),
        )
        st.session_state.experience = st.selectbox(
            "Experience Level", EXPERIENCE_LEVELS,
            index=EXPERIENCE_LEVELS.index(st.session_state.experience),
        )
        st.session_state.interview_type = st.selectbox(
            "Interview Type", INTERVIEW_TYPES,
            index=INTERVIEW_TYPES.index(st.session_state.interview_type),
        )
        num_questions = st.slider(
            "Number of Questions", min_value=3, max_value=10, value=5, step=1,
            help="How many questions in this session?",
        )
        st.session_state["num_questions"] = num_questions

        divider()
        ca, cb = st.columns(2)
        with ca:
            if st.button("← Back", use_container_width=True):
                st.session_state.page = "upload"; st.rerun()
        with cb:
            if st.button("Start Interview →", type="primary", use_container_width=True):
                with st.spinner("Generating questions with IBM watsonx.ai…"):
                    st.session_state.questions = generate_interview_questions(
                        job_role=st.session_state.job_role,
                        experience_level=st.session_state.experience,
                        interview_type=st.session_state.interview_type,
                        num_questions=num_questions,
                        resume_summary=st.session_state.get("resume_summary", ""),
                        skills=st.session_state.get("resume_skills", []),
                    )
                st.session_state.answers         = {}
                st.session_state.current_q       = 0
                st.session_state.interview_done  = False
                st.session_state.scores          = {}
                st.session_state.overall_score   = 0
                st.session_state.ai_feedback     = {}
                # ── Unlock Interview page ──
                st.session_state.interview_unlocked = True
                st.session_state.results_unlocked   = False
                st.session_state.page               = "interview"
                st.rerun()

    with col_preview:
        st.markdown(
            f'<div class="g-card g-card-blue">'
            f'<h3>Session Preview</h3>'
            f'<p><strong style="color:rgba(255,255,255,.75)">Role:</strong> {st.session_state.job_role}<br>'
            f'<strong style="color:rgba(255,255,255,.75)">Level:</strong> {st.session_state.experience}<br>'
            f'<strong style="color:rgba(255,255,255,.75)">Type:</strong> {st.session_state.interview_type}<br>'
            f'<strong style="color:rgba(255,255,255,.75)">Questions:</strong> {st.session_state.get("num_questions", 5)}</p></div>',
            unsafe_allow_html=True,
        )
        if st.session_state.resume_name:
            st.markdown(
                f'<div class="g-card g-card-teal">'
                f'<h3>📄 Resume Loaded</h3>'
                f'<p style="color:rgba(255,255,255,0.6)">{st.session_state.resume_name}</p></div>',
                unsafe_allow_html=True,
            )
        else:
            st.warning("No resume uploaded — questions will be generic.")

    footer()


# ──────────────────────────────────────────────────────────────────────────────
# Page 4 — Interview Session
# ──────────────────────────────────────────────────────────────────────────────
def page_interview() -> None:
    hero("Step 3 of 4  ·  Answer each question in your own words")
    render_timeline(4)

    questions = st.session_state.questions
    if not questions:
        st.warning("No questions loaded. Please configure your interview first.")
        if st.button("Go to Configuration"):
            st.session_state.page = "configure"; st.rerun()
        return

    total = len(questions)
    cq    = st.session_state.current_q

    if st.session_state.interview_done:
        st.markdown(
            '<div class="g-card g-card-teal" style="text-align:center;padding:2rem">'
            '<div style="font-size:2.5rem;margin-bottom:.6rem">🎉</div>'
            '<h3 style="font-size:1.1rem;margin-bottom:.4rem">Interview Complete!</h3>'
            '<p>Your answers have been evaluated. Head to the Results Dashboard.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("View Results →", type="primary"):
            st.session_state.page = "results"; st.rerun()
        return

    # Progress bar
    pct = int((cq / total) * 100)
    prog_col, lbl_col = st.columns([5, 1])
    with prog_col:
        st.markdown(
            f'<div class="prog-track">'
            f'<div class="prog-fill" style="width:{pct}%"></div></div>',
            unsafe_allow_html=True,
        )
    with lbl_col:
        st.markdown(
            f'<div style="font-size:0.78rem;color:rgba(255,255,255,0.4);'
            f'text-align:right;padding-top:.15rem">{cq} / {total}</div>',
            unsafe_allow_html=True,
        )

    # Question
    question = questions[cq]
    st.markdown(
        f'<span class="q-chip">Question {cq+1} of {total} &nbsp;·&nbsp; {st.session_state.interview_type}</span>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="g-card g-card-blue" style="font-size:1.05rem;font-weight:500;'
        f'line-height:1.75;color:#ffffff;padding:1.4rem 1.6rem">{question}</div>',
        unsafe_allow_html=True,
    )

    # Tags
    tags_html = (
        f'<span class="tag">{st.session_state.job_role}</span>'
        f'<span class="tag">{st.session_state.experience}</span>'
        f'<span class="tag">{st.session_state.interview_type}</span>'
    )
    st.markdown(f'<div style="margin-bottom:1rem">{tags_html}</div>', unsafe_allow_html=True)

    # Answer
    answer = st.text_area(
        "Your Answer",
        value=st.session_state.answers.get(cq, ""),
        height=190,
        placeholder="Type your answer here… Take your time.",
        key=f"answer_{cq}",
    )

    hint_col, btn_col = st.columns([3, 1])
    with hint_col:
        with st.expander("💡 Answering tips"):
            st.markdown(
                "- **STAR method** for behavioural: Situation → Task → Action → Result.\n"
                "- For technical questions, lead with the concept then the implementation.\n"
                "- Aim for 2–4 minute answers — focused beats exhaustive.\n"
                "- It's fine to say _\"Let me think for a moment\"_ before you start."
            )
    with btn_col:
        label = "Finish Interview ✓" if cq == total - 1 else "Next  →"
        if st.button(label, type="primary", use_container_width=True):
            st.session_state.answers[cq] = answer
            if cq == total - 1:
                with st.spinner("Evaluating your answers with IBM watsonx.ai…"):
                    evaluation = evaluate_answers(
                        questions=st.session_state.questions,
                        answers=st.session_state.answers,
                        role=st.session_state.job_role,
                        interview_type=st.session_state.interview_type,
                    )
                # Store the full rich evaluation dict
                st.session_state.evaluation      = evaluation
                # Keep legacy keys so sidebar / gates still work
                st.session_state.scores          = evaluation["category_scores"]
                st.session_state.overall_score   = evaluation["overall_score"]
                st.session_state.interview_done  = True
                # ── Unlock Results page ──
                st.session_state.results_unlocked = True
            else:
                st.session_state.current_q += 1
            st.rerun()

    if cq > 0:
        divider()
        with st.expander("Review previous answer"):
            prev_q = questions[cq - 1]
            prev_a = st.session_state.answers.get(cq - 1, "_No answer recorded_")
            st.markdown(f"**Q{cq}:** {prev_q}")
            st.markdown(f"**A:** {prev_a}")

    footer()


# ──────────────────────────────────────────────────────────────────────────────
# Page 5 — Results Dashboard
# ──────────────────────────────────────────────────────────────────────────────

# Correctness badge colours
_CORRECTNESS_STYLE = {
    "Correct":           ("rgba(66,190,101,0.15)",  "#42be65", "✓ Correct"),
    "Partially Correct": ("rgba(241,194,27,0.15)",  "#f1c21b", "◑ Partially Correct"),
    "Incorrect":         ("rgba(250,77,86,0.15)",   "#fa4d56", "✗ Incorrect"),
}

_HIRE_STYLE = {
    "Strong Hire": ("#42be65", "rgba(66,190,101,0.15)"),
    "Hire":        ("#08bdba", "rgba(8,189,186,0.15)"),
    "Borderline":  ("#f1c21b", "rgba(241,194,27,0.15)"),
    "No Hire":     ("#fa4d56", "rgba(250,77,86,0.15)"),
}


def page_results() -> None:
    hero("Step 4 of 4  ·  Your performance breakdown & improvement roadmap")
    render_timeline(5)
    section_heading(
        "Results",
        "Interview Performance Dashboard",
        "AI-evaluated scorecard across 5 dimensions with actionable insights.",
    )

    if not st.session_state.scores:
        st.info("No results yet. Complete an interview session first.")
        if st.button("Start Interview"):
            st.session_state.page = "configure"; st.rerun()
        return

    # Pull structured evaluation (rich) or fall back to legacy flat dict
    ev       = st.session_state.get("evaluation", {})
    per_q    = ev.get("per_question", [])
    summary  = ev.get("summary", {})
    scores   = st.session_state.scores          # dict[str, int]
    overall  = st.session_state.overall_score
    colour   = _score_colour(overall)
    grade    = _grade_label(overall)

    # ── Overall banner ──────────────────────────────────────────────────────
    st.markdown(
        f'<div class="result-banner">'
        f'<div class="rb-score-num" style="color:{colour}">{overall}</div>'
        f'<div class="rb-details">'
        f'<div class="rb-title">Overall Score</div>'
        f'<div class="rb-grade" style="color:{colour}">{grade}</div>'
        f'<div class="rb-meta">'
        f'{st.session_state.job_role} &nbsp;·&nbsp; '
        f'{st.session_state.interview_type} &nbsp;·&nbsp; '
        f'{len(st.session_state.questions)} questions</div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

    # ── Circular score rings (category scores) ───────────────────────────────
    ring_cols = st.columns(len(SCORE_CATEGORIES))
    for col, (cat, sc) in zip(ring_cols, scores.items()):
        with col:
            st.markdown(
                f'<div class="metric-glass">'
                + circular_score(sc, cat, size=90)
                + '</div>',
                unsafe_allow_html=True,
            )

    divider()

    # ── Interview Summary ────────────────────────────────────────────────────
    if summary:
        rec   = summary.get("hiring_recommendation", "Borderline")
        hcol, hbg = _HIRE_STYLE.get(rec, ("#e8eaf0", "rgba(255,255,255,0.05)"))
        section_heading("AI Summary", "Interview Summary")
        st.markdown(
            f'<div class="g-card" style="background:{hbg};border-left:3px solid {hcol};margin-bottom:1rem">'
            f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:.8rem">'
            f'<span style="font-size:0.85rem;font-weight:600;color:#ffffff">Hiring Recommendation</span>'
            f'<span style="background:{hcol}22;border:1px solid {hcol};border-radius:20px;'
            f'padding:.2rem .9rem;font-size:0.78rem;font-weight:700;color:{hcol}">{rec}</span>'
            f'</div>'
            f'<p style="font-size:0.86rem;line-height:1.7;margin-bottom:.8rem">'
            f'{summary.get("overall_performance","—")}</p>'
            f'<div style="display:flex;gap:1.5rem;flex-wrap:wrap">'
            f'<span style="font-size:0.78rem;color:rgba(255,255,255,0.5)">'
            f'💪 <strong style="color:#42be65">Strongest:</strong> {summary.get("strongest_skill","—")}</span>'
            f'<span style="font-size:0.78rem;color:rgba(255,255,255,0.5)">'
            f'⚡ <strong style="color:#f1c21b">Weakest:</strong> {summary.get("weakest_skill","—")}</span>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        divider()

    col_left, col_right = st.columns([3, 2])

    with col_left:
        # ── Category bar chart ───────────────────────────────────────────────
        section_heading("Breakdown", "Score by Category")
        for cat, sc in scores.items():
            c    = _score_colour(sc)
            grad = _score_gradient(sc)
            st.markdown(
                f'<div class="bar-row">'
                f'<div class="bar-header">'
                f'<span class="bar-cat">{cat}</span>'
                f'<span class="bar-score" style="color:{c}">{sc}/100</span>'
                f'</div>'
                f'<div class="bar-track">'
                f'<div class="bar-fill" style="width:{sc}%;background:{grad};'
                f'box-shadow:0 0 8px {c}55"></div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )

        divider()

        # ── Per-question review cards ────────────────────────────────────────
        section_heading("Review", "Answer-by-Answer Feedback")

        if per_q:
            for i, qdata in enumerate(per_q, 1):
                correctness = qdata.get("correctness", "Partially Correct")
                bg, bc, badge_text = _CORRECTNESS_STYLE.get(
                    correctness, _CORRECTNESS_STYLE["Partially Correct"]
                )
                q_score = qdata.get("score", 0)
                sc_col  = _score_colour(q_score)
                q_text  = qdata.get("question", "")
                a_text  = qdata.get("answer", "")

                with st.expander(
                    f"Q{i}: {q_text[:72]}{'…' if len(q_text) > 72 else ''}",
                    expanded=False,
                ):
                    # Badge row
                    st.markdown(
                        f'<div style="display:flex;align-items:center;'
                        f'justify-content:space-between;margin-bottom:.9rem">'
                        f'<span style="background:{bg};border:1px solid {bc};border-radius:20px;'
                        f'padding:.18rem .75rem;font-size:0.72rem;font-weight:700;color:{bc}">'
                        f'{badge_text}</span>'
                        f'<span style="font-size:1rem;font-weight:800;color:{sc_col}">'
                        f'{q_score}<span style="font-size:0.7rem;font-weight:500;'
                        f'color:rgba(255,255,255,0.4)">/100</span></span>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    # Question
                    st.markdown(
                        f'<div style="font-size:0.88rem;font-weight:600;color:#ffffff;'
                        f'margin-bottom:.5rem">{q_text}</div>',
                        unsafe_allow_html=True,
                    )
                    # Candidate answer
                    st.markdown(
                        f'<div style="background:rgba(255,255,255,0.04);border-radius:8px;'
                        f'padding:.75rem 1rem;margin-bottom:.9rem">'
                        f'<p style="font-size:0.68rem;font-weight:700;text-transform:uppercase;'
                        f'letter-spacing:.08em;color:rgba(255,255,255,0.35);margin-bottom:.3rem">'
                        f'Your Answer</p>'
                        f'<p style="font-size:0.85rem;color:rgba(255,255,255,0.65);line-height:1.65">'
                        f'{a_text if a_text.strip() else "<em>No answer provided</em>"}</p>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    # Ideal answer
                    ideal = qdata.get("ideal_answer", "—")
                    st.markdown(
                        f'<div style="background:rgba(8,189,186,0.06);border:1px solid '
                        f'rgba(8,189,186,0.2);border-radius:8px;padding:.75rem 1rem;margin-bottom:.9rem">'
                        f'<p style="font-size:0.68rem;font-weight:700;text-transform:uppercase;'
                        f'letter-spacing:.08em;color:#08bdba;margin-bottom:.3rem">Ideal Answer</p>'
                        f'<p style="font-size:0.85rem;color:rgba(255,255,255,0.65);line-height:1.65">'
                        f'{ideal}</p>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    # Feedback columns
                    fb1, fb2 = st.columns(2)
                    with fb1:
                        st.markdown(
                            f'<div style="background:rgba(255,255,255,0.04);border-radius:8px;'
                            f'padding:.7rem .9rem">'
                            f'<p style="font-size:0.68rem;font-weight:700;text-transform:uppercase;'
                            f'letter-spacing:.08em;color:rgba(255,255,255,0.35);margin-bottom:.3rem">'
                            f'Technical Feedback</p>'
                            f'<p style="font-size:0.82rem;color:rgba(255,255,255,0.6);line-height:1.6">'
                            f'{qdata.get("technical_feedback","—")}</p>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                    with fb2:
                        st.markdown(
                            f'<div style="background:rgba(255,255,255,0.04);border-radius:8px;'
                            f'padding:.7rem .9rem">'
                            f'<p style="font-size:0.68rem;font-weight:700;text-transform:uppercase;'
                            f'letter-spacing:.08em;color:rgba(255,255,255,0.35);margin-bottom:.3rem">'
                            f'Communication Feedback</p>'
                            f'<p style="font-size:0.82rem;color:rgba(255,255,255,0.6);line-height:1.6">'
                            f'{qdata.get("communication_feedback","—")}</p>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                    # Improvement suggestion
                    suggestion = qdata.get("improvement_suggestion", "—")
                    st.markdown(
                        f'<div style="background:rgba(138,63,252,0.07);border:1px solid '
                        f'rgba(138,63,252,0.2);border-radius:8px;padding:.7rem 1rem;margin-top:.7rem">'
                        f'<p style="font-size:0.68rem;font-weight:700;text-transform:uppercase;'
                        f'letter-spacing:.08em;color:#8a3ffc;margin-bottom:.25rem">'
                        f'💡 Improvement Suggestion</p>'
                        f'<p style="font-size:0.83rem;color:rgba(255,255,255,0.6);line-height:1.6">'
                        f'{suggestion}</p>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
        else:
            # Fallback: no per-question data (legacy flat scores)
            for i, q in enumerate(st.session_state.questions, 1):
                a = st.session_state.answers.get(i - 1, "")
                with st.expander(f"Q{i}: {q[:72]}{'…' if len(q) > 72 else ''}"):
                    st.markdown(f"**Question:** {q}")
                    st.markdown(f"**Your answer:** {a if a.strip() else '_No answer provided_'}")

    with col_right:
        # ── Strengths ────────────────────────────────────────────────────────
        section_heading("Insights", "Strengths")
        strengths = [cat for cat, sc in scores.items() if sc >= 75]
        if strengths:
            html = ""
            for s in strengths:
                html += (
                    f'<div class="insight-row">'
                    f'<span class="insight-check">✓</span>'
                    f'<span class="insight-text">{s}</span></div>'
                )
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.markdown(
                '<p style="font-size:0.85rem;color:rgba(255,255,255,0.4)">'
                'Keep practising — scores will improve with repetition.</p>',
                unsafe_allow_html=True,
            )

        divider()

        # ── Areas to improve ─────────────────────────────────────────────────
        section_heading("Insights", "Areas to Improve")
        improvements = [cat for cat, sc in scores.items() if sc < 75]
        tips = {
            "Communication":       "Practise explaining concepts to a non-technical audience.",
            "Technical Depth":     "Revisit core CS fundamentals and system design patterns.",
            "Problem-solving":     "Work through LeetCode / HackerRank problems daily.",
            "Confidence":          "Record yourself answering questions and review the playback.",
            "Clarity & Structure": "Use the STAR method and practise structured responses.",
        }
        if improvements:
            for imp in improvements:
                tip = tips.get(imp, "Practise more mock interviews.")
                c = _score_colour(scores.get(imp, 50))
                st.markdown(
                    f'<div class="g-card g-card-red" style="margin-bottom:.7rem;padding:1rem 1.1rem">'
                    f'<h3 style="font-size:0.85rem;color:{c};margin-bottom:.25rem">{imp}</h3>'
                    f'<p style="font-size:0.81rem">{tip}</p></div>',
                    unsafe_allow_html=True,
                )
        else:
            st.success("Outstanding — no weak categories! 🏆")

        divider()
        if st.button("🔁  Retry Interview", use_container_width=True):
            st.session_state.page = "configure"; st.rerun()
        if st.button("🏠  Back to Home",    use_container_width=True):
            st.session_state.page = "home";      st.rerun()

    footer()


# ──────────────────────────────────────────────────────────────────────────────
# Router
# ──────────────────────────────────────────────────────────────────────────────
PAGE_MAP = {
    "home":      page_home,
    "upload":    page_upload,
    "configure": page_configure,
    "interview": page_interview,
    "results":   page_results,
}

def _enforce_gates() -> bool:
    """
    Redirect to the appropriate page when the user tries to access a gated
    page without meeting the prerequisite.  Returns True if a redirect
    happened (caller should not render the original page).
    """
    page = st.session_state.page

    # Map: page key → (gate flag, friendly prerequisite description, redirect target)
    gates = {
        "configure": (
            st.session_state.configure_unlocked,
            "Please upload your resume before continuing.",
            "upload",
        ),
        "interview": (
            st.session_state.interview_unlocked,
            "Please upload your resume and configure your interview first.",
            "configure" if st.session_state.configure_unlocked else "upload",
        ),
        "results": (
            st.session_state.results_unlocked,
            "Please complete an interview session to view your results.",
            "interview" if st.session_state.interview_unlocked else (
                "configure" if st.session_state.configure_unlocked else "upload"
            ),
        ),
    }

    if page in gates:
        unlocked, message, redirect_to = gates[page]
        if not unlocked:
            hero("")
            st.markdown(
                f'<div class="g-card g-card-amber" style="margin-top:1rem">'
                f'<h3>🔒 Step Locked</h3>'
                f'<p>{message}</p></div>',
                unsafe_allow_html=True,
            )
            btn_labels = {
                "upload":    "📄  Go to Resume Upload",
                "configure": "⚙️  Go to Configure",
                "interview": "💬  Go to Interview",
            }
            if st.button(btn_labels.get(redirect_to, "← Go Back"), type="primary"):
                st.session_state.page = redirect_to
                st.rerun()
            footer()
            return True
    return False


def main() -> None:
    inject_css()
    init_state()
    sidebar()
    if not _enforce_gates():
        PAGE_MAP.get(st.session_state.page, page_home)()

if __name__ == "__main__":
    main()
