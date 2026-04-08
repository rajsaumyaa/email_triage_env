import dataclasses
import os
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    from ..models import Action, Observation, State
    from .email_environment import EmailTriageEnvironment
except ImportError:
    from models import Action, Observation, State
    from server.email_environment import EmailTriageEnvironment

VALID_TASKS = ["triage_easy", "triage_medium", "triage_hard"]
_sessions: Dict[str, EmailTriageEnvironment] = {}


def _to_dict(obj):
    if dataclasses.is_dataclass(obj):
        return dataclasses.asdict(obj)
    return obj


app = FastAPI(
    title="Email Triage OpenEnv",
    description="Real-world email triage environment for AI agent training and evaluation.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ResetRequest(BaseModel):
    task_name: str = "triage_easy"
    seed: Optional[int] = None
    episode_id: Optional[str] = None


class StepRequest(BaseModel):
    action_type: str
    email_id: Optional[str] = None
    value: Optional[str] = None
    task_name: str = "triage_easy"


@app.get("/")
def root():
    return {
        "name": "email-triage-env",
        "version": "1.0.0",
        "tasks": VALID_TASKS,
        "endpoints": ["/reset", "/step", "/state", "/health", "/tasks"],
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/reset")
def reset(req: ResetRequest):
    if req.task_name not in VALID_TASKS:
        raise HTTPException(400, f"Invalid task. Choose from {VALID_TASKS}")
    env = EmailTriageEnvironment(task_name=req.task_name)
    _sessions[req.task_name] = env
    obs = env.reset(seed=req.seed, episode_id=req.episode_id)
    obs_dict = _to_dict(obs)
    return obs_dict


@app.post("/step")
def step(req: StepRequest):
    if req.task_name not in _sessions:
        raise HTTPException(400, "Call /reset first.")
    env = _sessions[req.task_name]
    action = Action(
        action_type=req.action_type,
        email_id=req.email_id,
        value=req.value,
    )
    obs = env.step(action)
    obs_dict = _to_dict(obs)

    # Return OpenEnv-compliant structure: observation + reward + done + info
    return {
        "observation": obs_dict,
        "reward": obs_dict.get("reward", 0.0),
        "done": obs_dict.get("done", False),
        "info": obs_dict.get("metadata", {}),
        # Also keep flat fields for backward compat with inference.py
        **obs_dict,
    }


@app.get("/state")
def state(task_name: str = "triage_easy"):
    if task_name not in _sessions:
        raise HTTPException(400, "Call /reset first.")
    return _to_dict(_sessions[task_name].state)


@app.get("/tasks")
def list_tasks():
    return {
        "tasks": [
            {
                "name": "triage_easy",
                "difficulty": "easy",
                "description": "Classify 5 emails by urgency and label them correctly.",
                "max_steps": 10,
            },
            {
                "name": "triage_medium",
                "difficulty": "medium",
                "description": "Triage 10 emails, apply labels, flag items, detect spam.",
                "max_steps": 20,
            },
            {
                "name": "triage_hard",
                "difficulty": "hard",
                "description": "Full inbox: triage 15 emails, draft replies, detect phishing, unsubscribe.",
                "max_steps": 40,
            },
        ]
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 7860))
    uvicorn.run("server.app:app", host="0.0.0.0", port=port, reload=False)