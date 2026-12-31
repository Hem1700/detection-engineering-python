# Level 7: Counting and grouping

Most detections come down to **group by something, count, compare with a threshold**.
This is the pattern to know by heart for the interview.

If the basics feel shaky, begin with `basics.md` and the 25 small problems in `warmup.py`.

## Counter: how many of each?

```python
from collections import Counter

ips = ["1.1.1.1", "2.2.2.2", "1.1.1.1"]
counts = Counter(ips)
print(counts["1.1.1.1"])                 # 2
print(counts["9.9.9.9"])                 # 0
print(counts.most_common(1))             # [('1.1.1.1', 2)]
```

A missing key gives 0, not an error. `most_common(n)` is your top-N.

## defaultdict: group into buckets

```python
from collections import defaultdict

events = [("1.1.1.1", "dana"), ("1.1.1.1", "lee"), ("2.2.2.2", "dana"), ("1.1.1.1", "dana")]
users_by_ip = defaultdict(set)
for ip, user in events:
    users_by_ip[ip].add(user)            # a new key starts as an empty set
print(len(users_by_ip["1.1.1.1"]))       # 2
```

Use `defaultdict(list)` to keep everything, `defaultdict(set)` for distinct values and
`defaultdict(int)` for totals.

**Trap:** just reading `users_by_ip["new"]` creates that key. Use `.get("new")` to look
without creating it.

## Counting distinct things is what tells attacks apart

- **Brute force:** one account, many failures. Count failures per user.
- **Password spray:** one source, many accounts, few tries each. Count **distinct users** per
  source. The attacker stays under each account's lockout limit.

## Dedupe with "seen"

A tuple such as `("spray", "1.1.1.1")` can be a dict key. A list can't.

```python
seen = set()
unique = []
for item in ["a", "b", "a"]:
    if item in seen:
        continue
    seen.add(item)
    unique.append(item)
print(unique)                            # ['a', 'b']
```

## Sorting by a field

```python
alerts = [{"id": 1, "score": 5}, {"id": 2, "score": 9}]
top = sorted(alerts, key=lambda a: a["score"], reverse=True)
print(top[0]["id"])                      # 2
```

`lambda a: a["score"]` is a tiny unnamed function: given an alert, return what to sort by.

## Time buckets

Whole-number division `//` puts minutes in fixed windows: `minute // 10` gives 0 for
minutes 0 to 9, then 1 for 10 to 19.

```python
print(7 // 10, 12 // 10)                 # 0 1
```

Fixed windows are simple and cheap, but an attack across an edge (minutes 8 to 12) is split
in two. A sliding window catches it at a higher cost. Mention that trade-off in the interview.

## Check yourself

Answers are in `solutions/answers.md`.

### Q1: one IP fails once against each of 200 accounts. Which count finds it best?

- A) Failures per account, over a short time
- B) Distinct source IP addresses per account
- C) Distinct accounts per source IP address
- D) Total failures, across the whole company

### Q2: `c = Counter(["a"])`. What does `c["b"]` return?

- A) `0`, as a Counter treats missing keys as zero
- B) `None`, as a Counter works like a `.get()`
- C) A `KeyError`, as a Counter is still a dict
- D) `1`, as a Counter adds the key when asked

### Q3: a fixed 10-minute window needs 5 users. Three fail at minute 9, three more at minute 10. Result?

- A) It fires, as six users failed within minutes
- B) It misses, as a spray needs over ten users
- C) It fires twice, as both windows see traffic
- D) It misses, as the attack spans two windows

## Interview questions

Answer these out loud after solving the problems.

- An office behind one shared IP address has 300 people. How do you avoid false positives?
- Attackers rotate through hundreds of IPs. What else could you group by?
- Which alerts must never be merged by dedupe, even if they look alike?
