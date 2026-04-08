from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union


@dataclass
class Action:
    action_type: str = ""
    email_id: Optional[str] = None
    value: Optional[str] = None


@dataclass
class Email:
    id: str
    subject: str
    sender: str
    sender_domain: str
    body: str
    timestamp: str
    has_attachment: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Observation:
    done: bool = False
    reward: Union[float, None] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    inbox: List[Any] = field(default_factory=list)
    labels_applied: Dict[str, str] = field(default_factory=dict)
    flags_applied: Dict[str, str] = field(default_factory=dict)
    reply_drafts: Dict[str, str] = field(default_factory=dict)
    spam_marked: List[str] = field(default_factory=list)
    unsubscribed: List[str] = field(default_factory=list)
    step_count: int = 0
    task_name: str = ""
    message: str = ""


@dataclass
class State:
    episode_id: Optional[str] = None
    step_count: int = 0
    task_name: str = ""
    done: bool = False
    labels_applied: Dict[str, str] = field(default_factory=dict)
    flags_applied: Dict[str, str] = field(default_factory=dict)
    spam_marked: List[str] = field(default_factory=list)
    reply_drafts: Dict[str, str] = field(default_factory=dict)
    unsubscribed: List[str] = field(default_factory=list)
    email_ids: List[str] = field(default_factory=list)