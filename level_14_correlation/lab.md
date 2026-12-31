# Lab 14: sequences, risk scores and incidents

Target time: 2 hours. Times are whole minutes. Run `python3 check.py 14`.

- **`find_sequence`**: users who did all `steps` in order, where the last step is at most `minutes` after the
  first. Other events may happen in between. Events arrive in any order. Two events in the same minute keep
  their input order.
- **`risk_alerts`**: for each entity, the highest total in any window (both edges included), counting each
  distinct rule once at its highest score in that window.
- **`group_incidents`**: alerts that share an entity, directly or through other alerts, belong together.
  Entities in `ignore` never link alerts.

## Your data

Times are whole minutes:

```python
events = [
    {"time": 0, "user": "dana", "type": "mfa_reset"},
    {"time": 5, "user": "dana", "type": "login"},
    {"time": 9, "user": "dana", "type": "mail_rule"},
]
steps = ["mfa_reset", "login", "mail_rule"]

signals = [
    {"time": 0, "entity": "dana", "rule": "new_country", "score": 40},
    {"time": 5, "entity": "dana", "rule": "mfa_reset",   "score": 60},
]

alerts = [
    {"id": 1, "entities": ["dana", "web-01"]},
    {"id": 2, "entities": ["web-01", "db-01"]},
    {"id": 3, "entities": ["lee"]},
]
```

What your functions should return for this data:

```python
find_sequence(events, steps, 60)   # ['dana']
find_sequence(events, steps, 5)   # []
risk_alerts(signals, threshold=100, minutes=60)   # {'dana': 100}
group_incidents(alerts)   # [[1, 2], [3]]
group_incidents(alerts, ignore=["web-01"])   # [[1], [2], [3]]
```

## Write-up

- An attacker waits 25 hours between steps. Your window is 24. What else would catch them?
- Which entities would you put in `ignore`, and what do you lose?
