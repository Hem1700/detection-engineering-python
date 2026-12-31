# Level 13: Build a detection-as-code engine

So far each rule was Python code. At scale, teams usually separate the **rule** (data) from the **engine**
(code that runs the rules). Sigma is a public format that works this way. Rules as data are easy to review,
validate, convert for another SIEM (the system that collects logs and raises alerts) and generate reports from.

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
print(len(rule["selection"]), len(rule["filter"]))   # 2 1
```

- **line:** one key and its value inside `selection` or `filter`.
- **selection:** every line must match (AND). A list of values means any of them (OR).
- **filter:** if every line matches, the event is excluded.
- **tests:** travel with the rule, and CI (the automatic checks that run on every change) refuses a rule
  without them.

## Paths

`userIdentity.type` means the key `type` inside `userIdentity`. Split it at the dots, then go one level deeper
for each part. Reusing one variable for "where I am now" works for any depth.

```python
print("building.floor.door".split("."))  # ['building', 'floor', 'door']
print("door".split("."))                 # ['door']

place = {"building": {"floor": 3}}
place = place["building"]
print(place)                             # {'floor': 3}
place = place["floor"]
print(place, isinstance(place, dict))    # 3 False
```

`3` is not a dictionary, so you can't go any deeper. Check with `isinstance` before each step.

## Modifiers

A modifier is a word after the vertical bar that says how to compare. `partition` splits a text at the first
bar and always gives three parts, even when there is no bar.

```python
field, bar, modifier = "sourceIPAddress|cidr".partition("|")
print(field, modifier)                   # sourceIPAddress cidr
print("eventName".partition("|"))        # ('eventName', '', '')
```

| Modifier | Meaning |
|---|---|
| (none) | equal |
| `contains`, `startswith`, `endswith` | part of the text |
| `gte` | greater than or equal, for numbers |
| `cidr` | an IP address inside a range |

## Text comparisons

To ignore upper and lower case, make both sides lower case.

```python
print("Report.PDF".lower().endswith(".pdf"))     # True
print("Report.PDF".startswith("report"))         # False
print("port" in "Report.PDF".lower())            # True
print("7" == 7)                                  # False
```

## Checking the type

Events are messy, so a field can hold a type you didn't expect. `"7" >= 7` crashes with a `TypeError`, and
`None.lower()` crashes too. Check first. A tuple of types means "any of these".

```python
print(isinstance("7", str))              # True
print(isinstance(7.5, (int, float)))     # True
print(isinstance("7", (int, float)))     # False
print(isinstance(None, (int, float)))    # False
```

## IP ranges

CIDR is a short way to write a range of IP addresses. In `192.0.2.0/24`, the first 24 bits are fixed. Each of
the four numbers is 8 bits, so the first three numbers are fixed and the last one can be anything.

```python
import ipaddress

office = ipaddress.ip_network("192.0.2.0/24")
print(ipaddress.ip_address("192.0.2.7") in office)   # True
print(ipaddress.ip_address("192.0.3.7") in office)   # False
try:
    ipaddress.ip_address("printer")
except ValueError:
    print("not an IP address")                       # not an IP address
print(ipaddress.ip_address(3221225991))              # 192.0.2.7
```

Never use text matching for ranges: `"10.1"` also starts `"10.100.0.1"`.

**Trap:** the last line shows that `ip_address` also accepts a plain number. An event field that holds a number
is not an IP address, so check that the value is text first.

## Any and all

`any` is `True` if at least one item is true. `all` is `True` if every item is.

```python
numbers = [2, 5, 8]
print(any(n > 7 for n in numbers))       # True
print(all(n > 7 for n in numbers))       # False
```

## The empty filter trap

```python
print(all([]))                           # True
print(any([]))                           # False
print(bool({}))                          # False
```

`all` of nothing is `True`. If a rule has no filter and you run `all(...)` on it, every event is "filtered
out" and the rule never fires. An empty **selection** has the opposite problem: it matches everything.

An empty dictionary counts as false, so `if some_dict:` is a quick way to ask "is there anything in it?".
`rule.get("filter")` gives `None` when the key is missing, and that counts as false too.

## Quiet and loud mistakes

A strange value in an **event** is normal, so the comparison is simply `False`. A wrong modifier is a mistake in
the **rule**. Raise an error for it, so that somebody notices.

```python
SIZES = ("small", "large")

def price(size):
    if size not in SIZES:
        raise ValueError(f"unknown size: {size}")
    return 3 if size == "small" else 5

print(price("large"))                    # 5
try:
    price("huge")
except ValueError as error:
    print(error)                         # unknown size: huge
```

## Position and item together

```python
for position, name in enumerate(["dana", "lee"]):
    if name == "lee":
        print(position)                  # 1
```

## One bad rule must not stop the others

An **exception** is an error that stops the code unless you catch it. `type(error).__name__` is the name of its
class, as text.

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

Where you put the `try` matters. Around the whole inner loop, the first error ends that loop. Inside the inner
loop, the loop goes on and can fail many times.

## Check yourself

Answers are in `solutions/answers_advanced.md`.

### Q1: a teammate adds the filter `{"user|startswith": "svc_"}` to cut noise. Main risk?

- A) It slows the engine, as text matching costs time
- B) It breaks validation, as filters need a full name
- C) It hides only service accounts, so risk stays low
- D) Anyone who can name an account `svc_` is invisible

### Q2: which CI gate gives the most protection against a rule that silently stops working?

- A) Replaying a stored real attack through each rule
- B) Checking that each rule has a title and an owner
- C) Checking that each rule file is valid, clean YAML
- D) Requiring two reviewers on every rule change made

### Q3: a rule reads a field the vendor renamed. The engine treats missing as "no match". Result?

- A) The rule errors, and the error list shows it
- B) The rule goes quiet and looks perfectly healthy
- C) The rule fires on everything until it is fixed
- D) The rule fails validation at the next CI run

## Interview questions

Answer these out loud after solving the problems. `solutions/answers_advanced.md` has notes on them.

- When would you write a rule in Python instead of this format?
- How would you add "at least 5 in 10 minutes" to the format?
- How do you notice that a rule went blind because a field was renamed?

### Q4: design (10 minutes, spoken)

Design how a rule goes from pull request to production for 300 rules. Cover tests, backtest, silent mode,
rollback, ownership and how you retire a rule.
