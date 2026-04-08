"""
Inference Script — Email Triage OpenEnv
Baseline agent using LLM to triage emails.

Required env vars:
  HF_TOKEN       API key
  API_BASE_URL   LLM endpoint (default: https://router.huggingface.co/v1)
  MODEL_NAME     Model identifier (default: Qwen/Qwen2.5-72B-Instruct)
  ENV_BASE_URL   Running env URL (default: http://localhost:7860)
"""

import json
import os
import sys
import requests
from openai import OpenAI

API_KEY      = os.getenv("HF_TOKEN") or os.getenv("API_KEY", "hf_placeholder")
API_BASE_URL = os.getenv("API_BASE_URL", "https://router.huggingface.co/v1")
MODEL_NAME   = os.getenv("MODEL_NAME", "Qwen/Qwen2.5-72B-Instruct")
ENV_BASE_URL = os.getenv("ENV_BASE_URL", "http://localhost:7860")
BENCHMARK    = "email-triage-env"

client = OpenAI(api_key=API_KEY, base_url=API_BASE_URL)

SYSTEM_PROMPT = """You are an expert email triage assistant. For each step, output ONE JSON action.

ACTION TYPES and valid values:
- label       → value: urgent | important | low_priority | newsletter | spam | action_required
- flag        → value: needs_reply | waiting | phishing | delegate
- reply_draft → value: <your reply text (min 10 chars)>
- mark_spam   → (no value needed, marks email as spam/phishing)
- unsubscribe → (no value needed, unsubscribes from sender)
- skip        → (skip this email)
- submit      → (done triaging, submit for grading — no email_id needed)

OUTPUT FORMAT (strict JSON only, no markdown):
{"action_type": "label", "email_id": "e1", "value": "urgent"}
{"action_type": "submit"}

STRATEGY:
1. Label every email first (urgent/spam/newsletter/important/action_required/low_priority)
2. Flag urgent and action_required emails with needs_reply
3. Mark spam/phishing with mark_spam
4. Unsubscribe from newsletters
5. Draft replies for urgent emails needing response
6. Submit when done"""


def build_prompt(obs: dict) -> str:
    inbox  = obs.get("inbox", [])
    labels = obs.get("labels_applied", {})
    flags  = obs.get("flags_applied", {})
    spam   = obs.get("spam_marked", [])
    drafts = obs.get("reply_drafts", {})

    lines = [f"Step {obs.get('step_count', 0)}. {obs.get('message', '')}", "", "INBOX:"]
    for e in inbox:
        tags = []
        if e["id"] in labels: tags.append(f"label={labels[e['id']]}")
        if e["id"] in flags:  tags.append(f"flag={flags[e['id']]}")
        if e["id"] in spam:   tags.append("spam-marked")
        if e["id"] in drafts: tags.append("draft-written")
        status = f" [{','.join(tags)}]" if tags else ""
        lines.append(f"[{e['id']}]{status} FROM: {e['sender']} | SUBJECT: {e['subject']}")
        lines.append(f"  BODY: {e['body'][:180]}")
    lines += ["", "Output ONE JSON action now."]
    return "\n".join(lines)


def get_action(obs: dict) -> dict:
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": build_prompt(obs)},
        ],
        max_tokens=200,
        temperature=0.1,
    )
    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    # Take only first line if model outputs multiple
    raw = raw.split("\n")[0].strip()
    return json.loads(raw)


def run_task(task_name: str) -> dict:
    # Reset environment
    resp = requests.post(
        f"{ENV_BASE_URL}/reset",
        json={"task_name": task_name},
        timeout=30,
    )
    resp.raise_for_status()
    obs = resp.json()
    # If step returns nested observation key, unwrap it
    if "observation" in obs and isinstance(obs["observation"], dict):
        obs = obs["observation"]

    print(f"[START] task={task_name} env={BENCHMARK} model={MODEL_NAME}", flush=True)

    max_steps  = {"triage_easy": 12, "triage_medium": 22, "triage_hard": 42}[task_name]
    steps      = 0
    rewards    = []
    done       = False
    last_score = 0.0

    while not done and steps < max_steps:
        steps += 1
        error_str = "null"
        reward    = 0.0

        # --- Get action from LLM ---
        try:
            action = get_action(obs)
        except Exception as e:
            action    = {"action_type": "submit"}
            error_str = str(e)[:80].replace("\n", " ")

        # --- Step environment ---
        try:
            step_resp = requests.post(
                f"{ENV_BASE_URL}/step",
                json={**action, "task_name": task_name},
                timeout=30,
            )
            step_resp.raise_for_status()
            raw_obs = step_resp.json()

            # Unwrap nested observation if present
            if "observation" in raw_obs and isinstance(raw_obs["observation"], dict):
                obs = raw_obs["observation"]
            else:
                obs = raw_obs

            reward = float(obs.get("reward") or 0.0)
            done   = bool(obs.get("done", False))

            if done:
                meta = obs.get("metadata", {})
                if isinstance(meta, dict) and "final_score" in meta:
                    last_score = float(meta["final_score"].get("score", reward))
                else:
                    last_score = reward

        except Exception as e:
            reward    = 0.0
            done      = True
            error_str = str(e)[:80].replace("\n", " ")

        rewards.append(reward)
        action_str = json.dumps(action).replace("\n", " ")
        print(
            f"[STEP] step={steps} action={action_str} reward={reward:.4f} "
            f"done={'true' if done else 'false'} error={error_str}",
            flush=True,
        )

    success     = last_score >= 0.5
    rewards_str = ",".join(f"{r:.4f}" for r in rewards) if rewards else "0.0000"

    print(
        f"[END] success={'true' if success else 'false'} steps={steps} "
        f"score={last_score:.4f} rewards={rewards_str}",
        flush=True,
    )

    return {"task": task_name, "score": last_score, "steps": steps, "success": success}


def main():
    results = []
    for task in ["triage_easy", "triage_medium", "triage_hard"]:
        try:
            result = run_task(task)
            results.append(result)
        except Exception as e:
            print(
                f"[END] success=false steps=0 score=0.0000 rewards=0.0000",
                flush=True,
            )
            results.append({"task": task, "score": 0.0, "steps": 0, "success": False})

    print("\n=== BASELINE RESULTS ===", flush=True)
    for r in results:
        print(f"  {r['task']}: score={r['score']:.4f} steps={r['steps']}", flush=True)
    avg = sum(r["score"] for r in results) / len(results) if results else 0.0
    print(f"  AVERAGE: {avg:.4f}", flush=True)


if __name__ == "__main__":
    main()