import json


def load_events(path):
    events = []
    bad_count = 0
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                bad_count += 1
    return events, bad_count


def get_actor(event):
    identity = event.get("userIdentity") or {}
    return identity.get("userName") or identity.get("arn") or "unknown"


def check_event(event):
    name = event.get("eventName")
    params = event.get("requestParameters") or {}
    response = event.get("responseElements") or {}
    extra = event.get("additionalEventData") or {}
    worked = not event.get("errorCode")

    if name in ("StopLogging", "DeleteTrail"):
        return "cloudtrail_tampering"
    if (name == "ConsoleLogin" and response.get("ConsoleLogin") == "Success"
            and extra.get("MFAUsed") == "No"):
        return "console_login_without_mfa"
    if (name == "AttachUserPolicy" and worked
            and params.get("policyArn", "").endswith("/AdministratorAccess")):
        return "admin_policy_attached"
    if name == "CreateAccessKey" and worked:
        target = params.get("userName")
        if target and target != get_actor(event):
            return "access_key_for_other_user"
    return None


def detect(events):
    findings = []
    for event in events:
        rule = check_event(event)
        if rule:
            findings.append({
                "rule": rule,
                "actor": get_actor(event),
                "src_ip": event.get("sourceIPAddress"),
                "time": event.get("eventTime"),
            })
    return findings


def save_findings(findings, path):
    with open(path, "w") as f:
        for finding in findings:
            f.write(json.dumps(finding) + "\n")
