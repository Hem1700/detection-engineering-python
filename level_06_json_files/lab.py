# Lab 6: detections over a CloudTrail log. See lab.md for the four rules.
# See "Your data" in lab.md for sample inputs and the result of each function.
import json


def load_events(path):
    """Read a JSONL file. Return (events, bad_count). Skip blank lines without counting them."""
    events = []
    bad = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                bad += 1
    return events, bad


def get_actor(event):
    """Return userIdentity.userName, else userIdentity.arn, else "unknown"."""
    uid = event.get("userIdentity") or {}
    return uid.get("userName") or uid.get("arn") or "unknown"


def check_event(event):
    """Return the name of the rule that matches, or None if nothing matches."""
    name  = event.get("eventName")
    params = event.get("requestParameters") or {}
    response = event.get("responseElements") or {}
    additional = event.get("additionalEventData") or {}
    errormessage = event.get("errorMessage") 
    if name in ["StopLogging", "DeleteTrail"]:
        return "cloudtrail_tampering"

def detect(events):
    """Return a list of findings, one per matching event."""
    findings = []
    for event in events:
        rule = check_event(event)
        if rule:
            finding = {
                "rule": rule,
                "actor": get_actor(event),
                "src_ip": event.get("sourceIPAddress"),
                "time": event.get("eventTime"),
            }
            findings.append(finding)
    return findings


def save_findings(findings, path):
    """Write the findings to path as JSONL, one finding per line."""
    return None


# Runs only when you start this file yourself: python3 level_06_json_files/lab.py
if __name__ == "__main__":
    from pathlib import Path

    log = Path(__file__).parent / "cloudtrail.jsonl"
    events, bad = load_events(log)
    detect(events)
