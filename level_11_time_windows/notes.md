# Level 11: Time, sliding windows and classes

Level 7 used fixed blocks of time, which split an attack that crosses an edge. Here you build the
version used in production: real timestamps, sliding windows and a detector with memory.

## Dates and times: datetime

A `datetime` is a date and a time in one object. The numbers are year, month, day, hour, minute.

```python
from datetime import datetime, timezone

start = datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc)
later = datetime(2026, 1, 5, 10, 8, tzinfo=timezone.utc)
print(start.hour)                        # 10
print(later > start)                     # True
```

A later time is "bigger", so you can compare and sort datetimes like numbers.

## Lengths of time: timedelta

A `timedelta` is a length of time, such as 10 minutes. Subtracting two datetimes gives one.

```python
from datetime import datetime, timedelta, timezone

start = datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc)
later = datetime(2026, 1, 6, 10, 8, tzinfo=timezone.utc)
gap = later - start
print(gap)                               # 1 day, 0:08:00
print(gap > timedelta(minutes=10))       # True
print(gap.total_seconds())               # 86880.0
print(gap.seconds)                       # 480
print(abs(start - later) == gap)         # True
```

**Trap:** `.seconds` leaves out whole days. Use `.total_seconds()`, then divide by 60 for minutes or by
3600 for hours. `abs()` removes a minus sign.

## Timezones: keep everything in UTC

UTC is the world's reference time. An **offset** says how far a local clock is from UTC: `+02:00` is two
hours ahead. A **naive** datetime has no timezone, and an **aware** one does. Asking which of the two is
earlier crashes.

```python
from datetime import datetime, timezone

a = datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc)
b = datetime.fromisoformat("2026-01-05T12:00:00+02:00")
print(a == b)                            # True
print(b.hour)                            # 12
print(b.astimezone(timezone.utc).hour)   # 10
```

`a` and `b` are the same moment on two different clocks. `astimezone` converts from one clock to the other.

**Trap:** never compare timestamps as text. `"2026-01-05T12:00+02:00"` sorts after
`"2026-01-05T11:00+00:00"`, although it happened earlier.

## Reading a time from text

`datetime.fromisoformat` reads ISO text. Bad text raises a `ValueError`, which you can catch.

```python
from datetime import datetime, timezone

try:
    datetime.fromisoformat("soon")
except ValueError:
    print("not a time")                  # not a time

naive = datetime.fromisoformat("2026-01-05T10:00:00")
print(naive.tzinfo)                      # None
aware = naive.replace(tzinfo=timezone.utc)
print(aware.hour, aware.tzinfo)          # 10 UTC
print(isinstance("soon", str))           # True
print(isinstance(None, str))             # False
```

- `replace(tzinfo=...)` only puts a label on a naive time. The hour stays the same.
- `astimezone(...)` converts a time that already has a timezone. The hour can change.
- Python 3.9 doesn't understand a final `Z`, which means UTC. The text `+00:00` means the same, and Python
  can read that.
- `isinstance(x, str)` asks "is x text?". Use it to stop input that isn't text.

## Sliding window with two pointers

Question: what is the most events in any 10-minute span? Checking every pair is O(n²), which means that ten
times more events take a hundred times longer. Instead, sort once, then move two positions through the list.

```python
minutes = [0, 8, 9, 11, 12, 40]
start = 0
best = 0
for end in range(len(minutes)):
    while minutes[end] - minutes[start] > 10:
        start += 1                       # too old: move the left edge
    best = max(best, end - start + 1)
print(best)                              # 4
```

`end` looks at each event once. `start` moves right until everything between the two fits in the window.
Each position moves forward only, so this part is O(n). The sort makes the total O(n log n).

`sorted(items)` returns a new list. `items.sort()` changes the list you were given.

## deque: a queue that is fast at both ends

```python
from collections import deque

recent = deque([1, 2, 3])
recent.append(4)
print(recent[0])                         # 1
recent.popleft()                         # drop the oldest
print(list(recent), len(recent))         # [2, 3, 4] 3
```

`some_list.pop(0)` does the same job as `popleft`, but gets slow on long lists.

## Classes: a function with memory

A normal function forgets everything when it returns. A streaming detector sees one event at a time and must
remember earlier ones. A **class** bundles data with the functions that use it.

```python
class FailureCounter:
    def __init__(self, threshold):       # runs when the object is created
        self.threshold = threshold       # a setting
        self.counts = {}                 # the memory, empty at first

    def process(self, user):
        self.counts[user] = self.counts.get(user, 0) + 1
        return self.counts[user] >= self.threshold

counter = FailureCounter(threshold=2)
print(counter.process("dana"))           # False
print(counter.process("dana"))           # True
other = FailureCounter(threshold=2)
print(other.process("dana"))             # False
```

- A **class** is a design. An **object** is one thing made from it. `counter` and `other` are two objects.
- A function inside a class is called a **method**.
- `__init__` runs by itself when you write `FailureCounter(threshold=2)`. It returns nothing.
- `self` is this particular object. You write it first in every method, but you don't pass it yourself.
- What you store on `self` is still there at the next call. This memory is called **state**.

**Trap:** create the memory inside `__init__`, on `self`. A dictionary at the top of the class or the file is
shared by all objects.

```python
class Broken:
    seen = []                            # shared by every object

    def add(self, item):
        self.seen.append(item)

first, second = Broken(), Broken()
first.add("dana")
print(second.seen)                       # ['dana']
```

## One memory per IP

A `defaultdict(deque)` gives each new key its own empty deque. You can store tuples in it, to keep two facts
about each event together.

```python
from collections import defaultdict, deque

doors = defaultdict(deque)
doors["north"].append((1, "dana"))
doors["north"].append((3, "lee"))
doors["south"].append((4, "kim"))
print(doors["north"][0])                 # (1, 'dana')
print(doors["north"][0][0])              # 1
print(sorted({name for _, name in doors["north"]}))   # ['dana', 'lee']
```

`doors["north"][0]` is the oldest tuple, and another `[0]` gives its first part. The `{... for ...}` in the
last line builds a set, so every name is there once.

## Cooldown: quiet after an alert

Without a cooldown, one attack makes an alert for every event. Remember the time of the last alert, and
compare. An IP that never had an alert isn't in the dictionary yet, so check for that first.

```python
last_alert = {"a": 5}
print("a" in last_alert and 30 - last_alert["a"] < 60)   # True
print("b" in last_alert and 30 - last_alert["b"] < 60)   # False
```

Python stops at the first `False` in an `and`, so the second line doesn't crash.

## Previous item per user

To compare each item with the one before it, sort by time and keep the last item of each user in a
dictionary. `.get(user)` gives `None` for the first one.

```python
visits = [{"user": "dana", "day": 9}, {"user": "lee", "day": 4}, {"user": "dana", "day": 2}]
previous = {}
gaps = []
for visit in sorted(visits, key=lambda v: v["day"]):
    before = previous.get(visit["user"])
    if before is not None:
        gaps.append((visit["user"], visit["day"] - before["day"]))
    previous[visit["user"]] = visit
print(gaps)                              # [('dana', 7)]
```

## Speed without dividing

Speed is distance divided by time. If the time is 0, dividing crashes. "Distance / hours is above the limit"
is the same question as "distance is above limit * hours", and multiplying by 0 is safe.

```python
km, hours, limit = 700, 0, 900
print(km > limit * hours)                # True
hours = 1
print(km > limit * hours)                # False
```

## Production concerns to raise yourself

- **Late events:** logs can arrive minutes or hours late. Do you use event time or arrival time?
- **Memory:** state grows with every new IP. An attacker with many IPs can exhaust it, so expire it.
- **Cooldown:** without one, a single attack makes an alert per event.
- **Restarts:** memory is lost when the process restarts. Where do you keep the state?

## Check yourself

Answers are in `solutions/answers_advanced.md`.

### Q1: your detector uses arrival time, and one log source is delayed by 40 minutes. What breaks?

- A) Nothing, as each event is still counted exactly once
- B) Old events bunch together, giving false bursts
- C) The events are dropped, as they are out of order
- D) Only the alert's time is wrong, not the logic

### Q2: what is the main benefit of a cooldown per source?

- A) It lowers memory use, as less state is stored
- B) It improves recall, as more attacks are found
- C) One attack makes one alert, not hundreds
- D) It removes false positives from shared IPs

### Q3: the two-pointer window needs which condition?

- A) Events sorted by time, oldest to newest
- B) Events that all belong to a single user
- C) No two events with the same timestamp
- D) A window that is a whole number of minutes

## Interview questions

Answer these out loud after solving the problems. `solutions/answers_advanced.md` has notes on them.

- VPNs and mobile networks make impossible travel noisy. Which extra signals would you require?
- Your state is in memory. The process restarts in the middle of an attack. What happens?
- An attacker sends one failure from each of 100,000 IPs. What happens to your memory, and how do you
  protect it?

### Q4: design (5 minutes, spoken)

Your spray detector handles 50,000 events a second on 20 workers. How do you split the events so that
each worker still sees everything it needs? What goes wrong if one IP sends 40% of the traffic?
