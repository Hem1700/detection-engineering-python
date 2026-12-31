# Lab 13: a Sigma-like rule engine

Target time: 2 hours. Run `python3 check.py 13`.

**Field names** can be nested (`userIdentity.type`) and can have a modifier (`user|endswith`).

| Modifier | True when |
|---|---|
| (none) | equal |
| `contains`, `startswith`, `endswith` | text test |
| `gte` | the value is a number and at least the expected number |
| `cidr` | the value is an IP inside the range |

- Text compares ignore case. A list of expected values means "any of them".
- A missing or wrong-type value never matches, and never crashes.
- An unknown modifier raises `ValueError`.

**`validate`** returns a sorted list of problems, using exactly these texts:

- `missing <key>` for each of id, title, severity, selection, tests that is absent or empty
- `bad severity` if present but not low, medium, high or critical
- `unknown modifier: <name>` for each one, in selection or filter
- `needs a matching and a non-matching test` if tests exist but don't include both

**`run_rules`** returns `(alerts, errors)`:

- alert: `{"rule_id", "severity", "event"}`, ordered by rule and then event
- error: `{"rule_id", "error"}` with the exception's class name. Record each rule's first error only, then
  stop that rule. Keep the alerts it already raised.

## Your data

A **rule** is a dictionary, and so is an **event**:

```python
event = {"eventName": "ConsoleLogin", "userIdentity": {"type": "Root"}, "ip": "10.1.0.5"}

rule = {
    "id": "r1",
    "title": "Root login",
    "severity": "high",
    "selection": {"eventName": "ConsoleLogin", "userIdentity.type": "Root"},
    "filter": {"ip|cidr": "192.0.2.0/24"},
    "tests": [{"event": event, "match": True}, {"event": {}, "match": False}],
}
```

What your functions should return for this data:

```python
get_field(event, "userIdentity.type")   # "Root"
match_value("Root", "", "root")   # True
match_value("10.1.0.5", "cidr", "10.1.0.0/16")   # True
matches(rule, event)   # True
validate({**rule, "severity": "huge"})   # ['bad severity']
run_rule_tests(rule)   # []
```

- `run_rules([rule], [event])` returns two lists, `(alerts, errors)`.

## Write-up

- When would you write a rule in Python instead of this format?
- How would you add "at least 5 in 10 minutes" to the format?
- How do you notice that a rule went blind because a field was renamed?
