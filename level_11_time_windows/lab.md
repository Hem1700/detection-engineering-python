# Lab 11: streaming spray detector and impossible travel

Target time: 90 minutes. Run `python3 check.py 11`.

## The goal

You build two detections that depend on time. The first spots a **password spray**: one IP address
failing to log in as many different users within a few minutes. The second spots **impossible travel**:
one user logging in from two places that are too far apart for the time between the logins. Security teams
want both because they are common signs of stolen or guessed passwords.

## Words you need

| Word | Meaning |
|---|---|
| `datetime` | Python's type for a date and time. You can compare two of them and subtract one from another. |
| `timedelta` | Python's type for a length of time, such as 10 minutes. Subtracting two datetimes gives one. |
| ISO text | A standard way to write a time as text: `2026-01-05T10:00:00Z` |
| UTC | The world's reference time. Logs are easiest to compare when every time is in UTC. |
| `Z` | At the end of ISO text, it means "this time is in UTC" |
| Offset | How far a local time is from UTC. `+02:00` means two hours ahead of UTC. |
| Naive / aware | A naive datetime has no timezone. An aware one has a timezone. |
| Sliding window | A span of time, such as "any 10 minutes", that can begin at any moment |
| Inclusive | The limit itself counts. A 10-minute window includes an event exactly 10 minutes old. |
| `src_ip` | Source IP: the address the login came from |
| Password spray | Trying a few passwords against many different users |
| Streaming | Events arrive one at a time, and you decide after each one |
| Class / object | A class is a design for something that has memory. An object is one thing made from that design. |
| `self` | Inside a class, the object itself. What you store on `self` is remembered between calls. |
| State | What an object remembers between calls |
| Cooldown | A quiet time after an alert, so that one attack does not cause hundreds of alerts |
| `lat`, `lon` | Latitude and longitude: two numbers that give a position on Earth |
| `{**event, "user": "lee"}` | A copy of the dictionary `event` with `user` changed to `lee` |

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

In the examples below, `at(5)` means 10:05 UTC on 5 January 2026.

## Function by function

`distance_km` is already written for you. Do not change it.

### `parse_time`

**Job:** Turn a time written as text into a real `datetime` in UTC, like setting every clock in the
building to the same time.

**You get:**

- `text`: normally a string, such as `"2026-01-05T10:00:00Z"`. It can also be something else, such as `None`.

**You return:** an aware `datetime` in UTC. Return `None` when the input cannot be read as a time.

**Rules:**

1. Text that ends in `Z` is already in UTC.
2. Text with an offset, such as `+02:00`, must be converted. The result must show the UTC hour, and its own
   timezone must be UTC. Keeping the original offset is not enough.
3. Text with no timezone counts as UTC. The hour stays the same.
4. Text that is not a time gives `None`.
5. Input that is not text gives `None`.

**Examples:**

| Call | Result |
|---|---|
| `parse_time("2026-01-05T10:00:00Z")` | `at(0)` |
| `parse_time("2026-01-05T12:00:00+02:00")` | `at(0)` |
| `parse_time("2026-01-05T10:00:00")` | `at(0)` |
| `parse_time("yesterday")` | `None` |
| `parse_time(None)` | `None` |

**Watch out:**

- Your Python version (3.9) does not understand a final `Z` when it reads ISO text. You must deal with it.
- Bad input must never crash the function.

### `max_in_window`

**Job:** Find the busiest moment: the largest number of events that fit inside one window of time.

**You get:**

- `times`: a list of `datetime` objects in **any order**, such as `[at(30), at(2), at(1)]`
- `minutes`: the length of the window as a number, such as `10`

**You return:** a whole number (`int`). Return `0` for an empty list.

**Rules:**

1. The window can begin at any moment, not only at 10:00, 10:10 and so on.
2. Both edges are included. With `minutes` = 10, events at 10:00 and 10:10 fit in the same window.
3. The list may be unsorted.
4. An empty list gives `0`.
5. It must be fast: 60,000 times in under 3 seconds. Comparing every event with every other event is too
   slow. See "Sliding window with two pointers" in notes.md.

**Examples:**

| Call | Result |
|---|---|
| `max_in_window([at(0), at(8), at(9), at(11), at(12), at(40)], 10)` | `4` |
| `max_in_window([at(30), at(2), at(1), at(0)], 10)` | `3` |
| `max_in_window([at(0), at(10)], 10)` | `2` |
| `max_in_window([at(0), at(11)], 10)` | `1` |
| `max_in_window([], 10)` | `0` |

**Watch out:**

- In the first example the best window runs from minute 8 to minute 12. Fixed blocks of 10 minutes would
  split that group and miss it.

### `SprayDetector.__init__`

**Job:** Set up a new detector: store its settings and give it an empty memory. Python runs this
by itself when you write `SprayDetector(...)`.

**You get:** (all three are optional and already have default values)

- `min_users`: a number, default `5`. How many different users are needed for an alert.
- `window_minutes`: a number, default `10`. How far back failures count.
- `cooldown_minutes`: a number, default `60`. How long to stay quiet about an IP after an alert.

**You return:** nothing. You store things on `self`.

**Rules:**

1. Remember the three settings, because `process` needs them later.
2. Prepare a place to remember recent failures for each IP.
3. Prepare a place to remember when each IP last caused an alert.
4. Each detector has its own memory. Events given to one detector must never affect another one.

**Examples:**

| You write | `min_users` | `window_minutes` | `cooldown_minutes` |
|---|---|---|---|
| `SprayDetector()` | 5 | 10 | 60 |
| `SprayDetector(min_users=2)` | 2 | 10 | 60 |

**Watch out:**

- Memory stored outside `self`, for example at the top of the class or the file, is shared by all
  detectors. That breaks rule 4.

### `SprayDetector.process`

**Job:** Look at one new event and decide whether to raise an alert now, like a guard who remembers
who came to the door in the last few minutes.

**You get:**

- `event`: a dictionary with `time` (a `datetime`), `user` (text), `src_ip` (text) and `result`
  (text, `"fail"` or something else such as `"ok"`). `event` in "Your data" is one. Events arrive in time
  order, oldest first.

**You return:** a dictionary when there is an alert, otherwise `None`. The dictionary has exactly these keys:

| Key | Value |
|---|---|
| `src_ip` | the `src_ip` of this event |
| `users` | a sorted list of all the different users who failed from this IP inside the window |
| `time` | the `time` of this event, still a `datetime` |

**Rules:**

1. If `result` is not `"fail"`, return `None`. The event does not count towards anything.
2. Keep a separate memory for each `src_ip`. Failures from different IPs never add up.
3. Only failures inside the window count. The window ends at this event's time and is `window_minutes` long.
   A failure exactly `window_minutes` old still counts. An older one does not.
4. Count **different** users, not failures. This event's user is included.
5. If the number of different users is `min_users` or more, this is a spray. Fewer gives `None`.
6. After an alert on an IP, return `None` for that IP until the cooldown is over. The cooldown is measured from
   the time of that alert. When exactly `cooldown_minutes` have passed, an alert is allowed again.
7. Keep remembering failures during the cooldown. They count when it is over.

**Examples:** these calls are made in this order on one detector.

```python
spray = SprayDetector(min_users=2, window_minutes=10, cooldown_minutes=20)

def fail(minute, user, ip):
    return {"time": at(minute), "user": user, "src_ip": ip, "result": "fail"}
```

| Call | Result | Why |
|---|---|---|
| `spray.process(fail(0, "dana", "a"))` | `None` | only one user |
| `spray.process(fail(1, "dana", "a"))` | `None` | same user again |
| `spray.process(fail(2, "lee", "b"))` | `None` | a different IP |
| `spray.process({**fail(3, "lee", "a"), "result": "ok"})` | `None` | not a failure |
| `spray.process(fail(11, "lee", "a"))` | `{"src_ip": "a", "users": ["dana", "lee"], "time": at(11)}` | dana's failure at minute 1 is exactly 10 minutes old |
| `spray.process(fail(12, "kim", "a"))` | `None` | cooldown |
| `spray.process(fail(30, "dana", "a"))` | `None` | cooldown, only 19 minutes |
| `spray.process(fail(31, "lee", "a"))` | `{"src_ip": "a", "users": ["dana", "lee"], "time": at(31)}` | exactly 20 minutes, and the failure at minute 30 was remembered |

**Watch out:**

- One user failing 50 times is not a spray. It is one user.
- With the default settings and a new user failing every minute from minute 0, alerts come at minutes 4, 64
  and 124.
- The cooldown belongs to one IP. Another IP can still cause an alert.

This is the streaming version of `detect_spray` from level 7. That one put events into fixed blocks of time.

### `impossible_travel`

**Job:** Find users whose next login is so far away that no plane could have taken them there in time.

**You get:**

- `logins`: a list of dictionaries in **any order**, for many users. Each has `user` (text), `time` (a
  `datetime`), `lat` and `lon` (numbers). `logins` in "Your data" is one such list.
- `max_kmh`: the highest believable speed in km per hour, default `900` (about the speed of a passenger jet)
- `min_km`: distances shorter than this are ignored, default `500`

**You return:** a sorted list of tuples `(user, earlier_time, later_time)`. Both times are the `datetime`
objects from the two logins. Return `[]` when nothing is found.

**Rules:**

1. Compare each login with the **same user's** previous login in time. Never compare two different users.
2. The list may be unsorted, so "previous" means earlier in time, not earlier in the list.
3. The distance comes from the provided `distance_km`, using `lat` and `lon` of both logins.
4. Report the pair only when **both** of these are true:
   - the distance is `min_km` or more (inclusive)
   - the speed needed is **above** `max_kmh` (exactly `max_kmh` is not reported)
5. The speed needed is the distance in km divided by the time between the logins in hours.
6. Two logins at the same instant that are at least `min_km` apart are reported.

**Examples:**

```python
def login(user, time, place):
    return {"user": user, "time": time, "lat": place[0], "lon": place[1]}

def hour(h):
    return datetime(2026, 1, 5, h, 0, tzinfo=timezone.utc)

seattle, london, portland = (47.6, -122.3), (51.5, -0.1), (45.5, -122.7)
```

Seattle to London is about 7,700 km. Seattle to Portland is about 236 km.

| Call | Result |
|---|---|
| `impossible_travel([login("dana", hour(11), london), login("dana", hour(10), seattle)])` | `[("dana", hour(10), hour(11))]` |
| `impossible_travel([login("dana", hour(10), seattle), login("dana", hour(22), london)])` | `[]` |
| `impossible_travel([login("dana", hour(10), seattle), login("dana", hour(10), portland)])` | `[]` |
| `impossible_travel([login("dana", hour(10), seattle), login("dana", hour(10), london)])` | `[("dana", hour(10), hour(10))]` |
| `impossible_travel([login("dana", hour(10), seattle), login("lee", hour(10), london)])` | `[]` |

**Watch out:**

- Logins at the same instant have 0 hours between them. Dividing by zero crashes Python.
- Nearby places at the same instant are not reported, because `min_km` is not reached.
- Each item must be a tuple with round brackets, not a list.

## Order of work

1. `parse_time`: short, and it needs no other function.
2. `impossible_travel`: one pass through sorted logins, with the distance provided.
3. `max_in_window`: a small function, but the sliding window idea is new. Read the notes first.
4. `SprayDetector.__init__`: decide what the detector must remember.
5. `SprayDetector.process`: the hardest. Get rules 1 to 5 working first, then add the cooldown.

## Write-up

- VPNs and mobile networks make impossible travel noisy. Which extra signals would you require?
- Your state is in memory. The process restarts in the middle of an attack. What happens?
- An attacker sends one failure from each of 100,000 IPs. What happens to your memory, and how do you
  protect it?
