"""
Level 19: Fix the Broken Detections

You joined the team last week. The person who wrote this file has left. It runs every night, it has
never crashed, and the dashboard is green. But yesterday an attacker at 10.0.0.50 guessed the
passwords of two people, Dana and Lee. The job read those logs and raised nothing.

This level is different: the code is already written. Each problem says what the function SHOULD do.
Compare that with what the code DOES, and repair it. Some functions may need no change at all.
Keep the function names and their arguments.

Read notes.md first. Then read this whole file for 20 minutes and write down every bug you suspect,
BEFORE you run it. In an interview there are no tests to help you. Then solve from top to bottom:

    python3 level_19_debug_review/problems.py       run, and stop at the first wrong answer
    python3 level_19_debug_review/problems.py 3     run only problem 3

Most problems use login events and alerts. These are two samples:

    {"time": "2026-01-05T10:00:00Z", "user": "dana", "src_ip": "10.0.0.50", "result": "fail"}

    time     when it happened, as text. A Z at the end means UTC, the one world time
    user     the account that somebody tried to log in to
    src_ip   the IP address the attempt came from
    result   "fail" or "ok"

    {"rule_id": "brute-force", "severity": "high", "user": "dana", "src_ip": "10.0.0.50",
     "time": "2026-01-05T10:05:00Z"}

    rule_id  the name of the rule that found something
    severity how serious it is: "critical", "high", "medium" or "low"
"""
import json
from datetime import datetime, timedelta, timezone

# Provided. Do not change.
SEVERITIES = ("low", "medium", "high", "critical")
SECRET_HEADERS = ("authorization", "cookie", "x-api-key")
DEFAULT_MAX_RESETS = 3


# =============================================================================
# 1. Is It Our Own Scanner?                                               Easy
#
# A scanner is the company's own tool that attacks its systems on purpose, to find weak spots.
# The allowlist holds the addresses of our scanners. Alerts about them are removed.
#
# You are given ip, a text, and allowlist, a list of texts.
# Return True if ip is exactly one of the addresses in the list. Otherwise return False.
#
# Example 1
#     Input:   ip = "192.0.2.9", allowlist = ["10.0.0.5", "192.0.2.9"]
#     Output:  True
#     Why:     the address is in the list.
#
# Example 2
#     Input:   ip = "192.0.2.90", allowlist = ["10.0.0.5", "192.0.2.9"]
#     Output:  False
#     Why:     192.0.2.90 is a different machine from 192.0.2.9.
#
# Good to know
#     - The entries are single addresses, never ranges. The list can be empty.
# =============================================================================
def is_allowlisted(ip, allowlist):
    return any(entry in ip for entry in allowlist)


# =============================================================================
# 2. Too Many MFA Resets                                                  Easy
#
# An MFA reset removes someone's second login factor, so that they can set up a new one.
# Attackers ask for this too.
#
# You are given resets, how many resets a user had today, and settings, a dictionary with the
# settings of the user's group.
# Return True if resets is ABOVE the limit. Exactly the limit is allowed, so return False for it.
#
#     - The limit is settings["max_mfa_resets"].
#     - If that key is missing or its value is None, the limit is 3.
#     - A limit of 0 is a real limit. The admin group uses it.
#
# Example 1
#     Input:   resets = 4, settings = {}
#     Output:  True
#     Why:     no limit is set, so it is 3, and 4 is above 3.
#
# Example 2
#     Input:   resets = 2, settings = {"max_mfa_resets": 2}
#     Output:  False
#     Why:     2 is exactly the limit.
#
# Example 3
#     Input:   resets = 2, settings = {"max_mfa_resets": 0}
#     Output:  True
#     Why:     this group may have no resets at all.
# =============================================================================
def too_many_resets(resets, settings):
    limit = settings.get("max_mfa_resets") or DEFAULT_MAX_RESETS
    return resets > limit


# =============================================================================
# 3. Read the Log                                                         Easy
#
# You are given lines, a list of texts. Each line should hold one event as JSON.
# Return a tuple (events, bad): the list of parsed events, and the number of bad lines.
#
#     - Keep the events in the order of the lines.
#     - Skip blank lines. A line with only spaces is blank. Blank lines are not bad.
#     - A line that isn't valid JSON is bad. The lines after it are still read.
#
# Example 1
#     Input:   lines = ['{"a": 1}', 'broken', '{"a": 3}']
#     Output:  ([{"a": 1}, {"a": 3}], 1)
#     Why:     the second line isn't JSON, and the third line is still read.
#
# Example 2
#     Input:   lines = ["", "   "]
#     Output:  ([], 0)
#     Why:     both lines are blank.
# =============================================================================
def load_events(lines):
    events, bad = [], 0
    for line in lines:
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except ValueError:
            bad += 1
    return events, bad


# =============================================================================
# 4. The On-Call Queue                                                    Easy
#
# The queue is the list of alerts in the order in which the analyst should open them.
#
# You are given alerts, a list of dictionaries. Each has a "severity".
# Return a list with the same alerts in this order: critical, high, medium, low.
# Alerts with the same severity keep the order they had. An empty list gives [].
#
# Example 1
#     Input:   alerts = [{"id": 1, "severity": "medium"}, {"id": 2, "severity": "critical"}]
#     Output:  [{"id": 2, "severity": "critical"}, {"id": 1, "severity": "medium"}]
#     Why:     critical comes before medium.
#
# Example 2
#     Input:   alerts = [{"id": 1, "severity": "low"}, {"id": 2, "severity": "high"},
#                        {"id": 3, "severity": "medium"}]
#     Output:  [{"id": 2, "severity": "high"}, {"id": 3, "severity": "medium"},
#               {"id": 1, "severity": "low"}]
#     Why:     high, then medium, then low.
# =============================================================================
def triage_queue(alerts):
    return sorted(alerts, key=lambda alert: alert["severity"])


# =============================================================================
# 5. Remove Repeated Alerts                                               Easy
#
# You are given alerts, a list of dictionaries. Each has "rule_id", "user" and "src_ip".
# Two alerts are repeats if all three of these are the same. Other fields don't matter.
# Return a list that keeps only the first alert of each group of repeats, in the original order.
# An empty list gives [].
#
# These examples show only two of the fields. The rule_id is "brute-force" everywhere.
#
# Example 1
#     Input:   alerts = [ana from "x", ana from "x"]
#     Output:  [the first one]
#     Why:     the second alert repeats the first.
#
# Example 2
#     Input:   alerts = [ana from "x", ben from "x", ana from "x"]
#     Output:  [the first one, the second one]
#     Why:     ana and ben are two victims. Only the third alert is a repeat.
#
# Good to know
#     - Repeats don't have to be next to each other.
# =============================================================================
def dedupe(alerts):
    seen, kept = set(), []
    for alert in alerts:
        key = (alert["rule_id"], alert["src_ip"])
        if key not in seen:
            seen.add(key)
            kept.append(alert)
    return kept


# =============================================================================
# 6. Attach the Verdicts                                                  Easy
#
# A reputation service is an outside service that says whether an IP address is known to be bad.
# Its answer is called a verdict.
#
# You are given ips, a list of addresses, and verdicts, a list of answers in the same order: the
# first verdict belongs to the first address, and so on.
# Return a list with one {"ip": ..., "verdict": ...} for EVERY address, in the order of ips.
#
# The service stops when it reaches its limit, so there can be fewer verdicts than addresses.
# An address without an answer gets the verdict "unknown". There are never too many verdicts.
#
# Example 1
#     Input:   ips = ["1.1.1.1"], verdicts = ["clean"]
#     Output:  [{"ip": "1.1.1.1", "verdict": "clean"}]
#     Why:     one address, one answer.
#
# Example 2
#     Input:   ips = ["1.1.1.1", "2.2.2.2"], verdicts = ["bad"]
#     Output:  [{"ip": "1.1.1.1", "verdict": "bad"}, {"ip": "2.2.2.2", "verdict": "unknown"}]
#     Why:     the service gave no answer for the second address.
# =============================================================================
def attach_verdicts(ips, verdicts):
    return [{"ip": ip, "verdict": verdict} for ip, verdict in zip(ips, verdicts)]


# =============================================================================
# 7. Describe One Address                                               Medium
#
# You are given events, a list of login events, and ip, the address to describe.
# Return a dictionary with exactly these keys:
#
#     "src_ip"     the ip you were given
#     "failures"   how many "fail" events came from it
#     "users"      every user it tried, "ok" or "fail", each name once, in alphabetical order
#
# If the address isn't in the events, failures is 0 and users is [].
#
# Example 1
#     Input:   events = ["b" fails for lee, "b" succeeds for ana, "c" fails for sam], ip = "b"
#     Output:  {"src_ip": "b", "failures": 1, "users": ["ana", "lee"]}
#     Why:     b tried two users, and one of the attempts failed.
#
# Example 2
#     Input:   the same events, ip = "x"
#     Output:  {"src_ip": "x", "failures": 0, "users": []}
#     Why:     x isn't in the events.
# =============================================================================
def summarise_source(events, ip):
    rows = (event for event in events if event["src_ip"] == ip)
    failures = sum(1 for event in rows if event["result"] == "fail")
    users = sorted({event["user"] for event in rows})
    return {"src_ip": ip, "failures": failures, "users": users}


# =============================================================================
# 8. Read a Time                                                        Medium
#
# You are given text, a time such as "2026-01-05T10:00:00Z".
# Return it as a datetime in UTC that knows its timezone.
#
#     - A final Z means UTC.
#     - An offset is the difference from UTC, such as +03:00. Convert the time to UTC.
#     - A time without a Z or an offset is already in UTC.
#     - Text that isn't a time raises ValueError.
#
# Example 1
#     Input:   text = "2026-01-05T10:00:00Z"
#     Output:  a datetime that prints as 2026-01-05 10:00:00+00:00
#     Why:     it is already in UTC.
#
# Example 2
#     Input:   text = "2026-01-05T10:00:00+03:00"
#     Output:  a datetime that prints as 2026-01-05 07:00:00+00:00
#     Why:     that clock is 3 hours ahead of UTC.
#
# Good to know
#     - Converting to UTC can move a time to another day.
# =============================================================================
def parse_time(text):
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc)


# =============================================================================
# 9. Put Events in Order                                                Medium
#
# You are given events, a list of dictionaries. Each has a "time" as text.
# Return a NEW list with the same events, from oldest to newest. An empty list gives [].
#
#     - Order them by the real moment they happened. Our offices write times with different offsets.
#     - Events at the same moment keep the order they had.
#     - Don't change the events. Their "time" keeps its original text.
#
# Example 1
#     Input:   events = [{"id": "a", "time": "2026-01-05T09:00:00Z"},
#                        {"id": "b", "time": "2026-01-05T08:00:00Z"}]
#     Output:  b, then a
#     Why:     8 o'clock comes before 9 o'clock.
#
# Example 2
#     Input:   events = [{"id": "a", "time": "2026-01-05T09:00:00Z"},
#                        {"id": "b", "time": "2026-01-05T10:00:00+02:00"}]
#     Output:  b, then a
#     Why:     b happened at 08:00 in UTC.
#
# Example 3
#     Input:   events = [{"id": "a", "time": "2026-01-05T09:00:00Z"},
#                        {"id": "b", "time": "2026-01-05T10:00:00+01:00"}]
#     Output:  a, then b
#     Why:     both happened at the same moment, so they keep their order.
# =============================================================================
def build_timeline(events):
    return sorted(events, key=lambda event: event["time"])


# =============================================================================
# 10. Brute Force That Worked                                           Medium
#
# Brute force means trying many passwords on one account until one works.
#
# You are given events, a list of login events, and two whole numbers: threshold and minutes.
# Look at each "ok" event. Count the "fail" events of the SAME user in the minutes before it.
# If the count is threshold or more, the login is suspicious.
# Return a list with one alert for each suspicious login, in the order of those logins.
# If there are none, return [].
#
#     - A failure exactly that many minutes before the login counts.
#       So does a failure at the same moment as the login.
#     - The failures may come from any address.
#     - An alert has exactly these fields: "rule_id" is "brute-force", "severity" is "high", and
#       "user", "src_ip" and "time" are copied from the "ok" event.
#
# Example 1
#     Input:   events = dana fails at 10:15, 10:16 and 10:17, then dana is ok at 10:20 from "a",
#              threshold = 3, minutes = 10
#     Output:  [{"rule_id": "brute-force", "severity": "high", "user": "dana", "src_ip": "a",
#                "time": "2026-01-05T10:20:00Z"}]
#     Why:     3 failures in the 10 minutes before the login.
#
# Example 2
#     Input:   dana fails at 10:09, 10:16 and 10:17, the rest is the same
#     Output:  []
#     Why:     10:09 is 11 minutes before the login, so only 2 failures count.
#
# Good to know
#     - It uses parse_time from problem 8.
#     - Without the last two arguments, threshold is 5 and minutes is 10.
# =============================================================================
def brute_force_logins(events, threshold=5, minutes=10):
    alerts = []
    for event in events:
        if event["result"] != "ok":
            continue
        end = parse_time(event["time"])
        start = end - timedelta(minutes=minutes)
        failures = [e for e in events
                    if e["user"] == event["user"] and e["result"] == "fail"
                    and start <= parse_time(e["time"]) <= end]
        if len(failures) > threshold:
            alerts.append({"rule_id": "brute-force", "severity": "high", "user": event["user"],
                           "src_ip": event["src_ip"], "time": event["time"]})
    return alerts


# =============================================================================
# 11. Open a Case                                                       Medium
#
# A case is the file that an analyst keeps about one user during an investigation.
#
# You are given user, a text, and event, which can be any value.
# You may also be given timeline, a list of earlier events. The caller can leave it out.
# Return {"user": user, "status": "open", "timeline": a list of events}.
#
#     - Without a timeline, the case holds this one event and nothing else.
#       It is independent of all other cases.
#     - With a timeline, the event is added to the end of that list.
#
# Example 1
#     Input:   user = "ana", event = "reset"
#     Output:  {"user": "ana", "status": "open", "timeline": ["reset"]}
#     Why:     a new case holds the event that opened it.
#
# Example 2
#     Input:   user = "ana", event = "login", timeline = ["reset"]
#     Output:  {"user": "ana", "status": "open", "timeline": ["reset", "login"]}
#     Why:     the case continues an earlier one.
# =============================================================================
def start_case(user, event, timeline=[]):
    timeline.append(event)
    return {"user": user, "status": "open", "timeline": timeline}


# =============================================================================
# 12. Hide the Secrets                                                  Medium
#
# A header is a named extra field of a web request. Some headers hold passwords or keys, and anyone
# who sees them could sign in. We want to post events in chat without those values.
#
# You are given event, a dictionary. It may have "headers", a dictionary of header name -> value.
# Return a copy of the event in which the value of every secret header is "***".
#
#     - The secret headers are authorization, cookie and x-api-key (see SECRET_HEADERS).
#     - Capital letters in a header name don't matter. "Cookie" and "COOKIE" are both secret.
#     - Keep the header names as they were written. Everything else stays the same.
#     - If there are no "headers", the copy equals the event.
#     - The event you were given is evidence. After the call it must be exactly as it was before.
#
# Example 1
#     Input:   event = {"id": 7, "headers": {"COOKIE": "a=b", "Accept": "text"}}
#     Output:  {"id": 7, "headers": {"COOKIE": "***", "Accept": "text"}}
#     Why:     a cookie is secret. Accept isn't.
#
# Example 2
#     Input:   event = {"id": 8}
#     Output:  {"id": 8}
#     Why:     there is nothing to hide.
# =============================================================================
def mask_secrets(event):
    masked = dict(event)
    for name in masked.get("headers", {}):
        if name.lower() in SECRET_HEADERS:
            masked["headers"][name] = "***"
    return masked


# =============================================================================
# 13. Run Every Rule                                                    Medium
#
# Here a rule is a function. It gets one event, and returns True if the event is suspicious.
#
# You are given rules, a dictionary of rule name -> function, and events, a list of dictionaries.
# Return {"alerts": [...], "errors": [...]}. Both lists can be empty.
#
#     - Take the rules in order. For each rule, go through all events in order.
#     - If a rule returns True, add {"rule_id": rule name, "event": the event} to "alerts".
#     - If a rule crashes, add {"rule_id": rule name, "error": class name of the error} to "errors".
#       The class name is text, such as "KeyError".
#     - A rule that crashed looks at no more events, so it adds one error at most.
#       The alerts it raised before that stay in the report.
#     - The next rule still runs.
#
# In the examples, the rule "root-used" reads event["actor"] and returns True if it is "root".
# (root is the most powerful account of a system.)
#
# Example 1
#     Input:   rules = {"root-used": <function>}, events = [{"actor": "root"}]
#     Output:  {"alerts": [{"rule_id": "root-used", "event": {"actor": "root"}}], "errors": []}
#     Why:     the rule worked and found one event.
#
# Example 2
#     Input:   the same rules, events = [{"actor": "root"}, {"type": "heartbeat"}]
#     Output:  {"alerts": [{"rule_id": "root-used", "event": {"actor": "root"}}],
#               "errors": [{"rule_id": "root-used", "error": "KeyError"}]}
#     Why:     the second event has no "actor", so the rule crashed there.
# =============================================================================
def run_rules(rules, events):
    report = {"alerts": [], "errors": []}
    for name, rule in rules.items():
        try:
            for event in events:
                if rule(event):
                    report["alerts"].append({"rule_id": name, "event": event})
        except:
            pass
    return report


# =============================================================================
# 14. Build Rules From a Watchlist                                        Hard
#
# A watchlist says which actions each rule looks for.
#
# You are given watchlist, a dictionary of rule name -> set of actions.
# Return a dictionary of rule name -> function, with the same names in the same order.
# Each function takes one event, a dictionary with an "action". It returns True if that action is in
# the set of ITS OWN rule, and False otherwise.
#
# The examples use this watchlist. The actions are calls to AWS, a cloud provider. The first turns
# off a second login factor, and the second makes a new key.
#
#     rules = build_rules({"mfa-off": {"DeactivateMFADevice"}, "new-key": {"CreateAccessKey"}})
#
# Example 1
#     Input:   rules["mfa-off"]({"action": "DeactivateMFADevice"})
#     Output:  True
#     Why:     the action is in the set of "mfa-off".
#
# Example 2
#     Input:   rules["new-key"]({"action": "DeactivateMFADevice"})
#     Output:  False
#     Why:     the action belongs to another rule.
#
# Good to know
#     - The result holds functions, not answers. Nothing is tested until someone calls one.
# =============================================================================
def build_rules(watchlist):
    rules = {}
    for name, actions in watchlist.items():
        rules[name] = lambda event: event["action"] in actions
    return rules


# =============================================================================
# 15. The Attack We Missed                                                Hard
#
# This is the whole nightly job, from the lines of the log to the list for the analyst.
#
# You are given lines, as in problem 3, and allowlist, as in problem 1.
# Return {"alerts": [...], "bad_lines": a whole number}. The job should:
#
#     1. Read the lines. "bad_lines" is the number of lines that couldn't be read.
#     2. Put the events in time order, and look for brute force with threshold 5 and minutes 10.
#     3. Leave out alerts whose src_ip is on the allowlist.
#     4. Remove repeated alerts.
#     5. Return the remaining alerts in the order of the on-call queue.
#
# In the examples, an attack is 5 failures, one a minute, and then an "ok".
# The allowlist is ["192.0.2.9"].
#
# Example 1
#     Input:   lines = an attack on ana from "198.51.100.1", then a broken line
#     Output:  1 alert, for ana. "bad_lines" is 1.
#     Why:     5 failures reach the threshold, and the broken line is counted.
#
# Example 2
#     Input:   lines = an attack on ana from "192.0.2.9"
#     Output:  {"alerts": [], "bad_lines": 0}
#     Why:     that address is our own scanner.
#
# Good to know
#     - It uses your functions from problems 1, 3, 4, 5, 8, 9 and 10. Solve those first.
# =============================================================================
def nightly_run(lines, allowlist):
    events, bad = load_events(lines)
    alerts = brute_force_logins(build_timeline(events))
    alerts = [alert for alert in alerts if not is_allowlisted(alert["src_ip"], allowlist)]
    return {"alerts": triage_queue(dedupe(alerts)), "bad_lines": bad}


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import copy
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    def login(minute, user, ip, result="fail"):
        return {"time": f"2026-01-05T10:{minute:02d}:00Z", "user": user, "src_ip": ip, "result": result}

    def attack(user, ip, failures=5, start=0):
        rows = [login(start + i, user, ip) for i in range(failures)]
        return rows + [login(start + failures, user, ip, "ok")]

    def found(user, ip, minute):
        return {"rule_id": "brute-force", "severity": "high", "user": user, "src_ip": ip,
                "time": f"2026-01-05T10:{minute:02d}:00Z"}

    def al(number, user, ip="x", rule="brute-force"):
        return {"id": number, "rule_id": rule, "user": user, "src_ip": ip}

    def sev(number, severity):
        return {"id": number, "severity": severity}

    def at(name, time):
        return {"id": name, "time": time}

    def text_lines(events):
        return [json.dumps(event) for event in events]

    # Problem 8
    def time_as_text(text):
        try:
            return str(parse_time(text))
        except ValueError:
            return "ValueError"

    # Problem 9
    a, b_early = at("a", "2026-01-05T09:00:00Z"), at("b", "2026-01-05T08:00:00Z")
    b_plus2, b_plus1 = at("b", "2026-01-05T10:00:00+02:00"), at("b", "2026-01-05T10:00:00+01:00")
    office1, office2 = at(1, "2026-01-05T12:00:00+02:00"), at(2, "2026-01-05T10:30:00Z")
    office3 = at(3, "2026-01-05T06:00:00-05:00")

    def timeline_input():
        events = [dict(a), dict(b_early)]
        build_timeline(events)
        return events

    # Problem 11
    def two_cases():
        first = start_case("dana", "dana logged in")
        second = start_case("lee", "lee reset MFA")
        return [first, second]

    # Problem 12
    request = {"user": "dana", "headers": {"Authorization": "Bearer abc", "Host": "vpn.example"}}

    def stored_after_masking():
        stored = copy.deepcopy(request)
        mask_secrets(stored)
        return stored

    # Problem 13
    def root_used(event):
        return event["actor"] == "root"

    def always(event):
        return True

    root, heartbeat = {"actor": "root"}, {"type": "heartbeat"}
    root_alert = {"rule_id": "root-used", "event": root}
    root_error = {"rule_id": "root-used", "error": "KeyError"}

    # Problem 14
    small_list = {"mfa-off": {"DeactivateMFADevice"}, "new-key": {"CreateAccessKey"}}
    big_list = {"logging-off": {"StopLogging", "DeleteTrail"}, **small_list}

    def answers(watchlist, action):
        return {name: rule({"action": action}) for name, rule in build_rules(watchlist).items()}

    missed = attack("dana", "10.0.0.50") + attack("lee", "10.0.0.50", start=20)
    missed += attack("scanner", "10.0.0.5", 8, start=40)
    logins = [login(0, "lee", "b"), login(1, "ana", "b", "ok"), login(2, "sam", "c")]
    three = [login(15, "dana", "a"), login(16, "dana", "a"), login(17, "dana", "a")]
    success = login(20, "dana", "a", "ok")

    main([
        ("Is It Our Own Scanner?", "is_allowlisted", [
            (["192.0.2.9", ["10.0.0.5", "192.0.2.9"]], True),
            (["192.0.2.90", ["10.0.0.5", "192.0.2.9"]], False),
            (["198.51.100.7", ["10.0.0.5"]], False),
            (["10.0.0.5", ["10.0.0.50"]], False),
            (["192.0.2.9", []], False),
        ]),
        ("Too Many MFA Resets", "too_many_resets", [
            ([4, {}], True),
            ([2, {"max_mfa_resets": 2}], False),
            ([2, {"max_mfa_resets": 0}], True),
            ([3, {}], False),
            ([4, {"max_mfa_resets": None}], True),
            ([5, {"max_mfa_resets": 5}], False),
            ([0, {"max_mfa_resets": 0}], False),
        ]),
        ("Read the Log", "load_events", [
            ([['{"a": 1}', "broken", '{"a": 3}']], ([{"a": 1}, {"a": 3}], 1)),
            ([["", "   "]], ([], 0)),
            ([['{"a": 1}', "{oops", "", '{"a": 2}', "{cut"]], ([{"a": 1}, {"a": 2}], 2)),
        ]),
        ("The On-Call Queue", "triage_queue", [
            ([[sev(1, "medium"), sev(2, "critical")]], [sev(2, "critical"), sev(1, "medium")]),
            ([[sev(1, "low"), sev(2, "high"), sev(3, "medium")]],
             [sev(2, "high"), sev(3, "medium"), sev(1, "low")]),
            ([[sev(1, "high"), sev(2, "critical"), sev(3, "high")]],
             [sev(2, "critical"), sev(1, "high"), sev(3, "high")]),
            ([[]], []),
        ]),
        ("Remove Repeated Alerts", "dedupe", [
            ([[al(1, "ana"), al(2, "ana")]], [al(1, "ana")]),
            ([[al(1, "ana"), al(2, "ben"), al(3, "ana")]], [al(1, "ana"), al(2, "ben")]),
            ([[al(1, "ana"), al(2, "ana", "y")]], [al(1, "ana"), al(2, "ana", "y")]),
            ([[al(1, "ana"), al(2, "ana", rule="spray")]], [al(1, "ana"), al(2, "ana", rule="spray")]),
            ([[]], []),
        ]),
        ("Attach the Verdicts", "attach_verdicts", [
            ([["1.1.1.1"], ["clean"]], [{"ip": "1.1.1.1", "verdict": "clean"}]),
            ([["1.1.1.1", "2.2.2.2"], ["bad"]],
             [{"ip": "1.1.1.1", "verdict": "bad"}, {"ip": "2.2.2.2", "verdict": "unknown"}]),
            ([["1.1.1.1", "2.2.2.2"], ["clean", "bad"]],
             [{"ip": "1.1.1.1", "verdict": "clean"}, {"ip": "2.2.2.2", "verdict": "bad"}]),
            ([["1.1.1.1", "2.2.2.2"], []],
             [{"ip": "1.1.1.1", "verdict": "unknown"}, {"ip": "2.2.2.2", "verdict": "unknown"}]),
            ([[], []], []),
        ]),
        ("Describe One Address", "summarise_source", [
            ([logins, "b"], {"src_ip": "b", "failures": 1, "users": ["ana", "lee"]}),
            ([logins, "x"], {"src_ip": "x", "failures": 0, "users": []}),
            ([[login(0, "lee", "a"), login(1, "dana", "a"), login(2, "dana", "a")], "a"],
             {"src_ip": "a", "failures": 3, "users": ["dana", "lee"]}),
        ]),
        ("Read a Time", "parse_time", [
            Check('the answer for "2026-01-05T10:00:00Z", shown as text',
                  lambda: time_as_text("2026-01-05T10:00:00Z"), "2026-01-05 10:00:00+00:00"),
            Check('the answer for "2026-01-05T10:00:00+03:00", shown as text',
                  lambda: time_as_text("2026-01-05T10:00:00+03:00"), "2026-01-05 07:00:00+00:00"),
            Check('the answer for "2026-01-05T10:00:00" (no timezone), shown as text',
                  lambda: time_as_text("2026-01-05T10:00:00"), "2026-01-05 10:00:00+00:00"),
            Check('the answer for "2026-01-05T22:00:00-05:00" (the next day in UTC), shown as text',
                  lambda: time_as_text("2026-01-05T22:00:00-05:00"), "2026-01-06 03:00:00+00:00"),
            Check('the error for "soon"', lambda: time_as_text("soon"), "ValueError"),
        ]),
        ("Put Events in Order", "build_timeline", [
            ([[a, b_early]], [b_early, a]),
            ([[a, b_plus2]], [b_plus2, a]),
            ([[a, b_plus1]], [a, b_plus1]),
            ([[office3, office2, office1]], [office1, office2, office3]),
            ([[]], []),
            Check("the list you were given still has its old order", timeline_input, [a, b_early]),
        ]),
        ("Brute Force That Worked", "brute_force_logins", [
            ([three + [success], 3, 10], [found("dana", "a", 20)]),
            ([[login(9, "dana", "a")] + three[1:] + [success], 3, 10], []),
            ([[login(10, "dana", "a")] + three[1:] + [success], 3, 10], [found("dana", "a", 20)]),
            ([three[1:] + [success], 3, 10], []),
            ([three[1:] + [login(18, "lee", "a"), success], 3, 10], []),
            ([three[1:] + [login(20, "dana", "z"), success], 3, 10], [found("dana", "a", 20)]),
            Check("5 failures and then a success, without giving threshold or minutes",
                  lambda: brute_force_logins(attack("dana", "a")), [found("dana", "a", 5)]),
            ([three, 3, 10], []),
        ]),
        ("Open a Case", "start_case", [
            (["ana", "reset"], {"user": "ana", "status": "open", "timeline": ["reset"]}),
            (["ana", "login", ["reset"]], {"user": "ana", "status": "open", "timeline": ["reset", "login"]}),
            Check("open a case for dana and then one for lee, both without a timeline", two_cases,
                  [{"user": "dana", "status": "open", "timeline": ["dana logged in"]},
                   {"user": "lee", "status": "open", "timeline": ["lee reset MFA"]}]),
        ]),
        ("Hide the Secrets", "mask_secrets", [
            ([{"id": 7, "headers": {"COOKIE": "a=b", "Accept": "text"}}],
             {"id": 7, "headers": {"COOKIE": "***", "Accept": "text"}}),
            ([{"id": 8}], {"id": 8}),
            ([{"headers": {"X-Api-Key": "k1", "authorization": "Bearer abc"}}],
             {"headers": {"X-Api-Key": "***", "authorization": "***"}}),
            Check("mask an event with an Authorization header, then look at the ORIGINAL event",
                  stored_after_masking, request),
        ]),
        ("Run Every Rule", "run_rules", [
            Check('rule "root-used" on one event with the actor root',
                  lambda: run_rules({"root-used": root_used}, [root]), {"alerts": [root_alert], "errors": []}),
            Check('rule "root-used" on a root event, then on an event without an "actor"',
                  lambda: run_rules({"root-used": root_used}, [root, heartbeat]),
                  {"alerts": [root_alert], "errors": [root_error]}),
            Check('rule "root-used" crashes on the only event, then rule "any" says True to it',
                  lambda: run_rules({"root-used": root_used, "any": always}, [heartbeat]),
                  {"alerts": [{"rule_id": "any", "event": heartbeat}], "errors": [root_error]}),
            Check('rule "root-used" crashes on the first of three events, and the others are not looked at',
                  lambda: run_rules({"root-used": root_used}, [heartbeat, root, heartbeat]),
                  {"alerts": [], "errors": [root_error]}),
            Check("no rules at all", lambda: run_rules({}, [root]), {"alerts": [], "errors": []}),
        ]),
        ("Build Rules From a Watchlist", "build_rules", [
            Check('what each rule of the example says about "DeactivateMFADevice"',
                  lambda: answers(small_list, "DeactivateMFADevice"), {"mfa-off": True, "new-key": False}),
            Check('what each rule of the example says about "CreateAccessKey"',
                  lambda: answers(small_list, "CreateAccessKey"), {"mfa-off": False, "new-key": True}),
            Check('"DeleteTrail", with a third rule "logging-off" for StopLogging and DeleteTrail',
                  lambda: answers(big_list, "DeleteTrail"),
                  {"logging-off": True, "mfa-off": False, "new-key": False}),
            Check('"ListUsers", which no rule looks for',
                  lambda: answers(small_list, "ListUsers"), {"mfa-off": False, "new-key": False}),
        ]),
        ("The Attack We Missed", "nightly_run", [
            ([text_lines(attack("ana", "198.51.100.1")) + ["{cut off"], ["192.0.2.9"]],
             {"alerts": [found("ana", "198.51.100.1", 5)], "bad_lines": 1}),
            ([text_lines(attack("ana", "192.0.2.9")), ["192.0.2.9"]], {"alerts": [], "bad_lines": 0}),
            Check("yesterday's log: 10.0.0.50 attacks dana, then lee. Our scanner is 10.0.0.5",
                  lambda: nightly_run(text_lines(missed) + ["{cut off"], ["10.0.0.5"]),
                  {"alerts": [found("dana", "10.0.0.50", 5), found("lee", "10.0.0.50", 25)], "bad_lines": 1}),
        ]),
    ])
