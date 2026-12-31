def _build(denied_minutes, approved_minute=None):
    events = [{"minute": m, "result": "denied"} for m in denied_minutes]
    if approved_minute is not None:
        events.append({"minute": approved_minute, "result": "approved"})
    return sorted(events, key=lambda e: e["minute"])


def _detector(needed=5, window=10, need_approval=True, only_before=True):
    """The correct rule by default. Changing a setting creates a bug."""
    def detect(events):
        denied = [i for i, e in enumerate(events) if e["result"] == "denied"]
        if not need_approval:
            return len(denied) >= needed
        for i, e in enumerate(events):
            if e["result"] != "approved":
                continue
            hits = [d for d in denied
                    if (d < i or not only_before)
                    and abs(e["minute"] - events[d]["minute"]) <= window]
            if len(hits) >= needed:
                return True
        return False
    return detect


def run(lab, check):
    check("normalise user", "dana", lab.normalise_user, "  Dana ")
    check("number as text", 14, lab.to_int, "14")
    check("bad number uses default", 0, lab.to_int, "n/a")
    check("None uses your default", -1, lab.to_int, None, -1)
    rule = lab.detect_mfa_fatigue
    check("5 denials then approval", True, rule, _build([1, 2, 3, 4, 5], 6))
    check("only 4 denials", False, rule, _build([1, 2, 3, 4], 5))
    check("denials never approved", False, rule, _build([1, 2, 3, 4, 5, 6]))
    check("exactly 10 minutes counts", True, rule, _build([0, 1, 2, 3, 4], 10))
    check("11 minutes is too old", False, rule, _build([0, 1, 2, 3, 4], 11))
    check("denials after approval", False, rule, _build([2, 3, 4, 5, 6], 1))
    check("custom threshold", True, rule, _build([1, 2, 3], 4), 3)
    check("empty input", False, rule, [])

    print("\nPart 2: your own tests")
    correct = _detector()
    wrong = [case for case in lab.MY_CASES if correct(case[0]) != case[1]]
    check("your expected answers are right", [], lambda: wrong)
    bugs = {
        "uses > instead of >=": _detector(needed=6),
        "ignores the time window": _detector(window=10**9),
        "fires without an approval": _detector(need_approval=False),
        "counts denials after the approval": _detector(only_before=False),
    }
    for name, buggy in bugs.items():
        check(f"your tests catch: {name}", True,
              lambda b=buggy: any(b(ev) != want for ev, want in lab.MY_CASES))
