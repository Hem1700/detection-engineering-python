"""
Level 14: Sequences, Risk Scores and Incidents

Read notes.md first. Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_14_correlation/problems.py       run, and stop at the first unsolved problem
    python3 level_14_correlation/problems.py 3     run only problem 3

Correlation means connecting separate facts that belong together. You build it in three ways:

    Problems 1 to 4    events that happen in a suspicious order
    Problems 5 to 7    points that add up for one user or computer
    Problems 8 to 10   alerts that belong to the same story

All times are whole minutes. This event is used in problems 1, 3 and 4:

    {"time": 5, "user": "dana", "type": "login"}

    time   when it happened
    user   the account it is about
    type   what happened, such as "login", "read" or one of these:
             "mfa_reset"  someone reset the user's second login factor (MFA).
                          Attackers do this to add their own phone.
             "mail_rule"  someone made a rule that moves or forwards email.
                          Attackers use this to hide messages.

Problems 5 to 7 use signals, and problems 8 to 10 use alerts. They are shown there.

The examples use this sample data:

    dana = [
        {"time": 0, "user": "dana", "type": "mfa_reset"},
        {"time": 5, "user": "dana", "type": "login"},
        {"time": 9, "user": "dana", "type": "mail_rule"},
    ]
    attack = ["mfa_reset", "login", "mail_rule"]
"""
from collections import defaultdict


# =============================================================================
# 1. Login After an MFA Reset                                             Easy
#
# You are given events of ONE user and a number minutes. The events are sorted by time, and
# no two have the same time.
# Return True if a "login" comes after an "mfa_reset", at most `minutes` later (inclusive:
# exactly `minutes` later still counts). Otherwise return False.
# Any mfa_reset may be the start, not only the first one.
#
# Example 1
#     Input:   events = dana, minutes = 60
#     Output:  True
#     Why:     the reset is at 0 and the login is at 5. That is 5 minutes later.
#
# Example 2
#     Input:   events = dana, minutes = 4
#     Output:  False
#     Why:     5 minutes is too late.
#
# Example 3
#     Input:   events = [{"time": 0,   "user": "a", "type": "mfa_reset"},
#                        {"time": 300, "user": "a", "type": "mfa_reset"},
#                        {"time": 310, "user": "a", "type": "login"}]
#              minutes = 60
#     Output:  True
#     Why:     the reset at 0 is too old, but the one at 300 fits.
#
# Good to know
#     - See "Two steps: try every start" in notes.md.
# =============================================================================
def login_after_reset(events, minutes):
    return None  # Write your code here


# =============================================================================
# 2. Are the Steps in Order?                                            Medium
#
# A sequence is a list of steps that must happen in a certain order. Time doesn't matter yet.
#
# You are given two lists of event types:
#     types   what one user did, first to last
#     steps   what you are looking for, in order. It has at least one step.
# Return True if all the steps appear in types in the right order. Otherwise return False.
#     - Other types may come in between, even a repeat of an earlier step.
#     - One item of types counts for only one step.
#
# Example 1
#     Input:   types = ["mfa_reset", "read", "login", "mail_rule"], steps = attack
#     Output:  True
#     Why:     "read" is in between, and that is allowed.
#
# Example 2
#     Input:   types = ["mail_rule", "login", "mfa_reset"], steps = attack
#     Output:  False
#     Why:     all three are there, but in the wrong order.
#
# Example 3
#     Input:   types = ["login"], steps = ["login", "login"]
#     Output:  False
#     Why:     two separate logins are needed.
#
# Good to know
#     - You only need to remember which step you are waiting for.
#       See "Many steps: remember where you are" in notes.md.
# =============================================================================
def steps_in_order(types, steps):
    return None  # Write your code here


# =============================================================================
# 3. The Whole Chain in Time                                              Hard
#
# This puts problems 1 and 2 together.
#
# You are given events of ONE user, a list of steps (at least one) and a number minutes.
# The events are sorted by time. If two have the same time, the one that is first in the list
# happened first.
# Return True if all the steps happen in order, and the time from the FIRST step to the LAST
# step is `minutes` or less (inclusive). Otherwise return False.
#     - Other events may come in between, even a repeat of an earlier step.
#     - One event counts for only one step.
#     - The chain may begin at any event of the first type, not only the earliest one.
#
# Example 1
#     Input:   events = dana, steps = attack, minutes = 9
#     Output:  True
#     Why:     from 0 to 9 is exactly 9 minutes.
#
# Example 2
#     Input:   events = dana, steps = attack, minutes = 8
#     Output:  False
#     Why:     one minute too slow.
#
# Example 3
#     Input:   events = [{"time": 0,   "user": "a", "type": "mfa_reset"},
#                        {"time": 300, "user": "a", "type": "mfa_reset"},
#                        {"time": 310, "user": "a", "type": "login"},
#                        {"time": 320, "user": "a", "type": "mail_rule"}]
#              steps = attack, minutes = 60
#     Output:  True
#     Why:     the chain begins at 300. The old reset must not hide it.
#
# Good to know
#     - events[2:] is the list from position 2 to the end.
# =============================================================================
def has_chain(events, steps, minutes):
    return None  # Write your code here


# =============================================================================
# 4. Find the Attack Sequence                                           Medium
#
# This is problem 3 for many users at once.
#
# You are given events of MANY users in ANY order, a list of steps (at least one) and a
# number minutes.
# Return a sorted list of the users who have a chain, as in problem 3. List each user once.
# Return [] if there are none.
#     - All the steps must come from the SAME user.
#     - The time decides what happened first, not the place in the list.
#     - Two events with the same time keep the order they have in the list.
#
# Example 1
#     Input:   events = [{"time": 9, "user": "dana", "type": "mail_rule"},
#                        {"time": 0, "user": "dana", "type": "mfa_reset"},
#                        {"time": 5, "user": "dana", "type": "login"}]
#              steps = attack, minutes = 60
#     Output:  ["dana"]
#     Why:     sorted by time, the steps are in order.
#
# Example 2
#     Input:   events = [{"time": 0, "user": "a", "type": "mfa_reset"},
#                        {"time": 1, "user": "b", "type": "login"},
#                        {"time": 2, "user": "a", "type": "mail_rule"}]
#              steps = attack, minutes = 60
#     Output:  []
#     Why:     the login belongs to a different user.
#
# Good to know
#     - You may call your has_chain from problem 3. If you do, problem 3 must work first.
#     - sorted(...) with a key keeps items with equal keys in their old order.
# =============================================================================
def find_sequence(events, steps, minutes):
    return None  # Write your code here


# =============================================================================
# 5. Add Up the Risk                                                      Easy
#
# A signal is a small sign of trouble that one detection rule found:
#     {"time": 0, "entity": "dana", "rule": "new_country", "score": 40}
#
#     entity   who or what it is about: a user or a computer
#     rule     the name of the detection rule
#     score    points that say how worrying it is
#
# You are given signals.
# Return a normal dictionary: each entity -> the sum of all its scores.
#
# Example 1
#     Input:   signals = [{"time": 0, "entity": "dana", "rule": "new_country", "score": 40},
#                         {"time": 5, "entity": "dana", "rule": "mfa_reset", "score": 60},
#                         {"time": 6, "entity": "lee",  "rule": "new_country", "score": 40}]
#     Output:  {"dana": 100, "lee": 40}
#     Why:     dana has 40 + 60. Lee's points stay with lee.
#
# Example 2
#     Input:   signals = []
#     Output:  {}
#
# Good to know
#     - dict(...) turns a defaultdict into a normal dictionary.
# =============================================================================
def total_risk(signals):
    return None  # Write your code here


# =============================================================================
# 6. Count Each Rule Once                                               Medium
#
# One noisy rule can fire 30 times. That should not look like 30 different problems.
#
# You are given signals, as in problem 5.
# Return a normal dictionary: each entity -> its total, but now each different rule counts
# only ONCE per entity. If a rule fired more than once, use its highest score.
#
# Example 1
#     Input:   signals = [{"time": 0, "entity": "dana", "rule": "new_country", "score": 50},
#                         {"time": 1, "entity": "dana", "rule": "new_country", "score": 50}]
#     Output:  {"dana": 50}
#     Why:     it is the same rule twice.
#
# Example 2
#     Input:   signals = [{"time": 0, "entity": "dana", "rule": "new_country", "score": 10},
#                         {"time": 1, "entity": "dana", "rule": "new_country", "score": 60},
#                         {"time": 2, "entity": "dana", "rule": "mfa_reset", "score": 40}]
#     Output:  {"dana": 100}
#     Why:     new_country counts as 60, its highest score. 60 + 40 = 100.
#
# Good to know
#     - See "Count each rule once" in notes.md.
# =============================================================================
def distinct_risk(signals):
    return None  # Write your code here


# =============================================================================
# 7. Risk Alerts in a Time Window                                         Hard
#
# Now the points must come together within a short time, and only high totals are reported.
#
# You are given signals in ANY order, a number threshold and a number minutes.
# A window is a stretch of time. Two signals fit in the same window if they are at most
# `minutes` apart (inclusive). A window can begin at any time.
#     - The total of a window: each different rule counts once, with its highest score IN
#       THAT WINDOW.
#     - The result of an entity: the total of its best window, the one with the highest total.
# Return a normal dictionary: entity -> its result. Leave out every entity whose result is
# below threshold. Exactly threshold is enough. Return {} if there are none.
#
# Example 1
#     Input:   signals = [{"time": 0,  "entity": "dana", "rule": "new_country", "score": 60},
#                         {"time": 60, "entity": "dana", "rule": "mfa_reset", "score": 40}]
#              threshold = 100, minutes = 60
#     Output:  {"dana": 100}
#     Why:     they are exactly 60 minutes apart, and 60 + 40 is exactly 100.
#
# Example 2
#     Input:   signals = [{"time": 0,  "entity": "dana", "rule": "new_country", "score": 60},
#                         {"time": 61, "entity": "dana", "rule": "mfa_reset", "score": 60}]
#              threshold = 100, minutes = 60
#     Output:  {}
#     Why:     61 minutes apart is too far.
#
# Example 3
#     Input:   signals = [{"time": 0,   "entity": "dana", "rule": "new_country", "score": 50},
#                         {"time": 50,  "entity": "dana", "rule": "mfa_reset", "score": 50},
#                         {"time": 100, "entity": "dana", "rule": "mail_rule", "score": 60}]
#              threshold = 100, minutes = 60
#     Output:  {"dana": 110}
#     Why:     the first two give 100. The last two give 110, and the best window counts.
#
# Good to know
#     - It is enough to try windows that begin at a signal. See "Windows" in notes.md.
# =============================================================================
def risk_alerts(signals, threshold, minutes):
    return None  # Write your code here


# =============================================================================
# 8. Do Two Alerts Share an Entity?                                       Easy
#
# From here on, an alert has a unique id and a list of entities. The list may be empty:
#     {"id": 1, "entities": ["dana", "web-01"]}
#
# Some entities appear in alerts that have nothing to do with each other. An example is a
# proxy, a server that passes on web traffic for many people. The list `ignore` names them.
#
# You are given two alerts, first and second, and ignore (empty if it isn't given).
# Return True if they share at least one entity that is not in ignore. Otherwise return False.
#
# Example 1
#     Input:   first = {"id": 1, "entities": ["dana", "web-01"]}
#              second = {"id": 2, "entities": ["web-01", "db-01"]}
#     Output:  True
#     Why:     both have web-01.
#
# Example 2
#     Input:   first = {"id": 1, "entities": ["dana", "proxy"]}
#              second = {"id": 2, "entities": ["lee", "proxy"]}
#              ignore = ["proxy"]
#     Output:  False
#     Why:     they share only the proxy, and it is ignored.
#
# Good to know
#     - Sets can find what two lists have in common. See "What do two lists share?" in notes.md.
# =============================================================================
def share_entity(first, second, ignore=()):
    return None  # Write your code here


# =============================================================================
# 9. Follow the Links From One Alert                                    Medium
#
# Two alerts are linked if they share an entity that is not in ignore, as in problem 8.
# Links also pass through other alerts. If 1 is linked to 2, and 2 is linked to 3, then 1 and
# 3 belong together, even if they share nothing.
#
# You are given alerts in any order, start (the id of one of them) and ignore.
# Return a sorted list of the ids of all alerts that belong together with start. Include start.
#
# Example 1
#     Input:   alerts = [{"id": 1, "entities": ["dana", "web-01"]},
#                        {"id": 3, "entities": ["db-01"]},
#                        {"id": 2, "entities": ["web-01", "db-01"]},
#                        {"id": 4, "entities": ["lee"]}]
#              start = 1
#     Output:  [1, 2, 3]
#     Why:     1 and 2 share web-01, and 2 and 3 share db-01.
#
# Example 2
#     Input:   the same alerts, start = 4
#     Output:  [4]
#     Why:     nothing else is about lee.
#
# Good to know
#     - Keep a list of ids you still have to visit. See "Follow links" in notes.md.
# =============================================================================
def linked_alerts(alerts, start, ignore=()):
    return None  # Write your code here


# =============================================================================
# 10. Group Alerts Into Incidents                                         Hard
#
# An incident is a group of alerts that belong to the same story.
#
# You are given alerts in any order and ignore, as in problem 9.
# Return a list of incidents. Each incident is a sorted list of the ids that belong together.
# Sort the incidents by their first id. Return [] if there are no alerts.
#     - Every alert is in exactly one incident.
#     - An alert without links is an incident by itself. That includes an alert without
#       entities, and one whose entities are all ignored.
#     - A chain of 5,000 linked alerts must work in under 3 seconds, without a crash.
#
# Example 1
#     Input:   alerts = [{"id": 1, "entities": ["dana", "web-01"]},
#                        {"id": 3, "entities": ["db-01"]},
#                        {"id": 2, "entities": ["web-01", "db-01"]},
#                        {"id": 4, "entities": ["lee"]}]
#     Output:  [[1, 2, 3], [4]]
#     Why:     1, 2 and 3 are linked, as in problem 9. Alert 4 stands alone.
#
# Example 2
#     Input:   alerts = [{"id": 1, "entities": ["dana", "proxy"]},
#                        {"id": 2, "entities": ["lee", "proxy"]}]
#              ignore = ["proxy"]
#     Output:  [[1], [2]]
#     Why:     without the proxy, they share nothing.
#
# Good to know
#     - Comparing every alert with every other one is too slow for 5,000 alerts.
#       See "Make it fast" in notes.md.
#     - A function that calls itself stops with an error after about 1,000 levels. Use a loop.
# =============================================================================
def group_incidents(alerts, ignore=()):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import sys
    import time
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    def ev(minute, kind, user="a"):
        return {"time": minute, "user": user, "type": kind}

    def sig(minute, rule, score, entity="dana"):
        return {"time": minute, "entity": entity, "rule": rule, "score": score}

    def al(number, *entities):
        return {"id": number, "entities": list(entities)}

    attack = ["mfa_reset", "login", "mail_rule"]
    dana = [ev(0, "mfa_reset", "dana"), ev(5, "login", "dana"), ev(9, "mail_rule", "dana")]
    later = [ev(0, "mfa_reset"), ev(300, "mfa_reset"), ev(310, "login"), ev(320, "mail_rule")]
    linked = [al(1, "dana", "web-01"), al(3, "db-01"), al(2, "web-01", "db-01"), al(4, "lee")]
    proxy = [al(1, "dana", "proxy"), al(2, "lee", "proxy")]

    def long_chain():
        alerts = [al(i, f"e{i}", f"e{i + 1}") for i in range(5000)]
        begin = time.time()
        answer = group_incidents(alerts)
        seconds = time.time() - begin
        if answer != [list(range(5000))]:
            return "wrong groups"
        return "correct and fast" if seconds < 3 else f"correct, but too slow: {seconds:.0f} seconds"

    main([
        ("Login After an MFA Reset", "login_after_reset", [
            ([dana, 60], True),
            ([dana, 4], False),
            ([later[:3], 60], True),
            ([dana, 5], True),
            ([[ev(0, "login"), ev(5, "mfa_reset")], 60], False),
            ([[ev(0, "mfa_reset"), ev(3, "read")], 60], False),
            ([[], 60], False),
        ]),
        ("Are the Steps in Order?", "steps_in_order", [
            ([["mfa_reset", "read", "login", "mail_rule"], attack], True),
            ([["mail_rule", "login", "mfa_reset"], attack], False),
            ([["login"], ["login", "login"]], False),
            ([["login", "read", "login"], ["login", "login"]], True),
            ([["mfa_reset", "login", "mfa_reset", "mail_rule"], attack], True),
            ([["mfa_reset", "login"], attack], False),
            ([["mfa_reset", "login", "mail_rule", "read"], attack], True),
            ([[], attack], False),
        ]),
        ("The Whole Chain in Time", "has_chain", [
            ([dana, attack, 9], True),
            ([dana, attack, 8], False),
            ([later, attack, 60], True),
            ([[ev(0, "mfa_reset"), ev(5, "login"), ev(7, "mfa_reset"), ev(9, "mail_rule")], attack, 60], True),
            ([[ev(0, "mfa_reset"), ev(50, "login"), ev(100, "mail_rule")], attack, 60], False),
            ([[ev(0, "login")], ["login", "login"], 60], False),
            ([[ev(0, "login"), ev(3, "login")], ["login", "login"], 60], True),
            ([[], attack, 60], False),
        ]),
        ("Find the Attack Sequence", "find_sequence", [
            ([[dana[2], dana[0], dana[1]], attack, 60], ["dana"]),
            ([[ev(0, "mfa_reset", "a"), ev(1, "login", "b"), ev(2, "mail_rule", "a")], attack, 60], []),
            ([[{**e, "user": user} for user in ("lee", "dana") for e in dana], attack, 9], ["dana", "lee"]),
            ([dana, attack, 8], []),
            ([later[::-1], attack, 60], ["a"]),
            ([[ev(5, "mfa_reset"), ev(5, "login")], ["mfa_reset", "login"], 60], ["a"]),
            ([[ev(5, "login"), ev(5, "mfa_reset")], ["mfa_reset", "login"], 60], []),
            ([[], attack, 60], []),
        ]),
        ("Add Up the Risk", "total_risk", [
            ([[sig(0, "new_country", 40), sig(5, "mfa_reset", 60), sig(6, "new_country", 40, "lee")]],
             {"dana": 100, "lee": 40}),
            ([[]], {}),
            ([[sig(0, "new_country", 20), sig(1, "new_country", 20)]], {"dana": 40}),
        ]),
        ("Count Each Rule Once", "distinct_risk", [
            ([[sig(0, "new_country", 50), sig(1, "new_country", 50)]], {"dana": 50}),
            ([[sig(0, "new_country", 10), sig(1, "new_country", 60), sig(2, "mfa_reset", 40)]], {"dana": 100}),
            ([[sig(0, "new_country", 60), sig(1, "new_country", 10)]], {"dana": 60}),
            ([[sig(0, "new_country", 30), sig(1, "new_country", 20, "lee")]], {"dana": 30, "lee": 20}),
            ([[sig(0, "new_country", 30), sig(1, "mfa_reset", 30)]], {"dana": 60}),
            ([[]], {}),
        ]),
        ("Risk Alerts in a Time Window", "risk_alerts", [
            ([[sig(0, "new_country", 60), sig(60, "mfa_reset", 40)], 100, 60], {"dana": 100}),
            ([[sig(0, "new_country", 60), sig(61, "mfa_reset", 60)], 100, 60], {}),
            ([[sig(0, "new_country", 50), sig(50, "mfa_reset", 50), sig(100, "mail_rule", 60)], 100, 60],
             {"dana": 110}),
            ([[sig(50, "mfa_reset", 50), sig(100, "mail_rule", 60), sig(0, "new_country", 50)], 100, 60],
             {"dana": 110}),
            ([[sig(i, "new_country", 20) for i in range(30)], 100, 60], {}),
            ([[sig(0, "new_country", 10), sig(1, "new_country", 60), sig(2, "mfa_reset", 40)], 100, 60],
             {"dana": 100}),
            ([[sig(0, "new_country", 90), sig(100, "new_country", 30), sig(101, "mfa_reset", 60)], 95, 60], {}),
            ([[sig(0, "new_country", 60, "x"), sig(0, "mfa_reset", 60, "y")], 100, 60], {}),
        ]),
        ("Do Two Alerts Share an Entity?", "share_entity", [
            ([al(1, "dana", "web-01"), al(2, "web-01", "db-01")], True),
            ([al(1, "dana", "proxy"), al(2, "lee", "proxy"), ["proxy"]], False),
            ([al(1, "dana"), al(2, "lee")], False),
            ([al(1, "dana", "proxy"), al(2, "dana", "proxy"), ["proxy"]], True),
            ([al(1), al(2)], False),
        ]),
        ("Follow the Links From One Alert", "linked_alerts", [
            ([linked, 1], [1, 2, 3]),
            ([linked, 4], [4]),
            ([linked, 3], [1, 2, 3]),
            ([linked, 1, ["web-01"]], [1]),
            ([[al(1), al(2)], 2], [2]),
            ([[al(1, "a", "b"), al(2, "b", "c"), al(3, "c", "a"), al(4, "c", "d"), al(5, "d")], 5],
             [1, 2, 3, 4, 5]),
        ]),
        ("Group Alerts Into Incidents", "group_incidents", [
            ([linked], [[1, 2, 3], [4]]),
            ([proxy, ["proxy"]], [[1], [2]]),
            ([proxy], [[1, 2]]),
            ([linked[::-1]], [[1, 2, 3], [4]]),
            ([[al(2), al(1)]], [[1], [2]]),
            ([[al(1, "proxy"), al(2, "proxy")], ["proxy"]], [[1], [2]]),
            ([[]], []),
            Check("a chain of 5,000 linked alerts becomes one incident in under 3 seconds",
                  long_chain, "correct and fast"),
        ]),
    ])
