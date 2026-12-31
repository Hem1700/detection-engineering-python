"""
Level 11: Time, Sliding Windows and Classes

Read notes.md first. Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_11_time_windows/problems.py       run, and stop at the first unsolved problem
    python3 level_11_time_windows/problems.py 3     run only problem 3

Times are datetime objects, not text. In the examples, at(5) means 10:05 UTC on 5 January 2026,
at(0) means 10:00 and at(60) means 11:00. UTC is the world's reference time.

In problems 6 and 7, one event is one login attempt:

    {"time": at(0), "user": "dana", "src_ip": "1.1.1.1", "result": "fail"}

    time     when it happened, a datetime
    user     the account that somebody tried to log in to
    src_ip   the IP address the attempt came from
    result   "fail" or "ok"

In problems 8 and 9, one login has a place instead of an IP address:

    {"user": "dana", "time": at(0), "lat": 47.6, "lon": -122.3}

    lat, lon   latitude and longitude, two numbers that give a position on Earth

    Seattle is  lat 47.6, lon -122.3        London is    lat 51.5, lon -0.1
    Portland is lat 45.5, lon -122.7

    Seattle to London is about 7,700 km. Seattle to Portland is about 236 km.
"""
import math
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone


# Provided. Do not change.
def at(minute):
    """at(5) is 10:05 UTC on 5 January 2026."""
    return datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc) + timedelta(minutes=minute)


# Provided. Do not change.
def distance_km(lat1, lon1, lat2, lon2):
    """The distance between two points on Earth in km."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


# =============================================================================
# 1. Minutes Between Two Times                                            Easy
#
# You are given two datetimes, first and second. Either one can be the earlier one.
# Return how many minutes lie between them, as a float. The answer is never negative.
#
# Example 1
#     Input:   first = at(0), second = at(8)
#     Output:  8.0
#     Why:     10:00 to 10:08 is 8 minutes.
#
# Example 2
#     Input:   first = at(30), second = at(0)
#     Output:  30.0
#     Why:     the order doesn't matter.
#
# Example 3
#     Input:   first = at(0), second = at(1500)
#     Output:  1500.0
#     Why:     the times can be more than a day apart.
#
# Good to know
#     - Subtracting two datetimes gives a timedelta. See "Lengths of time" in notes.md.
# =============================================================================
def minutes_between(first, second):
    return None  # Write your code here


# =============================================================================
# 2. Turn Text Into a Time                                              Medium
#
# Logs write a time as ISO text, such as "2026-01-05T10:00:00Z".
#
# You are given text. Return it as a datetime whose timezone is UTC.
#
#     - A "Z" at the end means that the time is already in UTC.
#     - An offset such as "+02:00" means that the clock is 2 hours ahead of UTC.
#       Convert the time to UTC. The result must show the UTC hour.
#     - With no "Z" and no offset, treat the time as UTC.
#     - Return None if the text is not a time, or if the input is not text at all.
#
# Example 1
#     Input:   text = "2026-01-05T10:00:00Z"
#     Output:  at(0)
#     Why:     10:00 in UTC.
#
# Example 2
#     Input:   text = "2026-01-05T12:00:00+02:00"
#     Output:  at(0)
#     Why:     12:00 on a clock that is 2 hours ahead is 10:00 in UTC.
#
# Example 3
#     Input:   text = "2026-01-05T10:00:00"
#     Output:  at(0)
#     Why:     no timezone counts as UTC, so the hour stays the same.
#
# Example 4
#     Input:   text = "yesterday"
#     Output:  None
#     Why:     this is not a time. The function must not crash.
#
# Good to know
#     - Python 3.9 can't read the final "Z". See "Reading a time from text" in notes.md.
# =============================================================================
def parse_time(text):
    return None  # Write your code here


# =============================================================================
# 3. The Busiest Window                                                 Medium
#
# A sliding window is a span of time that can begin at any moment, not only at 10:00 or 10:10.
#
# You are given times, a list of datetimes in ANY order, and minutes, the length of the window.
# Return the largest number of times that fit inside one window. Return 0 for an empty list.
#
#     - Both edges count. With minutes = 10, the times 10:00 and 10:10 fit in one window.
#     - Don't change the list you were given.
#     - It must be fast: 60,000 times in under 3 seconds. Comparing every time with every
#       other time is too slow.
#
# Example 1
#     Input:   times = [at(0), at(8), at(9), at(11), at(12), at(40)], minutes = 10
#     Output:  4
#     Why:     minutes 8, 9, 11 and 12 fit together.
#
# Example 2
#     Input:   times = [at(30), at(2), at(1), at(0)], minutes = 10
#     Output:  3
#     Why:     minutes 0, 1 and 2 fit together. The list was not sorted.
#
# Example 3
#     Input:   times = [at(0), at(11)], minutes = 10
#     Output:  1
#     Why:     they are 11 minutes apart.
#
# Good to know
#     - See "Sliding window with two pointers" in notes.md.
# =============================================================================
def max_in_window(times, minutes):
    return None  # Write your code here


# =============================================================================
# 4. A Class That Remembers                                               Easy
#
# This is your first class with memory. An object made from it remembers earlier calls.
#
# Write the class NewAddressWatcher with two methods:
#
#     __init__(self)            prepares an empty memory. It returns nothing.
#     check(self, user, ip)     returns True if this user has never used this ip before in this
#                               object, and False if they have. It then remembers the pair.
#
# Each object has its own memory. What one object sees must not affect another one.
#
# Example 1
#     watcher = NewAddressWatcher()
#     watcher.check("dana", "1.1.1.1")       ->  True     the first time
#     watcher.check("dana", "1.1.1.1")       ->  False    seen before
#     watcher.check("dana", "2.2.2.2")       ->  True     a new address for dana
#
# Example 2
#     watcher = NewAddressWatcher()
#     watcher.check("dana", "1.1.1.1")       ->  True     the first time
#     watcher.check("lee", "1.1.1.1")        ->  True     lee has never used it
#
# Good to know
#     - Whatever you store on self is still there at the next call. See "Classes" in notes.md.
#     - A set can hold tuples, such as ("dana", "1.1.1.1").
# =============================================================================
class NewAddressWatcher:
    def __init__(self):
        pass  # Write your code here

    def check(self, user, ip):
        return None  # Write your code here


# =============================================================================
# 5. Count Within a Window, One Event at a Time                         Medium
#
# Problem 3 had the whole list. Here the times arrive one by one. This is called streaming.
#
# Write the class WindowCounter with two methods:
#
#     __init__(self, window_minutes)    stores the setting and prepares an empty memory.
#     add(self, time)                   remembers this time, then returns how many of the
#                                       remembered times are inside the window. Return an int.
#
# The window ends at the time you were just given and is window_minutes long. A time that is
# exactly window_minutes old still counts. An older one doesn't.
# The times arrive oldest first. Two of them can be equal, and then both count.
# Each object has its own memory.
#
# Example 1
#     counter = WindowCounter(10)
#     counter.add(at(0))       ->  1    only this one
#     counter.add(at(4))       ->  2    minutes 0 and 4
#     counter.add(at(10))      ->  3    minute 0 is exactly 10 minutes old, so it counts
#     counter.add(at(11))      ->  3    minute 0 is too old now. 4, 10 and 11 are left.
#
# Example 2
#     counter = WindowCounter(10)
#     counter.add(at(0))       ->  1    only this one
#     counter.add(at(50))      ->  1    minute 0 is far too old
#
# Good to know
#     - A deque lets you remove the oldest item quickly. See "deque" in notes.md.
# =============================================================================
class WindowCounter:
    def __init__(self, window_minutes):
        pass  # Write your code here

    def add(self, time):
        return None  # Write your code here


# =============================================================================
# 6. Spot the Spray                                                     Medium
#
# In a password spray, ONE IP address tries MANY different users in a short time.
#
# Write the class SprayWatcher with two methods:
#
#     __init__(self, min_users, window_minutes)    stores the settings and prepares the memory.
#     process(self, event)                         looks at one login attempt.
#
# process returns a sorted list of all the DIFFERENT users that failed from this event's src_ip
# inside the window, if there are min_users or more of them. Otherwise it returns None.
#
#     - If result is not "fail", return None. The event doesn't count towards anything.
#     - Keep a separate memory for each src_ip. Failures from different IPs never add up.
#     - The window works as in problem 5: it ends at this event's time, and a failure exactly
#       window_minutes old still counts.
#     - This event's own user is included.
#     - Events arrive oldest first. Each object has its own memory.
#
# Example 1    fail(minute, user, ip) stands for a "fail" event with those values.
#     watcher = SprayWatcher(2, 10)
#     watcher.process(fail(0, "dana", "a"))     ->  None               only one user
#     watcher.process(fail(1, "dana", "a"))     ->  None               the same user again
#     watcher.process(fail(2, "lee", "b"))      ->  None               a different IP
#     watcher.process(fail(11, "lee", "a"))     ->  ["dana", "lee"]    minute 1 still counts
#     watcher.process(fail(12, "kim", "a"))     ->  ["kim", "lee"]     dana is too old now
#
# Example 2
#     watcher = SprayWatcher(2, 10)
#     watcher.process(fail(0, "dana", "a"))     ->  None    only one user
#     watcher.process(fail(11, "lee", "a"))     ->  None    dana's failure is 11 minutes old
#
# Good to know
#     - A dictionary can hold one deque for each IP. See "One memory per IP" in notes.md.
# =============================================================================
class SprayWatcher:
    def __init__(self, min_users, window_minutes):
        pass  # Write your code here

    def process(self, event):
        return None  # Write your code here


# =============================================================================
# 7. The Full Spray Detector                                              Hard
#
# Problem 6 answers again and again during one attack. A cooldown is a quiet time after an
# alert, so that one attack doesn't cause hundreds of alerts.
#
# Write the class SprayDetector with two methods:
#
#     __init__(self, min_users=5, window_minutes=10, cooldown_minutes=60)
#     process(self, event)
#
# All the rules of problem 6 still hold, but process now returns an alert, or None:
#
#     {"src_ip": the IP of this event,
#      "users":  the sorted list of different users, as in problem 6,
#      "time":   the time of this event, still a datetime}
#
#     - After an alert for an IP, return None for that IP until the cooldown is over.
#     - The cooldown is measured from the time of that alert. When exactly cooldown_minutes
#       have passed, an alert is allowed again.
#     - The cooldown belongs to one IP. Another IP can still cause an alert.
#     - Keep remembering failures during the cooldown. They count when it is over.
#
# Example 1    fail(minute, user, ip) stands for a "fail" event with those values.
#     detector = SprayDetector(min_users=2, window_minutes=10, cooldown_minutes=20)
#     detector.process(fail(1, "dana", "a"))
#         ->  None    only one user
#     detector.process(fail(11, "lee", "a"))
#         ->  {"src_ip": "a", "users": ["dana", "lee"], "time": at(11)}    two users
#     detector.process(fail(12, "kim", "a"))
#         ->  None    cooldown
#     detector.process(fail(30, "dana", "a"))
#         ->  None    cooldown, only 19 minutes have passed
#     detector.process(fail(31, "lee", "a"))
#         ->  {"src_ip": "a", "users": ["dana", "lee"], "time": at(31)}    exactly 20 minutes
#
# Example 2
#     Input:   SprayDetector() with its default settings. A new user fails from the same IP
#              every minute, from minute 0 to minute 129.
#     Output:  alerts at minutes 4, 64 and 124, and None for every other event.
#     Why:     the fifth user comes at minute 4. After that, one alert per 60 minutes.
#
# Good to know
#     - You can copy your class from problem 6 and add to it.
#     - The detector must also remember when each IP last caused an alert.
# =============================================================================
class SprayDetector:
    def __init__(self, min_users=5, window_minutes=10, cooldown_minutes=60):
        pass  # Write your code here

    def process(self, event):
        return None  # Write your code here


# =============================================================================
# 8. Too Fast to Be True                                                Medium
#
# Somebody logs in from Seattle, and an hour later from London. No plane is that fast.
#
# You are given two logins of the same user, earlier and later, and two numbers:
#     max_kmh   the highest speed that is still believable, in km per hour
#     min_km    distances shorter than this are ignored
#
# Return True if BOTH of these are true, otherwise False:
#     - the distance between the two places is min_km or more
#     - the speed needed is ABOVE max_kmh. Exactly max_kmh is still believable.
#
# The speed needed is the distance in km divided by the time between the logins in hours.
# The two logins can have the same time. No speed is enough for that, so the second rule is
# then true.
#
# Example 1
#     Input:   earlier = Seattle at at(0), later = London at at(60), max_kmh = 900, min_km = 500
#     Output:  True
#     Why:     about 7,700 km in 1 hour.
#
# Example 2
#     Input:   earlier = Seattle at at(0), later = London at at(720), max_kmh = 900, min_km = 500
#     Output:  False
#     Why:     12 hours is enough. The speed needed is about 640 km per hour.
#
# Example 3
#     Input:   earlier = Seattle at at(0), later = Portland at at(0), max_kmh = 900, min_km = 500
#     Output:  False
#     Why:     236 km is less than min_km, so it is ignored.
#
# Good to know
#     - distance_km(lat1, lon1, lat2, lon2) is provided at the top of this file.
#     - Dividing by zero crashes. See "Speed without dividing" in notes.md.
# =============================================================================
def is_too_fast(earlier, later, max_kmh, min_km):
    return None  # Write your code here


# =============================================================================
# 9. Impossible Travel                                                    Hard
#
# You are given logins, a list of logins of MANY users in ANY order. max_kmh and min_km mean the
# same as in problem 8, and have default values.
#
# Compare each login with the SAME user's previous login in time. If that trip is too fast by
# the rules of problem 8, report it as a tuple:
#
#     (user, time of the earlier login, time of the later login)
#
# Return a sorted list of these tuples. Return [] if there are none.
# Never compare two different users. Don't change the list you were given.
#
# Example 1
#     Input:   logins = dana in London at at(60), dana in Seattle at at(0)
#     Output:  [("dana", at(0), at(60))]
#     Why:     in order of time, she went from Seattle to London in 1 hour.
#
# Example 2
#     Input:   logins = dana in Seattle at at(0), lee in London at at(5)
#     Output:  []
#     Why:     these are two different people.
#
# Example 3
#     Input:   logins = dana in Seattle at at(0), dana in London at at(0)
#     Output:  [("dana", at(0), at(0))]
#     Why:     nobody can be in two far places at the same moment.
#
# Good to know
#     - Problem 8 already does most of the work. You may call your own function.
#     - A dictionary can remember the last login of each user.
# =============================================================================
def impossible_travel(logins, max_kmh=900, min_km=500):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import sys
    import time as clock
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    seattle, london, portland = (47.6, -122.3), (51.5, -0.1), (45.5, -122.7)

    def fail(minute, user, ip):
        return {"time": at(minute), "user": user, "src_ip": ip, "result": "fail"}

    def login(user, minute, place):
        return {"user": user, "time": at(minute), "lat": place[0], "lon": place[1]}

    def speed_test():
        # A small list first, so that a slow answer fails quickly instead of running for hours.
        for size, limit in ((6000, 0.5), (60000, 3)):
            times = [at(0) + timedelta(seconds=i) for i in range(size)]
            begin = clock.perf_counter()
            answer = max_in_window(times, 50)
            if clock.perf_counter() - begin > limit:
                return "too slow"
            if answer != 3001:
                return f"wrong answer: {answer} instead of 3001"
        return "right and fast"

    def times_after_call():
        times = [at(30), at(0)]
        max_in_window(times, 10)
        return times == [at(30), at(0)]

    def logins_after_call():
        logins = [login("dana", 60, london), login("dana", 0, seattle)]
        impossible_travel(logins)
        return logins == [login("dana", 60, london), login("dana", 0, seattle)]

    def watch(*pairs):
        watcher = NewAddressWatcher()
        return [watcher.check(user, ip) for user, ip in pairs]

    def two_watchers():
        first, second = NewAddressWatcher(), NewAddressWatcher()
        return [first.check("dana", "1.1.1.1"), second.check("dana", "1.1.1.1")]

    def count(window, *minutes):
        counter = WindowCounter(window)
        return [counter.add(at(minute)) for minute in minutes]

    def two_counters():
        first, second = WindowCounter(10), WindowCounter(10)
        return [first.add(at(0)), first.add(at(1)), second.add(at(2))]

    def feed(detector, events):
        return [detector.process(event) for event in events]

    def alert_minutes(events, **settings):
        answers = feed(SprayDetector(**settings), events)
        return [int((a["time"] - at(0)).total_seconds() // 60) for a in answers if a is not None]

    def two_detectors(name, events, half):
        first, second = name(min_users=2, window_minutes=10), name(min_users=2, window_minutes=10)
        return feed(first, events[:half]) + feed(second, events[half:])

    dana_ok = {**fail(0, "dana", "a"), "result": "ok"}
    burst = [fail(6 + i, f"u{i}", "a") for i in range(5)]
    steady = [fail(i, f"u{i}", "a") for i in range(130)]
    km = distance_km(*seattle, *london)

    main([
        ("Minutes Between Two Times", "minutes_between", [
            ([at(0), at(8)], 8.0),
            ([at(30), at(0)], 30.0),
            ([at(0), at(1500)], 1500.0),
            ([at(0), at(0) + timedelta(seconds=90)], 1.5),
            ([at(7), at(7)], 0.0),
        ]),
        ("Turn Text Into a Time", "parse_time", [
            (["2026-01-05T10:00:00Z"], at(0)),
            (["2026-01-05T12:00:00+02:00"], at(0)),
            (["2026-01-05T10:00:00"], at(0)),
            (["yesterday"], None),
            ([None], None),
            (["2026-01-05T05:30:00-05:00"], at(30)),
            Check('the hour shown by the result for "2026-01-05T12:00:00+02:00" (it must be the UTC hour)',
                  lambda: parse_time("2026-01-05T12:00:00+02:00").hour, 10),
            Check('the offset from UTC of the result for "2026-01-05T12:00:00+02:00" (it must be zero)',
                  lambda: parse_time("2026-01-05T12:00:00+02:00").utcoffset(), timedelta(0)),
        ]),
        ("The Busiest Window", "max_in_window", [
            ([[at(m) for m in (0, 8, 9, 11, 12, 40)], 10], 4),
            ([[at(m) for m in (30, 2, 1, 0)], 10], 3),
            ([[at(0), at(11)], 10], 1),
            ([[at(0), at(10)], 10], 2),
            ([[], 10], 0),
            Check("is the list you were given still the same after the call?", times_after_call, True),
            Check("a list of 6,000 times in under half a second, then 60,000 in under 3 seconds",
                  speed_test, "right and fast"),
        ]),
        ("A Class That Remembers", "NewAddressWatcher", [
            Check("one object: dana from 1.1.1.1, dana from 1.1.1.1 again, dana from 2.2.2.2",
                  lambda: watch(("dana", "1.1.1.1"), ("dana", "1.1.1.1"), ("dana", "2.2.2.2")),
                  [True, False, True]),
            Check("one object: dana from 1.1.1.1, then lee from 1.1.1.1",
                  lambda: watch(("dana", "1.1.1.1"), ("lee", "1.1.1.1")), [True, True]),
            Check("one object: dana from 1.1.1.1, dana from 2.2.2.2, dana from 1.1.1.1 again",
                  lambda: watch(("dana", "1.1.1.1"), ("dana", "2.2.2.2"), ("dana", "1.1.1.1")),
                  [True, True, False]),
            Check("two objects: each sees dana from 1.1.1.1 once (they must not share memory)",
                  two_watchers, [True, True]),
        ]),
        ("Count Within a Window, One Event at a Time", "WindowCounter", [
            Check("WindowCounter(10), then add minutes 0, 4, 10 and 11",
                  lambda: count(10, 0, 4, 10, 11), [1, 2, 3, 3]),
            Check("WindowCounter(10), then add minutes 0 and 50", lambda: count(10, 0, 50), [1, 1]),
            Check("WindowCounter(10), then add minute 3 three times", lambda: count(10, 3, 3, 3), [1, 2, 3]),
            Check("WindowCounter(5), then add minutes 0, 1, 2 and 7 (two become too old at once)",
                  lambda: count(5, 0, 1, 2, 7), [1, 2, 3, 2]),
            Check("two counters: the first gets minutes 0 and 1, the second gets minute 2",
                  two_counters, [1, 2, 1]),
        ]),
        ("Spot the Spray", "SprayWatcher", [
            Check("SprayWatcher(2, 10), then the five events of example 1",
                  lambda: feed(SprayWatcher(2, 10), [
                      fail(0, "dana", "a"), fail(1, "dana", "a"), fail(2, "lee", "b"),
                      fail(11, "lee", "a"), fail(12, "kim", "a")]),
                  [None, None, None, ["dana", "lee"], ["kim", "lee"]]),
            Check("SprayWatcher(2, 10): dana fails at minute 0 and lee at minute 11, same IP",
                  lambda: feed(SprayWatcher(2, 10), [fail(0, "dana", "a"), fail(11, "lee", "a")]), [None, None]),
            Check('SprayWatcher(2, 10): dana with result "ok", then lee fails, same IP',
                  lambda: feed(SprayWatcher(2, 10), [dana_ok, fail(1, "lee", "a")]), [None, None]),
            Check('SprayWatcher(2, 10): dana fails, lee fails, then dana with result "ok", same IP',
                  lambda: feed(SprayWatcher(2, 10), [fail(0, "dana", "a"), fail(0, "lee", "a"), dana_ok]),
                  [None, ["dana", "lee"], None]),
            Check("SprayWatcher(2, 10): the same user fails 50 times. How many answers are not None?",
                  lambda: sum(a is not None for a in feed(SprayWatcher(2, 10), [fail(1, "dana", "a")] * 50)), 0),
            Check("two watchers with min_users 2: the first sees dana fail, the second sees lee fail",
                  lambda: two_detectors(SprayWatcher, [fail(0, "dana", "a"), fail(1, "lee", "a")], 1),
                  [None, None]),
        ]),
        ("The Full Spray Detector", "SprayDetector", [
            Check("the five events of example 1, with cooldown_minutes=20",
                  lambda: feed(SprayDetector(min_users=2, window_minutes=10, cooldown_minutes=20), [
                      fail(1, "dana", "a"), fail(11, "lee", "a"), fail(12, "kim", "a"),
                      fail(30, "dana", "a"), fail(31, "lee", "a")]),
                  [None, {"src_ip": "a", "users": ["dana", "lee"], "time": at(11)}, None, None,
                   {"src_ip": "a", "users": ["dana", "lee"], "time": at(31)}]),
            Check("default settings, a new user fails every minute from 0 to 129: minutes with an alert",
                  lambda: alert_minutes(steady), [4, 64, 124]),
            Check("default settings, five users fail at minutes 6 to 10: all five answers",
                  lambda: feed(SprayDetector(), burst),
                  [None] * 4 + [{"src_ip": "a", "users": ["u0", "u1", "u2", "u3", "u4"], "time": at(10)}]),
            Check("default settings, a new user fails only every 3 minutes: minutes with an alert",
                  lambda: alert_minutes([fail(i * 3, f"u{i}", "a") for i in range(8)]), []),
            Check("min_users=2: IP a is in its cooldown when IP b starts a spray. The IP of each alert:",
                  lambda: [a["src_ip"] for a in feed(SprayDetector(min_users=2), [
                      fail(0, "dana", "a"), fail(1, "lee", "a"), fail(2, "dana", "b"), fail(3, "lee", "b")])
                      if a is not None], ["a", "b"]),
            Check('default settings, six users log in with result "ok": minutes with an alert',
                  lambda: alert_minutes([{**fail(i, f"u{i}", "a"), "result": "ok"} for i in range(6)]), []),
            Check("two detectors with min_users 2: the first sees dana fail, the second sees lee fail",
                  lambda: two_detectors(SprayDetector, [fail(0, "dana", "a"), fail(1, "lee", "a")], 1),
                  [None, None]),
            Check("two detectors with min_users 2: each one sees dana and lee fail. Number of alerts:",
                  lambda: sum(a is not None for a in two_detectors(
                      SprayDetector, [fail(0, "dana", "a"), fail(1, "lee", "a")] * 2, 2)), 2),
        ]),
        ("Too Fast to Be True", "is_too_fast", [
            ([login("dana", 0, seattle), login("dana", 60, london), 900, 500], True),
            ([login("dana", 0, seattle), login("dana", 720, london), 900, 500], False),
            ([login("dana", 0, seattle), login("dana", 0, portland), 900, 500], False),
            ([login("dana", 0, seattle), login("dana", 0, london), 900, 500], True),
            Check("Seattle to London in 1 hour, and max_kmh is exactly the speed needed",
                  lambda: is_too_fast(login("dana", 0, seattle), login("dana", 60, london), km, 500), False),
            Check("Seattle to London in 1 hour, and min_km is exactly the distance",
                  lambda: is_too_fast(login("dana", 0, seattle), login("dana", 60, london), 900, km), True),
        ]),
        ("Impossible Travel", "impossible_travel", [
            ([[login("dana", 60, london), login("dana", 0, seattle)]], [("dana", at(0), at(60))]),
            ([[login("dana", 0, seattle), login("lee", 5, london)]], []),
            ([[login("dana", 0, seattle), login("dana", 0, london)]], [("dana", at(0), at(0))]),
            ([[login("dana", 0, seattle), login("dana", 720, london), login("dana", 780, seattle)]],
             [("dana", at(720), at(780))]),
            ([[login("lee", 0, london), login("dana", 1, seattle), login("lee", 60, seattle),
               login("dana", 61, london)]], [("dana", at(1), at(61)), ("lee", at(0), at(60))]),
            ([[login("dana", 0, seattle), login("dana", 60, portland)], 200, 100], [("dana", at(0), at(60))]),
            ([[]], []),
            Check("is the list you were given still the same after the call?", logins_after_call, True),
        ]),
    ])
