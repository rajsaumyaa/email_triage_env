import copy
from typing import Any, Dict, Optional

try:
    from ..models import Action, Observation, State
    from .data import TASK_EMAILS
    from .graders import GRADERS
except ImportError:
    from models import Action, Observation, State
    from server.data import TASK_EMAILS
    from server.graders import GRADERS

VALID_LABELS = {"urgent", "important", "low_priority", "newsletter", "spam", "action_required"}
VALID_FLAGS = {"needs_reply", "waiting", "phishing", "delegate"}
MAX_STEPS = {"triage_easy": 10, "triage_medium": 20, "triage_hard": 40}


class EmailTriageEnvironment:
    def __init__(self, task_name: str = "triage_easy"):
        if task_name not in TASK_EMAILS:
            raise ValueError(f"Unknown task: {task_name}. Choose from {list(TASK_EMAILS.keys())}")
        self.task_name = task_name
        self._emails = []
        self._labels: Dict[str, str] = {}
        self._flags: Dict[str, str] = {}
        self._drafts: Dict[str, str] = {}
        self._spam: list = []
        self._unsub: list = []
        self._step_count = 0
        self._done = False

    def reset(self, seed=None, episode_id=None, **kwargs) -> Observation:
        self._emails = copy.deepcopy(TASK_EMAILS[self.task_name])
        self._labels, self._flags, self._drafts = {}, {}, {}
        self._spam, self._unsub = [], []
        self._step_count = 0
        self._done = False
        return self._obs(f"Inbox loaded with {len(self._emails)} emails. Start triaging.")

    def step(self, action: Action, **kwargs) -> Observation:
        if self._done:
            return self._obs("Episode done. Call reset().", done=True, reward=0.0)

        self._step_count += 1
        reward = 0.0
        message = ""

        if action.action_type == "submit":
            self._done = True
            result = self._grade()
            return self._obs(f"Submitted. Score: {result['score']}", done=True, reward=result["score"], metadata={"final_score": result})

        if not action.email_id:
            return self._obs("Missing email_id.", reward=-0.01)

        email = next((e for e in self._emails if e.id == action.email_id), None)
        if not email:
            return self._obs(f"Email {action.email_id} not found.", reward=-0.01)

        if action.action_type == "label":
            if not action.value or action.value not in VALID_LABELS:
                reward, message = -0.02, f"Invalid label. Valid: {VALID_LABELS}"
            else:
                self._labels[email.id] = action.value
                if action.value == email.metadata.get("expected_label"):
                    reward, message = 0.1, f"Correct label '{action.value}' on {email.id}."
                else:
                    reward, message = 0.01, f"Label '{action.value}' applied to {email.id}."

        elif action.action_type == "flag":
            if not action.value or action.value not in VALID_FLAGS:
                reward, message = -0.02, f"Invalid flag. Valid: {VALID_FLAGS}"
            else:
                self._flags[email.id] = action.value
                if action.value == email.metadata.get("expected_flag"):
                    reward, message = 0.08, f"Correct flag '{action.value}' on {email.id}."
                else:
                    reward, message = 0.01, f"Flag '{action.value}' on {email.id}."

        elif action.action_type == "reply_draft":
            val = (action.value or "").strip()
            if len(val) < 10:
                reward, message = -0.02, "Draft too short."
            else:
                self._drafts[email.id] = val
                kws = email.metadata.get("expected_reply_keywords", [])
                matched = sum(1 for kw in kws if kw.lower() in val.lower()) if kws else 0
                reward = round(0.04 + 0.06 * matched / len(kws), 4) if kws else 0.05
                message = f"Draft saved for {email.id}."

        elif action.action_type == "mark_spam":
            if email.id not in self._spam:
                self._spam.append(email.id)
            if email.metadata.get("expected_label") == "spam":
                self._labels[email.id] = "spam"
                reward, message = 0.12, f"Correctly marked {email.id} as spam."
            else:
                reward, message = -0.05, f"Incorrectly marked {email.id} as spam."

        elif action.action_type == "unsubscribe":
            if email.id not in self._unsub:
                self._unsub.append(email.id)
            if email.metadata.get("expected_label") == "newsletter":
                reward, message = 0.07, f"Unsubscribed from {email.sender}."
            else:
                reward, message = -0.03, f"Unnecessary unsubscribe from {email.sender}."

        elif action.action_type == "skip":
            reward, message = -0.02, f"Skipped {email.id}."

        if self._step_count >= MAX_STEPS.get(self.task_name, 20):
            self._done = True
            result = self._grade()
            message += f" Max steps. Score: {result['score']}"
            return self._obs(message, done=True, reward=round(reward, 4), metadata={"final_score": result})

        return self._obs(message, reward=round(reward, 4))

    @property
    def state(self) -> State:
        return State(
            step_count=self._step_count,
            task_name=self.task_name,
            done=self._done,
            labels_applied=self._labels,
            flags_applied=self._flags,
            spam_marked=self._spam,
            reply_drafts=self._drafts,
            unsubscribed=self._unsub,
            email_ids=[e.id for e in self._emails],
        )

    def _grade(self) -> Dict[str, Any]:
        return GRADERS[self.task_name](
            emails=self._emails,
            labels_applied=self._labels,
            flags_applied=self._flags,
            spam_marked=self._spam,
            reply_drafts=self._drafts,
            unsubscribed=self._unsub,
        )

    def _obs(self, message: str, done: bool = False, reward: float = 0.0, metadata: Dict = None) -> Observation:
        inbox_data = [
            {"id": e.id, "subject": e.subject, "sender": e.sender,
             "sender_domain": e.sender_domain, "body": e.body,
             "timestamp": e.timestamp, "has_attachment": e.has_attachment}
            for e in self._emails
        ]
        return Observation(
            done=done or self._done,
            reward=reward,
            metadata=metadata or {},
            inbox=inbox_data,
            labels_applied=self._labels.copy(),
            flags_applied=self._flags.copy(),
            reply_drafts=self._drafts.copy(),
            spam_marked=list(self._spam),
            unsubscribed=list(self._unsub),
            step_count=self._step_count,
            task_name=self.task_name,
            message=message,
        )