"""
Level 15: Baselines and Statistics

Read notes.md first. Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_15_baselines_statistics/problems.py       run, and stop at the first unsolved problem
    python3 level_15_baselines_statistics/problems.py 3     run only problem 3

New attacks often match no known pattern, but they still look different from normal. Here you use
simple maths to find what is unusual:

    Problem 1          how many of a detector's alerts are real
    Problem 2          programs that almost nobody runs
    Problems 3 to 5    a number that is far from normal
    Problem 6          connections that are as regular as a clock
    Problems 7 to 10   data that is smuggled out through DNS

Most inputs are plain numbers and lists. Other data is shown in the problem that uses it.
mean, median and pstdev are already imported for you. notes.md explains them.
"""
import math
from collections import Counter, defaultdict
from statistics import mean, median, pstdev


# =============================================================================
# 1. How Many Alerts Are Real?                                            Easy
#
# You are given four numbers:
#     events                how many events there are per day. This includes the attacks.
#     attacks               how many of those events are attacks
#     recall                the share of attacks that is caught. 0.99 means 99%.
#     false_positive_rate   the share of HARMLESS events that cause an alert. 0.01 means 1%.
#
# True alerts are attacks times recall. False alerts are the harmless events times
# false_positive_rate. All alerts are the two added together.
# Precision is the share of alerts that are real: true alerts divided by all alerts.
#
# Return a tuple (alerts, precision):
#     alerts      all alerts, rounded to a whole number
#     precision   rounded to 3 decimals. Work it out from the numbers BEFORE rounding.
# If there are no alerts at all, return (0, None).
#
# Example 1
#     Input:   events = 1_000_000, attacks = 10, recall = 0.99, false_positive_rate = 0.01
#     Output:  (10010, 0.001)
#     Why:     9.9 true and 9,999.9 false alerts. Only 1 alert in 1,000 is real.
#
# Example 2
#     Input:   events = 1000, attacks = 100, recall = 0.5, false_positive_rate = 0
#     Output:  (50, 1.0)
#     Why:     there are no false alerts, so every alert is real.
#
# Example 3
#     Input:   events = 1000, attacks = 0, recall = 0.99, false_positive_rate = 0
#     Output:  (0, None)
#     Why:     no alerts. Dividing by zero would crash.
#
# Good to know
#     - round(x) gives a whole number. round(x, 3) keeps 3 decimals.
#     - 1_000_000 is one million. Python ignores the underscores.
# =============================================================================
def alert_quality(events, attacks, recall, false_positive_rate):
    return None  # Write your code here


# =============================================================================
# 2. Find the Rare Programs                                               Easy
#
# A process is a running program. A host is a computer. A program that only one laptop runs
# deserves a look.
#
# You are given events such as {"host": "lap-1", "process": "chrome.exe"}, and max_hosts
# (1 if it isn't given).
# Return a sorted list of the processes that were seen on max_hosts DIFFERENT hosts or fewer
# (inclusive). Return [] if there are none.
#     - Upper and lower case don't matter in process. Return the names in lower case, each once.
#
# Example 1
#     Input:   events = [{"host": "lap-1", "process": "chrome.exe"},
#                        {"host": "lap-2", "process": "chrome.exe"},
#                        {"host": "lap-1", "process": "Upd8r.exe"}]
#     Output:  ["upd8r.exe"]
#     Why:     chrome.exe is on two hosts. Only 1 is allowed.
#
# Example 2
#     Input:   events = [{"host": "lap-1", "process": "Upd8r.exe"},
#                        {"host": "lap-1", "process": "upd8r.exe"}]
#     Output:  ["upd8r.exe"]
#     Why:     two events, but one program on one host.
#
# Good to know
#     - This is the same grouping as in level 7: a set for each key.
# =============================================================================
def rare_processes(events, max_hosts=1):
    return None  # Write your code here


# =============================================================================
# 3. How Much Do Values Normally Vary?                                    Easy
#
# The median is the middle value after sorting. A distance is how far a number is from the
# median. It is never negative.
#
# You are given history, a list of one or more numbers.
# Return the median of the distances between each number and the median of history.
# This is called the MAD, the median absolute deviation. Don't round it.
#
# Example 1
#     Input:   history = [8, 9, 10, 11, 12]
#     Output:  1
#     Why:     the median is 10. The distances are 2, 1, 0, 1, 2. Sorted: 0, 1, 1, 2, 2.
#
# Example 2
#     Input:   history = [10, 12, 11, 9, 10, 900]
#     Output:  1.0
#     Why:     the median is 10.5. The 900 is far away, but it is only one of six distances.
#
# Good to know
#     - Use median(...) from the top of the file. abs(-3) is 3.
#     - You use median twice. See "Robust z-score" in notes.md.
# =============================================================================
def median_distance(history):
    return None  # Write your code here


# =============================================================================
# 4. How Unusual Is a Number?                                           Medium
#
# You are given a new number, value, and a list of earlier numbers, history.
# Return the score
#
#     0.6745 * (value - median of history) / MAD of history
#
# as a float. The MAD is what problem 3 returns. It is never 0 in this problem.
# Don't round the score. (The tests round it before they compare.)
#
# Example 1
#     Input:   value = 100, history = [8, 9, 10, 11, 12]
#     Output:  60.7 (rounded to 2 decimals)
#     Why:     100 is 90 above the median 10, and the MAD is 1. 0.6745 * 90 / 1 is about 60.7.
#
# Example 2
#     Input:   value = 7, history = [8, 9, 10, 11, 12]
#     Output:  -2.02 (rounded to 2 decimals)
#     Why:     7 is below the median, so the score is negative.
#
# Good to know
#     - You may call your median_distance from problem 3. If you do, problem 3 must work first.
# =============================================================================
def distance_score(value, history):
    return None  # Write your code here


# =============================================================================
# 5. The Robust Z-Score                                                 Medium
#
# Problem 4 breaks on two kinds of real data: a new employee with almost no history, and a
# number that never changes, so that the MAD is 0.
#
# You are given value and history. Return:
#     - None if history has fewer than 5 numbers. Exactly 5 is enough.
#     - If the MAD is not 0: the score from problem 4, not rounded.
#     - If the MAD is 0:
#           0.0         if value equals the median
#           math.inf    if value is higher
#           -math.inf   if value is lower
#
# Example 1
#     Input:   value = 5, history = [1, 2, 3, 4]
#     Output:  None
#     Why:     only 4 numbers.
#
# Example 2
#     Input:   value = 4, history = [3, 3, 3, 3, 3, 3]
#     Output:  math.inf
#     Why:     the number was always 3, so any change is extremely unusual.
#
# Example 3
#     Input:   value = 3, history = [3, 3, 3, 3, 3, 3]
#     Output:  0.0
#     Why:     nothing changed.
#
# Good to know
#     - math.inf is Python's value for infinity. It is higher than every other number.
#     - Return 0.0, not 0. The tests treat them as different types.
# =============================================================================
def robust_z(value, history):
    return None  # Write your code here


# =============================================================================
# 6. Find the Beacon                                                    Medium
#
# A beacon is malware that contacts its owner on a regular timer. A gap is the time between
# one connection and the next.
#
# You are given:
#     times        the seconds at which one computer connected, in ANY order
#     min_events   how many times you need (6 if it isn't given)
#     max_cv       how irregular the gaps may be (0.1 if it isn't given)
#
# Sort the times and work out the gaps. Six times give five gaps. Then
#     CV = pstdev of the gaps / mean of the gaps
# This is the coefficient of variation. Near 0 means very regular.
#
# Return True if the CV is max_cv or less (inclusive). Otherwise return False.
# Also return False if there are fewer than min_events times, or if the mean gap is 0.
#
# Example 1
#     Input:   times = [300, 0, 61, 119, 181, 240]
#     Output:  True
#     Why:     in order, the gaps are 61, 58, 62, 59 and 60. That is almost a clock.
#
# Example 2
#     Input:   times = [0, 5, 9, 300, 310, 900, 2000]
#     Output:  False
#     Why:     the gaps go from 4 to 1,100. That looks like a person.
#
# Example 3
#     Input:   times = [0, 60, 120, 180, 240]
#     Output:  False
#     Why:     perfectly regular, but only 5 times.
#
# Good to know
#     - See "Beaconing" in notes.md for gaps and pstdev.
# =============================================================================
def is_beacon(times, min_events=6, max_cv=0.1):
    return None  # Write your code here


# =============================================================================
# 7. How Random Does Text Look?                                         Medium
#
# Entropy measures how mixed the characters of a text are, in bits per character.
#
# You are given text.
#     1. For each DIFFERENT character, work out its share: how often it appears, divided by
#        the length of the text.
#     2. Multiply each share by its base-2 logarithm, math.log2(share).
#     3. Add up the results and change the sign, so that minus becomes plus.
# Return that number. Don't round it. Return 0.0 for empty text.
#
# Example 1
#     Input:   text = "aabb"
#     Output:  1.0
#     Why:     a and b have a share of 0.5 each. 0.5 * -1 + 0.5 * -1 = -1, and the sign changes.
#
# Example 2
#     Input:   text = "abcdefgh"
#     Output:  3.0
#     Why:     8 different characters with a share of 1/8 each. log2(1/8) is -3.
#
# Example 3
#     Input:   text = ""
#     Output:  0.0
#
# Good to know
#     - See "Entropy" in notes.md. It works through log2 with small numbers.
#     - For "aaaa" Python may show -0.0. That is fine, because it equals 0.0.
# =============================================================================
def entropy(text):
    return None  # Write your code here


# =============================================================================
# 8. Split a DNS Name                                                     Easy
#
# DNS turns names such as www.shop.example into IP addresses. The parts between the dots are
# called labels. In this level:
#     parent domain   the last two labels, such as shop.example
#     subdomain       everything before them, with its dots, such as www
#
# You are given name.
# Return a tuple (subdomain, parent domain), both in lower case.
# Return None if the name has fewer than three labels, because then it has no subdomain.
#
# Example 1
#     Input:   name = "www.Shop.example"
#     Output:  ("www", "shop.example")
#
# Example 2
#     Input:   name = "ab.cd.evil.example"
#     Output:  ("ab.cd", "evil.example")
#     Why:     both labels before the parent domain belong to the subdomain.
#
# Example 3
#     Input:   name = "evil.example"
#     Output:  None
#     Why:     only two labels.
#
# Good to know
#     - See "Split and join" in notes.md.
# =============================================================================
def split_name(name):
    return None  # Write your code here


# =============================================================================
# 9. Collect the Subdomains                                             Medium
#
# You are given queries. A query is one request to look up a name, and the client is the
# computer that sent it:
#     {"client": "10.0.0.5", "name": "www.shop.example"}
#
# Return a normal dictionary: (client, parent domain) -> the SET of different subdomains that
# this client asked for under this parent domain.
#     - Split the names as in problem 8. Names that differ only in case are the same name.
#     - Skip names with fewer than three labels.
#
# Example 1
#     Input:   queries = [{"client": "10.0.0.5", "name": "www.shop.example"},
#                         {"client": "10.0.0.5", "name": "WWW.shop.example"},
#                         {"client": "10.0.0.5", "name": "mail.shop.example"}]
#     Output:  {("10.0.0.5", "shop.example"): {"www", "mail"}}
#     Why:     www was asked twice, but a set keeps it once.
#
# Example 2
#     Input:   queries = [{"client": "a", "name": "www.shop.example"},
#                         {"client": "b", "name": "www.shop.example"},
#                         {"client": "b", "name": "localhost"}]
#     Output:  {("a", "shop.example"): {"www"}, ("b", "shop.example"): {"www"}}
#     Why:     each client has its own set. localhost has no subdomain.
#
# Good to know
#     - You may call your split_name from problem 8. If you do, problem 8 must work first.
# =============================================================================
def collect_subdomains(queries):
    return None  # Write your code here


# =============================================================================
# 10. Find the DNS Tunnel                                                 Hard
#
# In a DNS tunnel, malware smuggles data out by hiding it in subdomains. You see many
# different, random-looking subdomains under one parent domain.
#
# You are given:
#     queries       as in problem 9
#     min_unique    how many different subdomains are needed (20 if it isn't given)
#     min_entropy   how random they must look on average (3.0 if it isn't given)
#
# Judge each pair of client and parent domain separately. It is suspicious if BOTH are true:
#     - It has min_unique or more DIFFERENT subdomains (inclusive).
#     - The mean entropy of those subdomains is min_entropy or more (inclusive).
#       Use each different subdomain once. Measure the whole subdomain with its dots, not each
#       label. Entropy is what problem 7 returns.
# Return a sorted list of (client, parent domain) tuples. Return [] if there are none.
#
# Example 1
#     Input:   queries = [{"client": "10.0.0.5", "name": "a8f3k2q9.evil.example"},
#                         {"client": "10.0.0.5", "name": "z7x1m4p6.evil.example"}]
#              min_unique = 2
#     Output:  [("10.0.0.5", "evil.example")]
#     Why:     two different subdomains, each with an entropy of 3.0.
#
# Example 2
#     Input:   the same queries, without min_unique
#     Output:  []
#     Why:     now 20 different subdomains are needed.
#
# Example 3
#     Input:   queries = [{"client": "10.0.0.6", "name": "www1.shop.example"},
#                         {"client": "10.0.0.6", "name": "www2.shop.example"}]
#              min_unique = 2
#     Output:  []
#     Why:     www1 and www2 look ordinary. Their entropy is about 0.81.
#
# Good to know
#     - You may call your functions from problems 7 and 9. If you do, they must work first.
# =============================================================================
def dns_suspects(queries, min_unique=20, min_entropy=3.0):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import hashlib
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    def rounded(name, *args):
        """Test a function after rounding, because decimal numbers can differ by a tiny bit."""
        def run():
            answer = globals()[name](*args)
            return round(answer, 2) if isinstance(answer, float) else answer
        return run

    def score(name, value, history, expected):
        return Check(f"{name}({value}, {history}), rounded to 2 decimals", rounded(name, value, history), expected)

    def on(host, process):
        return {"host": host, "process": process}

    def ask(client, name):
        return {"client": client, "name": name}

    def chunk(number):
        return hashlib.sha256(str(number).encode()).hexdigest()[:32]

    steady = [8, 9, 10, 11, 12]
    flat = [3, 3, 3, 3, 3, 3]
    old_attack = [10, 12, 11, 9, 10, 900]
    programs = [on("lap-1", "chrome.exe"), on("lap-2", "chrome.exe"), on("lap-1", "Upd8r.exe")]
    pair = [ask("10.0.0.5", "a8f3k2q9.evil.example"), ask("10.0.0.5", "z7x1m4p6.evil.example")]
    ordinary = [ask("10.0.0.6", "www1.shop.example"), ask("10.0.0.6", "www2.shop.example")]
    tunnel = [ask("10.0.0.5", f"{chunk(i)}.Evil.example") for i in range(20)]
    many_www = [ask("10.0.0.6", f"www{i}.shop.example") for i in range(50)]
    one_name = [ask("10.0.0.7", f"{chunk(1)}.cdn.example")] * 100
    mixed = [ask("c", "a1b2c3d4e5f6g7h8.cdn.example")] * 50 + [ask("c", "www1.cdn.example")]

    main([
        ("How Many Alerts Are Real?", "alert_quality", [
            ([1_000_000, 10, 0.99, 0.01], (10010, 0.001)),
            ([1000, 100, 0.5, 0], (50, 1.0)),
            ([1000, 0, 0.99, 0], (0, None)),
            ([100, 50, 1, 0.5], (75, 0.667)),
            ([10, 1, 0.9, 0.1], (2, 0.5)),
        ]),
        ("Find the Rare Programs", "rare_processes", [
            ([programs], ["upd8r.exe"]),
            ([[on("lap-1", "Upd8r.exe"), on("lap-1", "upd8r.exe")]], ["upd8r.exe"]),
            ([programs, 2], ["chrome.exe", "upd8r.exe"]),
            ([[on("lap-1", "Tool.exe"), on("lap-2", "tool.exe")]], []),
            ([[on("lap-1", "z.exe"), on("lap-2", "a.exe")]], ["a.exe", "z.exe"]),
            ([[]], []),
        ]),
        ("How Much Do Values Normally Vary?", "median_distance", [
            ([steady], 1),
            ([old_attack], 1.0),
            ([[12, 8, 10, 9, 11]], 1),
            ([[0, 10, 50]], 10),
            ([[3, 3, 3, 3, 3]], 0),
        ]),
        ("How Unusual Is a Number?", "distance_score", [
            score("distance_score", 100, steady, 60.7),
            score("distance_score", 7, steady, -2.02),
            score("distance_score", 10, steady, 0.0),
            score("distance_score", 30, [0, 10, 50], 1.35),
            score("distance_score", 500, old_attack, 330.17),
        ]),
        ("The Robust Z-Score", "robust_z", [
            ([5, [1, 2, 3, 4]], None),
            ([4, flat], math.inf),
            ([3, flat], 0.0),
            ([2, flat], -math.inf),
            score("robust_z", 100, steady, 60.7),
            score("robust_z", 10, steady, 0.0),
            ([9, [5, 5, 5, 5, 9]], math.inf),
            score("robust_z", 500, old_attack, 330.17),
        ]),
        ("Find the Beacon", "is_beacon", [
            ([[300, 0, 61, 119, 181, 240]], True),
            ([[0, 5, 9, 300, 310, 900, 2000]], False),
            ([[0, 60, 120, 180, 240]], False),
            ([[0, 180, 60, 240, 120, 300]], True),
            ([[5, 5, 5, 5, 5, 5, 5, 5, 5, 5]], False),
            ([[0, 60, 120], 3, 0], True),
            ([[0, 85, 200, 300, 400, 500]], True),
            ([[0, 70, 200, 300, 400, 500]], False),
        ]),
        ("How Random Does Text Look?", "entropy", [
            (["aabb"], 1.0),
            (["abcdefgh"], 3.0),
            ([""], 0.0),
            Check('entropy("www1"), rounded to 2 decimals', rounded("entropy", "www1"), 0.81),
            Check('entropy("aaaa"), rounded to 2 decimals', rounded("entropy", "aaaa"), 0.0),
        ]),
        ("Split a DNS Name", "split_name", [
            (["www.Shop.example"], ("www", "shop.example")),
            (["ab.cd.evil.example"], ("ab.cd", "evil.example")),
            (["evil.example"], None),
            (["localhost"], None),
            (["A8F3.x.y.Evil.Example"], ("a8f3.x.y", "evil.example")),
        ]),
        ("Collect the Subdomains", "collect_subdomains", [
            ([[ask("10.0.0.5", "www.shop.example"), ask("10.0.0.5", "WWW.shop.example"),
               ask("10.0.0.5", "mail.shop.example")]], {("10.0.0.5", "shop.example"): {"www", "mail"}}),
            ([[ask("a", "www.shop.example"), ask("b", "www.shop.example"), ask("b", "localhost")]],
             {("a", "shop.example"): {"www"}, ("b", "shop.example"): {"www"}}),
            ([[ask("a", "x.y.evil.example"), ask("a", "x.shop.example")]],
             {("a", "evil.example"): {"x.y"}, ("a", "shop.example"): {"x"}}),
            ([[ask("a", "evil.example")]], {}),
            ([[]], {}),
        ]),
        ("Find the DNS Tunnel", "dns_suspects", [
            ([pair, 2], [("10.0.0.5", "evil.example")]),
            ([pair], []),
            ([ordinary, 2], []),
            ([[pair[0], ask("10.0.0.9", "z7x1m4p6.evil.example")], 2], []),
            ([[ask("c", "a8f3.k2q9.evil.example"), ask("c", "z7x1.m4p6.evil.example")], 2],
             [("c", "evil.example")]),
            Check("a client asks for one random name 50 times and for www1 once, all under cdn.example "
                  "(min_unique = 2). The mean entropy of the 2 different names is too low",
                  lambda: dns_suspects(mixed, 2), []),
            Check("20 random subdomains from 10.0.0.5, 50 names like www7 from 10.0.0.6, and one random "
                  "name asked 100 times by 10.0.0.7",
                  lambda: dns_suspects(tunnel + many_www + one_name), [("10.0.0.5", "evil.example")]),
            Check("only 19 random subdomains, one below the default limit",
                  lambda: dns_suspects(tunnel[:19]), []),
        ]),
    ])
