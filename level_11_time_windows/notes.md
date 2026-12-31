# Level 11: Time, sliding windows and streaming state

Level 7 used fixed buckets, which split an attack that crosses an edge. Here you build the
version used in production: real timestamps, sliding windows and a detector with memory.

## Timezones: keep everything in UTC

A **naive** datetime has no timezone, and an **aware** one does. Comparing the two crashes.

```python
from datetime import datetime, timedelta, timezone

a = datetime(2026, 1, 5, 10, 0, tzinfo=timezone.utc)
b = datetime.fromisoformat("2026-01-05T12:00:00+02:00")
print(a == b)                            # True
print(b.astimezone(timezone.utc).hour)   # 10
```

**Trap:** never compare timestamps as text. `"2026-01-05T12:00+02:00"` sorts after
`"2026-01-05T11:00+00:00"`, although it happened earlier.

## Sliding window with two pointers

Question: what is the most events in any 10-minute span? Checking every pair is O(n²). Instead,
sort once, then move two positions through the list.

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

Each position moves forward only, so this part is O(n). The sort makes the total O(n log n).

## deque: a queue that is fast at both ends

```python
from collections import deque

recent = deque([1, 2, 3])
recent.append(4)
recent.popleft()                         # drop the oldest
print(list(recent))                      # [2, 3, 4]
```

`some_list.pop(0)` does the same job but gets slow on long lists.

## Classes: a function with memory

A streaming detector sees one event at a time and must remember earlier ones. A **class** bundles
data with the functions that use it. `self` is this particular object.

```python
class FailureCounter:
    def __init__(self, threshold):       # runs when the object is created
        self.threshold = threshold
        self.counts = {}

    def process(self, user):
        self.counts[user] = self.counts.get(user, 0) + 1
        return self.counts[user] >= self.threshold

counter = FailureCounter(threshold=2)
print(counter.process("dana"))           # False
print(counter.process("dana"))           # True
```

## Production concerns to raise yourself

- **Late events:** logs can arrive minutes or hours late. Do you use event time or arrival time?
- **Memory:** state grows with every new IP. An attacker with many IPs can exhaust it, so expire it.
- **Cooldown:** without one, a single attack makes an alert per event.
- **Restarts:** memory is lost when the process restarts. Where do you keep the state?
