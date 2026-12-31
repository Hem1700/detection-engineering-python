# Level 19 model answer: the inherited file with 12 bugs fixed.
import copy
import json
from datetime import datetime, timedelta, timezone
from itertools import zip_longest

SEVERITIES = ("low", "medium", "high", "critical")
SECRET_HEADERS = ("authorization", "cookie", "x-api-key")
DEFAULT_MAX_RESETS = 3


# --- Reading events ---

def load_events(lines):
    """Parse JSON lines. Return (events, number of lines that could not be parsed)."""
    events, bad = [], 0
    for line in lines:
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except ValueError:
            bad += 1
    return events, bad


def parse_time(text):
    """Parse ISO text into an aware UTC datetime. No timezone means UTC."""
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc)


def build_timeline(events):
    """Return the events from oldest to newest."""
    return sorted(events, key=lambda event: parse_time(event["time"]))  # fix: compare real times, not text


# --- Detections ---

def brute_force_logins(events, threshold=5, minutes=10):
    """Find successful logins that follow a burst of failures for the same user."""
    alerts = []
    for event in events:
        if event["result"] != "ok":
            continue
        end = parse_time(event["time"])
        start = end - timedelta(minutes=minutes)
        failures = [e for e in events
                    if e["user"] == event["user"] and e["result"] == "fail"
                    and start <= parse_time(e["time"]) <= end]
        if len(failures) >= threshold:  # fix: exactly the threshold counts
            alerts.append({"rule_id": "brute-force", "severity": "high", "user": event["user"],
                           "src_ip": event["src_ip"], "time": event["time"]})
    return alerts


def too_many_resets(resets, settings):
    """True if a user had more MFA resets today than their group's limit allows."""
    limit = settings.get("max_mfa_resets")
    if limit is None:  # fix: "or" also replaced a real limit of 0
        limit = DEFAULT_MAX_RESETS
    return resets > limit


def build_rules(watchlist):
    """Turn {rule name: set of actions} into {rule name: function that tests one event}."""
    rules = {}
    for name, actions in watchlist.items():
        # fix: the default value saves this rule's own actions. Without it, every rule used the last set.
        rules[name] = lambda event, actions=actions: event["action"] in actions
    return rules


def run_rules(rules, events):
    """Run every rule on every event. Return {"alerts": [...], "errors": [...]}."""
    report = {"alerts": [], "errors": []}
    for name, rule in rules.items():
        try:
            for event in events:
                if rule(event):
                    report["alerts"].append({"rule_id": name, "event": event})
        except Exception as error:  # fix: record the failure, so a dead rule is visible
            report["errors"].append({"rule_id": name, "error": type(error).__name__})
    return report


# --- Context for the analyst ---

def is_allowlisted(ip, allowlist):
    """True if the address belongs to one of our own scanners."""
    return ip in allowlist  # fix: compare whole addresses, not parts of text


def summarise_source(events, ip):
    """Describe what one address did, for the alert text."""
    rows = [event for event in events if event["src_ip"] == ip]  # fix: a list can be read twice
    failures = sum(1 for event in rows if event["result"] == "fail")
    users = sorted({event["user"] for event in rows})
    return {"src_ip": ip, "failures": failures, "users": users}


def attach_verdicts(ips, verdicts):
    """Pair each address with the verdict the reputation service returned for it."""
    # fix: zip stops at the shorter list, so addresses without a verdict vanished
    pairs = zip_longest(ips, verdicts, fillvalue="unknown")
    return [{"ip": ip, "verdict": verdict} for ip, verdict in pairs]


def mask_secrets(event):
    """Return a copy of the event that is safe to post in chat."""
    masked = copy.deepcopy(event)  # fix: dict(event) still shared the inner headers dict
    for name in masked.get("headers", {}):
        if name.lower() in SECRET_HEADERS:
            masked["headers"][name] = "***"
    return masked


# --- Cases and the on-call queue ---

def start_case(user, event, timeline=None):
    """Open a case for a user. Pass a timeline to continue an earlier case."""
    if timeline is None:  # fix: a default list is made once and shared by every call
        timeline = []
    timeline.append(event)
    return {"user": user, "status": "open", "timeline": timeline}


def dedupe(alerts):
    """Keep the first of each group of repeated alerts, in the original order."""
    seen, kept = set(), []
    for alert in alerts:
        key = (alert["rule_id"], alert["user"], alert["src_ip"])  # fix: two users are two alerts
        if key not in seen:
            seen.add(key)
            kept.append(alert)
    return kept


def triage_queue(alerts):
    """Return the alerts in the order the on-call analyst should open them."""
    # fix: sort by position in SEVERITIES, because alphabetical order puts low before medium
    return sorted(alerts, key=lambda alert: -SEVERITIES.index(alert["severity"]))


def nightly_run(lines, allowlist):
    """The whole job: read the log, detect, remove our scanners, dedupe, sort."""
    events, bad = load_events(lines)
    alerts = brute_force_logins(build_timeline(events))
    alerts = [alert for alert in alerts if not is_allowlisted(alert["src_ip"], allowlist)]
    return {"alerts": triage_queue(dedupe(alerts)), "bad_lines": bad}
