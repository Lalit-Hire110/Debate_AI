"""
Topic loading and selection helpers.
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import List

_DATA_FILE = Path(__file__).parent.parent / "data" / "topics.json"

_DEFAULT_TOPICS: List[str] = [
    "Should exams be open-book?",
    "Is social media good for democracy?",
    "Should voting be mandatory?",
    "Is remote work better than office work?",
    "Should AI-generated art be considered real art?",
    "Is fast fashion ethical?",
    "Should college education be free?",
    "Is nuclear energy the future of clean power?",
    "Should smartphones be banned in schools?",
    "Is space exploration worth the cost?",
]


def get_all_topics() -> List[str]:
    """Load topics from data/topics.json, falling back to defaults."""
    try:
        with open(_DATA_FILE, "r", encoding="utf-8") as f:
            topics: List[str] = json.load(f)
        if topics and isinstance(topics, list):
            return topics
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    return _DEFAULT_TOPICS


def get_random_topic() -> str:
    """Return a single random topic."""
    return random.choice(get_all_topics())
