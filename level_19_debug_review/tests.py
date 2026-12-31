import copy
import json
from datetime import datetime, timezone


def login(minute, user, ip, result):
    return {"time": f"2026-01-05T10:{minute:02d}:00Z", "user": user, "src_ip": ip, "result": result}


def attack(user, ip, failures, start=0):
    """Some failures, one a minute, and then a success."""
    rows = [login(start + i, user, ip, "fail") for i in range(failures)]
    return rows + [login(start + failures, user, ip, "ok")]


def run(lab, check):
    # Reading events
    check("bad line is counted, later lines are kept", ([{"a": 1}, {"a": 2}], 1), lab.load_events,
          ['{"a": 1}', "{oops", "", '{"a": 2}'])
    check("time with an offset", datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc), lab.parse_time,
          "2026-01-05T12:00:00+02:00")

    first = {"id": 1, "time": "2026-01-05T12:00:00+02:00"}
    second = {"id": 2, "time": "2026-01-05T10:30:00Z"}
    third = {"id": 3, "time": "2026-01-05T06:00:00-05:00"}
    check("timeline: one timezone", [{"time": "2026-01-05T10:00:00Z"}, {"time": "2026-01-05T11:00:00Z"}],
          lab.build_timeline, [{"time": "2026-01-05T11:00:00Z"}, {"time": "2026-01-05T10:00:00Z"}])
    check("timeline: logs from three offices", [first, second, third], lab.build_timeline,
          [third, second, first])

    # Detections
    def users_found(events, *settings):
        return [alert["user"] for alert in lab.brute_force_logins(events, *settings)]
    check("brute force: 4 failures is quiet", [], users_found, attack("dana", "a", 4))
    check("brute force: 5 failures then a success", ["dana"], users_found, attack("dana", "a", 5))
    check("brute force: 9 failures then a success", ["dana"], users_found, attack("dana", "a", 9))
    check("brute force: failure exactly 10 minutes before counts", ["dana"], users_found,
          [login(0, "dana", "a", "fail"), login(9, "dana", "a", "fail"), login(10, "dana", "a", "ok")], 2)
    check("brute force: older failures do not count", [], users_found,
          [login(0, "dana", "a", "fail")] * 9 + [login(11, "dana", "a", "ok")])

    resets = lab.too_many_resets
    check("resets: no limit set, 3 is allowed", False, resets, 3, {})
    check("resets: no limit set, 4 is too many", True, resets, 4, {})
    check("resets: the group's limit is 5", False, resets, 5, {"max_mfa_resets": 5})
    check("resets: admins may have none, 1 is too many", True, resets, 1, {"max_mfa_resets": 0})

    watchlist = {"logging-off": {"StopLogging", "DeleteTrail"}, "new-key": {"CreateAccessKey"},
                 "mfa-off": {"DeactivateMFADevice"}}

    def rules_that_fire(action):
        return [name for name, rule in lab.build_rules(watchlist).items() if rule({"action": action})]
    check("rules: turning off MFA", ["mfa-off"], rules_that_fire, "DeactivateMFADevice")
    check("rules: turning off logging", ["logging-off"], rules_that_fire, "DeleteTrail")
    check("rules: ordinary action", [], rules_that_fire, "DescribeInstances")

    def root(event):
        return event["actor"] == "root"
    good, odd = {"actor": "root"}, {"type": "heartbeat"}
    found = {"rule_id": "root-used", "event": good}
    check("run: healthy rule", {"alerts": [found], "errors": []}, lab.run_rules, {"root-used": root}, [good])
    check("run: a rule that crashes is reported",
          {"alerts": [found], "errors": [{"rule_id": "root-used", "error": "KeyError"}]},
          lab.run_rules, {"root-used": root}, [good, odd])
    check("run: the next rule still runs", [{"rule_id": "all", "event": odd}],
          lambda: lab.run_rules({"root-used": root, "all": lambda event: True}, [odd])["alerts"])

    # Context for the analyst
    check("allowlist: our scanner", True, lab.is_allowlisted, "10.0.0.5", ["192.0.2.9", "10.0.0.5"])
    check("allowlist: unrelated address", False, lab.is_allowlisted, "198.51.100.7", ["10.0.0.5"])
    check("allowlist: 10.0.0.50 is not our scanner", False, lab.is_allowlisted, "10.0.0.50", ["10.0.0.5"])

    rows = [login(0, "lee", "a", "fail"), login(1, "dana", "a", "fail"), login(2, "sam", "b", "fail"),
            login(3, "dana", "a", "ok")]
    check("summary: failures and users for one address",
          {"src_ip": "a", "failures": 2, "users": ["dana", "lee"]}, lab.summarise_source, rows, "a")
    check("summary: address not seen", {"src_ip": "z", "failures": 0, "users": []},
          lab.summarise_source, rows, "z")

    check("verdicts: one for each address", [{"ip": "a", "verdict": "clean"}, {"ip": "b", "verdict": "bad"}],
          lab.attach_verdicts, ["a", "b"], ["clean", "bad"])
    check("verdicts: the service answered for 1 of 3",
          [{"ip": "a", "verdict": "clean"}, {"ip": "b", "verdict": "unknown"},
           {"ip": "c", "verdict": "unknown"}], lab.attach_verdicts, ["a", "b", "c"], ["clean"])

    request = {"user": "dana", "headers": {"Authorization": "Bearer abc", "Host": "vpn.example"}}
    check("mask: secret is hidden, the rest stays",
          {"user": "dana", "headers": {"Authorization": "***", "Host": "vpn.example"}},
          lambda: lab.mask_secrets(copy.deepcopy(request)))
    check("mask: event without headers", {"user": "dana"}, lab.mask_secrets, {"user": "dana"})

    def stored_after_masking():
        stored = copy.deepcopy(request)
        lab.mask_secrets(stored)
        return stored
    check("mask: the stored evidence is unchanged", request, stored_after_masking)

    # Cases and the on-call queue
    def two_cases():
        lab.start_case("dana", "dana logged in")
        return lab.start_case("lee", "lee reset MFA")
    check("case: Lee's case holds only Lee's event",
          {"user": "lee", "status": "open", "timeline": ["lee reset MFA"]}, two_cases)
    check("case: continue an earlier timeline", ["old", "new"],
          lambda: lab.start_case("dana", "new", ["old"])["timeline"])

    def alert(number, user, ip="a", rule="brute-force", severity="high"):
        return {"id": number, "rule_id": rule, "user": user, "src_ip": ip, "severity": severity}
    check("dedupe: exact repeat is dropped", [alert(1, "dana")], lab.dedupe,
          [alert(1, "dana"), alert(2, "dana")])
    check("dedupe: another address is kept", [alert(1, "dana"), alert(2, "dana", "b")], lab.dedupe,
          [alert(1, "dana"), alert(2, "dana", "b")])
    check("dedupe: two victims, one address", [alert(1, "dana"), alert(2, "lee")], lab.dedupe,
          [alert(1, "dana"), alert(2, "lee")])

    def queue(*severities):
        alerts = [alert(i, "dana", severity=name) for i, name in enumerate(severities)]
        return [(item["severity"], item["id"]) for item in lab.triage_queue(alerts)]
    check("queue: critical before high, ties keep their order", [("critical", 1), ("high", 0), ("high", 2)],
          queue, "high", "critical", "high")
    check("queue: all four severities", [("critical", 2), ("high", 3), ("medium", 1), ("low", 0)],
          queue, "low", "medium", "critical", "high")

    # The missed attack: 10.0.0.50 guesses two passwords. Our scanner is 10.0.0.5.
    log = attack("dana", "10.0.0.50", 5) + attack("lee", "10.0.0.50", 5, start=20)
    log += attack("scanner", "10.0.0.5", 8, start=40)
    lines = [json.dumps(event) for event in log] + ["{cut off"]

    def night():
        report = lab.nightly_run(lines, ["10.0.0.5"])
        return [(item["user"], item["time"]) for item in report["alerts"]], report["bad_lines"]
    check("the missed attack, end to end (needs several fixes)",
          ([("dana", "2026-01-05T10:05:00Z"), ("lee", "2026-01-05T10:25:00Z")], 1), night)
