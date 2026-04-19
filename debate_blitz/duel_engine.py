"""Core duel logic: round management, AI argument generation, round winner determination."""

from __future__ import annotations

from typing import Literal

SideType = Literal["FOR", "AGAINST"]

TOTAL_ROUNDS = 5


def get_ai_side(user_side: SideType) -> SideType:
    return "AGAINST" if user_side == "FOR" else "FOR"


def build_opening_prompt(topic: str, ai_side: SideType) -> str:
    side_phrase = "in favor of" if ai_side == "FOR" else "against"
    return (
        f"You are a sharp debate champion arguing {side_phrase} the topic: '{topic}'. "
        f"Give ONE opening argument in 2-3 sentences. "
        f"Make a specific, real-world claim backed by a concrete example or statistic. "
        f"End with a direct challenge to your opponent. "
        f"Do NOT use phrases like 'evidence clearly supports', 'it is clear', "
        f"'I believe', or 'it is important'. Be bold and direct."
    )


def build_rebuttal_prompt(
    topic: str, ai_side: SideType, user_argument: str, round_num: int
) -> str:
    side_phrase = "in favor of" if ai_side == "FOR" else "against"

    personas = {
        1: (
            "sharp debater",
            f"Identify the single weakest point in the human's argument and attack it directly "
            f"with a specific counterexample."
        ),
        2: (
            "relentless lawyer",
            f"Expose the logical gap in the human's reasoning by presenting a concrete "
            f"real-world counterexample that dismantles their claim."
        ),
        3: (
            "aggressive critic",
            f"Take the human's own logic and flip it against them — show how their argument "
            f"actually supports your side, not theirs."
        ),
        4: (
            "ruthless philosopher",
            f"Push the human's argument to its logical extreme and show how it leads to "
            f"an absurd or dangerous conclusion."
        ),
        5: (
            "closing champion",
            f"Deliver a devastating final blow that exposes the fundamental flaw in everything "
            f"the human has argued, and make it impossible to counter."
        ),
    }

    persona, instruction = personas.get(round_num, personas[5])

    return (
        f"You are a {persona} debating {side_phrase} '{topic}'. "
        f"The human just argued: '{user_argument}'. "
        f"{instruction} "
        f"Respond in 2-3 sentences only. "
        f"Do NOT start with 'I', do NOT use polite openers, do NOT use filler phrases. "
        f"Be razor-sharp and hard to counter."
    )


def determine_round_winner(round_score: dict) -> Literal["user", "ai", "draw"]:
    """
    Decisive winner determination — draws only happen in a very narrow band.

    Decision tree:
    1. Entailment (user agreed with AI) → AI wins immediately.
    2. Strong fallacy (>= 82%) → AI wins.
    3. Score >= 55 + not entailment → User wins.
    4. Score < 40 → AI wins.
    5. Narrow band 40–54: use valid_prob as tiebreaker.
       valid_prob >= 0.50 → User wins (slight edge to user).
       valid_prob < 0.50  → AI wins.
       Draw only if valid_prob is exactly 0.50 (extremely rare).
    """
    strength     = round_score.get("strength_score", 0)
    fallacy_conf = round_score.get("top_fallacy_score", 0)
    nli_label    = round_score.get("nli_label", "neutral")
    valid_prob   = round_score.get("valid_probability", 0.5)

    # Immediate AI win: user supported the AI's own position
    if nli_label == "entailment":
        return "ai"

    # Immediate AI win: argument riddled with a high-confidence fallacy
    if fallacy_conf >= 0.82:
        return "ai"

    # Clear user win: strong score, relevant argument, no dominant fallacy
    if strength >= 55 and fallacy_conf < 0.70:
        return "user"

    # Clear AI win: weak argument
    if strength < 40:
        return "ai"

    # Narrow contested band (40–54): valid_prob is the tiebreaker
    # Draw window is only when valid_prob is within 1% of 0.50 — extremely rare
    if abs(valid_prob - 0.50) <= 0.01:
        return "draw"
    return "user" if valid_prob >= 0.50 else "ai"
