import requests
from dataclasses import asdict
from typing import Optional

try:
    from .models import Action, Observation, State
except ImportError:
    from models import Action, Observation, State


class EmailTriageEnv:
    def __init__(self, base_url: str = "http://localhost:7860", task_name: str = "triage_easy"):
        self.base_url = base_url.rstrip("/")
        self.task_name = task_name
        self._session = requests.Session()

    def reset(self, seed: Optional[int] = None, episode_id: Optional[str] = None) -> Observation:
        resp = self._session.post(
            f"{self.base_url}/reset",
            json={"task_name": self.task_name, "seed": seed, "episode_id": episode_id},
            timeout=30,
        )
        resp.raise_for_status()
        return self._parse_obs(resp.json())

    def step(self, action: Action) -> Observation:
        resp = self._session.post(
            f"{self.base_url}/step",
            json={"action_type": action.action_type, "email_id": action.email_id, "value": action.value, "task_name": self.task_name},
            timeout=30,
        )
        resp.raise_for_status()
        return self._parse_obs(resp.json())

    def state(self) -> State:
        resp = self._session.get(f"{self.base_url}/state", params={"task_name": self.task_name}, timeout=30)
        resp.raise_for_status()
        d = resp.json()
        return State(
            episode_id=d.get("episode_id"),
            step_count=d.get("step_count", 0),
            task_name=d.get("task_name", self.task_name),
            done=d.get("done", False),
            labels_applied=d.get("labels_applied", {}),
            flags_applied=d.get("flags_applied", {}),
            spam_marked=d.get("spam_marked", []),
            reply_drafts=d.get("reply_drafts", {}),
            unsubscribed=d.get("unsubscribed", []),
            email_ids=d.get("email_ids", []),
        )

    def close(self):
        self._session.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def _parse_obs(self, d: dict) -> Observation:
        return Observation(
            done=d.get("done", False),
            reward=d.get("reward"),
            metadata=d.get("metadata", {}),
            inbox=d.get("inbox", []),
            labels_applied=d.get("labels_applied", {}),
            flags_applied=d.get("flags_applied", {}),
            reply_drafts=d.get("reply_drafts", {}),
            spam_marked=d.get("spam_marked", []),
            unsubscribed=d.get("unsubscribed", []),
            step_count=d.get("step_count", 0),
            task_name=d.get("task_name", ""),
            message=d.get("message", ""),
        )


EmailEnv = EmailTriageEnv