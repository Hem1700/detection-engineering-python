# Lab 7: password spray, dedupe and top-N

## The goal

In a **password spray**, one attacker tries a common password on many accounts, once or twice each. No single account
looks attacked, so you have to look at the **source** instead (MITRE ATT&CK T1110.003). You will count and group
login failures to find the source, then merge repeated alerts so analysts see each problem once.

Complete `lab.py`, then run `python3 check.py 7`.

## Words you need

| Word | Meaning |
|---|---|
| Source, `src_ip` | The IP address that a login attempt came from |
| Top-N | The N biggest, such as the top 3 |
| Set | A collection without repeats, such as `{"dana", "lee"}` |
| Window | A block of time, such as 10 minutes |
| Dedupe | Merge repeats into one |
| Tuple | Values in round brackets, such as `("1.1.1.1", 3)` |

## Function by function

### 1. `top_sources(events, n)`
- **Job:** which IPs have the most failed logins?
- **You get:** a list of events and how many IPs you want.
- **You return:** a list of `(ip, count)` tuples, biggest count first, at most `n` of them. Count only events where
  `result` is `"fail"`.
- `Counter` and its `most_common` from the notes return exactly this form.

### 2. `failed_users_by_ip(events)`
- **Job:** for each IP, which users did it fail to log in as?
- **You return:** a normal dictionary: each key is an IP and each value is a **set** of user names. Use only `"fail"`
  events. An IP with no failures doesn't appear. If you use a `defaultdict`, convert it with `dict(...)` at the end.

### 3. `detect_spray(events, min_users=5, window=10)`
- **Job:** which IPs failed against many **different** users in a short time?
- **You get:** events, the number of different users that is suspicious, and the window length in minutes.
- **You return:** a sorted list of IPs, each once. Return `[]` if there are none.
- **Rules:**
  - Use only `"fail"` events.
  - Time is cut into fixed blocks. With `window=10`, minutes 0 to 9 are one block and 10 to 19 are the next. An event's
    block number is `minute // window`.
  - Count different users for each IP **in each block** separately. At least `min_users` in one block means the IP is
    on the list.
  - One user failing 20 times is still one user.

### 4. `dedupe(alerts)`
- **Job:** merge alerts that say the same thing.
- **You return:** a new list. Two alerts are the same if `rule`, `user` **and** `src_ip` are all equal. Keep the first
  one, with all of its keys, and add `"count"`: how many there were, including the first. An alert without repeats gets
  a count of 1.
- Keep the original order. Don't change the alerts you were given, so make copies.

## Your data

Each **event** is one login attempt. Each **alert** is a dictionary too:

```python
events = [
    {"minute": 1, "user": "dana", "src_ip": "1.1.1.1", "result": "fail"},
    {"minute": 2, "user": "lee",  "src_ip": "1.1.1.1", "result": "fail"},
    {"minute": 3, "user": "omar", "src_ip": "1.1.1.1", "result": "fail"},
    {"minute": 3, "user": "kim",  "src_ip": "2.2.2.2", "result": "fail"},
    {"minute": 4, "user": "kim",  "src_ip": "2.2.2.2", "result": "ok"},
]
alerts = [
    {"id": 1, "rule": "spray", "user": "dana", "src_ip": "1.1.1.1"},
    {"id": 2, "rule": "spray", "user": "dana", "src_ip": "1.1.1.1"},
]
```

What your functions should return for this data:

```python
top_sources(events, 1)   # [('1.1.1.1', 3)]
detect_spray(events, min_users=3)   # ['1.1.1.1']
detect_spray(events, min_users=4)   # []
dedupe(alerts)   # [{'id': 1, 'rule': 'spray', 'user': 'dana', 'src_ip': '1.1.1.1', 'count': 2}]
```

- `failed_users_by_ip(events)` gives `{"1.1.1.1": {"dana", "lee", "omar"}, "2.2.2.2": {"kim"}}`. The inner `{ }` are sets.

## Write-up

- An office behind one shared IP address has 300 people. How do you avoid false positives?
- Attackers rotate through hundreds of IPs. What else could you group by?
- Which alerts must never be merged by dedupe, even if they look alike?
