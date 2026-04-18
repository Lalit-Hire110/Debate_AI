---
title: Debate Blitz
emoji: ⚔️
colorFrom: indigo
colorTo: purple
sdk: streamlit
sdk_version: 1.32.0
app_file: app.py
pinned: false
license: mit
short_description: Battle a real AI in a 5-round structured debate scored by NLP models
---

# ⚔️ Debate Blitz — AI Argument Duel

> **Battle a real AI in a 5-round structured debate.**
> Get scored by NLP models on argument strength, logical fallacies, and reasoning validity.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-red?logo=streamlit)
![Groq](https://img.shields.io/badge/LLaMA_3-Groq-orange)
![HuggingFace](https://img.shields.io/badge/HuggingFace-Inference_API-yellow?logo=huggingface)
![License](https://img.shields.io/badge/license-MIT-green)

---

## What is Debate Blitz?

Debate Blitz is an interactive NLP-powered debate game where you go head-to-head against an AI opponent across **5 structured rounds**. Each argument you make is analyzed in real time by machine learning models that check for logical fallacies, argument validity, and whether your rebuttal actually counters what the AI said.

Part game, part logic trainer — designed to sharpen critical thinking and argumentation skills.

---

## Demo

```
Topic: "Should AI replace human judges in courts?"
You argue: FOR

Round 1 — AI opens:
  "Judicial decisions require empathy and contextual understanding that no algorithm
   can replicate — the 2016 COMPAS recidivism scandal proved AI bias is systemic."

Your rebuttal (87s remaining):
  "Human judges are equally biased — studies show sentencing varies by 20% based on
   the judge's mood before lunch. AI at least applies rules consistently."

  ✅ Round 1 — YOU WIN THIS EXCHANGE
  Strength: 71/100 | Fallacy: None detected | Relevance: Direct Rebuttal ✓
```

---

## How the Game Works

1. **Pick a topic** from 30 curated options, roll random, or type your own
2. **Choose your side** — FOR or AGAINST
3. The **AI opens** with a sharp argument on the opposite side
4. You have **90 seconds** to type your counter-argument
5. Three NLP models score your argument:
   - **Fallacy Classifier** — detects 13 types of logical fallacies
   - **Validity Detector** — binary valid vs. fallacious classifier
   - **NLI Judge** — checks if your argument actually rebuts the AI's claim
6. Round winner is determined — repeat for **5 rounds**
7. **Final verdict**: Victory / Defeat / Deadlock with a dramatic title

**Win 3 out of 5 rounds to defeat the AI.**

---

## Models and APIs

| Model | Provider | Role |
|-------|----------|------|
| `q3fer/distilbert-base-fallacy-classification` | Hugging Face | Detects 13 types of logical fallacies |
| `Navy0067/Fallacy-detector-binary` | Hugging Face | Binary valid vs. fallacious classifier |
| `llama-3.1-8b-instant` | Groq (Meta) | AI opponent argument generation |
| `llama-3.1-8b-instant` | Groq (Meta) | NLI relevance judge |

Classification models run via the **HF Inference API** — no local GPU needed.
Generation and NLI run via **Groq** for sub-second latency.

---

## Scoring System

Each round produces a **Strength Score (0–100)**:

| Component | Range | What it measures |
|-----------|-------|-----------------|
| Base score | 50 pts | Starting point |
| Validity bonus | 0 to +20 | How logically sound your argument is |
| NLI modifier | −12 to +14.8 | Whether you directly rebut the AI's claim |
| Connector bonus | 0 to +10 | Use of logical connectors (because, therefore, hence…) |
| Length bonus | 0 to +8 | Substantive argument length |
| Fallacy penalty | 0 to −30 | Detected logical fallacies |

**Round winner logic:**

| Outcome | Condition |
|---------|-----------|
| ✅ You win | Score ≥ 52, not agreeing with AI, no dominant fallacy (< 80% confidence) |
| ❌ AI wins | Score < 38, or fallacy ≥ 85%, or you agreed with the AI's position |
| 🤝 Draw | Everything in between |

---

## Quickstart

### 1. Clone and install

```bash
git clone https://github.com/Lalit-Hire110/Debate_AI.git
cd Debate_AI
pip install -r requirements.txt
```

### 2. Set up environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:

```env
HF_TOKEN=hf_your_token_here
GROQ_API_KEY=gsk_your_key_here
```

### 3. Run

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Environment Variables

| Variable | Required | How to get it |
|----------|----------|---------------|
| `GROQ_API_KEY` | **Required** | Sign up free at [console.groq.com](https://console.groq.com) → API Keys → Create key. No credit card needed. |
| `HF_TOKEN` | Optional | [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) — increases rate limits for HF Inference API |
| `DEBUG_API` | Optional | Set to `true` to print raw HF API responses to the terminal |

---

## Project Structure

```
Debate_AI/
├── app.py                     # Streamlit entrypoint — all screen routing
├── debate_blitz/
│   ├── __init__.py
│   ├── config.py              # Pydantic settings singleton
│   ├── models.py              # HF Inference API + Groq clients
│   ├── scoring.py             # Round scoring formula
│   ├── duel_engine.py         # Prompts, personas, winner determination
│   ├── game_state.py          # st.session_state wrappers
│   ├── ui_components.py       # Reusable Streamlit UI blocks
│   └── topics.py              # Topic list loader
├── data/
│   └── topics.json            # 30 curated debate topics
├── requirements.txt
├── .env.example
└── README.md
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| UI | [Streamlit](https://streamlit.io) |
| AI generation | [Groq](https://console.groq.com) — LLaMA 3.1 8B Instant |
| NLP classification | [Hugging Face Inference API](https://huggingface.co/inference-api) |
| Config | [Pydantic v2](https://docs.pydantic.dev) |
| Env management | [python-dotenv](https://pypi.org/project/python-dotenv/) |

---

## Fallacy Types Detected

| Fallacy | Description |
|---------|-------------|
| Ad Hominem | Attacking the person, not the argument |
| Appeal to Emotion | Using feelings instead of logic |
| Appeal to Authority | Citing authority without evidence |
| False Cause | Assuming causation from correlation |
| False Dilemma | Presenting only two options when more exist |
| Slippery Slope | Assuming one event leads to extreme consequences |
| Straw Man | Misrepresenting someone's argument to attack it |
| Hasty Generalization | Drawing broad conclusions from limited examples |
| Circular Reasoning | Using the conclusion as a premise |
| Red Herring | Introducing irrelevant information to distract |
| Bandwagon | Arguing something is true because many believe it |
| Tu Quoque | Deflecting criticism by pointing to the accuser |
| False Reasoning | General logical inconsistency |

---

## AI Opponent Personas

The AI escalates its aggression across rounds:

| Round | Persona | Strategy |
|-------|---------|----------|
| 1 | Sharp Debater | Attacks the weakest point with a counterexample |
| 2 | Relentless Lawyer | Exposes the logical gap with a real-world case |
| 3 | Aggressive Critic | Flips your own logic against you |
| 4 | Ruthless Philosopher | Pushes your argument to an absurd conclusion |
| 5 | Closing Champion | Delivers a devastating final blow |

---

## Notes

- Argument scoring is heuristic and for educational/demo purposes — not philosophical ground truth.
- If the AI fails to generate (Groq unavailable), the round is automatically awarded to you.
- The app runs entirely on CPU — no GPU required.

---

## License

MIT — free to use, modify, and distribute.
