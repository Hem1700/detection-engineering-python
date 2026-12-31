import json
from collections import Counter

ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}
REQUIRED = ("id", "rule", "host", "severity")


def process_batch(raw, owners):
    merged = {}
    for alert in json.loads(raw):
        if not isinstance(alert, dict) or any(key not in alert for key in REQUIRED):
            continue  # in production, count and report these
        key = (alert["rule"], alert["host"])
        if key not in merged:
            owner = owners.get(alert["host"], "unknown")
            merged[key] = {**alert, "count": 0, "owner": owner}
        merged[key]["count"] += 1
    # The minus sign sorts the biggest count first. 99 puts unknown severities last.
    return sorted(merged.values(), key=lambda a: (ORDER.get(a["severity"], 99), -a["count"]))


def summary(alerts):
    if not alerts:
        return "No alerts"
    counts = Counter(a["severity"] for a in alerts)
    parts = [f"{counts[sev]} {sev}" for sev in ORDER if counts[sev]]
    lines = [f"{len(alerts)} unique alerts: {', '.join(parts)}"]
    for a in alerts:
        lines.append(f"[{a['severity'].upper()}] {a['rule']} on {a['host']} "
                     f"x{a['count']} (owner: {a['owner']})")
    return "\n".join(lines)


def new_country_logins(logins, baseline):
    seen = {user: set(countries) for user, countries in baseline.items()}
    alerts = []
    for login in logins:
        user, country = login["user"], login["country"]
        if user not in seen:
            seen[user] = {country}
        elif country not in seen[user]:
            alerts.append(login)
            seen[user].add(country)
    return alerts


def parse_verdict(reply, alert):
    try:
        data = json.loads(reply)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    if data.get("verdict") not in ("benign", "malicious", "unsure"):
        return None
    confidence = data.get("confidence")
    # In Python, True counts as an int, so rule it out first.
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        return None
    if not 0 <= confidence <= 1:
        return None
    evidence = data.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        return None
    if not all(isinstance(item, str) and item in alert for item in evidence):
        return None
    return data


def decide(alert, verdict):
    if verdict is None:
        return "human_review"
    if verdict["verdict"] == "malicious":
        return "escalate"
    if (verdict["verdict"] == "benign" and verdict["confidence"] >= 0.9
            and alert["severity"] in ("low", "medium")):
        return "auto_close"
    return "human_review"


def measure(decisions, truth):
    closed = [alert_id for alert_id, decision in decisions.items() if decision == "auto_close"]
    return {"auto_closed": len(closed), "missed_attacks": sum(truth[i] for i in closed)}
