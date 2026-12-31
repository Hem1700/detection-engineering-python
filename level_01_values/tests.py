import json
from pathlib import Path


def run(lab, check):
    events = json.loads((Path(__file__).parent / "events.json").read_text())
    for e in events:
        kind = "attack " if e["malicious"] else "harmless"
        check(f"event {e['id']} ({kind}): {e['why']}", e["malicious"], lab.rule,
              e["user"], e["src_ip"], e["failed"], e["succeeded"], e["known_ip"])
