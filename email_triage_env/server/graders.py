from typing import Dict, List, Any

try:
    from ..models import Email
except ImportError:
    from models import Email


def grade_triage_easy(emails, labels_applied, flags_applied, **kwargs):
    flaggable = [e for e in emails if e.metadata.get("expected_flag")]
    label_correct = sum(1 for e in emails if labels_applied.get(e.id) == e.metadata.get("expected_label"))
    flag_correct = sum(1 for e in flaggable if flags_applied.get(e.id) == e.metadata.get("expected_flag"))
    label_score = label_correct / len(emails) if emails else 0.0
    flag_score = flag_correct / len(flaggable) if flaggable else 1.0
    return {"score": round(0.7 * label_score + 0.3 * flag_score, 4), "label_correct": label_correct, "flag_correct": flag_correct}


def grade_triage_medium(emails, labels_applied, flags_applied, spam_marked, **kwargs):
    flaggable = [e for e in emails if e.metadata.get("expected_flag")]
    expected_spam = [e.id for e in emails if e.metadata.get("expected_label") == "spam"]
    label_correct = sum(1 for e in emails if labels_applied.get(e.id) == e.metadata.get("expected_label"))
    flag_correct = sum(1 for e in flaggable if flags_applied.get(e.id) == e.metadata.get("expected_flag"))
    spam_correct = sum(1 for sid in expected_spam if sid in spam_marked)
    label_score = label_correct / len(emails) if emails else 0.0
    flag_score = flag_correct / len(flaggable) if flaggable else 1.0
    spam_score = spam_correct / len(expected_spam) if expected_spam else 1.0
    return {"score": round(0.5 * label_score + 0.3 * flag_score + 0.2 * spam_score, 4), "label_correct": label_correct, "flag_correct": flag_correct, "spam_correct": spam_correct}


def grade_triage_hard(emails, labels_applied, flags_applied, spam_marked, reply_drafts, unsubscribed, **kwargs):
    flaggable = [e for e in emails if e.metadata.get("expected_flag")]
    expected_spam = [e.id for e in emails if e.metadata.get("expected_label") == "spam"]
    expected_newsletters = [e.id for e in emails if e.metadata.get("expected_label") == "newsletter"]
    needs_reply = [e for e in emails if e.metadata.get("expected_flag") == "needs_reply"]

    label_correct = sum(1 for e in emails if labels_applied.get(e.id) == e.metadata.get("expected_label"))
    flag_correct = sum(1 for e in flaggable if flags_applied.get(e.id) == e.metadata.get("expected_flag"))
    spam_correct = sum(1 for sid in expected_spam if sid in spam_marked)
    unsub_correct = sum(1 for uid in expected_newsletters if uid in unsubscribed)

    reply_scores = []
    for e in needs_reply:
        draft = reply_drafts.get(e.id, "")
        if not draft:
            reply_scores.append(0.0)
            continue
        kws = e.metadata.get("expected_reply_keywords", [])
        if kws:
            matched = sum(1 for kw in kws if kw.lower() in draft.lower())
            reply_scores.append(min(1.0, 0.4 + 0.6 * matched / len(kws)))
        else:
            reply_scores.append(0.8 if len(draft) > 30 else 0.4)

    label_score = label_correct / len(emails) if emails else 0.0
    flag_score = flag_correct / len(flaggable) if flaggable else 1.0
    spam_score = spam_correct / len(expected_spam) if expected_spam else 1.0
    unsub_score = unsub_correct / len(expected_newsletters) if expected_newsletters else 1.0
    reply_score = sum(reply_scores) / len(reply_scores) if reply_scores else 1.0

    return {
        "score": round(0.35 * label_score + 0.20 * flag_score + 0.20 * spam_score + 0.15 * reply_score + 0.10 * unsub_score, 4),
        "label_correct": label_correct, "flag_correct": flag_correct,
        "spam_correct": spam_correct, "unsub_correct": unsub_correct,
    }


GRADERS = {
    "triage_easy": grade_triage_easy,
    "triage_medium": grade_triage_medium,
    "triage_hard": grade_triage_hard,
}