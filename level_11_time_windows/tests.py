import time
from datetime import datetime, timedelta, timezone

T0 = datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc)


def at(minutes):
    return T0 + timedelta(minutes=minutes)


def run(lab, check):
    p = lab.parse_time
    check("time with Z", T0, p, "2026-01-05T10:00:00Z")
    check("time with an offset", T0, p, "2026-01-05T12:00:00+02:00")
    check("result is really in UTC", timedelta(0), lambda: p("2026-01-05T12:00:00+02:00").utcoffset())
    check("no timezone means UTC", T0, p, "2026-01-05T10:00:00")
    check("bad text", None, p, "yesterday")
    check("not text", None, p, None)

    w = lab.max_in_window
    check("window crosses a bucket edge", 4, w, [at(m) for m in (0, 8, 9, 11, 12, 40)], 10)
    check("unsorted input", 3, w, [at(m) for m in (30, 2, 1, 0)], 10)
    check("both edges included", 2, w, [at(0), at(10)], 10)
    check("no events", 0, w, [], 10)

    def fast():
        times = [T0 + timedelta(seconds=i) for i in range(60000)]
        begin = time.time()
        result = w(times, 500)
        return result == 30001 and time.time() - begin < 3
    check("60,000 events in under 3 seconds", True, fast)

    def feed(rows, **settings):
        detector = lab.SprayDetector(**settings)
        out = []
        for minute, user, ip, result in rows:
            alert = detector.process({"time": at(minute), "user": user, "src_ip": ip, "result": result})
            if alert is not None:
                out.append((minute, alert))
        return out
    burst = [(6 + i, f"u{i}", "a", "fail") for i in range(5)]
    check("spray across a bucket edge", [(10, {"src_ip": "a", "users": ["u0", "u1", "u2", "u3", "u4"],
          "time": at(10)})], feed, burst)
    check("same user 50 times", [], feed, [(1, "u0", "a", "fail")] * 50)
    check("successes ignored", [], feed, [(i, f"u{i}", "a", "ok") for i in range(6)])
    check("different IPs are separate", [], feed, [(i, f"u{i}", f"ip{i}", "fail") for i in range(6)])
    check("too slow", [], feed, [(i * 3, f"u{i}", "a", "fail") for i in range(8)])
    check("exactly the window still counts", 1, lambda: len(feed(
        [(0, "u0", "a", "fail")] + [(10, f"u{i}", "a", "fail") for i in range(1, 5)])))
    steady = [(i, f"u{i}", "a", "fail") for i in range(130)]
    check("cooldown: alerts at 4, 64 and 124", [4, 64, 124], lambda: [m for m, _ in feed(steady)])
    check("two detectors do not share state", [], lambda: feed(burst[:3]) + feed(burst[3:]))

    def login(user, minute, lat, lon):
        return {"user": user, "time": at(minute), "lat": lat, "lon": lon}
    seattle, london, portland = (47.6, -122.3), (51.5, -0.1), (45.5, -122.7)
    f = lab.impossible_travel
    check("Seattle to London in 1 hour", [("dana", at(0), at(60))], f,
          [login("dana", 60, *london), login("dana", 0, *seattle)])
    check("Seattle to London in 12 hours", [], f, [login("dana", 0, *seattle), login("dana", 720, *london)])
    check("nearby cities, same minute", [], f, [login("dana", 0, *seattle), login("dana", 0, *portland)])
    check("far apart at the same instant", [("dana", at(0), at(0))], f,
          [login("dana", 0, *seattle), login("dana", 0, *london)])
    check("users are not mixed", [], f, [login("dana", 0, *seattle), login("lee", 5, *london)])
