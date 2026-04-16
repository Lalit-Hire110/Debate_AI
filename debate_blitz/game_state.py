"""Session state management for Argument Duel mode."""

import streamlit as st
import time
from dataclasses import dataclass, field
from typing import List, Literal, Optional

ROUND_DURATION = 90  # seconds per round


@dataclass
class RoundEntry:
    round_num: int                        # 1-indexed
    ai_argument: str                      # What AI said this round
    user_argument: str                    # What user said this round
    score: dict                           # Output of score_round()
    winner: Literal["user", "ai", "draw"]
    timestamp: float = field(default_factory=time.time)


def init_duel_state():
    defaults = {
        "duel_active": False,
        "duel_complete": False,
        "topic": "",
        "user_side": "FOR",
        "ai_side": "AGAINST",
        "current_round": 0,       # 0 = not started, 1-5 = active
        "rounds": [],             # List[RoundEntry]
        "current_ai_argument": "",
        "round_start_time": None,
        "awaiting_user": False,   # True when AI has spoken and waiting for user input
        "last_round_result": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def start_duel(topic: str, user_side: str):
    st.session_state["duel_active"] = True
    st.session_state["duel_complete"] = False
    st.session_state["topic"] = topic
    st.session_state["user_side"] = user_side
    st.session_state["ai_side"] = "AGAINST" if user_side == "FOR" else "FOR"
    st.session_state["current_round"] = 1
    st.session_state["rounds"] = []
    st.session_state["current_ai_argument"] = ""
    st.session_state["round_start_time"] = None
    st.session_state["awaiting_user"] = False
    st.session_state["last_round_result"] = None


def set_ai_argument(text: str):
    st.session_state["current_ai_argument"] = text
    st.session_state["round_start_time"] = time.time()
    st.session_state["awaiting_user"] = True


def get_time_remaining() -> float:
    start = st.session_state.get("round_start_time")
    if start is None:
        return float(ROUND_DURATION)
    elapsed = time.time() - start
    return max(0.0, ROUND_DURATION - elapsed)


def submit_round(user_argument: str, score: dict, winner: str, ai_argument: str):
    entry = RoundEntry(
        round_num=st.session_state["current_round"],
        ai_argument=ai_argument,
        user_argument=user_argument,
        score=score,
        winner=winner,
    )
    st.session_state["rounds"].append(entry)
    st.session_state["last_round_result"] = entry
    st.session_state["awaiting_user"] = False

    if st.session_state["current_round"] >= 5:
        st.session_state["duel_active"] = False
        st.session_state["duel_complete"] = True
    else:
        st.session_state["current_round"] += 1


def reset_duel():
    keys = [
        "duel_active", "duel_complete", "topic", "user_side", "ai_side",
        "current_round", "rounds", "current_ai_argument",
        "round_start_time", "awaiting_user", "last_round_result",
    ]
    for k in keys:
        if k in st.session_state:
            del st.session_state[k]
    init_duel_state()


def get_rounds() -> list:
    return st.session_state.get("rounds", [])


def get_current_round() -> int:
    return st.session_state.get("current_round", 0)
