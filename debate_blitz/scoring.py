"""Round-based scoring for Argument Duel mode."""

import streamlit as st
from typing import List, Dict

FALLACY_LABEL_MAP = {
    "fallacy of logic": "False Reasoning",
    "ad hominem": "Ad Hominem",
    "appeal to emotion": "Appeal to Emotion",
    "false causality": "False Cause",
    "slippery slope": "Slippery Slope",
    "strawman": "Straw Man",
    "straw man": "Straw Man",
    "appeal to authority": "Appeal to Authority",
    "false dilemma": "False Dilemma",
    "hasty generalization": "Hasty Generalization",
    "hasty generalisation": "Hasty Generalization",
    "circular reasoning": "Circular Reasoning",
    "red herring": "Red Herring",
    "appeal to nature": "Appeal to Nature",
    "bandwagon": "Bandwagon",
    "tu quoque": "Tu Quoque",
    "black and white": "False Dilemma",
    "intentional": "Intentional Fallacy",
}


def clean_fallacy_label(raw_label: str) -> str:
    return FALLACY_LABEL_MAP.get(raw_label.lower().strip(), raw_label.replace("_", " ").title())


CONNECTOR_WORDS = [
    "because", "therefore", "hence", "thus", "since", "as a result",
    "consequently", "this means", "it follows", "evidence shows",
    "research indicates", "for example", "furthermore", "however",
    "in contrast", "on the other hand", "studies show",
]


def score_round(
    text: str,
    analysis: dict,    # output of analyze_argument()
    nli_result: dict,  # output of run_nli()
) -> dict:
    """
    Score a single user argument in a duel round.
    Returns a scoring dict with all components.
    """
    # Base
    base = 50.0

    # Fallacy penalty (0 to -30)
    fallacy_prob = analysis.get("fallacious_probability", 0.5)
    fallacy_penalty = fallacy_prob * 30.0

    # Validity bonus (0 to +20)
    valid_prob = analysis.get("valid_probability", 0.5)
    validity_bonus = valid_prob * 20.0

    # Connector bonus (0 to +10)
    text_lower = text.lower()
    connector_count = sum(1 for w in CONNECTOR_WORDS if w in text_lower)
    connector_bonus = min(connector_count * 3.5, 10.0)

    # Length bonus (0 to +8) — reward substantive arguments
    word_count = len(text.split())
    length_bonus = min((word_count / 40.0) * 8.0, 8.0)

    # NLI relevance modifier
    nli_label = nli_result.get("nli_label", "neutral")
    nli_score = nli_result.get("nli_score", 0.5)

    if nli_label == "contradiction":
        nli_modifier = nli_score * 18.0    # Strong reward for direct rebuttal
    elif nli_label == "neutral":
        # Neutral: use validity to decide direction — good arguments still score well
        nli_modifier = (valid_prob - 0.5) * 8.0  # -4 to +4 based on validity
    elif nli_label == "entailment":
        nli_modifier = -14.0               # Hard penalty — you agreed with the AI
    else:
        nli_modifier = 0.0

    raw_score = base - fallacy_penalty + validity_bonus + connector_bonus + length_bonus + nli_modifier
    strength_score = max(0.0, min(100.0, raw_score))

    top_fallacy_label = clean_fallacy_label(analysis.get("top_fallacy_label", "None"))
    top_fallacy_score = analysis.get("top_fallacy_score", 0.0)

    return {
        "strength_score": round(strength_score, 1),
        "fallacy_penalty": round(fallacy_penalty, 1),
        "validity_bonus": round(validity_bonus, 1),
        "connector_bonus": round(connector_bonus, 1),
        "nli_modifier": round(nli_modifier, 1),
        "nli_label": nli_label,
        "nli_score": round(nli_score, 3),
        "top_fallacy_label": top_fallacy_label,
        "top_fallacy_score": round(top_fallacy_score, 3),
        "valid_probability": round(valid_prob, 3),
        "fallacious_probability": round(fallacy_prob, 3),
    }


def compute_duel_verdict(rounds: List[dict]) -> dict:
    """
    Compute the final duel verdict from a list of round result dicts.
    Each round dict must have 'winner' key ('user', 'ai', 'draw').
    """
    user_wins = sum(1 for r in rounds if r.get("winner") == "user")
    ai_wins   = sum(1 for r in rounds if r.get("winner") == "ai")
    draws     = sum(1 for r in rounds if r.get("winner") == "draw")
    total     = len(rounds)

    avg_score = round(
        sum(r.get("score", {}).get("strength_score", 0) for r in rounds) / max(total, 1),
        1,
    )

    if user_wins > ai_wins:
        outcome = "victory"
    elif ai_wins > user_wins:
        outcome = "defeat"
    else:
        # Tied on round wins — break by average score
        # (draws counted as half-wins for each side, so avg score is the cleanest tiebreaker)
        outcome = "victory" if avg_score >= 50.0 else "defeat"

    # Dramatic titles
    if outcome == "victory":
        if user_wins == total:
            title = "🏆 FLAWLESS VICTORY — Undefeated Logician"
        elif user_wins >= 4:
            title = "⚔️ DOMINANT WIN — Master Debater"
        elif user_wins > ai_wins:
            title = "✅ NARROW VICTORY — Sharp Mind"
        else:
            title = "📊 POINTS VICTORY — Won on Strength"   # tied rounds, won on avg score
    elif outcome == "defeat":
        if ai_wins == total:
            title = "💀 TOTAL DEFEAT — The AI showed no mercy"
        elif ai_wins >= 4:
            title = "😤 HEAVY LOSS — Strong opposition today"
        elif ai_wins > user_wins:
            title = "😬 CLOSE DEFEAT — Almost had it"
        else:
            title = "📉 POINTS DEFEAT — Lost on Strength"   # tied rounds, lost on avg score
    else:
        title = "🤝 DEADLOCK — Equally matched"             # only if avg_score == exactly 50.0

    return {
        "user_wins": user_wins,
        "ai_wins": ai_wins,
        "draws": draws,
        "total_rounds": total,
        "avg_score": avg_score,
        "outcome": outcome,
        "title": title,
    }
