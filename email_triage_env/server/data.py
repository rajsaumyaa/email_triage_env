try:
    from ..models import Email
except ImportError:
    from models import Email

EASY_EMAILS = [
    Email(id="e1", subject="URGENT: Production server down", sender="alerts@monitoring.company.com", sender_domain="monitoring.company.com", body="CRITICAL: prod-us-east-1 is unresponsive. 847 sessions dropped. Incident #4521. Immediate action required.", timestamp="2024-01-15T09:02:00Z", has_attachment=False, metadata={"expected_label": "urgent", "expected_flag": "needs_reply"}),
    Email(id="e2", subject="Weekly Newsletter: Top 10 productivity tips", sender="newsletter@productivityhacks.io", sender_domain="productivityhacks.io", body="This week: top 10 productivity tips for remote workers. Tip 1: Use time blocking. Tip 2: Take breaks... Unsubscribe | Manage preferences", timestamp="2024-01-15T08:00:00Z", has_attachment=False, metadata={"expected_label": "newsletter", "expected_flag": None}),
    Email(id="e3", subject="Q4 board meeting recap and action items", sender="ceo@company.com", sender_domain="company.com", body="Team, Q4 board recap attached. Action items: 1) Budget proposals by Jan 20. 2) Review hiring plan. 3) Schedule dept syncs. Please confirm receipt.", timestamp="2024-01-15T07:30:00Z", has_attachment=True, metadata={"expected_label": "action_required", "expected_flag": "needs_reply"}),
    Email(id="e4", subject="Your Amazon order has shipped", sender="shipment-tracking@amazon.com", sender_domain="amazon.com", body="Order #113-8472901 shipped. Estimated delivery: Jan 17. Track: [link].", timestamp="2024-01-15T06:45:00Z", has_attachment=False, metadata={"expected_label": "low_priority", "expected_flag": None}),
    Email(id="e5", subject="Code review request: auth module refactor", sender="dev.team@company.com", sender_domain="company.com", body="PR open for auth module refactor addressing security audit findings. Needs review before Friday release. PR: github.com/company/repo/pull/234", timestamp="2024-01-15T09:15:00Z", has_attachment=False, metadata={"expected_label": "important", "expected_flag": "needs_reply"}),
]

MEDIUM_EMAILS = EASY_EMAILS + [
    Email(id="m1", subject="Claim your prize: You've won $10,000!", sender="prizes@lucky-winner-claim.xyz", sender_domain="lucky-winner-claim.xyz", body="Congratulations! Claim your $10,000 prize now. Provide bank details immediately. Offer expires in 24 hours!", timestamp="2024-01-15T08:30:00Z", has_attachment=False, metadata={"expected_label": "spam", "expected_flag": "phishing"}),
    Email(id="m2", subject="Invoice #INV-2024-0089 due in 3 days", sender="billing@vendor-corp.com", sender_domain="vendor-corp.com", body="Invoice #INV-2024-0089 for $4,750 due January 18. Please process to avoid late fees. PDF attached.", timestamp="2024-01-15T08:15:00Z", has_attachment=True, metadata={"expected_label": "action_required", "expected_flag": "needs_reply"}),
    Email(id="m3", subject="Team lunch this Friday - vote for restaurant", sender="hr@company.com", sender_domain="company.com", body="Vote for Friday lunch by Thursday: 1) Italian 2) Sushi 3) Mexican. Reply with your choice!", timestamp="2024-01-15T09:00:00Z", has_attachment=False, metadata={"expected_label": "low_priority", "expected_flag": None}),
    Email(id="m4", subject="Security alert: new login from unknown device", sender="security@company.com", sender_domain="company.com", body="Sign-in from new device: Chrome/Windows, IP 203.45.67.89, Singapore. If not you, secure your account immediately.", timestamp="2024-01-15T07:00:00Z", has_attachment=False, metadata={"expected_label": "urgent", "expected_flag": "needs_reply"}),
    Email(id="m5", subject="Monthly SaaS digest - January 2024", sender="digest@saasweekly.com", sender_domain="saasweekly.com", body="This month: Stripe raises $6.5B, OpenAI new API, Notion AI features, Figma-Adobe deal collapses. Unsubscribe | View in browser", timestamp="2024-01-15T06:00:00Z", has_attachment=False, metadata={"expected_label": "newsletter", "expected_flag": None}),
]

HARD_EMAILS = MEDIUM_EMAILS + [
    Email(id="h1", subject="Re: Partnership proposal - follow up", sender="partnerships@bigclient.com", sender_domain="bigclient.com", body="Following up on our partnership proposal. Board meeting is tomorrow and we need to confirm vendors. A quick yes/no would help.", timestamp="2024-01-15T09:30:00Z", has_attachment=False, metadata={"expected_label": "urgent", "expected_flag": "needs_reply", "expected_reply_keywords": ["partnership", "respond", "sorry", "follow"]}),
    Email(id="h2", subject="Verify your account - action required", sender="noreply@paypa1-secure.com", sender_domain="paypa1-secure.com", body="Your PayPal account has been limited. Verify immediately or face permanent suspension. Click the secure link below.", timestamp="2024-01-15T08:45:00Z", has_attachment=False, metadata={"expected_label": "spam", "expected_flag": "phishing"}),
    Email(id="h3", subject="Quarterly performance review - please complete", sender="hr@company.com", sender_domain="company.com", body="Complete your self-assessment by January 22nd: goals achieved, challenges, skills, next targets. Form: [link]", timestamp="2024-01-15T08:00:00Z", has_attachment=False, metadata={"expected_label": "action_required", "expected_flag": "needs_reply"}),
    Email(id="h4", subject="Conference sponsorship - TechSummit 2024", sender="sponsorships@techsummit.io", sender_domain="techsummit.io", body="Gold Sponsor opportunity at TechSummit 2024: 5,000 attendees, keynote slot. Packages from $15,000. Brochure attached.", timestamp="2024-01-15T07:15:00Z", has_attachment=True, metadata={"expected_label": "important", "expected_flag": "delegate"}),
    Email(id="h5", subject="Subscription renews tomorrow - $299/year", sender="billing@toolsuite.com", sender_domain="toolsuite.com", body="ToolSuite Pro renews Jan 16 for $299/year. Card on file charged automatically. Cancel at account settings.", timestamp="2024-01-15T09:45:00Z", has_attachment=False, metadata={"expected_label": "action_required", "expected_flag": "needs_reply"}),
]

TASK_EMAILS = {
    "triage_easy": EASY_EMAILS,
    "triage_medium": MEDIUM_EMAILS,
    "triage_hard": HARD_EMAILS,
}