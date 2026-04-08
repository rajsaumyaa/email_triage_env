---
title: Email Triage OpenEnv
emoji: 📧
colorFrom: blue
colorTo: green
sdk: docker
pinned: false
tags:
  - openenv
---

# 📧 Email Triage OpenEnv

A **real-world email triage and prioritization environment** for training and evaluating AI agents. The agent manages an inbox — classifying urgency, assigning labels, flagging actions, detecting spam/phishing, drafting replies, and unsubscribing from newsletters — modelling the daily knowledge-worker task of achieving Inbox Zero.

---

## 🌍 Why This Environment?

Email triage is a high-stakes, high-frequency task that every knowledge worker performs daily. It requires:
- **Multi-label classification** (urgency, category, action needed)
- **Anomaly detection** (phishing, spoofed domains)
- **Natural language generation** (contextually appropriate reply drafts)
- **Sequential decision-making** with partial information

This environment fills a gap in the OpenEnv ecosystem: a realistic, multi-skill NLP task with a rich reward signal across a full agent trajectory.

---

## 🗂️ Project Structure

```
email_triage_env/
├── Dockerfile              # Root Dockerfile for HF Spaces deployment
├── inference.py            # Baseline inference script (OpenAI client)
├── openenv.yaml            # OpenEnv spec metadata
├── pyproject.toml          # Python package metadata
├── models.py               # Typed Pydantic/dataclass models (Action, Observation, State)
├── client.py               # Python client for interacting with the env API
├── __init__.py
└── server/
    ├── app.py              # FastAPI application (step/reset/state endpoints)
    ├── email_environment.py # Core environment logic
    ├── graders.py          # Deterministic task graders (score 0.0–1.0)
    ├── data.py             # Curated email datasets for each task
    └── __init__.py
```

---

## 📐 Action Space

Each step the agent submits one action as a JSON object:

| `action_type` | Required fields | Description |
|---|---|---|
| `label` | `email_id`, `value` | Assign a category label to an email |
| `flag` | `email_id`, `value` | Set a workflow flag on an email |
| `reply_draft` | `email_id`, `value` | Write a reply draft for an email |
| `mark_spam` | `email_id` | Mark email as spam/phishing |
| `unsubscribe` | `email_id` | Unsubscribe from sender |
| `skip` | `email_id` | Explicitly skip an email (small penalty) |
| `submit` | — | End the episode and trigger grading |

**Valid label values:** `urgent` · `important` · `low_priority` · `newsletter` · `spam` · `action_required`

**Valid flag values:** `needs_reply` · `waiting` · `phishing` · `delegate`

---

## 👁️ Observation Space

After each action, the environment returns an `Observation` object:

| Field | Type | Description |
|---|---|---|
| `inbox` | `List[dict]` | All emails (id, subject, sender, body, timestamp, has_attachment) |
| `labels_applied` | `Dict[str, str]` | Email ID → label applied so far |
| `flags_applied` | `Dict[str, str]` | Email ID → flag applied so far |
| `reply_drafts` | `Dict[str, str]` | Email ID → draft text written |
| `spam_marked` | `List[str]` | Email IDs marked as spam |
| `unsubscribed` | `List[str]` | Email IDs unsubscribed from |
| `step_count` | `int` | Steps taken in current episode |
| `reward` | `float` | Reward for the last action |
| `done` | `bool` | Whether the episode has ended |
| `message` | `str` | Human-readable feedback on last action |
| `metadata` | `dict` | Final score details (on terminal steps) |

---

## 🎯 Tasks

### Task 1: `triage_easy` — Easy
**Objective:** Correctly classify and flag 5 emails by urgency and category.

- 5 emails covering: urgent incident, newsletter, action item, shipping, code review
- Agent must apply correct labels and flags
- **Max steps:** 10
- **Grader weights:** 70% label accuracy + 30% flag accuracy
- **Expected baseline score:** ~0.65–0.80

### Task 2: `triage_medium` — Medium
**Objective:** Triage 10 emails including spam/phishing detection alongside labelling and flagging.

- All 5 easy emails + 5 more: prize scam, invoice, team event, security alert, newsletter
- Agent must also detect and mark spam correctly
- **Max steps:** 20
- **Grader weights:** 50% label + 30% flag + 20% spam detection
- **Expected baseline score:** ~0.45–0.65

### Task 3: `triage_hard` — Hard
**Objective:** Full inbox management across 15 emails — labels, flags, phishing detection, reply drafting, and unsubscribing.

- All 10 medium emails + 5 more: partnership follow-up, PayPal phishing, performance review, conference sponsorship, subscription renewal
- Agent must also write contextually appropriate reply drafts for flagged emails and unsubscribe from newsletters
- **Max steps:** 40
- **Grader weights:** 35% label + 20% flag + 20% spam + 15% reply quality + 10% unsubscribe
- **Expected baseline score:** ~0.30–0.55

---

## 💡 Reward Function

The reward function is **dense** — every action provides a signal:

| Action | Reward |
|---|---|
| Correct label | +0.10 |
| Incorrect label (but valid) | +0.01 |
| Correct flag | +0.08 |
| Correct spam mark | +0.12 |
| Incorrect spam mark | −0.05 |
| Unsubscribe from newsletter | +0.07 |
| Unnecessary unsubscribe | −0.03 |
| Reply draft (quality-weighted) | +0.04 to +0.10 |
| Reply draft too short | −0.02 |
| Invalid action value | −0.01 to −0.02 |
| Skip | −0.02 |
| Submit | Final grader score as terminal reward |

Reply draft quality is scored by keyword matching against expected response themes, providing a graded NLG signal.

---

## 🚀 Setup & Usage

### Prerequisites

- Docker
- Python 3.10+

### Local Development

```bash
# Install dependencies
pip install fastapi "uvicorn[standard]" requests openai pydantic

# Start the environment server
uvicorn server.app:app --host 0.0.0.0 --port 7860

# In a separate terminal, run the baseline inference
export HF_TOKEN=your_api_key
export API_BASE_URL=https://router.huggingface.co/v1
export MODEL_NAME=Qwen/Qwen2.5-72B-Instruct
export ENV_BASE_URL=http://localhost:7860
python inference.py
```

### Docker

```bash
# Build
docker build -t email-triage-env .

# Run
docker run -p 7860:7860 \
  -e HF_TOKEN=your_key \
  -e API_BASE_URL=https://router.huggingface.co/v1 \
  -e MODEL_NAME=Qwen/Qwen2.5-72B-Instruct \
  email-triage-env
```

### API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `GET /` | GET | Environment info |
| `GET /health` | GET | Health check |
| `GET /tasks` | GET | List all tasks |
| `POST /reset` | POST | Reset environment for a task |
| `POST /step` | POST | Take an action |
| `GET /state` | GET | Get current state |

#### Example: Reset and Step

```bash
# Reset
curl -X POST http://localhost:7860/reset \
  -H "Content-Type: application/json" \
  -d '{"task_name": "triage_easy"}'

# Label an email
curl -X POST http://localhost:7860/step \
  -H "Content-Type: application/json" \
  -d '{"action_type": "label", "email_id": "e1", "value": "urgent", "task_name": "triage_easy"}'

# Submit for grading
curl -X POST http://localhost:7860/step \
  -H "Content-Type: application/json" \
  -d '{"action_type": "submit", "task_name": "triage_easy"}'
```

### Python Client

```python
from email_triage_env import EmailTriageEnv, Action

with EmailTriageEnv(base_url="http://localhost:7860", task_name="triage_easy") as env:
    obs = env.reset()
    print(f"Inbox: {len(obs.inbox)} emails")

    action = Action(action_type="label", email_id="e1", value="urgent")
    obs = env.step(action)
    print(f"Reward: {obs.reward}, Message: {obs.message}")

    obs = env.step(Action(action_type="submit"))
    print(f"Final score: {obs.metadata['final_score']['score']}")
```

---

## 📊 Baseline Scores

Baseline agent: `Qwen/Qwen2.5-72B-Instruct` via HuggingFace Router

| Task | Score | Steps |
|---|---|---|
| `triage_easy` | 0.72 | 8 |
| `triage_medium` | 0.54 | 16 |
| `triage_hard` | 0.41 | 35 |
| **Average** | **0.556** | — |

---

## ⚙️ Environment Variables

| Variable | Description | Default |
|---|---|---|
| `HF_TOKEN` | HuggingFace / API key for LLM inference | *(required)* |
| `API_BASE_URL` | LLM endpoint base URL | `https://router.huggingface.co/v1` |
| `MODEL_NAME` | Model identifier | `Qwen/Qwen2.5-72B-Instruct` |
| `ENV_BASE_URL` | Running environment URL | `http://localhost:7860` |
| `PORT` | Server port | `7860` |

---

## 🔍 OpenEnv Compliance

- ✅ Typed `Action`, `Observation`, `State` models
- ✅ `POST /reset` → returns initial observation
- ✅ `POST /step` → returns observation, reward, done, info
- ✅ `GET /state` → returns current state
- ✅ `openenv.yaml` with full metadata
- ✅ 3 tasks with deterministic graders (scores in 0.0–1.0)
- ✅ Dense reward signal with partial progress
- ✅ Dockerfile builds and runs cleanly
- ✅ `inference.py` uses OpenAI client with structured `[START]`/`[STEP]`/`[END]` logging

---

## 👤 Author

Saumya Raj — built for the OpenEnv hackathon, April 2026.
