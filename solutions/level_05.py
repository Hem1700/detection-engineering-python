def normalise_user(raw):
    return raw.strip().lower()


def to_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def detect_mfa_fatigue(events, threshold=5, window=10):
    denied_minutes = []
    for event in events:
        if event["result"] == "denied":
            denied_minutes.append(event["minute"])
        elif event["result"] == "approved":
            recent = [m for m in denied_minutes if event["minute"] - m <= window]
            if len(recent) >= threshold:
                return True
    return False


def _denied(*minutes):
    return [{"minute": m, "result": "denied"} for m in minutes]


def _approved(minute):
    return [{"minute": minute, "result": "approved"}]


MY_CASES = [
    ([], False),
    (_denied(1, 2, 3, 4, 5) + _approved(6), True),       # exactly 5: catches > for >=
    (_denied(1, 2, 3, 4) + _approved(5), False),         # one below the threshold
    (_denied(0, 1, 2, 3, 4) + _approved(60), False),     # too old: catches no window
    (_denied(1, 2, 3, 4, 5), False),                     # never approved
    (_approved(1) + _denied(2, 3, 4, 5, 6), False),      # denials came afterwards
]
