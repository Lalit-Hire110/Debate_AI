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
    Balanced winner determination.
    User wins if: decent strength + not agreeing with AI + no strong fallacy.
    AI wins only on clearly weak arguments.
    Everything in between is a draw.
    """
    strength     = round_score.get("strength_score", 0)
    fallacy_conf = round_score.get("top_fallacy_score", 0)
    nli_label    = round_score.get("nli_label", "neutral")

    # User wins: reasonable strength, not supporting AI's side, no dominant fallacy
    if strength >= 52 and nli_label != "entailment" and fallacy_conf < 0.80:
        return "user"
    # AI wins only on clearly weak arguments
    elif strength < 38 or fallacy_conf >= 0.85 or nli_label == "entailment":
        return "ai"
    # Everything in between is a draw
    else:
        return "draw"
