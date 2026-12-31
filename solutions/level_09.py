import json
from collections import Counter

ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}
REQUIRED = ("id", "rule", "host", "severity")


def read_batch(raw):
    # In production, count and report the items that you leave out.
    return [item for item in json.loads(raw)
            if isinstance(item, dict) and all(key in item for key in REQUIRED)]


def sort_alerts(alerts):
    # The minus sign puts the biggest count first.
    return sorted(alerts, key=lambda a: (ORDER[a["severity"]], -a["count"]))


def process_batch(raw, owners):
    merged = {}
    for alert in read_batch(raw):
        key = (alert["rule"], alert["host"])
        if key not in merged:
            owner = owners.get(alert["host"], "unknown")
            merged[key] = {**alert, "count": 0, "owner": owner}
        merged[key]["count"] += 1
    return sort_alerts(merged.values())


def summary(alerts):
    if not alerts:
        return "No alerts"
    counts = Counter(a["severity"] for a in alerts)
    parts = [f"{counts[severity]} {severity}" for severity in ORDER if counts[severity]]
    lines = [f"{len(alerts)} unique alerts: {', '.join(parts)}"]
    for a in alerts:
        lines.append(f"[{a['severity'].upper()}] {a['rule']} on {a['host']} "
                     f"x{a['count']} (owner: {a['owner']})")
    return "\n".join(lines)


def unknown_country_logins(logins, baseline):
    return [login for login in logins
            if login["user"] in baseline and login["country"] not in baseline[login["user"]]]


def new_country_logins(logins, baseline):
    # New sets, so that the baseline itself is never changed.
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


def valid_confidence(value):
    # In Python, True counts as an int, so rule it out first.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return 0 <= value <= 1


def parse_verdict(reply, alert):
    try:
        data = json.loads(reply)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    if data.get("verdict") not in ("benign", "malicious", "unsure"):
        return None
    if not valid_confidence(data.get("confidence")):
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
