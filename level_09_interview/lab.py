# Lab 9: three timed exercises. The rules are in lab.md.
# See "Your data" in lab.md for sample inputs and the result of each function.
import json
from collections import Counter

ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


# ---------- Part A: alert batch (30 min) ----------

def process_batch(raw, owners):
    """raw is JSON text: a list of alerts with "id", "rule", "host" and "severity".
    1. Skip items that are not dicts or lack any of those four keys.
    2. Dedupe on (rule, host): keep the first and add "count".
    3. Add "owner" from owners (host -> owner), default "unknown".
    4. Sort by severity (critical first), then by count (biggest first).
    Return the list of new dicts."""
    return None


def summary(alerts):
    """alerts is process_batch output. Return text lines joined with "\\n":
        3 unique alerts: 1 critical, 2 low
        [CRITICAL] malware on web-01 x2 (owner: platform)
        ...one line per alert, in order
    List only severities that occur, in ORDER. For no alerts return "No alerts"."""
    return None


# ---------- Part B: new country login (20 min) ----------

def new_country_logins(logins, baseline):
    """logins: [{"user": "dana", "country": "US"}, ...] oldest first.
    baseline: {"dana": ["US"]}. Return the logins from a country not seen for that user.
    After alerting once, treat that country as seen. A user with no baseline is still
    learning: do not alert on their first login, just remember it. Do not change baseline."""
    return None


# ---------- Part C: AI triage guardrails (30 min) ----------

def parse_verdict(reply, alert):
    """Validate the model's text reply. Return the dict, or None if any rule fails."""
    return None


def decide(alert, verdict):
    """Return "human_review", "escalate" or "auto_close"."""
    return None


def measure(decisions, truth):
    """decisions: {alert_id: decision}. truth: {alert_id: True if a real attack}.
    Return {"auto_closed": how many were auto-closed, "missed_attacks": how many of those
    were real attacks}."""
    return None
