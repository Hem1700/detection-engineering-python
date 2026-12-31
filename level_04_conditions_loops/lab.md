# Lab 4: severity scoring and failure streaks

Replace the bodies in `lab.py`, then run `python3 check.py 4`.

**Severity rules, checked in this order:**

| Condition | Severity |
|---|---|
| `critical_asset` and `bad_ip` are both True | `critical` |
| either one is True | `high` |
| `failed` is 10 or more | `medium` |
| anything else | `low` |

## Function by function

### `severity(alert)`
- **Job:** give one alert a level, using the table above. Check the rows from top to bottom. The first match wins.
- **You return:** one of the texts `"critical"`, `"high"`, `"medium"`, `"low"`.

### `count_failures(events, user)`
- **Job:** count how many times one person failed to log in.
- **You get:** a list of events and one name, such as `"dana"`.
- **You return:** a number. Count an event only if its `user` is that name **and** its `result` is `"fail"`. Return
  0 if there are none.

### `ids_with_severity(alerts, wanted)`
- **Job:** find all alerts of one level.
- **You get:** a list of alerts and a level, such as `"high"`. Use your own `severity` function to judge each one.
- **You return:** a list of their `id` values, in the same order. Return `[]` if nothing matches.

### `success_after_failures(results, threshold)`
- **Job:** did a login succeed straight after a run of failures?
- **You get:** a list of `"fail"` and `"ok"`, oldest first, and a number.
- **You return:** `True` if some `"ok"` comes straight after at least `threshold` failures **in a row**. Otherwise
  `False`. Every `"ok"` ends the run, so counting starts again at 0.

```python
success_after_failures(["fail", "fail", "fail", "ok"], 3)   # True
success_after_failures(["fail", "fail", "ok", "fail", "ok"], 3)   # False
success_after_failures(["fail", "fail", "fail"], 3)   # False
```

## Your data

An **alert** is one dictionary. **alerts** is a list of them:

```python
alert = {"id": 1, "critical_asset": True, "bad_ip": True, "failed": 0}

alerts = [
    {"id": 1, "critical_asset": True,  "bad_ip": True,  "failed": 0},
    {"id": 2, "critical_asset": True,  "bad_ip": False, "failed": 0},
    {"id": 3, "critical_asset": False, "bad_ip": False, "failed": 12},
]

# one event is one login attempt
events = [
    {"user": "dana", "result": "fail"},
    {"user": "lee",  "result": "fail"},
    {"user": "dana", "result": "ok"},
]

# results is a plain list of text, oldest first
results = ["fail", "fail", "fail", "ok"]
```

What your functions should return for this data:

```python
severity(alert)   # "critical"
count_failures(events, "dana")   # 1
ids_with_severity(alerts, "high")   # [2]
success_after_failures(results, 3)   # True
success_after_failures(results, 4)   # False
```

- `critical_asset`: is the machine important? `bad_ip`: is the source IP known to be bad? Both are `True` or `False`.
- `failed`: how many logins failed (a number).

## Write-up

- What goes wrong when too many alerts are marked high?
- `success_after_failures` works on one user. How would an attacker avoid it?
