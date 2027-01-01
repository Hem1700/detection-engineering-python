"""
Level 7: Counting and Grouping

Read notes.md first. Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_07_counting_grouping/problems.py       run, and stop at the first unsolved problem
    python3 level_07_counting_grouping/problems.py 3     run only problem 3

In every problem, one event is one login attempt:

    {"minute": 3, "user": "dana", "src_ip": "1.1.1.1", "result": "fail"}

    minute   when it happened, a whole number
    user     the account that somebody tried to log in to
    src_ip   the IP address the attempt came from
    result   "fail" or "ok"
"""
from collections import Counter, defaultdict


# =============================================================================
# 1. Count Failures Per IP                                                Easy
#
# You are given events, a list of login attempts.
# Return a normal dictionary: each IP -> how many "fail" events it has.
# Leave out IPs that have no failures.
#
# Example 1
#     Input:   events = [{"minute": 1, "user": "dana", "src_ip": "1.1.1.1", "result": "fail"},
#                        {"minute": 2, "user": "lee",  "src_ip": "1.1.1.1", "result": "fail"},
#                        {"minute": 3, "user": "kim",  "src_ip": "2.2.2.2", "result": "ok"}]
#     Output:  {"1.1.1.1": 2}
#     Why:     1.1.1.1 failed twice. 2.2.2.2 never failed.
#
# Example 2
#     Input:   events = []
#     Output:  {}
#
# Good to know
#     - A Counter is almost a dictionary. dict(counter) turns it into a normal one.
# =============================================================================
def count_failures_per_ip(events):
    ip = {}
    for event in events:
        src_ip = event.get("src_ip")
        result = event.get("result")
        if src_ip and result == "fail":
            ip[src_ip]= ip.get(src_ip, 0) + 1
    return ip


# =============================================================================
# 2. Top Sources                                                          Easy
#
# You are given events and a number n.
# Return the n IPs with the most "fail" events, as a list of (ip, count) tuples.
# The biggest count comes first. If there are fewer than n IPs, return them all.
#
# Example 1
#     Input:   events = 3 failures from "1.1.1.1" and 1 failure from "2.2.2.2", n = 1
#     Output:  [("1.1.1.1", 3)]
#     Why:     only the top 1 is wanted.
#
# Example 2
#     Input:   the same events, n = 5
#     Output:  [("1.1.1.1", 3), ("2.2.2.2", 1)]
#
# Good to know
#     - Counter has a method that gives exactly this form. See "Counter" in notes.md.
# =============================================================================
def top_sources(events, n):
    ips = []
    for event in events:
        if event.get("result") == "fail":
            ips.append(event.get("src_ip"))
    counts = Counter(ips)
    return counts.most_common(n)


# =============================================================================
# 3. Which Users Did Each IP Try?                                       Medium
#
# You are given events.
# Return a normal dictionary: each IP -> the SET of users it failed to log in as.
# Use only "fail" events. Leave out IPs that have no failures.
#
# Example 1
#     Input:   events = [{"minute": 1, "user": "dana", "src_ip": "1.1.1.1", "result": "fail"},
#                        {"minute": 2, "user": "lee",  "src_ip": "1.1.1.1", "result": "fail"},
#                        {"minute": 3, "user": "dana", "src_ip": "1.1.1.1", "result": "fail"}]
#     Output:  {"1.1.1.1": {"dana", "lee"}}
#     Why:     dana was tried twice, but a set keeps each name once.
#
# Good to know
#     - dict(...) turns a defaultdict into a normal dictionary.
# =============================================================================
def users_tried_by_ip(events):
    ip = {}
    for event in events:
        src_ip = event.get("src_ip")
        user_name = event.get("user")
        result = event.get("result")
        if result == "fail":
            if src_ip not in ip:
                ip[src_ip] = set()
            ip[src_ip].add(user_name)
    return ip


# =============================================================================
# 4. Find the Password Spray                                            Medium
#
# In a password spray, ONE IP tries MANY different users.
#
# You are given events and a number min_users.
# Return a sorted list of the IPs that failed against at least min_users DIFFERENT users.
# Return [] if there are none. Time doesn't matter yet.
#
# Example 1
#     Input:   events = "1.1.1.1" fails for dana, lee and omar, min_users = 3
#     Output:  ["1.1.1.1"]
#
# Example 2
#     Input:   events = "2.2.2.2" fails for dana 20 times, min_users = 3
#     Output:  []
#     Why:     that is only one user. It is brute force, not a spray.
#
# Good to know
#     - Problem 3 already does most of the work. You may call your own function.
#     - .items() lets you loop over a dictionary's keys and values together.
# =============================================================================
def find_spray(events, min_users):
    users_by_ip = users_tried_by_ip(events)
    sus = []
    for ip , users in users_by_ip.items():
        if len(users) >= min_users:
            sus.append(ip)
    return sorted(sus)

# =============================================================================
# 5. Find the Password Spray in a Time Window                             Hard
#
# This is problem 4, but the different users must fail within a short time.
#
# Time is cut into fixed blocks of `window` minutes. With window = 10, minutes 0 to 9 are
# block 0, and minutes 10 to 19 are block 1. The block number is minute // window.
#
# You are given events, min_users and window.
# Return a sorted list of the IPs that failed against at least min_users DIFFERENT users
# inside ONE block. List each IP once. Return [] if there are none.
#
# Example 1
#     Input:   events = "1.1.1.1" fails for a, b and c at minutes 1, 2 and 3
#              min_users = 3, window = 10
#     Output:  ["1.1.1.1"]
#     Why:     all three are in block 0.
#
# Example 2
#     Input:   events = "1.1.1.1" fails for a, b and c at minutes 1, 11 and 21
#              min_users = 3, window = 10
#     Output:  []
#     Why:     each one is in a different block.
#
# Good to know
#     - A dictionary key can be a tuple of two things, such as ("1.1.1.1", 0).
# =============================================================================
def find_spray_in_window(events, min_users, window):
    ip = {}
    for event in events:
        src_ip = event.get("src_ip")
        user_name = event.get("user")
        result = event.get("result")
        minute = event.get("minute")
        sheet = minute // window
        if result == "fail":
            key = (src_ip , sheet)
            if key not in ip:
                ip[key] = set()
            ip[key].add(user_name) 
    sus = set()
    for key , users in ip.items():
        if len(users) >= min_users:
            sus.add(key[0])
    return sorted(sus)


# =============================================================================
# 6. Merge Repeated Alerts                                              Medium
#
# You are given alerts, a list of dictionaries such as
#     {"id": 1, "rule": "spray", "user": "dana", "src_ip": "1.1.1.1"}
#
# Two alerts are the same if "rule", "user" AND "src_ip" are all equal.
# Return a new list that keeps the first of each, in the original order, with one more key:
# "count", which says how many there were. An alert without repeats gets a count of 1.
# Don't change the alerts you were given.
#
# Example 1
#     Input:   alerts = [{"id": 1, "rule": "spray", "user": "dana", "src_ip": "1.1.1.1"},
#                        {"id": 2, "rule": "spray", "user": "dana", "src_ip": "1.1.1.1"}]
#     Output:  [{"id": 1, "rule": "spray", "user": "dana", "src_ip": "1.1.1.1", "count": 2}]
#     Why:     the second alert says the same thing. The id is not compared.
#
# Example 2
#     Input:   the same rule and IP, but one alert is about dana and one is about lee
#     Output:  both alerts, each with "count": 1
#     Why:     two people are affected. Merging them would hide one.
#
# Good to know
#     - dict(alert) makes a copy.
# =============================================================================
def merge_alerts(alerts):
    kept = {}
    for alert in alerts:
        src_ip = alert.get("src_ip")
        user_name = alert.get("user")
        rule = alert.get("rule")
        label = (rule , user_name , src_ip)
        if label not in kept:
            kept[label] = dict(alert)
            kept[label]["count"] = 1
        else:
            kept[label]["count"] +=1
    return list(kept.values())
    

# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    def ev(minute, user, ip, result="fail"):
        return {"minute": minute, "user": user, "src_ip": ip, "result": result}

    def al(number, user, rule="spray", ip="1.1.1.1"):
        return {"id": number, "rule": rule, "user": user, "src_ip": ip}

    small = [ev(1, "dana", "1.1.1.1"), ev(2, "lee", "1.1.1.1"), ev(3, "kim", "2.2.2.2", "ok")]
    four = [ev(1, "a", "2.2.2.2")] + [ev(i, "a", "1.1.1.1") for i in range(3)]
    spray = [ev(i, name, "1.1.1.1") for i, name in enumerate("abc", start=1)]
    slow = [ev(1, "a", "1.1.1.1"), ev(11, "b", "1.1.1.1"), ev(21, "c", "1.1.1.1")]
    brute = [ev(1, "dana", "2.2.2.2")] * 20

    def input_is_unchanged():
        alerts = [al(1, "dana"), al(2, "dana")]
        merge_alerts(alerts)
        return alerts

    main([
        ("Count Failures Per IP", "count_failures_per_ip", [
            ([small], {"1.1.1.1": 2}),
            ([[]], {}),
            ([four], {"2.2.2.2": 1, "1.1.1.1": 3}),
        ]),
        ("Top Sources", "top_sources", [
            ([four, 1], [("1.1.1.1", 3)]),
            ([four, 5], [("1.1.1.1", 3), ("2.2.2.2", 1)]),
            ([[ev(1, "a", "3.3.3.3", "ok")], 3], []),
            ([[], 3], []),
        ]),
        ("Which Users Did Each IP Try?", "users_tried_by_ip", [
            ([[ev(1, "dana", "1.1.1.1"), ev(2, "lee", "1.1.1.1"), ev(3, "dana", "1.1.1.1")]],
             {"1.1.1.1": {"dana", "lee"}}),
            ([small + [ev(4, "kim", "3.3.3.3")]], {"1.1.1.1": {"dana", "lee"}, "3.3.3.3": {"kim"}}),
            ([[]], {}),
        ]),
        ("Find the Password Spray", "find_spray", [
            ([spray, 3], ["1.1.1.1"]),
            ([brute, 3], []),
            ([spray, 4], []),
            ([[ev(1, u, "9.9.9.9") for u in "ab"] + [ev(1, u, "1.1.1.1") for u in "ab"], 2],
             ["1.1.1.1", "9.9.9.9"]),
            ([[ev(1, u, "1.1.1.1", "ok") for u in "abc"], 3], []),
        ]),
        ("Find the Password Spray in a Time Window", "find_spray_in_window", [
            ([spray, 3, 10], ["1.1.1.1"]),
            ([slow, 3, 10], []),
            ([slow, 3, 60], ["1.1.1.1"]),
            ([spray + [ev(m + 10, u, "1.1.1.1") for m, u in enumerate("abc")], 3, 10], ["1.1.1.1"]),
            ([brute, 2, 10], []),
        ]),
        ("Merge Repeated Alerts", "merge_alerts", [
            ([[al(1, "dana"), al(2, "dana")]], [{**al(1, "dana"), "count": 2}]),
            ([[al(1, "dana"), al(2, "lee")]], [{**al(1, "dana"), "count": 1}, {**al(2, "lee"), "count": 1}]),
            ([[al(1, "dana"), al(2, "lee"), al(3, "dana")]],
             [{**al(1, "dana"), "count": 2}, {**al(2, "lee"), "count": 1}]),
            ([[]], []),
            ([[al(1, "dana"), al(2, "dana", rule="malware")]],
             [{**al(1, "dana"), "count": 1}, {**al(2, "dana", rule="malware"), "count": 1}]),
            ([[al(1, "dana"), al(2, "dana", ip="2.2.2.2")]],
             [{**al(1, "dana"), "count": 1}, {**al(2, "dana", ip="2.2.2.2"), "count": 1}]),
            Check("the alerts you were given are not changed", input_is_unchanged, [al(1, "dana"), al(2, "dana")]),
        ]),
    ])
