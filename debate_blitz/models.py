"""
HuggingFace Inference API client for Debate Blitz.

All model calls go through the HF Inference API (HTTP) — no local
transformers/torch required. Set HF_TOKEN in .env for authenticated access
(required for some models and higher rate limits).
"""

from __future__ import annotations

import os
import time
import requests
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN", "")
BASE_URL  = "https://api-inference.huggingface.co/models"
HEADERS   = {"Authorization": f"Bearer {HF_TOKEN}"}

FALLACY_MODEL  = "q3fer/distilbert-base-fallacy-classification"
VALIDITY_MODEL = "Navy0067/Fallacy-detector-binary"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Sentinel string returned when Groq generation fails — used by UI to flag the round
AI_FALLBACK_TEXT = "Your argument lacks logical foundation — without evidence, a claim is just an opinion."


def is_ai_fallback(text: str) -> bool:
    """Return True if the AI argument is the hardcoded fallback (generation failed)."""
    return text.strip() == AI_FALLBACK_TEXT

if not HF_TOKEN:
    print("WARNING: HF_TOKEN not set. HF Inference API calls will fail.")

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


def clean_fallacy_label(raw: str) -> str:
    return FALLACY_LABEL_MAP.get(raw.lower().strip(), raw.replace("_", " ").title())


# ── Core HTTP helper ──────────────────────────────────────────────────────────

def call_hf_api(model_id: str, payload: dict, retries: int = 3) -> dict | list | None:
    """
    Call the HF Inference API with automatic retry on model-loading (503).
    Returns parsed JSON or None on failure.
    """
    url = f"{BASE_URL}/{model_id}"
    for attempt in range(retries):
        try:
            resp = requests.post(url, headers=HEADERS, json=payload, timeout=30)

            if resp.status_code == 503:
                # Model is cold-starting on HF side — wait and retry
                wait = int(resp.headers.get("X-Estimated-Time", 20))
                wait = min(wait, 25)
                time.sleep(wait)
                continue

            if resp.status_code == 200:
                data = resp.json()
                if os.getenv("DEBUG_API", "false").lower() == "true":
                    print(f"[HF API] {model_id}: {str(data)[:200]}")
                return data

            # Any other error — give up
            return None

        except requests.exceptions.Timeout:
            if attempt < retries - 1:
                time.sleep(3)
                continue
            return None
        except Exception:
            return None

    return None


# ── Public API ────────────────────────────────────────────────────────────────

def analyze_argument(text: str) -> dict:
    """
    Run fallacy classification and validity check via HF Inference API.
    Returns a dict compatible with scoring.py expectations:
      top_fallacy_label, top_fallacy_score, fallacy_scores,
      valid_probability, fallacious_probability
    """
    # ── Fallacy classification ────────────────────────────────────────────────
    fallacy_result = call_hf_api(
        FALLACY_MODEL,
        {"inputs": text, "parameters": {"return_all_scores": True}},
    )

    top_fallacy_label = "None detected"
    top_fallacy_score = 0.0
    fallacy_scores: list = []

    if fallacy_result:
        # Shape 1: list (batched [[{...}]] or flat [{...}])
        if isinstance(fallacy_result, list) and len(fallacy_result) > 0:
            inner = fallacy_result[0]
            if isinstance(inner, list):
                scores = inner          # [[{label, score}, ...]]
            elif isinstance(inner, dict):
                scores = fallacy_result # [{label, score}, ...]
            else:
                scores = []
            if scores:
                fallacy_scores = scores
                best = max(scores, key=lambda x: x.get("score", 0))
                raw_label = best.get("label", "None detected")
                top_fallacy_score = float(best.get("score", 0.0))
                top_fallacy_label = clean_fallacy_label(raw_label)
        # Shape 2: single dict {"label": ..., "score": ...}
        elif isinstance(fallacy_result, dict):
            raw_label = fallacy_result.get("label", "None detected")
            top_fallacy_score = float(fallacy_result.get("score", 0.0))
            top_fallacy_label = clean_fallacy_label(raw_label)

    # ── Binary validity check ─────────────────────────────────────────────────
    validity_result = call_hf_api(
        VALIDITY_MODEL,
        {"inputs": text, "parameters": {"return_all_scores": True}},
    )

    valid_probability      = 0.0
    fallacious_probability = 0.0

    if validity_result:
        # Normalise to a flat list of {label, score} dicts
        if isinstance(validity_result, list) and len(validity_result) > 0:
            inner = validity_result[0]
            if isinstance(inner, list):
                items = inner           # [[{...}]]
            elif isinstance(inner, dict):
                items = validity_result # [{...}]
            else:
                items = []
        elif isinstance(validity_result, dict):
            items = [validity_result]
        else:
            items = []

        for item in items:
            lbl = item.get("label", "").lower()
            score = float(item.get("score", 0.0))
            if "valid" in lbl and "not" not in lbl and "in" not in lbl:
                valid_probability = score
            elif "fallaci" in lbl or "invalid" in lbl or "not valid" in lbl:
                fallacious_probability = score

    # Normalise so they sum to 1; fall back to 0.5/0.5 if nothing was parsed
    total = valid_probability + fallacious_probability
    if total > 0:
        valid_probability      /= total
        fallacious_probability /= total
    else:
        valid_probability      = 0.5
        fallacious_probability = 0.5

    return {
        "top_fallacy_label":      top_fallacy_label,
        "top_fallacy_score":      top_fallacy_score,
        "fallacy_scores":         fallacy_scores,
        "valid_probability":      valid_probability,
        "fallacious_probability": fallacious_probability,
    }


def generate_ai_argument(prompt: str) -> str:
    """
    Generate AI debate argument using Groq (LLaMA 3.1 8B) for fast, reliable generation.
    Classification/scoring still uses HF models.
    """
    if not GROQ_API_KEY:
        return "Your argument lacks logical foundation — without evidence, a claim is just an opinion."
    try:
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a razor-sharp debate champion. "
                        "Always give arguments that are specific, bold, and hard to counter. "
                        "Never use filler phrases like 'it is clear' or 'evidence supports'. "
                        "Keep responses to 2-3 sentences maximum."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=120,
            temperature=0.82,
        )
        text = response.choices[0].message.content.strip().strip('"').strip("'")
        return text if len(text) > 15 else "Your position collapses under basic scrutiny — try again."
    except Exception as e:
        print(f"[debate-blitz] Groq generation error: {type(e).__name__}: {e}")
        return "Your argument lacks logical foundation — without evidence, a claim is just an opinion."


def run_nli(premise: str, hypothesis: str) -> dict:
    """
    Check if user's argument (hypothesis) is relevant to / contradicts
    the AI's argument (premise). Uses Groq LLaMA for reliability.
    """
    if not GROQ_API_KEY:
        return {"nli_label": "contradiction", "nli_score": 0.6}
    try:
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a debate judge. Classify the relationship between "
                        "two debate arguments. Reply with ONLY one word: "
                        "CONTRADICTION (if the second argument directly opposes the first), "
                        "ENTAILMENT (if the second argument agrees with or supports the first), "
                        "or NEUTRAL (if the second argument is completely unrelated)."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Argument 1: {premise}\n\nArgument 2: {hypothesis}\n\nClassify:",
                },
            ],
            max_tokens=5,
            temperature=0.1,
        )
        label_raw = response.choices[0].message.content.strip().upper()
        if "CONTRA" in label_raw:
            return {"nli_label": "contradiction", "nli_score": 0.82}
        elif "ENTAIL" in label_raw:
            return {"nli_label": "entailment", "nli_score": 0.78}
        else:
            return {"nli_label": "neutral", "nli_score": 0.55}
    except Exception as e:
        print(f"[debate-blitz] Groq NLI error: {type(e).__name__}: {e}")
        return {"nli_label": "contradiction", "nli_score": 0.6}
