"""
Level 20: The Final Loop, Round 1 (Coding)

Read notes.md first. Two problems here are full interview questions: Problem A (number 4) and
Problem B (number 8). The smaller problems before each one practise the parts you need for it.

    python3 level_20_final_loop/problems.py       run, and stop at the first unsolved problem
    python3 level_20_final_loop/problems.py 3     run only problem 3

For the timed mock loop, solve only 4 and 8, with 30 minutes for each. See mock_loop.md.
Use only Python's standard library.

Problems 2, 3 and 4 use events of a payment company. A payout is money sent to a customer's bank
account. A withdrawal is a customer moving money out. There are three types of event:

    {"id": 1, "time": 100, "account": "A", "type": "login", "device": "dev-9", "new_device": True}
    {"id": 2, "time": 108, "account": "A", "type": "payout_changed", "payout": "P7"}
    {"id": 3, "time": 112, "account": "A", "type": "withdrawal", "payout": "P7", "amount": 900}

    id          a number that is different for every event. A repeated event has the same id
    time        when it happened, in whole minutes
    account     the customer
    device      the phone or computer
    new_device  True if this customer never used the device before
    payout      the ID of the bank account that receives the money
    amount      how much money

Problems 6 and 8 use records from CloudTrail, the activity log of the AWS cloud. One record is one
call by one access key. An access key is an ID and a secret that let a program use AWS. The log
shows only the ID.

    {"eventID": "e1", "eventTime": "2026-03-02T10:01:00Z", "eventName": "AssumeRole",
     "userIdentity": {"accessKeyId": "AKIA-STOLEN"},
     "responseElements": {"credentials": {"accessKeyId": "ASIA-ADMIN"}}}

    eventID           the ID of the record. The same record can be delivered twice
    userIdentity      who made the call. The caller's key is the accessKeyId inside it
    responseElements  what AWS answered. It is None if AWS refused the call
"""


# =============================================================================
# 1. Which Events Came Too Late?                                          Easy
#
# Events travel over a network, so an old event can arrive after a newer one. We wait a little for
# late events, but not forever.
#
# You are given times, the time of each event in the order they ARRIVED, and lateness, how many
# minutes we are willing to wait.
#
#     - The clock is the highest time received so far, including the event that just arrived.
#     - The watermark is the clock minus lateness.
#     - An event is too late if its time is BELOW the watermark. Exactly at the watermark is fine.
#
# Return a list of the times that were too late, in the order they arrived.
# If there are none, return [].
#
# Example 1
#     Input:   times = [100, 112, 108, 125, 90], lateness = 10
#     Output:  [90]
#     Why:     after 125 the watermark is 115, and 90 is below it. 108 came when it was 102.
#
# Example 2
#     Input:   times = [100, 110, 100, 99], lateness = 10
#     Output:  [99]
#     Why:     the watermark is 100. The second 100 is exactly at it, and 99 is below it.
#
# Good to know
#     - The clock never moves back.
# =============================================================================
def dropped_times(times, lateness):
    return None  # Write your code here


# =============================================================================
# 2. Put Late Events in Order                                           Medium
#
# Now keep the events waiting, and release them in the right order.
#
# Write a class. EventBuffer(lateness) makes a new, empty buffer. It has:
#
#     add(event)   takes one event. Returns a list of the events that are released now, or []
#     flush()      releases every event that still waits, in the order below, and returns the list
#     dropped      how many events arrived too late. It starts at 0
#
# For every call to add, do these steps in this order:
#
#     1. Update the clock and the watermark, as in problem 1.
#     2. If the event's time is below the watermark, add 1 to dropped and return [].
#     3. If an event with the same id is waiting, ignore the new one and return []. Don't count it.
#     4. Otherwise keep the event. Then release every waiting event whose time is BELOW the
#        watermark. A released event no longer waits.
#
# Order of release: by time. In the same minute: "login", then "payout_changed", then "withdrawal".
# If the type is the same too, in the order they arrived.
#
# These examples show only id, time and type.
#
# Example 1
#     Input:   EventBuffer(10), then add (1, 100, "login"), (2, 105, "withdrawal"), (3, 112, "login")
#     Output:  add returns [], then [], then [event 1]
#     Why:     event 3 moves the watermark to 102. Only event 1 is below that.
#
# Example 2
#     Input:   EventBuffer(10), then add (1, 100, "withdrawal"), (2, 100, "login"), then flush()
#     Output:  flush returns [event 2, event 1]
#     Why:     in the same minute, a login comes before a withdrawal.
#
# Good to know
#     - See "A class that remembers" and "Sort by more than one thing" in notes.md.
# =============================================================================
class EventBuffer:
    def __init__(self, lateness):
        self.dropped = 0

    def add(self, event):
        return None  # Write your code here

    def flush(self):
        return None  # Write your code here


# =============================================================================
# 3. Find Stolen Accounts                                               Medium
#
# A thief signs in to a customer's account from a new device, changes the bank account that receives
# payouts, and then withdraws money to it.
#
# You are given events, already in the right order, and window, a number of minutes.
# Return a list of alerts, in the order of the withdrawals. If there are none, return [].
#
# Alert on a withdrawal if the SAME account had both of these before it in the list:
#
#     - A payout change to the same payout. If there are several, use the latest one.
#     - Before that change, a login with new_device True. If there are several, use the latest one
#       before the change.
#
# From that login to the withdrawal there are at most window minutes. Exactly window counts.
# Each payout change can lead to one alert at most.
# A login with new_device False is ignored. It doesn't cancel an earlier login from a new device.
#
# An alert has these keys: "account", "device", "payout", "amount" and "time". The device comes from
# the login. The others come from the withdrawal.
#
# Example 1
#     Input:   events = the three events at the top of this file, window = 60
#     Output:  [{"account": "A", "device": "dev-9", "payout": "P7", "amount": 900, "time": 112}]
#     Why:     new device, then a change to P7, then a withdrawal to P7, all within 12 minutes.
#
# Example 2
#     Input:   the same events, window = 11
#     Output:  []
#     Why:     there are 12 minutes from the login to the withdrawal.
# =============================================================================
def find_takeovers(events, window):
    return None  # Write your code here


# =============================================================================
# 4. Problem A: Payout Takeover With Late Events                          Hard
#
# Find the thief of problem 3 while events arrive OUT OF ORDER and sometimes TWICE.
#
# Write a class. TakeoverDetector(window, lateness) makes a new detector. It has:
#
#     process(event)   takes one event. Returns a list of the alerts that became certain now, or []
#     flush()          judges every event that still waits, in the order of step 4, and returns a list
#                      of the alerts, or []
#     dropped          how many events arrived too late. It starts at 0
#
# To judge an event means to look at it with the rule below. For every call to process:
#
#     1. The clock is the highest time received so far, including this event. The watermark is the
#        clock minus lateness.
#     2. If the event's time is below the watermark, drop it and add 1 to dropped. This is also true
#        for a repeat of an old event.
#     3. If its id is already waiting, ignore it. Don't count it.
#     4. Otherwise keep it waiting. Then judge every waiting event whose time is BELOW the watermark,
#        oldest first. In the same minute: logins, then payout changes, then withdrawals. If the type
#        is the same too, in the order they arrived.
#
# The rule. Alert on a withdrawal if the same account had:
#
#     - a payout change to the SAME payout, earlier or in the same minute. Use the latest one
#     - before that change or in the same minute, a login with new_device True. Use the latest one
#     - at most window minutes from that login to the withdrawal. Exactly window counts
#
# "Earlier" is about the time field, never about the order of arrival. A login after the change
# doesn't count for that change. A login with new_device False is ignored. Each payout change leads
# to one alert at most. After a second change to the same payout, there can be a second alert.
#
# An alert has these keys: "account", "device", "payout", "amount" and "time". The device comes from
# the login. The others come from the withdrawal.
#
# Memory must not grow forever: forget data that can no longer lead to an alert.
#
# Example 1
#     d = TakeoverDetector(window=60, lateness=10)
#
#     process arrives in this order (all fields as at the top of this file)        returns
#       id 1  time 100  account A  login from dev-9, new_device True               []
#       id 3  time 112  account A  withdrawal to P7, amount 900                    []
#       id 2  time 108  account A  payout_changed to P7                            []
#       id 2  time 108  the same event again                                       []
#       id 4  time 125  account B  login from dev-1, new_device False              [the alert]
#       id 5  time  90  account B  payout_changed to P2                            []
#
#     the alert: {"account": "A", "device": "dev-9", "payout": "P7", "amount": 900, "time": 112}
#     Then d.dropped is 1, and d.flush() returns [].
#     Why:     event 4 moves the watermark to 115, so events 1, 2 and 3 are judged, in time order.
#              Event 5 is too late.
#
# Example 2
#     d = TakeoverDetector(window=60, lateness=10)
#
#       id 1  time  0   account A  login from dev-9, new_device True
#       id 2  time  5   account A  payout_changed to P7
#       id 3  time  8   account A  withdrawal to P1, amount 50
#       id 4  time 60   account A  withdrawal to P7, amount 400
#       id 5  time 60   account A  withdrawal to P7, amount 400
#
#     After these, d.flush() returns
#     [{"account": "A", "device": "dev-9", "payout": "P7", "amount": 400, "time": 60}]
#     Why:     event 3 goes to another bank account. Event 4 is exactly 60 minutes after the login.
#              Event 5 belongs to a payout change that already gave an alert.
#
# Good to know
#     - You may reuse your code from problems 2 and 3, but you don't have to.
#     - After solving it, answer the follow-up questions at the end of notes.md.
# =============================================================================
class TakeoverDetector:
    def __init__(self, window, lateness):
        self.dropped = 0

    def process(self, event):
        return None  # Write your code here

    def flush(self):
        return None  # Write your code here


# =============================================================================
# 5. Read a Nested Field                                                  Easy
#
# In real logs, a dictionary inside a dictionary is often missing or None.
#
# You are given record, a dictionary, and path, a list of names.
# Follow the names one by one, each time one level deeper, and return the value at the end.
# If a name is missing, or a value on the way isn't a dictionary, return None. Never crash.
#
# Example 1
#     Input:   record = {"userIdentity": {"accessKeyId": "AKIA-1"}},
#              path = ["userIdentity", "accessKeyId"]
#     Output:  "AKIA-1"
#     Why:     it is the accessKeyId inside the userIdentity.
#
# Example 2
#     Input:   record = {"userIdentity": None}, path = ["userIdentity", "accessKeyId"]
#     Output:  None
#     Why:     there is nothing inside None.
# =============================================================================
def get_nested(record, path):
    return None  # Write your code here


# =============================================================================
# 6. Which New Key Did This Call Create?                                  Easy
#
# Some AWS calls give the caller a new access key. A thief uses them to get more keys.
#
# You are given record, one CloudTrail record. Return the ID of the new key:
#
#     eventName                                             where the new key ID is
#     "AssumeRole", "GetSessionToken", "GetFederationToken" responseElements, credentials, accessKeyId
#     "CreateAccessKey"                                     responseElements, accessKey, accessKeyId
#
# Return None for any other eventName. Any field can be missing or None. Then return None too.
#
# Example 1
#     Input:   record = {"eventName": "CreateAccessKey",
#                        "responseElements": {"accessKey": {"accessKeyId": "AKIA-2"}}}
#     Output:  "AKIA-2"
#     Why:     for CreateAccessKey, the new key is inside accessKey.
#
# Example 2
#     Input:   record = {"eventName": "AssumeRole", "errorCode": "AccessDenied",
#                        "responseElements": None}
#     Output:  None
#     Why:     AWS refused the call, so there is no new key.
#
# Good to know
#     - AssumeRole borrows the permissions of a role. It returns a key that works for a short time.
#       CreateAccessKey makes a key that works until somebody turns it off.
#     - Your function from problem 5 can help here.
# =============================================================================
def created_key(record):
    return None  # Write your code here


# =============================================================================
# 7. Follow the Keys                                                    Medium
#
# One key can create other keys, and those can create more. It is like a family tree.
#
# You are given links, a list of (old key, new key) tuples in ANY order, and start, one key.
# Return a dictionary: each key that you can reach from start -> its path. The path is the list of
# keys from start to that key. The start itself is always in the result, with the path [start].
#
# Bad data can contain a loop, such as A -> B -> A. Your function must still end. If a key can be
# reached in more than one way, use the shortest path.
#
# Example 1
#     Input:   links = [("B", "C"), ("A", "B"), ("X", "Y")], start = "A"
#     Output:  {"A": ["A"], "B": ["A", "B"], "C": ["A", "B", "C"]}
#     Why:     A created B, and B created C. Nothing leads from A to X or Y.
#
# Example 2
#     Input:   links = [("A", "B"), ("B", "A")], start = "A"
#     Output:  {"A": ["A"], "B": ["A", "B"]}
#     Why:     A was reached already, so it keeps its path.
#
# Good to know
#     - The order of the keys inside the dictionary doesn't matter.
#     - See "Follow links with a to-do list" in notes.md.
# =============================================================================
def key_paths(links, start):
    return None  # Write your code here


# =============================================================================
# 8. Problem B: How Far Did the Stolen Key Reach?                         Hard
#
# An AWS access key was stolen. The thief may have used it to create more keys, and used those to
# create still more. Find every key that came from it, and everything that was done with them.
#
# You are given:
#
#     events       a list of CloudTrail records, in ANY order
#     stolen_key   the ID of the stolen key
#     since        the time from which the thief had the key, such as "2026-03-02T10:00:00Z"
#
# Return {"credentials": {...}, "events": [...]}.
#
#     "credentials"  each reached key -> its path, as in problem 7. The stolen key is always there.
#                    Problem 6 shows which calls create a key.
#     "events"       the eventID of every call made by those keys, sorted by time, then by eventID
#
# Rules:
#
#     - Ignore everything the stolen key did before since, including keys it created then. A call
#       exactly at since counts. This rule is only about the stolen key itself.
#     - A refused call creates no key, but it is still a call, so its eventID is in "events".
#     - The call that creates a key belongs to the key that made the call.
#     - A repeated eventID counts once.
#     - Any field can be missing or None. Skip a record without a caller key, without an eventID or
#       without a valid eventTime. Valid times look like since.
#     - Times are exact to one second only. A key can be created and used in the same second, and
#       the records of that second can be in any order. This must not change your result.
#
# The examples write a record as (eventID, time, caller key, eventName -> new key). All are on
# 2026-03-02. since is "2026-03-02T10:00:00Z", and stolen_key is "AKIA-STOLEN".
#
# Example 1
#     Input:   events = [("e5", 10:09:00, "AKIA-BACKUP", ListUsers),
#                        ("e1", 09:00:00, "AKIA-STOLEN", AssumeRole -> "ASIA-OLD"),
#                        ("e3", 10:05:00, "ASIA-ADMIN",  CreateAccessKey -> "AKIA-BACKUP"),
#                        ("e2", 10:01:00, "AKIA-STOLEN", AssumeRole -> "ASIA-ADMIN"),
#                        ("e4", 10:06:00, "AKIA-OTHER",  ListBuckets),
#                        ("e6", 09:30:00, "ASIA-OLD",    ListBuckets)]
#     Output:  {"credentials": {"AKIA-STOLEN": ["AKIA-STOLEN"],
#                               "ASIA-ADMIN": ["AKIA-STOLEN", "ASIA-ADMIN"],
#                               "AKIA-BACKUP": ["AKIA-STOLEN", "ASIA-ADMIN", "AKIA-BACKUP"]},
#               "events": ["e2", "e3", "e5"]}
#     Why:     e1 was before since, so ASIA-OLD doesn't count. AKIA-OTHER was never reached.
#
# Example 2
#     Input:   events = [("e1", 10:00:00, "AKIA-STOLEN", AssumeRole, refused by AWS),
#                        the same record again,
#                        {"eventID": "e2"}]
#     Output:  {"credentials": {"AKIA-STOLEN": ["AKIA-STOLEN"]}, "events": ["e1"]}
#     Why:     the refused call counts once and creates nothing. The last record has no caller key.
#
# Good to know
#     - You may use your functions from problems 5, 6 and 7. Then solve those first.
#     - The key IDs are shortened, so that they are easy to read. Real ones are longer.
#     - After solving it, answer the follow-up questions at the end of notes.md.
# =============================================================================
def blast_radius(events, stolen_key, since):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import sys
    import tracemalloc
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    # Problems 1 to 4
    def login(number, time, device="dev-9", new=True, account="A"):
        return {"id": number, "time": time, "account": account, "type": "login", "device": device,
                "new_device": new}

    def change(number, time, payout="P7", account="A"):
        return {"id": number, "time": time, "account": account, "type": "payout_changed", "payout": payout}

    def money(number, time, payout="P7", amount=900, account="A"):
        return {"id": number, "time": time, "account": account, "type": "withdrawal", "payout": payout,
                "amount": amount}

    def alert(time, amount=900, device="dev-9", payout="P7", account="A"):
        return {"account": account, "device": device, "payout": payout, "amount": amount, "time": time}

    def buffer_ids(lateness, events):
        """Return the ids that each add released, then the ids from flush, then dropped."""
        buffer = EventBuffer(lateness)
        steps = [[event["id"] for event in buffer.add(event)] for event in events]
        return {"add": steps, "flush": [event["id"] for event in buffer.flush()], "dropped": buffer.dropped}

    def flush_twice():
        buffer = EventBuffer(10)
        buffer.add(login(1, 100))
        return [[event["id"] for event in buffer.flush()] for _ in range(2)]

    def detect(events, window=60, lateness=10):
        detector = TakeoverDetector(window, lateness)
        steps = [detector.process(event) for event in events]
        return {"process": steps, "flush": detector.flush(), "dropped": detector.dropped}

    def all_alerts(events, window=60, lateness=10):
        detector = TakeoverDetector(window, lateness)
        return [found for event in events for found in detector.process(event)] + detector.flush()

    def memory_stays_small():
        """One attacked account a minute. Compare the memory after 3,000 and after 15,000 accounts."""
        detector = TakeoverDetector(60, 10)
        tracemalloc.start()
        try:
            sizes = []
            for minute in range(15000):
                name = f"customer-{minute}"
                detector.process(login(f"a{minute}", minute, account=name))
                detector.process(change(f"b{minute}", minute, account=name))
                detector.process(money(f"c{minute}", minute, account=name))
                if minute in (2999, 14999):
                    sizes.append(tracemalloc.get_traced_memory()[0])
        finally:
            tracemalloc.stop()
        return sizes[1] - sizes[0] < 300000

    attack = [login(1, 100), change(2, 108), money(3, 112)]
    example_a1 = [login(1, 100), money(3, 112), change(2, 108), change(2, 108),
                  login(4, 125, "dev-1", False, "B"), change(5, 90, "P2", "B")]
    example_a2 = [login(1, 0), change(2, 5), money(3, 8, "P1", 50), money(4, 60, amount=400),
                  money(5, 60, amount=400)]
    nobody = [change(1, 10), login(2, 11), money(3, 12),
              login(4, 10, new=False, account="B"), change(5, 11, account="B"), money(6, 12, account="B"),
              login(7, 10, account="C"), change(8, 11, account="D"), money(9, 12, account="D")]

    # Problems 5 to 8
    STOLEN, SINCE = "AKIA-STOLEN", "2026-03-02T10:00:00Z"

    def record(event_id, time, key, name="ListUsers", new_key=None):
        response = None
        if new_key and name == "CreateAccessKey":
            response = {"accessKey": {"accessKeyId": new_key}}
        elif new_key:
            response = {"credentials": {"accessKeyId": new_key}}
        return {"eventID": event_id, "eventTime": f"2026-03-02T{time}Z", "eventName": name,
                "userIdentity": {"accessKeyId": key}, "responseElements": response}

    example_b1 = [
        record("e5", "10:09:00", "AKIA-BACKUP"),
        record("e1", "09:00:00", STOLEN, "AssumeRole", "ASIA-OLD"),
        record("e3", "10:05:00", "ASIA-ADMIN", "CreateAccessKey", "AKIA-BACKUP"),
        record("e2", "10:01:00", STOLEN, "AssumeRole", "ASIA-ADMIN"),
        record("e4", "10:06:00", "AKIA-OTHER", "ListBuckets"),
        record("e6", "09:30:00", "ASIA-OLD", "ListBuckets"),
    ]
    denied = {**record("e1", "10:00:00", STOLEN, "AssumeRole"), "errorCode": "AccessDenied"}
    same_second = [
        record("a", "10:00:05", "AKIA-2"),
        record("b", "10:00:05", "ASIA-1", "CreateAccessKey", "AKIA-2"),
        record("c", "10:00:05", STOLEN, "GetSessionToken", "ASIA-1"),
    ]
    broken = [
        {**record("x1", "10:01:00", STOLEN), "userIdentity": None},
        {**record("x2", "10:01:00", STOLEN), "eventTime": None},
        {**record("x3", "10:01:00", STOLEN), "eventTime": "yesterday"},
        {**record(None, "10:01:00", STOLEN)},
        {"eventID": "ok", "eventTime": "2026-03-02T10:02:00Z", "userIdentity": {"accessKeyId": STOLEN}},
    ]
    only_stolen = {STOLEN: [STOLEN]}

    main([
        ("Which Events Came Too Late?", "dropped_times", [
            ([[100, 112, 108, 125, 90], 10], [90]),
            ([[100, 110, 100, 99], 10], [99]),
            ([[50, 20, 45, 30], 0], [20, 45, 30]),
            ([[5, 6, 7], 10], []),
            ([[], 10], []),
        ]),
        ("Put Late Events in Order", "EventBuffer", [
            Check("example 1: the ids released by each add, by flush at the end, and dropped",
                  lambda: buffer_ids(10, [login(1, 100), money(2, 105), login(3, 112)]),
                  {"add": [[], [], [1]], "flush": [2, 3], "dropped": 0}),
            Check("example 2: a withdrawal and then a login in the same minute, then flush",
                  lambda: buffer_ids(10, [money(1, 100), login(2, 100)]),
                  {"add": [[], []], "flush": [2, 1], "dropped": 0}),
            Check("minute 110, then 100 (exactly at the watermark: it waits), then 99 (too late)",
                  lambda: buffer_ids(10, [login(1, 110), login(2, 100), login(3, 99)]),
                  {"add": [[], [], []], "flush": [2, 1], "dropped": 1}),
            Check("a repeat of a waiting event is ignored, and a repeat of an old event is counted",
                  lambda: buffer_ids(10, [login(1, 100), login(1, 100), login(2, 120), login(1, 100)]),
                  {"add": [[], [], [1], []], "flush": [2], "dropped": 1}),
            Check("events 1 to 4 arrive mixed up, and event 5 releases them all at once",
                  lambda: buffer_ids(10, [money(4, 101), money(2, 100), change(1, 100), money(3, 100),
                                          login(5, 150)]),
                  {"add": [[], [], [], [], [1, 2, 3, 4]], "flush": [5], "dropped": 0}),
            Check("flush twice: the second time nothing waits", flush_twice, [[1], []]),
        ]),
        ("Find Stolen Accounts", "find_takeovers", [
            ([attack, 60], [alert(112)]),
            ([attack, 11], []),
            ([attack, 12], [alert(112)]),
            ([nobody, 60], []),
            ([[login(1, 0, "dev-1"), login(2, 10, "dev-2"), login(3, 12, "dev-3", False), change(4, 20),
               login(5, 30, "dev-4"), money(6, 65)], 60], [alert(65, device="dev-2")]),
            ([[login(1, 0), change(2, 1), money(3, 2, "P1"), money(4, 3), money(5, 4), change(6, 5),
               money(7, 6)], 60], [alert(3), alert(6)]),
            ([[], 60], []),
        ]),
        ("Problem A: Payout Takeover With Late Events", "TakeoverDetector", [
            Check("example 1: what each process returns, then flush, then dropped",
                  lambda: detect(example_a1),
                  {"process": [[], [], [], [], [alert(112)], []], "flush": [], "dropped": 1}),
            Check("example 2: what each process returns, then flush, then dropped",
                  lambda: detect(example_a2),
                  {"process": [[], [], [], [], []], "flush": [alert(60, 400)], "dropped": 0}),
            Check("a withdrawal 61 minutes after the login, with a window of 60",
                  lambda: all_alerts([login(1, 0), change(2, 5), money(3, 61)]), []),
            Check("no alert: A's login is after the change, B's device is known, C's login isn't D's",
                  lambda: all_alerts(nobody), []),
            Check("login, change and withdrawal in the same minute, arriving in the wrong order",
                  lambda: all_alerts([money(3, 7), change(2, 7), login(1, 7)]), [alert(7)]),
            Check("the same payout is changed twice, and after each change there are withdrawals",
                  lambda: all_alerts([login(1, 0), change(2, 1), money(3, 2), money(4, 3), change(5, 4),
                                      money(6, 5)]), [alert(2), alert(5)]),
            Check("a withdrawal at 105 waits, because the watermark is exactly 105. Then its change at 105 "
                  "arrives, twice, and a change at 99 that is too late",
                  lambda: detect([login(1, 100), money(3, 105), login(5, 115, account="B"), change(2, 105),
                                  change(2, 105), change(4, 99)]),
                  {"process": [[], [], [], [], [], []], "flush": [alert(105)], "dropped": 1}),
            Check("15,000 accounts, one a minute: old accounts are forgotten (True = memory stays small)",
                  memory_stays_small, True),
        ]),
        ("Read a Nested Field", "get_nested", [
            ([{"userIdentity": {"accessKeyId": "AKIA-1"}}, ["userIdentity", "accessKeyId"]], "AKIA-1"),
            ([{"userIdentity": None}, ["userIdentity", "accessKeyId"]], None),
            ([{}, ["userIdentity", "accessKeyId"]], None),
            ([{"a": "text"}, ["a", "b", "c"]], None),
            ([{"a": {"b": {"c": 0}}}, ["a", "b", "c"]], 0),
        ]),
        ("Which New Key Did This Call Create?", "created_key", [
            ([{"eventName": "CreateAccessKey", "responseElements": {"accessKey": {"accessKeyId": "AKIA-2"}}}],
             "AKIA-2"),
            ([{"eventName": "AssumeRole", "errorCode": "AccessDenied", "responseElements": None}], None),
            ([record("e1", "10:00:00", "AKIA-1", "AssumeRole", "ASIA-1")], "ASIA-1"),
            ([record("e1", "10:00:00", "AKIA-1", "GetSessionToken", "ASIA-2")], "ASIA-2"),
            ([record("e1", "10:00:00", "AKIA-1", "GetFederationToken", "ASIA-3")], "ASIA-3"),
            ([record("e1", "10:00:00", "AKIA-1", "ListUsers", "ASIA-4")], None),
            ([{}], None),
        ]),
        ("Follow the Keys", "key_paths", [
            ([[("B", "C"), ("A", "B"), ("X", "Y")], "A"],
             {"A": ["A"], "B": ["A", "B"], "C": ["A", "B", "C"]}),
            ([[("A", "B"), ("B", "A")], "A"], {"A": ["A"], "B": ["A", "B"]}),
            ([[], "A"], {"A": ["A"]}),
            ([[("C", "D"), ("A", "B"), ("B", "C"), ("A", "D")], "A"],
             {"A": ["A"], "B": ["A", "B"], "D": ["A", "D"], "C": ["A", "B", "C"]}),
            ([[("A", "B"), ("B", "C")], "B"], {"B": ["B"], "C": ["B", "C"]}),
            ([[("A", "B"), ("A", "E"), ("A", "F"), ("B", "C"), ("F", "G"), ("C", "D"), ("G", "D"),
               ("E", "D")], "A"],
             {"A": ["A"], "B": ["A", "B"], "C": ["A", "B", "C"], "D": ["A", "E", "D"], "E": ["A", "E"],
              "F": ["A", "F"], "G": ["A", "F", "G"]}),
        ]),
        ("Problem B: How Far Did the Stolen Key Reach?", "blast_radius", [
            ([example_b1, STOLEN, SINCE],
             {"credentials": {STOLEN: [STOLEN], "ASIA-ADMIN": [STOLEN, "ASIA-ADMIN"],
                              "AKIA-BACKUP": [STOLEN, "ASIA-ADMIN", "AKIA-BACKUP"]},
              "events": ["e2", "e3", "e5"]}),
            ([[denied, denied, {"eventID": "e2"}], STOLEN, SINCE],
             {"credentials": only_stolen, "events": ["e1"]}),
            ([same_second, STOLEN, SINCE],
             {"credentials": {STOLEN: [STOLEN], "ASIA-1": [STOLEN, "ASIA-1"],
                              "AKIA-2": [STOLEN, "ASIA-1", "AKIA-2"]},
              "events": ["a", "b", "c"]}),
            ([broken, STOLEN, SINCE], {"credentials": only_stolen, "events": ["ok"]}),
            ([[record("b", "10:00:02", STOLEN), record("c", "10:00:01", STOLEN),
               record("a", "10:00:02", STOLEN), record("d", "09:59:59", STOLEN)], STOLEN, SINCE],
             {"credentials": only_stolen, "events": ["c", "a", "b"]}),
            ([[], STOLEN, SINCE], {"credentials": only_stolen, "events": []}),
        ]),
    ])
