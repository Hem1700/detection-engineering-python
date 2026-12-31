# Lab 5: MFA fatigue.
# See "Your data" in lab.md for sample inputs and the result of each function.
# An event looks like {"minute": 3, "result": "denied"} or {"minute": 9, "result": "approved"}.
# "minute" is a whole number. Events belong to one user and are sorted oldest first.


def normalise_user(raw):
    """Return the name without outer spaces and in lower case. " Dana " becomes "dana".
    Hint: text has .strip() and .lower()"""
    return raw.strip().lower()



def to_int(value, default=0):
    """Return value as an int, or default when it cannot be converted."""
    try:
        return int(value)
    except (TypeError , ValueError):
        return default


def detect_mfa_fatigue(events, threshold=5, window=10):
    """True if any "approved" event has at least `threshold` "denied" events before it,
    each no more than `window` minutes earlier (exactly `window` minutes still counts)."""
    denied = []
    for event in events:
        if event["result"] == "denied":
            denied.append(event["minute"])
        elif event["result"] == "approved":
            count =0
            for minute in denied:
                if event["minute"]-minute <= window:
                    count +=1
            if count >=threshold:
                return True
    return False
                


# Part 2: add tests as (events, expected) pairs. They use threshold=5 and window=10.
FIVE_DENIED = [
    {"minute": 1, "result": "denied"},
    {"minute": 2, "result": "denied"},
    {"minute": 3, "result": "denied"},
    {"minute": 4, "result": "denied"},
    {"minute": 5, "result": "denied"},
]

MY_CASES = [
    # no events at all
    ([], False),
    # exactly 5 denials, then an approval: catches > typed instead of >=
    (FIVE_DENIED + [{"minute": 6, "result": "approved"}], True),
    # the approval comes an hour later: catches a missing time window
    (FIVE_DENIED + [{"minute": 60, "result": "approved"}], False),
    # nobody approved: catches a rule that fires on denials alone
    (FIVE_DENIED, False),
    # the approval came first: catches a rule that counts later denials
    ([{"minute": 0, "result": "approved"}] + FIVE_DENIED, False),
]
