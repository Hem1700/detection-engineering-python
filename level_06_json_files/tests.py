import json
import tempfile
from pathlib import Path


def run(lab, check):
    path = Path(__file__).parent / "cloudtrail.jsonl"
    check("loads 10 good events and counts 1 bad line", (10, 1),
          lambda: (lambda r: (len(r[0]), r[1]))(lab.load_events(path)))
    check("actor from userName", "dana", lab.get_actor, {"userIdentity": {"userName": "dana"}})
    check("actor from arn", "arn:x", lab.get_actor, {"userIdentity": {"arn": "arn:x"}})
    check("actor missing", "unknown", lab.get_actor, {})

    # Parsed here, so these checks work even before load_events does.
    events = []
    for line in path.read_text().splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    wanted = [None, None, "console_login_without_mfa", "access_key_for_other_user", None,
              "admin_policy_attached", None, None, "cloudtrail_tampering", None]
    for event, want in zip(events, wanted):
        label = f"{event['eventTime'][11:16]} {event['eventName']}"
        check(f"{label} -> {want}", want, lab.check_event, event)

    check("detect finds 4", 4, lambda: len(lab.detect(events)))
    check("finding has the right fields",
          {"rule": "console_login_without_mfa", "actor": "lee", "src_ip": "203.0.113.50",
           "time": "2026-01-05T09:06:00Z"}, lambda: lab.detect(events)[0])

    def round_trip():
        out = Path(tempfile.mkdtemp()) / "out.jsonl"
        lab.save_findings([{"a": 1}, {"b": 2}], out)
        return [json.loads(line) for line in out.read_text().splitlines()]
    check("findings saved as JSONL", [{"a": 1}, {"b": 2}], round_trip)
