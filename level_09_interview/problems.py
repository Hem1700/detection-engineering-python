"""
Level 9: Timed Interview Practice

Read notes.md first. Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_09_interview/problems.py       run, and stop at the first unsolved problem
    python3 level_09_interview/problems.py 3     run only problem 3

These are the size and style of real interview questions. Each problem has a suggested time. Read
the problem first, then start a timer, and talk out loud while you write. Being slower at first is normal.

    Part A   problems 1 to 4     35 minutes    clean up a batch of alerts and write a summary
    Part B   problems 5 and 6    20 minutes    find logins from a new country
    Part C   problems 7 to 10    35 minutes    decide whether to trust an AI's opinion

Part A uses alerts. A batch is many alerts that arrive together:

    {"id": 2, "rule": "malware", "host": "web-01", "severity": "critical"}

    id         the number of the alert
    rule       the detection rule that raised it
    host       the computer that it is about
    severity   how serious it is: "critical", "high", "medium" or "low"

Part B uses logins:

    {"user": "dana", "country": "US"}

Part C uses one alert and the AI's opinion about it. The opinion is called a verdict:

    alert   = {"id": 1, "severity": "low", "user": "dana", "src_ip": "1.1.1.1"}
    verdict = {"verdict": "benign", "confidence": 0.95, "evidence": ["src_ip"]}

    verdict      "benign" (harmless), "malicious" (an attack) or "unsure"
    confidence   how sure the AI says it is, from 0 to 1
    evidence     the alert's fields that the AI says it looked at
"""
import json
from collections import Counter

# Provided. Do not change. A smaller number is more serious.
ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


# =============================================================================
# 1. Read the Batch                                             Easy, 5 minutes
#
# You are given raw, which is JSON TEXT. It holds a list, but some items are broken.
# Return a list of the good items, in the same order.
# A good item is a dictionary that has all four keys: "id", "rule", "host" and "severity".
# Return [] if there are none. The text itself is always valid JSON.
#
# Example 1
#     Input:   raw = '[{"id": 1, "rule": "scan", "host": "db-01", "severity": "low"}, {"id": 4}, "junk"]'
#     Output:  [{"id": 1, "rule": "scan", "host": "db-01", "severity": "low"}]
#     Why:     {"id": 4} has only one of the four keys, and "junk" isn't a dictionary.
#
# Example 2
#     Input:   raw = '[]'
#     Output:  []
#     Why:     the batch is empty.
#
# Good to know
#     - isinstance(item, dict) tells you whether item is a dictionary.
# =============================================================================
def read_batch(raw):
    return None  # Write your code here


# =============================================================================
# 2. Sort the Worst First                                       Medium, 5 minutes
#
# You are given alerts, a list of dictionaries that have a "severity" and a "count".
# Return a new sorted list:
#     - first by severity: critical, high, medium, low
#     - with the same severity, the biggest count comes first
#     - if both are the same, keep the order that you were given
# Don't change the list you were given.
#
# Example 1
#     Input:   alerts = [{"id": 1, "severity": "low", "count": 9},
#                        {"id": 2, "severity": "critical", "count": 1}]
#     Output:  [{"id": 2, "severity": "critical", "count": 1},
#               {"id": 1, "severity": "low", "count": 9}]
#     Why:     critical comes before low, whatever the count is.
#
# Example 2
#     Input:   alerts = [{"id": 1, "severity": "low", "count": 1},
#                        {"id": 2, "severity": "low", "count": 3}]
#     Output:  [{"id": 2, "severity": "low", "count": 3},
#               {"id": 1, "severity": "low", "count": 1}]
#     Why:     the severity is the same, so the bigger count wins.
#
# Good to know
#     - ORDER at the top of this file gives each severity a number.
#     - See "Sorting by two things" in notes.md.
# =============================================================================
def sort_alerts(alerts):
    return None  # Write your code here


# =============================================================================
# 3. Process the Batch                                         Hard, 15 minutes
#
# This is the full interview question for part A.
#
# You are given raw, the JSON text from problem 1, and owners, a dictionary: host -> owner.
# Return a list of new dictionaries. Follow these steps:
#     1. Leave out the broken items, as in problem 1.
#     2. Alerts with the same "rule" AND the same "host" are repeats. Keep the first one, and add
#        "count": how many there were in total. An alert without repeats gets a count of 1.
#     3. Add "owner": the owner of the host, or "unknown" if the host isn't in owners.
#     4. Sort the list as in problem 2.
# Return [] if there are no good items.
#
# Example 1
#     Input:   raw = '[{"id": 3, "rule": "scan", "host": "db-01", "severity": "low"},
#                      {"id": 1, "rule": "malware", "host": "web-01", "severity": "critical"},
#                      {"id": 2, "rule": "malware", "host": "web-01", "severity": "critical"}]'
#              owners = {"web-01": "platform"}
#     Output:  [{"id": 1, "rule": "malware", "host": "web-01", "severity": "critical",
#                "count": 2, "owner": "platform"},
#               {"id": 3, "rule": "scan", "host": "db-01", "severity": "low",
#                "count": 1, "owner": "unknown"}]
#     Why:     1 and 2 are repeats, so 1 stays with count 2. Critical comes before low.
#
# Example 2
#     Input:   raw = '[]', owners = {"web-01": "platform"}
#     Output:  []
#     Why:     the batch is empty.
#
# Good to know
#     - You may call your problems 1 and 2.
#     - Merging repeats was problem 6 of level 7.
# =============================================================================
def process_batch(raw, owners):
    return None  # Write your code here


# =============================================================================
# 4. Write the Summary                                        Medium, 10 minutes
#
# You are given alerts, a list in the form that process_batch returns, already sorted.
# Return one text. Its lines are separated by "\n", and there is no "\n" at the end.
#     First line:   the number of alerts, then how many there are of each severity.
#                   Go from critical to low, and leave out severities that don't occur.
#     Other lines:  one for each alert, in the given order. The number after x is the count.
# If the list is empty, return "No alerts".
# Always write "alerts", also when there is only one.
#
# Example 1
#     Input:   alerts = [{"id": 1, "rule": "malware", "host": "web-01", "severity": "critical",
#                         "count": 2, "owner": "platform"},
#                        {"id": 3, "rule": "scan", "host": "db-01", "severity": "low",
#                         "count": 1, "owner": "unknown"}]
#     Output:  a text that prints like this:
#                  2 unique alerts: 1 critical, 1 low
#                  [CRITICAL] malware on web-01 x2 (owner: platform)
#                  [LOW] scan on db-01 x1 (owner: unknown)
#     Why:     there are 2 dictionaries in the list. The first line doesn't add up the counts.
#
# Example 2
#     Input:   alerts = []
#     Output:  "No alerts"
#
# Good to know
#     - "\n".join(lines) puts a line break between the lines. ", ".join(parts) works the same way.
#     - Return the text. Don't print it.
# =============================================================================
def summary(alerts):
    return None  # Write your code here


# =============================================================================
# 5. Logins From an Unknown Country                             Easy, 5 minutes
#
# A baseline is what is normal. Here it is a dictionary: user -> list of countries that the user
# normally logs in from, such as {"dana": ["US"]}.
#
# You are given logins, a list, and baseline.
# Return a list of the logins whose country isn't in that user's baseline, in the same order.
# Leave out users who aren't in baseline at all. Return [] if there is nothing to report.
#
# Example 1
#     Input:   logins = [{"user": "dana", "country": "US"}, {"user": "dana", "country": "BR"}]
#              baseline = {"dana": ["US"]}
#     Output:  [{"user": "dana", "country": "BR"}]
#     Why:     dana normally logs in from US, never from BR.
#
# Example 2
#     Input:   logins = [{"user": "lee", "country": "FR"}], baseline = {"dana": ["US"]}
#     Output:  []
#     Why:     we don't know yet what is normal for lee.
# =============================================================================
def unknown_country_logins(logins, baseline):
    return None  # Write your code here


# =============================================================================
# 6. New Country Logins                                        Hard, 15 minutes
#
# This is the full interview question for part B. It is like problem 5, but now the program learns
# while it reads.
#
# You are given logins, oldest first, and baseline, as in problem 5.
# Return a list of the suspicious logins, unchanged and in the same order. For each login:
#     - The country is known for that user: don't report it.
#     - The country is new for that user: report it. From then on it counts as known, so the same
#       country is reported only once for that user.
#     - The user has no known countries, because they aren't in baseline: don't report their first
#       login. Remember its country as known. After that, treat them like everybody else.
# Don't change the baseline you were given.
#
# Example 1
#     Input:   logins = [{"user": "dana", "country": "US"}, {"user": "dana", "country": "BR"},
#                        {"user": "dana", "country": "BR"}]
#              baseline = {"dana": ["US"]}
#     Output:  [{"user": "dana", "country": "BR"}]
#     Why:     the second login from BR isn't new any more.
#
# Example 2
#     Input:   logins = [{"user": "lee", "country": "IN"}, {"user": "lee", "country": "IN"},
#                        {"user": "lee", "country": "FR"}]
#              baseline = {"dana": ["US"]}
#     Output:  [{"user": "lee", "country": "FR"}]
#     Why:     IN is lee's first country, so it is only remembered. FR is new after that.
#
# Good to know
#     - See "Learning without changing the input" in notes.md.
# =============================================================================
def new_country_logins(logins, baseline):
    return None  # Write your code here


# =============================================================================
# 7. Is the Confidence Usable?                                  Easy, 5 minutes
#
# An AI can answer with anything, so check every value before you use it.
#
# You are given value, which can be anything.
# Return True if it is a number from 0 to 1, with 0 and 1 included. Otherwise return False.
# Text isn't a number, even if it looks like one. True and False don't count as numbers either.
#
# Example 1
#     Input:   value = 0.95
#     Output:  True
#     Why:     it is a number between 0 and 1.
#
# Example 2
#     Input:   value = "0.95"
#     Output:  False
#     Why:     this is text.
#
# Example 3
#     Input:   value = True
#     Output:  False
#     Why:     Python treats True like 1, but it isn't a confidence.
#
# Good to know
#     - See "Is it really a number?" in notes.md.
# =============================================================================
def valid_confidence(value):
    return None  # Write your code here


# =============================================================================
# 8. Check the AI's Answer                                     Hard, 15 minutes
#
# You are given reply, which is TEXT from the AI, and the alert that it is about.
# Return the answer as a dictionary if ALL of these are true:
#     1. The text is valid JSON, and it holds a dictionary.
#     2. "verdict" is exactly "benign", "malicious" or "unsure".
#     3. "confidence" is a number from 0 to 1, with the same rules as in problem 7.
#     4. "evidence" is a list with at least one item. Every item is text, and it is a KEY of the
#        alert. If the AI names a field that the alert doesn't have, it made that up.
# Otherwise return None. A missing key also means None. Never crash.
#
# Example 1
#     Input:   reply = '{"verdict": "benign", "confidence": 0.95, "evidence": ["src_ip"]}'
#              alert = {"id": 1, "severity": "low", "user": "dana", "src_ip": "1.1.1.1"}
#     Output:  {"verdict": "benign", "confidence": 0.95, "evidence": ["src_ip"]}
#     Why:     all four rules are met.
#
# Example 2
#     Input:   reply = "Looks fine to me!", and the same alert
#     Output:  None
#     Why:     this isn't JSON.
#
# Example 3
#     Input:   reply = '{"verdict": "benign", "confidence": 0.95, "evidence": ["edr_result"]}',
#              and the same alert
#     Output:  None
#     Why:     the alert has no field "edr_result".
#
# Good to know
#     - You may call valid_confidence from problem 7.
#     - json.loads raises json.JSONDecodeError if the text isn't JSON.
#     - An item of evidence can be a list. Check that it is text before you look it up.
# =============================================================================
def parse_verdict(reply, alert):
    return None  # Write your code here


# =============================================================================
# 9. Decide What Happens                                      Medium, 10 minutes
#
# The AI only gives an opinion. Your code decides.
#
# You are given alert, and verdict: a dictionary as in the header, or None if the AI's answer
# wasn't usable.
# Return one of three texts. Check from top to bottom. The first line that is true wins:
#
#     verdict is None                                                    "human_review"
#     its "verdict" is "malicious"                                       "escalate"
#     its "verdict" is "benign", AND its "confidence" is 0.9 or more,
#         AND the alert's "severity" is "low" or "medium"                "auto_close"
#     anything else                                                      "human_review"
#
# To escalate means to pass the alert to somebody at once.
#
# Example 1
#     Input:   alert = {"id": 1, "severity": "low", "user": "dana", "src_ip": "1.1.1.1"}
#              verdict = {"verdict": "benign", "confidence": 0.95, "evidence": ["src_ip"]}
#     Output:  "auto_close"
#     Why:     harmless, sure enough, and not a serious alert.
#
# Example 2
#     Input:   the same verdict, but the alert's severity is "critical"
#     Output:  "human_review"
#     Why:     a serious alert is never closed by the AI alone.
# =============================================================================
def decide(alert, verdict):
    return None  # Write your code here


# =============================================================================
# 10. Measure the Harm                                           Easy, 5 minutes
#
# Before you trust automatic closing, find out how many real attacks it closed.
#
# You are given two dictionaries. Both have alert ids as keys:
#     decisions   id -> a text from problem 9: "auto_close", "escalate" or "human_review"
#     truth       id -> True if the alert was a real attack, otherwise False
# Every id in decisions is also in truth.
# Return a dictionary with two numbers:
#     "auto_closed"      how many alerts were closed automatically
#     "missed_attacks"   how many of THOSE were real attacks
#
# Example 1
#     Input:   decisions = {1: "auto_close", 2: "auto_close", 3: "escalate"}
#              truth = {1: False, 2: True, 3: True}
#     Output:  {"auto_closed": 2, "missed_attacks": 1}
#     Why:     1 and 2 were closed, and 2 was an attack. 3 was an attack too, but it wasn't closed.
#
# Example 2
#     Input:   decisions = {}, truth = {}
#     Output:  {"auto_closed": 0, "missed_attacks": 0}
#     Why:     no alerts, so nothing was closed.
# =============================================================================
def measure(decisions, truth):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    def al(number, rule, host, severity):
        return {"id": number, "rule": rule, "host": host, "severity": severity}

    def done(alert, count, owner):
        return {**alert, "count": count, "owner": owner}

    def sev(number, severity, count):
        return {"id": number, "severity": severity, "count": count}

    def login(user, country):
        return {"user": user, "country": country}

    scan, malware = al(3, "scan", "db-01", "low"), al(1, "malware", "web-01", "critical")
    batch = [scan, malware, {**malware, "id": 2}]
    platform = {"web-01": "platform"}
    result = [done(malware, 2, "platform"), done(scan, 1, "unknown")]
    big_batch = [al(1, "scan", "db-01", "low"), al(2, "malware", "web-01", "critical"),
                 al(3, "malware", "web-01", "critical"), {"id": 4}, "junk", al(5, "login", "lap-9", "low"),
                 al(6, "login", "lap-9", "low"), al(7, "login", "lap-9", "low")]
    big_result = [done(big_batch[1], 2, "platform"), done(big_batch[5], 3, "unknown"),
                  done(big_batch[0], 1, "data")]
    same_rule = [al(1, "scan", "a", "high"), al(2, "scan", "b", "high"), al(3, "login", "a", "high")]

    us = {"dana": ["US"]}
    alert = {"id": 1, "severity": "low", "user": "dana", "src_ip": "1.1.1.1"}
    good = {"verdict": "benign", "confidence": 0.95, "evidence": ["src_ip"]}

    def reply(**changes):
        return json.dumps({**good, **changes})

    def missing(key):
        return json.dumps({k: v for k, v in good.items() if k != key})

    def sort_leaves_input():
        alerts = [sev(1, "low", 9), sev(2, "critical", 1)]
        sort_alerts(alerts)
        return alerts

    def baseline_after():
        baseline = {"dana": ["US"]}
        new_country_logins([login("dana", "BR"), login("lee", "IN")], baseline)
        return baseline

    def bad_replies():
        """All of these must give None. Return the ones that don't."""
        replies = {
            "a list, not a dictionary": "[1]",
            "an empty dictionary": "{}",
            "no verdict": missing("verdict"),
            "no confidence": missing("confidence"),
            "no evidence": missing("evidence"),
            'the verdict "safe"': reply(verdict="safe"),
            "the verdict is a list": reply(verdict=["benign"]),
            "the confidence 95": reply(confidence=95),
            'the confidence "0.95" as text': reply(confidence="0.95"),
            "the confidence true": reply(confidence=True),
            "the evidence is an empty list": reply(evidence=[]),
            "the evidence is text, not a list": reply(evidence="user"),
            "one real field and one made-up field": reply(evidence=["src_ip", "edr_result"]),
            "an evidence item that is a list": reply(evidence=[["src_ip"]]),
        }
        wrong = []
        for name, text in replies.items():
            try:
                if parse_verdict(text, dict(alert)) is not None:
                    wrong.append(name)
            except Exception as error:
                wrong.append(f"{name} (crashed with {type(error).__name__})")
        return wrong

    main([
        ("Read the Batch", "read_batch", [
            ([json.dumps([al(1, "scan", "db-01", "low"), {"id": 4}, "junk"])], [al(1, "scan", "db-01", "low")]),
            (["[]"], []),
            ([json.dumps([malware, None, 7, ["id"], scan])], [malware, scan]),
            ([json.dumps([{k: v for k, v in scan.items() if k != key} for key in scan])], []),
            ([json.dumps(["id rule host severity"])], []),
        ]),
        ("Sort the Worst First", "sort_alerts", [
            ([[sev(1, "low", 9), sev(2, "critical", 1)]], [sev(2, "critical", 1), sev(1, "low", 9)]),
            ([[sev(1, "low", 1), sev(2, "low", 3)]], [sev(2, "low", 3), sev(1, "low", 1)]),
            ([[sev(1, "medium", 5), sev(2, "high", 1), sev(3, "low", 7), sev(4, "critical", 2), sev(5, "high", 4)]],
             [sev(4, "critical", 2), sev(5, "high", 4), sev(2, "high", 1), sev(1, "medium", 5), sev(3, "low", 7)]),
            ([[sev(2, "low", 1), sev(1, "low", 1)]], [sev(2, "low", 1), sev(1, "low", 1)]),
            ([[]], []),
            Check("the list you were given is not changed", sort_leaves_input,
                  [sev(1, "low", 9), sev(2, "critical", 1)]),
        ]),
        ("Process the Batch", "process_batch", [
            ([json.dumps(batch), platform], result),
            (["[]", platform], []),
            ([json.dumps(big_batch), {"web-01": "platform", "db-01": "data"}], big_result),
            ([json.dumps(same_rule), {}], [done(a, 1, "unknown") for a in same_rule]),
            (['[{"id": 4}, "junk"]', platform], []),
        ]),
        ("Write the Summary", "summary", [
            ([result], "2 unique alerts: 1 critical, 1 low\n"
                       "[CRITICAL] malware on web-01 x2 (owner: platform)\n"
                       "[LOW] scan on db-01 x1 (owner: unknown)"),
            ([[]], "No alerts"),
            ([big_result], "3 unique alerts: 1 critical, 2 low\n"
                           "[CRITICAL] malware on web-01 x2 (owner: platform)\n"
                           "[LOW] login on lap-9 x3 (owner: unknown)\n"
                           "[LOW] scan on db-01 x1 (owner: data)"),
            ([[done(al(1, "scan", "a", "medium"), 1, "data")]],
             "1 unique alerts: 1 medium\n[MEDIUM] scan on a x1 (owner: data)"),
        ]),
        ("Logins From an Unknown Country", "unknown_country_logins", [
            ([[login("dana", "US"), login("dana", "BR")], us], [login("dana", "BR")]),
            ([[login("lee", "FR")], us], []),
            ([[login("dana", "BR"), login("dana", "BR")], us], [login("dana", "BR"), login("dana", "BR")]),
            ([[login("dana", "IN"), login("lee", "IN")], {"dana": ["US"], "lee": ["IN", "FR"]}],
             [login("dana", "IN")]),
            ([[], us], []),
        ]),
        ("New Country Logins", "new_country_logins", [
            ([[login("dana", "US"), login("dana", "BR"), login("dana", "BR")], us], [login("dana", "BR")]),
            ([[login("lee", "IN"), login("lee", "IN"), login("lee", "FR")], us], [login("lee", "FR")]),
            ([[login("dana", "BR"), login("lee", "BR")], {"dana": ["US"], "lee": ["IN"]}],
             [login("dana", "BR"), login("lee", "BR")]),
            ([[login("dana", "BR"), login("dana", "US"), login("dana", "FR"), login("dana", "BR")], us],
             [login("dana", "BR"), login("dana", "FR")]),
            ([[], us], []),
            Check("the baseline you were given is not changed", baseline_after, {"dana": ["US"]}),
        ]),
        ("Is the Confidence Usable?", "valid_confidence", [
            ([0.95], True),
            (["0.95"], False),
            ([True], False),
            ([0], True),
            ([1], True),
            ([1.01], False),
            ([-0.1], False),
            ([None], False),
        ]),
        ("Check the AI's Answer", "parse_verdict", [
            ([reply(), alert], good),
            (["Looks fine to me!", alert], None),
            ([reply(evidence=["edr_result"]), alert], None),
            ([reply(verdict="unsure", confidence=0, evidence=["user", "id"]), alert],
             {"verdict": "unsure", "confidence": 0, "evidence": ["user", "id"]}),
            ([reply(verdict="malicious", confidence=1), alert], {**good, "verdict": "malicious", "confidence": 1}),
            Check("14 broken replies that must all give None. The list shows the ones that didn't", bad_replies, []),
        ]),
        ("Decide What Happens", "decide", [
            ([alert, good], "auto_close"),
            ([{**alert, "severity": "critical"}, good], "human_review"),
            ([alert, None], "human_review"),
            ([{**alert, "severity": "critical"}, {**good, "verdict": "malicious", "confidence": 0.2}], "escalate"),
            ([{**alert, "severity": "medium"}, {**good, "confidence": 0.9}], "auto_close"),
            ([alert, {**good, "confidence": 0.89}], "human_review"),
            ([alert, {**good, "verdict": "unsure"}], "human_review"),
            ([{**alert, "severity": "high"}, good], "human_review"),
        ]),
        ("Measure the Harm", "measure", [
            ([{1: "auto_close", 2: "auto_close", 3: "escalate"}, {1: False, 2: True, 3: True}],
             {"auto_closed": 2, "missed_attacks": 1}),
            ([{}, {}], {"auto_closed": 0, "missed_attacks": 0}),
            ([{1: "auto_close", 2: "auto_close", 3: "escalate", 4: "human_review"},
              {1: False, 2: True, 3: True, 4: True}], {"auto_closed": 2, "missed_attacks": 1}),
            ([{1: "escalate"}, {1: True, 2: True}], {"auto_closed": 0, "missed_attacks": 0}),
        ]),
    ])
