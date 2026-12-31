"""
Level 13: Build a Rule Engine

Read notes.md first. Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_13_rule_engine/problems.py       run, and stop at the first unsolved problem
    python3 level_13_rule_engine/problems.py 3     run only problem 3

A rule is a dictionary that says what to look for. The engine is the code that runs rules against
events. An event is one log record, also a dictionary. The examples use these two:

    event = {"eventName": "ConsoleLogin", "userIdentity": {"type": "Root"},
             "ip": "10.1.0.5", "count": 7}

    rule = {"id": "r1", "title": "Root login", "severity": "high",
            "selection": {"eventName": "ConsoleLogin", "userIdentity.type": "Root"},
            "filter": {"ip|cidr": "192.0.2.0/24"},
            "tests": [{"event": event, "match": True}, {"event": {}, "match": False}]}

    selection   what to find. Each key with its value is called a line.
    filter      what to leave out, such as logins from the office. It is optional.
    tests       small tests that the rule carries with it

    "userIdentity.type"   a path with a dot: the key "type" inside "userIdentity"
    "ip|cidr"             a path, a vertical bar and a modifier. The modifier is a word that says
                          how to compare. Without one, the values must be equal.

{**rule, "id": "r2"} means a copy of rule with "id" changed to "r2".
"""
import ipaddress

# Provided. Do not change.
SEVERITIES = ("low", "medium", "high", "critical")
MODIFIERS = ("", "contains", "startswith", "endswith", "gte", "cidr")


# =============================================================================
# 1. Follow a Path                                                        Easy
#
# You are given event (a dictionary) and path (a text such as "ip" or "userIdentity.type").
# Return the value at that path. Each dot goes one level deeper, and there can be any number of
# dots. A path without a dot is a normal key.
#
# Return None if any part is missing, or if the path tries to go inside something that is not a
# dictionary.
#
# Example 1
#     Input:   event = event, path = "userIdentity.type"
#     Output:  "Root"
#     Why:     "type" is inside "userIdentity".
#
# Example 2
#     Input:   event = event, path = "count"
#     Output:  7
#     Why:     no dot, so this is a normal key.
#
# Example 3
#     Input:   event = event, path = "eventName.x"
#     Output:  None
#     Why:     the value of eventName is text. You can't look inside it, and it must not crash.
#
# Good to know
#     - "a.b.c".split(".") gives a list of the parts. See "Paths" in notes.md.
# =============================================================================
def get_field(event, path):
    return None  # Write your code here


# =============================================================================
# 2. Are They Equal?                                                      Easy
#
# This is the comparison without a modifier.
#
# You are given value (from an event) and expected (from a rule).
# Return True if they are equal, otherwise False.
#
#     - If both are text, ignore upper and lower case.
#     - Text and a number are never equal.
#     - A value of None is never equal to anything. It means that the field was missing.
#
# Example 1
#     Input:   value = "Root", expected = "root"
#     Output:  True
#     Why:     only the case differs.
#
# Example 2
#     Input:   value = 7, expected = 7
#     Output:  True
#     Why:     numbers work too. A number has no lower(), so it must not crash.
#
# Example 3
#     Input:   value = "7", expected = 7
#     Output:  False
#     Why:     one is text and the other is a number.
#
# Good to know
#     - isinstance(x, str) is True when x is text.
# =============================================================================
def is_equal(value, expected):
    return None  # Write your code here


# =============================================================================
# 3. Compare Parts of Text                                                Easy
#
# You are given value, modifier and expected. modifier is one of these three texts:
#
#     "contains"     expected is somewhere inside value
#     "startswith"   value begins with expected
#     "endswith"     value ends with expected
#
# Return True if that is so, otherwise False. Ignore upper and lower case.
# expected is always text. If value is not text, return False.
#
# Example 1
#     Input:   value = "Dana@corp.example", modifier = "contains", expected = "CORP"
#     Output:  True
#     Why:     "corp" is inside, and the case doesn't matter.
#
# Example 2
#     Input:   value = "dana", modifier = "startswith", expected = "x"
#     Output:  False
#     Why:     "dana" begins with "d".
#
# Example 3
#     Input:   value = None, modifier = "contains", expected = "x"
#     Output:  False
#     Why:     None is not text. It must not crash.
#
# Good to know
#     - "a" in "cat" asks whether one text is inside another.
# =============================================================================
def match_text(value, modifier, expected):
    return None  # Write your code here


# =============================================================================
# 4. At Least This Number                                                 Easy
#
# This is the modifier "gte", which is short for "greater than or equal".
#
# You are given value and expected. expected is always a number.
# Return True if value is a number (an int or a float) and is expected or more. Otherwise return
# False. Exactly expected counts.
#
# Example 1
#     Input:   value = 7, expected = 7
#     Output:  True
#     Why:     equal is enough.
#
# Example 2
#     Input:   value = "7", expected = 7
#     Output:  False
#     Why:     this 7 is text, not a number. Comparing text with a number crashes in Python.
#
# Good to know
#     - isinstance can check for two types at once. See "Checking the type" in notes.md.
# =============================================================================
def at_least(value, expected):
    return None  # Write your code here


# =============================================================================
# 5. Is the IP in the Range?                                            Medium
#
# This is the modifier "cidr". CIDR is a short way to write a range of IP addresses.
# "10.1.0.0/16" means every address that begins with 10.1.
#
# You are given value and expected. expected is always a valid range, as text.
# Return True if value is an IP address inside that range, otherwise False.
# Events are messy: value can be text that is not an IP address, a number or None. All of these
# give False.
#
# Example 1
#     Input:   value = "10.1.0.5", expected = "10.1.0.0/16"
#     Output:  True
#     Why:     it begins with 10.1.
#
# Example 2
#     Input:   value = "10.100.0.1", expected = "10.1.0.0/16"
#     Output:  False
#     Why:     the second number is 100, not 1. Comparing the start of the text gets this wrong.
#
# Example 3
#     Input:   value = "AWS Internal", expected = "10.1.0.0/16"
#     Output:  False
#     Why:     this is not an IP address. It must not crash.
#
# Good to know
#     - The ipaddress module does the hard part. See "IP ranges" in notes.md, and its trap.
# =============================================================================
def ip_in_range(value, expected):
    return None  # Write your code here


# =============================================================================
# 6. One Function for Every Modifier                                    Medium
#
# You are given value, modifier and expected. Return True or False, using the comparison that
# belongs to the modifier:
#
#     ""                                       problem 2
#     "contains", "startswith", "endswith"     problem 3
#     "gte"                                    problem 4
#     "cidr"                                   problem 5
#
#     - Any other modifier raises a ValueError, whatever value and expected are.
#     - expected can also be a list. Then return True if ANY item in it matches, using the same
#       modifier. An empty list matches nothing.
#
# Example 1
#     Input:   value = "Root", modifier = "", expected = ["admin", "root"]
#     Output:  True
#     Why:     the second item matches.
#
# Example 2
#     Input:   value = "10.1.0.5", modifier = "cidr", expected = "10.1.0.0/16"
#     Output:  True
#     Why:     the address is inside the range.
#
# Example 3
#     Input:   value = "a", modifier = "regexx", expected = "a"
#     Output:  raises ValueError
#     Why:     a messy event is normal, so it gives False. A wrong modifier is a mistake in the
#              rule, and somebody must fix it.
#
# Good to know
#     - This needs your functions from problems 2 to 5, so finish those first.
#     - MODIFIERS at the top of this file lists the six modifiers that are allowed.
# =============================================================================
def match_value(value, modifier, expected):
    return None  # Write your code here


# =============================================================================
# 7. Does the Rule Fire?                                                  Hard
#
# You are given rule and event. Here, only the rule's "selection" and "filter" matter.
# Return True if the rule fires on this event, otherwise False.
#
#     - The key of a line is a path, or a path, "|" and a modifier. Without "|", the modifier
#       is "". A line matches when the event's value at that path matches the line's value.
#     - EVERY line in selection must match. If one doesn't, return False.
#     - If EVERY line in filter matches, the event is left out, so return False. If only some of
#       them match, the event is not left out.
#     - A missing filter or an empty one ({}) leaves nothing out.
#     - An unknown modifier raises a ValueError in problem 6. Don't catch it here.
#
# Example 1
#     Input:   rule = {"selection": {"eventName": "ConsoleLogin"}, "filter": {}}, event = event
#     Output:  True
#     Why:     the selection matches, and an empty filter leaves nothing out.
#
# Example 2
#     Input:   rule = {"selection": {"eventName": "ConsoleLogin"},
#                      "filter": {"ip|cidr": "10.1.0.0/16"}}, event = event
#     Output:  False
#     Why:     the only filter line matches, so the event is left out.
#
# Example 3
#     Input:   rule = {"selection": {"eventName": "ConsoleLogin"},
#                      "filter": {"ip|cidr": "10.1.0.0/16", "user": "lee"}}, event = event
#     Output:  True
#     Why:     the event has no user, so one filter line doesn't match.
#
# Good to know
#     - This needs your functions from problems 1 and 6.
#     - Python says that "all of nothing" is True. See "The empty filter trap" in notes.md.
# =============================================================================
def matches(rule, event):
    return None  # Write your code here


# =============================================================================
# 8. Run a Rule's Own Tests                                               Easy
#
# Each item in rule["tests"] has two keys: "event" (the event to try) and "match" (True or False,
# the answer that the author expects).
#
# You are given rule. A test fails when matches gives a different answer than the test's "match".
# Return a list of the positions of the tests that fail, in order. The first test is position 0.
# Return [] if they all pass.
#
# Example 1
#     Input:   rule = rule
#     Output:  []
#     Why:     the rule fires on the first event and not on the second, as the author expects.
#
# Example 2
#     Input:   rule = {**rule, "filter": {"ip|cidr": "10.1.0.0/16"}}
#     Output:  [0]
#     Why:     the new filter leaves out the event that test 0 expects to match.
#
# Good to know
#     - This needs your function from problem 7.
#     - enumerate gives the position and the item together.
# =============================================================================
def run_rule_tests(rule):
    return None  # Write your code here


# =============================================================================
# 9. Check That a Rule Is Well Written                                  Medium
#
# You are given rule, a dictionary that can be incomplete or even empty.
# Return a sorted list of problem texts. Return [] if the rule is good. Use exactly these texts:
#
#     "missing <key>"
#         for each of id, title, severity, selection and tests that is not there or is empty
#     "bad severity"
#         if severity is there, but is not low, medium, high or critical
#     "unknown modifier: <name>"
#         for each modifier in selection or filter that is not in MODIFIERS. List each name once.
#     "needs a matching and a non-matching test"
#         if tests is not empty, but doesn't have both a test with "match": True and a test with
#         "match": False
#
# A missing filter is not a problem.
#
# Example 1
#     Input:   rule = {}
#     Output:  ["missing id", "missing selection", "missing severity", "missing tests",
#               "missing title"]
#     Why:     a missing severity is not also a bad one, and missing tests are reported once.
#
# Example 2
#     Input:   rule = {**rule, "severity": "huge", "filter": {"a|like": 1}}
#     Output:  ["bad severity", "unknown modifier: like"]
#     Why:     two different problems, in sorted order.
#
# Example 3
#     Input:   rule = {**rule, "tests": [{"event": event, "match": True}]}
#     Output:  ["needs a matching and a non-matching test"]
#     Why:     no test shows an event that the rule must ignore.
#
# Good to know
#     - A set keeps each problem once.
# =============================================================================
def validate(rule):
    return None  # Write your code here


# =============================================================================
# 10. Run Every Rule                                                      Hard
#
# An exception is an error that stops the code unless you catch it. One broken rule must not stop
# the others.
#
# You are given rules (a list of rules) and events (a list of events). Run every rule on every
# event. Return a tuple of two lists, (alerts, errors).
#
#     Each alert is   {"rule_id": the rule's id, "severity": the rule's severity,
#                      "event": the whole event}
#     Each error is   {"rule_id": the rule's id, "error": the name of the exception's class,
#                      as text, such as "ValueError"}
#
#     - Add one alert each time matches returns True.
#     - All alerts of the first rule come before those of the second. Within one rule, they are in
#       the order of the events.
#     - If a rule raises any exception, add one error, stop that rule and go on with the next one.
#       So a rule never has more than one error.
#     - Keep the alerts that the rule already raised before its error.
#
# Example 1
#     Input:   rules = [rule], events = [event]
#     Output:  ([{"rule_id": "r1", "severity": "high", "event": event}], [])
#     Why:     one alert and no errors.
#
# Example 2
#     Input:   rules = [{**rule, "id": "bad", "selection": {"count|like": 1}}, rule],
#              events = [event, {}]
#     Output:  ([{"rule_id": "r1", "severity": "high", "event": event}],
#               [{"rule_id": "bad", "error": "ValueError"}])
#     Why:     "like" is not a modifier, so the first rule breaks. The second one still runs.
#
# Good to know
#     - This needs your function from problem 7.
#     - See "One bad rule must not stop the others" in notes.md.
# =============================================================================
def run_rules(rules, events):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    event = {"eventName": "ConsoleLogin", "userIdentity": {"type": "Root"}, "ip": "10.1.0.5", "count": 7}
    rule = {"id": "r1", "title": "Root login", "severity": "high",
            "selection": {"eventName": "ConsoleLogin", "userIdentity.type": "Root"},
            "filter": {"ip|cidr": "192.0.2.0/24"},
            "tests": [{"event": event, "match": True}, {"event": {}, "match": False}]}
    login = {"eventName": "ConsoleLogin"}
    office = {"ip|cidr": "10.1.0.0/16"}
    bad = {**rule, "id": "bad", "selection": {"count|like": 1}}
    alert = {"rule_id": "r1", "severity": "high", "event": event}

    class BrokenEvent(dict):
        """An event that raises a RuntimeError when somebody reads it."""
        def broken(self, *args):
            raise RuntimeError("broken event")
        get = __getitem__ = __contains__ = __iter__ = keys = values = items = broken

    def raises_value_error(function, *args):
        try:
            return function(*args)
        except ValueError:
            return "ValueError"

    main([
        ("Follow a Path", "get_field", [
            ([event, "userIdentity.type"], "Root"),
            ([event, "count"], 7),
            ([event, "eventName.x"], None),
            ([event, "userIdentity.a.b"], None),
            ([{"a": {"b": {"c": 1}}}, "a.b.c"], 1),
            ([{}, "ip"], None),
        ]),
        ("Are They Equal?", "is_equal", [
            (["Root", "root"], True),
            ([7, 7], True),
            (["7", 7], False),
            (["Root", "admin"], False),
            ([None, None], False),
            ([None, "root"], False),
        ]),
        ("Compare Parts of Text", "match_text", [
            (["Dana@corp.example", "contains", "CORP"], True),
            (["dana", "startswith", "x"], False),
            ([None, "contains", "x"], False),
            (["Dana@corp.example", "endswith", ".EXAMPLE"], True),
            (["Dana@corp.example", "startswith", "dana"], True),
            (["Dana@corp.example", "startswith", "corp"], False),
            (["Dana@corp.example", "endswith", "corp"], False),
            ([7, "contains", "7"], False),
        ]),
        ("At Least This Number", "at_least", [
            ([7, 7], True),
            (["7", 7], False),
            ([6, 7], False),
            ([7.5, 7], True),
            ([None, 7], False),
        ]),
        ("Is the IP in the Range?", "ip_in_range", [
            (["10.1.0.5", "10.1.0.0/16"], True),
            (["10.100.0.1", "10.1.0.0/16"], False),
            (["AWS Internal", "10.1.0.0/16"], False),
            (["10.1.9.9", "10.1.8.0/23"], True),
            ([167837701, "10.1.0.0/16"], False),
            ([None, "10.1.0.0/16"], False),
        ]),
        ("One Function for Every Modifier", "match_value", [
            (["Root", "", ["admin", "root"]], True),
            (["10.1.0.5", "cidr", "10.1.0.0/16"], True),
            Check('match_value("a", "regexx", "a") must raise a ValueError',
                  lambda: raises_value_error(match_value, "a", "regexx", "a"), "ValueError"),
            (["Root", "", []], False),
            (["Dana@corp.example", "endswith", [".test", ".example"]], True),
            ([7, "gte", 7], True),
            ([None, "contains", "x"], False),
            Check('match_value(None, "regexx", []) must raise a ValueError',
                  lambda: raises_value_error(match_value, None, "regexx", []), "ValueError"),
        ]),
        ("Does the Rule Fire?", "matches", [
            ([{"selection": login, "filter": {}}, event], True),
            ([{"selection": login, "filter": office}, event], False),
            ([{"selection": login, "filter": {**office, "user": "lee"}}, event], True),
            ([{"selection": login}, event], True),
            ([rule, event], True),
            ([rule, {**event, "eventName": "x"}], False),
            ([{"selection": {"count|gte": 5, "userIdentity.type|startswith": ["ro", "ad"]}}, event], True),
            Check('a selection line "count|like" must raise a ValueError',
                  lambda: raises_value_error(matches, bad, event), "ValueError"),
        ]),
        ("Run a Rule's Own Tests", "run_rule_tests", [
            ([rule], []),
            ([{**rule, "filter": office}], [0]),
            ([{**rule, "tests": [{"event": event, "match": False}, {"event": event, "match": True},
                                 {"event": {}, "match": True}]}], [0, 2]),
        ]),
        ("Check That a Rule Is Well Written", "validate", [
            ([{}], ["missing id", "missing selection", "missing severity", "missing tests", "missing title"]),
            ([{**rule, "severity": "huge", "filter": {"a|like": 1}}], ["bad severity", "unknown modifier: like"]),
            ([{**rule, "tests": rule["tests"][:1]}], ["needs a matching and a non-matching test"]),
            ([rule], []),
            ([{**rule, "selection": {}}], ["missing selection"]),
            ([{**rule, "tests": rule["tests"][1:]}], ["needs a matching and a non-matching test"]),
            ([{**rule, "selection": {"a|like": 1, "b|like": 2}, "filter": {"c|near": 3}}],
             ["unknown modifier: like", "unknown modifier: near"]),
            ([{key: value for key, value in rule.items() if key != "filter"}], []),
        ]),
        ("Run Every Rule", "run_rules", [
            ([[rule], [event]], ([alert], [])),
            ([[bad, rule], [event, {}]], ([alert], [{"rule_id": "bad", "error": "ValueError"}])),
            ([[rule], [{}]], ([], [])),
            ([[rule, {**rule, "id": "r2"}], [event, {}, {**event, "count": 8}]],
             ([alert, {**alert, "event": {**event, "count": 8}},
               {**alert, "rule_id": "r2"}, {**alert, "rule_id": "r2", "event": {**event, "count": 8}}], [])),
            ([[bad, rule], [event, event, event]], ([alert] * 3, [{"rule_id": "bad", "error": "ValueError"}])),
            Check("one rule and three events. The second event raises a RuntimeError when it is read, "
                  "so the rule stops there",
                  lambda: run_rules([rule], [event, BrokenEvent(), event]),
                  ([alert], [{"rule_id": "r1", "error": "RuntimeError"}])),
        ]),
    ])
