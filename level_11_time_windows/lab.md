# Lab 11: streaming spray detector and impossible travel

Target time: 90 minutes. Run `python3 check.py 11`.

**`SprayDetector.process(event)`** receives events in time order, one at a time:

1. Ignore anything whose `result` is not `fail`.
2. Per `src_ip`, keep only failures from the last `window_minutes` (exactly that old still counts).
3. When the number of **different** users reaches `min_users`, return
   `{"src_ip": ..., "users": [sorted names], "time": event time}`.
4. After alerting on an IP, stay quiet for it until at least `cooldown_minutes` have passed since
   that alert. Keep recording failures meanwhile.
5. Otherwise return `None`.

**`impossible_travel`** compares each login with the same user's previous one. Report the pair when the
distance is at least `min_km` **and** the speed needed is above `max_kmh`. Two far-apart logins at the
same instant count as impossible.

## Your data

Times are `datetime` objects, not text:

```python
from datetime import datetime, timezone

def at(minute):
    return datetime(2026, 1, 5, 10, minute, tzinfo=timezone.utc)

event = {"time": at(0), "user": "dana", "src_ip": "1.1.1.1", "result": "fail"}

logins = [
    {"user": "dana", "time": at(0),  "lat": 47.6, "lon": -122.3},    # Seattle
    {"user": "dana", "time": at(50), "lat": 51.5, "lon": -0.1},      # London
]

detector = SprayDetector(min_users=2)
```

What your functions should return for this data:

```python
parse_time("2026-01-05T12:00:00+02:00")   # datetime.datetime(2026, 1, 5, 10, 0, tzinfo=datetime.timezone.utc)
max_in_window([at(0), at(8), at(9), at(30)], 10)   # 3
detector.process(event)   # None
detector.process({**event, "user": "lee"})
# {'src_ip': '1.1.1.1', 'users': ['dana', 'lee'], 'time': datetime.datetime(2026, 1, 5, 10, 0, tzinfo=datetime.timezone.utc)}
len(impossible_travel(logins))   # 1
```

- `detector.process` is called once per event. It returns `None` until the attack is clear.

## Write-up

- VPNs and mobile networks make impossible travel noisy. Which extra signals would you require?
- Your state is in memory. The process restarts in the middle of an attack. What happens?
- An attacker sends one failure from each of 100,000 IPs. What happens to your memory, and how do you
  protect it?
