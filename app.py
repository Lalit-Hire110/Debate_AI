"""
Debate Blitz – Argument Duel
Main Streamlit entrypoint.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import time
import streamlit as st

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="Debate Blitz – AI Argument Duel",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif !important; }

/* BACKGROUND */
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%) !important;
    min-height: 100vh;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.04) !important;
    border-right: 1px solid rgba(255,255,255,0.08) !important;
}
[data-testid="stSidebar"] * { color: #ddd8ff !important; }
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #fff !important; font-weight: 700 !important; }

.block-container { padding-top: 2rem !important; }

/* TEXT VISIBILITY */
.main .stMarkdown p,
.main .stMarkdown li,
.main .stMarkdown span { color: rgba(220,215,255,0.88) !important; }
.main h2, .main h3 { color: #e0e7ff !important; font-weight: 700; }
[data-testid="stRadio"] label span { color: #ddd8ff !important; }
[data-testid="stSelectbox"] div[data-baseweb="select"] span { color: #e0e7ff !important; }
[data-testid="stCheckbox"] label span { color: #ddd8ff !important; }
.stSpinner p { color: #c4b5fd !important; }
.topic-chooser-label {
    color: rgba(220,215,255,0.92) !important;
    font-size: 1rem !important;
    font-weight: 600;
    margin-bottom: 6px;
}

/* TEXTAREA */
.stTextArea textarea,
div[data-baseweb="textarea"] textarea {
    background: #1e1c3a !important;
    background-color: #1e1c3a !important;
    border: 1.5px solid rgba(99,102,241,0.45) !important;
    border-radius: 12px !important;
    color: #f1f0ff !important;
    caret-color: #a78bfa !important;
    font-size: 1rem !important;
    padding: 14px 16px !important;
    -webkit-text-fill-color: #f1f0ff !important;
}
.stTextArea textarea::placeholder {
    color: rgba(200,195,255,0.35) !important;
    -webkit-text-fill-color: rgba(200,195,255,0.35) !important;
}
div[data-baseweb="textarea"],
div[data-baseweb="textarea"] > div { background: #1e1c3a !important; border-radius: 12px !important; }

/* BUTTONS */
.stButton > button {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 12px 24px !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 15px rgba(99,102,241,0.3) !important;
    width: 100%;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(99,102,241,0.5) !important;
}

/* HOW TO PLAY */
.how-to-play {
    background: rgba(99,102,241,0.08);
    border: 1px solid rgba(99,102,241,0.22);
    border-radius: 14px;
    padding: 20px 24px;
    margin: 16px 0 28px;
    animation: fadeSlideUp 0.6s ease both;
}
.how-to-play h4 {
    color: #c4b5fd !important;
    font-size: 0.8rem !important;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-bottom: 12px;
}
.how-to-play li {
    color: rgba(220,215,255,0.85) !important;
    font-size: 0.92rem !important;
    margin-bottom: 7px;
    line-height: 1.55;
}
.how-to-play li strong { color: #a78bfa !important; }

/* ROUND PROGRESS */
.round-progress {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    padding: 16px 0 24px;
}
.round-dot {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.9rem;
    font-weight: 700;
    transition: all 0.3s ease;
}
.round-dot.done { color: white; font-size: 1rem; }
.round-dot.active {
    background: rgba(99,102,241,0.3);
    border: 2px solid #6366f1;
    color: white;
    animation: pulseGlow 1.5s ease-in-out infinite;
    font-size: 1.1rem;
}
.round-dot.upcoming {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.15);
    color: rgba(255,255,255,0.3);
    font-size: 0.85rem;
}

/* AI ARGUMENT CARD */
.ai-argument-card {
    background: rgba(15,12,41,0.8);
    border: 1px solid rgba(99,102,241,0.35);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 20px;
    animation: fadeSlideDown 0.5s cubic-bezier(0.16,1,0.3,1) both;
}
.ai-card-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 16px;
    flex-wrap: wrap;
}
.ai-avatar { font-size: 1.4rem; }
.ai-name { font-weight: 700; color: #e0e7ff; font-size: 1rem; }
.ai-side-badge {
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
.round-label {
    margin-left: auto;
    color: rgba(255,255,255,0.35);
    font-size: 0.8rem;
    font-family: 'JetBrains Mono', monospace;
}
.ai-argument-text {
    color: #e0e7ff;
    font-size: 1.05rem;
    line-height: 1.75;
    font-style: italic;
    margin-bottom: 14px;
}
.ai-challenge-label {
    color: rgba(200,195,255,0.4);
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
}

/* TIMER */
.timer-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.3rem;
    font-weight: 700;
    margin-bottom: 8px;
}
.timer-label.safe    { color: #34d399; }
.timer-label.warning { color: #fbbf24; }
.timer-label.urgent  { color: #f87171; animation: blink 0.7s step-start infinite; }
[data-testid="stProgress"] > div > div { border-radius: 8px !important; height: 12px !important; }

/* RESULT BANNERS */
.result-banner {
    border-radius: 14px;
    padding: 18px 22px;
    margin: 16px 0;
    animation: popIn 0.45s cubic-bezier(0.16,1,0.3,1) both;
}
.result-banner-title { font-size: 1.1rem; font-weight: 700; margin-bottom: 10px; }
.result-mini-stats {
    display: flex;
    gap: 20px;
    flex-wrap: wrap;
    font-size: 0.85rem;
    color: rgba(220,215,255,0.7);
}
.result-mini-stats strong { color: #e0e7ff; }
.result-banner-win  { background: rgba(52,211,153,0.12); border: 1px solid rgba(52,211,153,0.35); }
.result-banner-win  .result-banner-title { color: #34d399; }
.result-banner-lose { background: rgba(248,113,113,0.1);  border: 1px solid rgba(248,113,113,0.3); }
.result-banner-lose .result-banner-title { color: #f87171; }
.result-banner-draw { background: rgba(251,191,36,0.1);   border: 1px solid rgba(251,191,36,0.3); }
.result-banner-draw .result-banner-title { color: #fbbf24; }

/* ARGUMENT ROWS */
.argument-row {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    gap: 12px;
    animation: fadeSlideUp 0.35s cubic-bezier(0.16,1,0.3,1) both;
}
.argument-text { flex: 1; color: #e0e7ff; font-size: 0.9rem; }
.argument-score-bubble {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1rem;
    font-weight: 700;
    min-width: 48px;
    height: 48px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.score-high { background: rgba(34,197,94,0.2);  color: #86efac; border: 2px solid rgba(34,197,94,0.4); }
.score-mid  { background: rgba(234,179,8,0.2);  color: #fde68a; border: 2px solid rgba(234,179,8,0.4); }
.score-low  { background: rgba(239,68,68,0.2);  color: #fca5a5; border: 2px solid rgba(239,68,68,0.4); }

/* FALLACY BADGES */
.fallacy-badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}
.badge-red    { background: rgba(239,68,68,0.2);  color: #fca5a5; border: 1px solid rgba(239,68,68,0.3); }
.badge-yellow { background: rgba(234,179,8,0.2);  color: #fde68a; border: 1px solid rgba(234,179,8,0.3); }
.badge-green  { background: rgba(34,197,94,0.2);  color: #86efac; border: 1px solid rgba(34,197,94,0.3); }
.badge-blue   { background: rgba(59,130,246,0.2); color: #93c5fd; border: 1px solid rgba(59,130,246,0.3); }
.badge-purple { background: rgba(168,85,247,0.2); color: #d8b4fe; border: 1px solid rgba(168,85,247,0.3); }
.badge-neutral { background: rgba(255,255,255,0.06); color: rgba(200,195,255,0.45); border: 1px solid rgba(255,255,255,0.12); }

/* RESULTS */
.results-hero { text-align: center; padding: 32px 16px; animation: fadeSlideUp 0.6s ease both; }
.results-title { font-size: 2.2rem; font-weight: 800; margin-bottom: 8px; }
.stat-grid { display: grid; gap: 16px; margin-bottom: 28px; }
.stat-box {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 14px;
    padding: 20px;
    text-align: center;
    animation: popIn 0.5s cubic-bezier(0.16,1,0.3,1) both;
}
.stat-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2rem;
    font-weight: 700;
    color: #a78bfa;
}
.stat-name {
    font-size: 0.75rem;
    color: rgba(255,255,255,0.4);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 4px;
}

/* TOPIC BANNER */
.topic-banner {
    background: linear-gradient(90deg, rgba(99,102,241,0.25) 0%, rgba(168,85,247,0.15) 100%);
    border: 1px solid rgba(99,102,241,0.35);
    border-radius: 12px;
    padding: 14px 22px;
    color: #e0e7ff !important;
    font-size: 1.05rem;
    font-weight: 600;
    margin-bottom: 20px;
    animation: fadeSlideDown 0.5s ease both;
}

/* ANIMATIONS */
@keyframes fadeSlideUp   { from{opacity:0;transform:translateY(20px)}  to{opacity:1;transform:translateY(0)} }
@keyframes fadeSlideDown { from{opacity:0;transform:translateY(-16px)} to{opacity:1;transform:translateY(0)} }
@keyframes pulseGlow     { 0%,100%{box-shadow:0 0 12px rgba(99,102,241,0.3)} 50%{box-shadow:0 0 28px rgba(99,102,241,0.7),0 0 50px rgba(168,85,247,0.3)} }
@keyframes popIn         { 0%{transform:scale(0.7);opacity:0} 70%{transform:scale(1.08);opacity:1} 100%{transform:scale(1);opacity:1} }
@keyframes blink         { 0%,100%{opacity:1} 50%{opacity:0} }
@keyframes confetti-fall { 0%{transform:translateY(-20px) rotate(0deg);opacity:1} 100%{transform:translateY(100vh) rotate(720deg);opacity:0} }
.confetti-piece {
    position: fixed; width: 10px; height: 10px; top: -20px;
    animation: confetti-fall 3s ease-in forwards;
    pointer-events: none; z-index: 9999; border-radius: 2px;
}

/* DEBATE SUBTITLE */
.debate-subtitle { color: rgba(220,215,255,0.7) !important; font-size: 1rem !important; letter-spacing: 0.06em; }
</style>
""", unsafe_allow_html=True)

# ── Internal imports (after CSS) ──────────────────────────────────────────────
from debate_blitz.game_state import (
    init_duel_state,
    start_duel,
    set_ai_argument,
    submit_round,
    reset_duel,
    get_rounds,
    get_current_round,
    get_time_remaining,
)
from debate_blitz.models import analyze_argument, generate_ai_argument, run_nli, is_ai_fallback
from debate_blitz.scoring import score_round, compute_duel_verdict
from debate_blitz.duel_engine import (
    build_opening_prompt,
    build_rebuttal_prompt,
    determine_round_winner,
    TOTAL_ROUNDS,
)
from debate_blitz.ui_components import (
    render_header,
    render_how_to_play,
    render_side_selector,
    render_topic_selector,
    render_round_progress,
    render_ai_argument_card,
    render_timer_bar,
    render_round_result,
    render_final_verdict,
)

# ── Bootstrap ─────────────────────────────────────────────────────────────────
init_duel_state()
render_header()

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Game Settings")
    st.markdown("---")
    show_advanced = st.checkbox("Show advanced model output", value=False)
    st.markdown("---")
    st.markdown(
        '<p style="font-size:0.75rem; color:rgba(200,195,255,0.35); text-align:center;">'
        'HF Models: '
        '<a href="https://huggingface.co/q3fer/distilbert-base-fallacy-classification" '
        'target="_blank" style="color:#a78bfa;">fallacy classifier</a> · '
        '<a href="https://huggingface.co/Navy0067/Fallacy-detector-binary" '
        'target="_blank" style="color:#a78bfa;">validity detector</a> · '
        '<a href="https://huggingface.co/cross-encoder/nli-MiniLM2-L6-H768" '
        'target="_blank" style="color:#a78bfa;">NLI</a>'
        ' | Generation: '
        '<a href="https://console.groq.com" target="_blank" style="color:#a78bfa;">LLaMA 3 via Groq</a>'
        '</p>',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    if st.button("🔍 Test AI connection", use_container_width=True):
        _FALLBACK = "Your argument lacks logical foundation"
        with st.spinner("Testing Groq / LLaMA 3 connection..."):
            test_response = generate_ai_argument(
                "You are a debater. Give one sharp sentence arguing that "
                "open-book exams are harmful to real learning."
            )
        if len(test_response) > 20 and _FALLBACK not in test_response:
            st.success(f"✅ AI connected: \"{test_response[:100]}...\"")
        else:
            st.error("❌ AI generation failed. Check GROQ_API_KEY in .env (get a free key at console.groq.com).")

# ═════════════════════════════════════════════════════════════════════════════
# SCREEN 1 — START
# ═════════════════════════════════════════════════════════════════════════════
if not st.session_state["duel_active"] and not st.session_state["duel_complete"]:
    render_how_to_play()
    st.markdown("---")

    col1, col2 = st.columns([1, 2], gap="large")
    with col1:
        topic = render_topic_selector()
    with col2:
        user_side = render_side_selector()

    st.markdown("<br>", unsafe_allow_html=True)
    col_btn, _ = st.columns([2, 1])
    with col_btn:
        if st.button("⚔️ Start Duel", use_container_width=True):
            if not topic or len(topic.strip()) < 5:
                st.warning("Please enter or select a valid topic (at least 5 characters).")
            else:
                start_duel(topic.strip(), user_side)
                st.rerun()

# ═════════════════════════════════════════════════════════════════════════════
# SCREEN 2 — ACTIVE DUEL
# ═════════════════════════════════════════════════════════════════════════════
elif st.session_state["duel_active"]:
    topic = st.session_state["topic"]
    ai_side = st.session_state["ai_side"]
    user_side = st.session_state["user_side"]
    current_round = get_current_round()
    rounds = get_rounds()

    st.markdown(
        f'<div class="topic-banner">📌 {topic} — You argue <strong>{user_side}</strong></div>',
        unsafe_allow_html=True,
    )
    render_round_progress(current_round, rounds)

    # ── Generate AI argument if not yet set for this round ────────────────────
    if not st.session_state["awaiting_user"]:
        with st.spinner(f"🤖 AI is preparing Round {current_round} argument…"):
            if current_round == 1:
                prompt = build_opening_prompt(topic, ai_side)
            else:
                last_user_arg = rounds[-1].user_argument if rounds else ""
                prompt = build_rebuttal_prompt(topic, ai_side, last_user_arg, current_round)
            ai_arg = generate_ai_argument(prompt)
            set_ai_argument(ai_arg)
        st.rerun()

    # ── Show AI argument ──────────────────────────────────────────────────────
    ai_argument = st.session_state["current_ai_argument"]
    render_ai_argument_card(ai_argument, ai_side, current_round)

    # If AI failed to generate, auto-award the round to the user
    if is_ai_fallback(ai_argument):
        fallback_score = {
            "strength_score": 75.0, "nli_label": "contradiction", "nli_score": 0.8,
            "top_fallacy_label": "None detected", "top_fallacy_score": 0.0,
            "valid_probability": 0.75, "fallacious_probability": 0.25,
            "fallacy_penalty": 0.0, "validity_bonus": 15.0,
            "connector_bonus": 0.0, "nli_modifier": 14.4,
        }
        if st.button("➡️ Continue to next round", use_container_width=True):
            submit_round("[AI failed to generate — round awarded]", fallback_score, "user", ai_argument)
            st.rerun()
        st.stop()

    time_remaining = get_time_remaining()

    # ── Auto-submit on timeout ────────────────────────────────────────────────
    if time_remaining <= 0:
        timed_out_text = "[No response — timed out]"
        with st.spinner("⏳ Time's up! Scoring…"):
            analysis = analyze_argument(timed_out_text)
            nli_result = run_nli(ai_argument, timed_out_text)
            round_score = score_round(timed_out_text, analysis, nli_result)
            winner = determine_round_winner(round_score)
            submit_round(timed_out_text, round_score, winner, ai_argument)
        st.rerun()
    else:
        # Tick every second to keep the timer live.
        # time.sleep + st.rerun() is safe — it does NOT reset browser state
        # unlike <meta http-equiv="refresh"> which causes a full page reload.
        render_timer_bar(time_remaining, total_seconds=90)

        col_input, col_history = st.columns([1, 2], gap="large")

        with col_input:
            user_input = st.text_area(
                "Your rebuttal",
                placeholder="Counter the AI's argument above… (min 20 characters)",
                height=130,
                key=f"user_input_round_{current_round}",
                label_visibility="collapsed",
            )
            submit_disabled = not user_input or len(user_input.strip()) < 20

            if st.button(
                f"⚡ Submit Rebuttal — Round {current_round}",
                disabled=submit_disabled,
                use_container_width=True,
            ):
                with st.spinner("🧠 Analyzing your argument…"):
                    analysis = analyze_argument(user_input.strip())
                    nli_result = run_nli(ai_argument, user_input.strip())
                    round_score = score_round(user_input.strip(), analysis, nli_result)
                    winner = determine_round_winner(round_score)
                    submit_round(user_input.strip(), round_score, winner, ai_argument)
                st.rerun()

            if submit_disabled and user_input:
                st.markdown(
                    '<p style="color:#f87171; font-size:0.82rem; margin-top:4px;">'
                    'Minimum 20 characters required.</p>',
                    unsafe_allow_html=True,
                )

            # Advanced output for last round
            if show_advanced and st.session_state.get("last_round_result"):
                last = st.session_state["last_round_result"]
                with st.expander("🔬 Advanced model output"):
                    st.json(last.score)

        with col_history:
            st.markdown("### 📋 Round History")
            if not rounds:
                st.markdown(
                    '<p style="color:rgba(200,195,255,0.3); font-size:0.88rem;">No rounds yet.</p>',
                    unsafe_allow_html=True,
                )
            else:
                for r in reversed(rounds):
                    render_round_result(r, r.round_num)

        # Sleep AFTER rendering all UI, then rerun to tick the timer
        time.sleep(1)
        st.rerun()

# ═════════════════════════════════════════════════════════════════════════════
# SCREEN 3 — RESULTS
# ═════════════════════════════════════════════════════════════════════════════
elif st.session_state["duel_complete"]:
    rounds = get_rounds()
    verdict = compute_duel_verdict(
        [{"winner": r.winner, "score": r.score} for r in rounds]
    )
    render_final_verdict(verdict, rounds)

    st.markdown("<br>", unsafe_allow_html=True)
    col_btn, _ = st.columns([2, 1])
    with col_btn:
        if st.button("🔄 New Duel", use_container_width=True):
            reset_duel()
            st.rerun()
