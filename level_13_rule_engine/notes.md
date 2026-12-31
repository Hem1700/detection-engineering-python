# Level 13: Build a detection-as-code engine

So far each rule was Python code. At scale, teams usually separate the **rule** (data) from the **engine**
(code). Sigma is a public format that works this way. Rules as data are easy to review, validate, convert for
another SIEM and generate reports from.

## A rule

```python
rule = {
    "id": "aws-root-login",
    "title": "Root user signed in",
    "severity": "high",
    "selection": {"eventName": "ConsoleLogin", "userIdentity.type": "Root"},
    "filter": {"sourceIPAddress|cidr": "192.0.2.0/24"},
    "tests": [
        {"event": {"eventName": "ConsoleLogin", "userIdentity": {"type": "Root"}}, "match": True},
        {"event": {"eventName": "ConsoleLogin", "userIdentity": {"type": "IAMUser"}}, "match": False},
    ],
}
field, _, modifier = "sourceIPAddress|cidr".partition("|")
print(field, modifier)                   # sourceIPAddress cidr
```

- **selection:** every line must match (AND). A list of values means any of them (OR).
- **filter:** if every line matches, the event is excluded.
- **tests:** travel with the rule, and CI refuses a rule without them.

## The empty filter trap

```python
print(all([]))                           # True
print(any([]))                           # False
```

`all` of nothing is `True`. If a rule has no filter and you run `all(...)` on it, every event is "filtered
out" and the rule never fires. An empty **selection** has the opposite problem: it matches everything.

## One bad rule must not stop the others

```python
def risky(n):
    return 10 / n

results, errors = [], []
for n in [5, 0, 2]:
    try:
        results.append(risky(n))
    except Exception as error:           # broad on purpose: this is the isolation boundary
        errors.append((n, type(error).__name__))
print(results, errors)                   # [2.0, 5.0] [(0, 'ZeroDivisionError')]
```

A broad `except` is acceptable at this kind of boundary **because the error is recorded**.

## IP ranges

```python
import ipaddress

print(ipaddress.ip_address("192.0.2.7") in ipaddress.ip_network("192.0.2.0/24"))   # True
```

Never use text matching for ranges: `"10.1"` also starts `"10.100.0.1"`.
