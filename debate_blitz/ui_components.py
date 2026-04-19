"""UI components for Argument Duel mode."""

from __future__ import annotations

import random
from typing import Dict, List

import streamlit as st

from debate_blitz.topics import get_all_topics
from debate_blitz.models import is_ai_fallback


# ── Header ────────────────────────────────────────────────────────────────────

def render_header() -> None:
    st.markdown(
        """
        <div class="debate-header" style="text-align:center; padding:10px 0 4px;">
          <h1 style="font-size:2.6rem; font-weight:800;
                     background:linear-gradient(135deg,#6366f1,#a78bfa,#ec4899);
                     -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                     background-clip:text; margin-bottom:6px;">⚔️ Debate Blitz</h1>
          <p class="debate-subtitle">5 rounds. Real AI opponent. One winner.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── How to play ───────────────────────────────────────────────────────────────

def render_how_to_play() -> None:
    st.markdown(
        """
        <div class="how-to-play">
          <h4>🎮 How the Duel Works</h4>
          <ol>
            <li><strong>Pick a topic</strong> and choose your side — FOR or AGAINST.</li>
            <li>The AI opens with its argument. You have <strong>90 seconds</strong> to counter it.</li>
            <li>The AI scores each exchange — who gave the stronger rebuttal?</li>
            <li>5 rounds total. <strong>Most rounds won = Victory.</strong></li>
            <li>Watch out for fallacies — they hand the round to the AI.</li>
          </ol>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── Side selector ─────────────────────────────────────────────────────────────

def render_side_selector() -> str:
    """Returns 'FOR' or 'AGAINST'."""
    st.markdown(
        '<div class="topic-chooser-label">⚖️ Choose your side</div>',
        unsafe_allow_html=True,
    )
    side = st.radio(
        label="side",
        options=["FOR", "AGAINST"],
        horizontal=True,
        label_visibility="collapsed",
    )
    side_color = "#34d399" if side == "FOR" else "#f87171"
    side_desc = (
        "You will argue IN FAVOR of the topic."
        if side == "FOR"
        else "You will argue AGAINST the topic."
    )
    st.markdown(
        f'<p style="color:{side_color}; font-size:0.85rem; margin-top:4px;">👉 {side_desc}</p>',
        unsafe_allow_html=True,
    )
    return side


# ── Topic selector ────────────────────────────────────────────────────────────

def render_topic_selector() -> str:
    st.markdown(
        '<div class="topic-chooser-label">📌 Choose a topic</div>',
        unsafe_allow_html=True,
    )
    topics = get_all_topics()
    mode = st.radio(
        "Topic mode",
        ["Pick from list", "Random", "Custom"],
        horizontal=True,
        label_visibility="collapsed",
    )
    if mode == "Pick from list":
        return st.selectbox("Topic", topics, label_visibility="collapsed")
    elif mode == "Random":
        if "random_topic" not in st.session_state:
            st.session_state["random_topic"] = random.choice(topics)
        if st.button("🎲 New random topic"):
            st.session_state["random_topic"] = random.choice(topics)
        st.markdown(
            f'<p style="color:#a78bfa; font-size:0.95rem; margin-top:6px;">'
            f'🎯 {st.session_state["random_topic"]}</p>',
            unsafe_allow_html=True,
        )
        return st.session_state["random_topic"]
    else:
        return st.text_input(
            "Your topic",
            placeholder="e.g. AI will replace all jobs",
            label_visibility="collapsed",
        )


# ── Round progress indicator ──────────────────────────────────────────────────

def render_round_progress(current_round: int, rounds: list) -> None:
    """Show 5 round indicator dots at the top."""
    dots = ""
    for i in range(1, 6):
        if i < current_round:
            past = [r for r in rounds if r.round_num == i]
            if past:
                w = past[0].winner
                color = "#34d399" if w == "user" else "#f87171" if w == "ai" else "#fbbf24"
                icon = "✓" if w == "user" else "✗" if w == "ai" else "~"
            else:
                color = "#6366f1"
                icon = "✓"
            dots += f'<div class="round-dot done" style="background:{color};">{icon}</div>'
        elif i == current_round:
            dots += f'<div class="round-dot active">⚔️</div>'
        else:
            dots += f'<div class="round-dot upcoming">{i}</div>'

    st.markdown(
        f"""
        <div class="round-progress">
          <span style="color:rgba(200,195,255,0.5); font-size:0.78rem;
                       text-transform:uppercase; letter-spacing:0.1em;
                       margin-right:12px;">Round</span>
          {dots}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── AI argument card ──────────────────────────────────────────────────────────

def render_ai_argument_card(ai_argument: str, ai_side: str, round_num: int) -> None:
    side_badge_color = "#f87171" if ai_side == "FOR" else "#60a5fa"
    side_text = f"AI argues {ai_side}"

    if is_ai_fallback(ai_argument):
        st.markdown(
            f"""
            <div class="ai-argument-card" style="border-color:rgba(251,191,36,0.4);">
              <div class="ai-card-header">
                <span class="ai-avatar">🤖</span>
                <span class="ai-name">AI Opponent</span>
                <span class="ai-side-badge"
                      style="background:rgba(99,102,241,0.2);
                             border:1px solid {side_badge_color};
                             color:{side_badge_color};">{side_text}</span>
                <span class="round-label">Round {round_num} of 5</span>
              </div>
              <div style="background:rgba(251,191,36,0.1); border:1px solid rgba(251,191,36,0.35);
                          border-radius:10px; padding:12px 16px; color:#fde68a; font-size:0.9rem;">
                ⚠️ AI failed to generate — round awarded to you
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        f"""
        <div class="ai-argument-card">
          <div class="ai-card-header">
            <span class="ai-avatar">🤖</span>
            <span class="ai-name">AI Opponent</span>
            <span class="ai-side-badge"
                  style="background:rgba(99,102,241,0.2);
                         border:1px solid {side_badge_color};
                         color:{side_badge_color};">{side_text}</span>
            <span class="round-label">Round {round_num} of 5</span>
          </div>
          <div class="ai-argument-text">"{ai_argument}"</div>
          <div class="ai-challenge-label">⬇️ Your turn to counter this</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── Fallacy badge helper ──────────────────────────────────────────────────────

def _fallacy_badge(label: str) -> str:
    """Return an HTML fallacy badge, using muted grey for non-fallacy labels."""
    normalized = label.lower().strip()
    if normalized in ("none detected", "none", "—", "", "unknown"):
        display = "No Fallacy" if "none" in normalized else "—"
        return (
            f'<span class="fallacy-badge badge-neutral" style="flex-shrink:0;">'
            f'{display}</span>'
        )
    return f'<span class="fallacy-badge badge-blue" style="flex-shrink:0;">{label}</span>'

def render_timer_bar(seconds_remaining: float, total_seconds: int = 90) -> None:
    pct = max(0.0, min(1.0, seconds_remaining / total_seconds))
    secs = int(seconds_remaining)

    if pct > 0.55:
        color_class = "safe"
        bar_color = "#34d399"
    elif pct > 0.25:
        color_class = "warning"
        bar_color = "#fbbf24"
    else:
        color_class = "urgent"
        bar_color = "#f87171"

    # Urgency label changes in the last 20 seconds
    if secs <= 20:
        timer_text = f"⚡ LAST {secs}s — SUBMIT NOW!"
    else:
        timer_text = f"⏱ {secs}s to respond"

    st.markdown(
        f"""
        <style>
        [data-testid="stProgress"] > div > div > div {{
            background: {bar_color} !important;
            transition: background 0.5s ease, width 0.3s ease !important;
        }}
        </style>
        <div class="timer-label {color_class}">{timer_text}</div>
        """,
        unsafe_allow_html=True,
    )
    st.progress(pct)


# ── Round result banner ───────────────────────────────────────────────────────

def render_round_result(entry, round_num: int) -> None:
    """Show the result of a completed round."""
    winner = entry.winner
    score = entry.score
    strength = int(score.get("strength_score", 0))
    fallacy = score.get("top_fallacy_label", "None")
    nli = score.get("nli_label", "neutral")

    if winner == "user":
        banner_class = "result-banner-win"
        banner_text = f"✅ Round {round_num} — YOU WIN THIS EXCHANGE"
    elif winner == "ai":
        banner_class = "result-banner-lose"
        banner_text = f"❌ Round {round_num} — AI WINS THIS EXCHANGE"
    else:
        banner_class = "result-banner-draw"
        banner_text = f"🤝 Round {round_num} — DRAW"

    nli_display = {
        "contradiction": "Direct Rebuttal ✓",
        "neutral":       "Tangential ~",
        "entailment":    "Agreeing with AI ✗",
    }.get(nli, "Unknown")

    nli_color = {
        "contradiction": "#34d399",
        "neutral":       "#fbbf24",
        "entailment":    "#f87171",
    }.get(nli, "#fbbf24")

    st.markdown(
        f"""
        <div class="{banner_class} result-banner">
          <div class="result-banner-title">{banner_text}</div>
          <div class="result-mini-stats">
            <span>Strength: <strong>{strength}/100</strong></span>
            <span>Fallacy: <strong>{fallacy}</strong></span>
            <span style="color:{nli_color};">Relevance: <strong>{nli_display}</strong></span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── Final verdict screen ──────────────────────────────────────────────────────

def render_final_verdict(verdict: dict, rounds: list) -> None:
    """Full results screen after 5 rounds."""
    outcome = verdict["outcome"]
    title = verdict["title"]
    user_wins = verdict["user_wins"]
    ai_wins = verdict["ai_wins"]
    avg = verdict["avg_score"]

    if outcome == "victory":
        header_gradient = "linear-gradient(135deg,#34d399,#6366f1)"
    elif outcome == "defeat":
        header_gradient = "linear-gradient(135deg,#f87171,#991b1b)"
    else:
        header_gradient = "linear-gradient(135deg,#fbbf24,#a78bfa)"

    # CSS confetti for victory
    confetti_html = ""
    if outcome == "victory":
        colors = ["#6366f1", "#a78bfa", "#ec4899", "#34d399", "#fbbf24"]
        for _ in range(40):
            left = random.randint(0, 100)
            delay = round(random.uniform(0, 1.8), 2)
            color = random.choice(colors)
            confetti_html += (
                f'<div class="confetti-piece" style="left:{left}vw; '
                f'animation-delay:{delay}s; background:{color};"></div>'
            )
    st.markdown(confetti_html, unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="results-hero">
          <div class="results-title"
               style="background:{header_gradient};
                      -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                      background-clip:text;">{title}</div>
          <div class="stat-grid" style="grid-template-columns:repeat(3,1fr); margin-top:28px;">
            <div class="stat-box">
              <div class="stat-value" style="color:#34d399;">{user_wins}</div>
              <div class="stat-name">Your Wins</div>
            </div>
            <div class="stat-box">
              <div class="stat-value" style="color:#f87171;">{ai_wins}</div>
              <div class="stat-name">AI Wins</div>
            </div>
            <div class="stat-box">
              <div class="stat-value">{avg}</div>
              <div class="stat-name">Avg Strength</div>
            </div>
          </div>
          {
            f'<p style="color:rgba(200,195,255,0.5); font-size:0.82rem; margin-top:-16px; margin-bottom:8px;">'
            f'Rounds tied — decided by average argument strength ({avg}/100)</p>'
            if verdict.get("draws", 0) > 0 and user_wins == ai_wins else ""
          }
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Per-round breakdown
    st.markdown("### 📋 Round Breakdown")
    for r in rounds:
        w = r.winner
        color = "#34d399" if w == "user" else "#f87171" if w == "ai" else "#fbbf24"
        icon = "✅" if w == "user" else "❌" if w == "ai" else "🤝"
        score = int(r.score.get("strength_score", 0))
        fallacy = r.score.get("top_fallacy_label", "None")
        score_class = "score-high" if score >= 65 else "score-mid" if score >= 45 else "score-low"

        st.markdown(
            f"""
            <div class="argument-row" style="margin-bottom:10px; border-left:3px solid {color};">
              <div style="min-width:80px; font-weight:700; color:{color};">{icon} R{r.round_num}</div>
              <div class="argument-text">
                <div style="color:rgba(200,195,255,0.5); font-size:0.75rem; margin-bottom:4px;">
                  Your argument
                </div>
                {r.user_argument}
              </div>
              {_fallacy_badge(fallacy)}
              <div class="argument-score-bubble {score_class}">{score}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
