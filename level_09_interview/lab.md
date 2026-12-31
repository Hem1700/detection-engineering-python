# Lab 9: three timed exercises

## The goal

These are the size and style of real interview questions. Set a timer and talk out loud while you work. Read this page
before you start the timer, and try to write the code without the notes. Check with `python3 check.py 9`.

| Part | Time | Task |
|---|---|---|
| A | 30 min | Clean up a batch of alerts and write a summary |
| B | 20 min | Find logins from a country that is new for the user |
| C | 30 min | Decide whether to trust an AI's verdict on an alert |

## Words you need

| Word | Meaning |
|---|---|
| Batch | Many alerts that arrive together |
| Baseline | What is normal for a user, such as the countries they usually log in from |
| Triage | Deciding what an alert means and what to do next |
| Verdict | The AI's opinion: benign (harmless), malicious (an attack) or unsure |
| Confidence | How sure the AI says it is, from 0 to 1 |
| Evidence | The alert fields that the AI says it based its verdict on |
| Escalate | Pass the alert to somebody at once |

## Function by function

### A1. `process_batch(raw, owners)`
- **Job:** turn a messy batch into a clean, sorted list.
- **You get:** `raw`, which is JSON **text** holding a list, and `owners`, a dictionary of host name to owner.
- **You return:** a list of new dictionaries. For an empty batch, return `[]`.
- **Rules:**
  1. Leave out items that aren't dictionaries, or that lack any of `id`, `rule`, `host`, `severity`.
  2. Alerts with the same `rule` **and** the same `host` are repeats. Keep the first, and add `"count"`: how many there
     were in total.
  3. Add `"owner"`: the host's owner, or `"unknown"`.
  4. Sort by severity: critical, high, medium, low. `ORDER` at the top of the file gives each one a number. With the
     same severity, the biggest count comes first.

### A2. `summary(alerts)`
- **Job:** write a short report of what `process_batch` returned.
- **You return:** text. The lines are separated by `"\n"`, with no `"\n"` at the end.
  - First line: `3 unique alerts: 1 critical, 2 low`. Mention only severities that occur, from critical to low.
  - Then one line for each alert, in the given order: `[CRITICAL] malware on web-01 x2 (owner: platform)`. The number
    after `x` is the count.
  - If the list is empty, return only `No alerts`.

### B. `new_country_logins(logins, baseline)`
- **Job:** find logins from a country that the user has never used before.
- **You get:** a list of logins, oldest first, and `baseline`: a dictionary of user to a list of known countries.
- **You return:** a list of the suspicious logins, unchanged and in order.
- **Rules:**
  - Known country for that user: no alert.
  - New country: alert, and from then on treat it as known, so the same country alerts only once.
  - A user who isn't in `baseline` has no history. Don't alert on their first login. Just remember its country.
  - Don't change the `baseline` you were given.

### C1. `parse_verdict(reply, alert)`
- **Job:** check that the AI's answer can be used. Trust nothing.
- **You get:** `reply`, which is **text** from the AI, and the alert it was about.
- **You return:** the answer as a dictionary if **all** of these are true. Otherwise return `None`, and never crash.
  1. The text is valid JSON, and it is a dictionary.
  2. `verdict` is exactly `"benign"`, `"malicious"` or `"unsure"`.
  3. `confidence` is a number from 0 to 1, both included. Text such as `"0.95"` isn't a number. `True` doesn't count
     either, although Python treats it like 1.
  4. `evidence` is a list with at least one item, and every item is text that is a **key** in the alert. If the AI names
     a field that the alert doesn't have, it made that up.

### C2. `decide(alert, verdict)`
- **Job:** choose what happens to the alert. Your code decides, not the AI.
- **You get:** the alert, and the result of `parse_verdict` (a dictionary or `None`).
- **You return:** one of three texts. Check from top to bottom, and the first match wins:

| Condition | Return |
|---|---|
| `verdict` is `None` | `"human_review"` |
| its `verdict` is `"malicious"` | `"escalate"` |
| its `verdict` is `"benign"`, **and** `confidence` is 0.9 or more, **and** the alert's `severity` is `"low"` or `"medium"` | `"auto_close"` |
| anything else | `"human_review"` |

### C3. `measure(decisions, truth)`
- **Job:** find out how much harm the automatic closing did.
- **You get:** two dictionaries with alert ids as keys. `decisions` holds the texts from `decide`. `truth` holds `True`
  if the alert was a real attack.
- **You return:** `{"auto_closed": ..., "missed_attacks": ...}`: how many alerts were auto-closed, and how many of
  **those** were real attacks.

## Your data

Part A gets the alerts as **text**, so you must turn it into Python first:

```python
raw = """[
  {"id": 1, "rule": "malware", "host": "web-01", "severity": "critical"},
  {"id": 2, "rule": "malware", "host": "web-01", "severity": "critical"},
  {"id": 3, "rule": "scan",    "host": "db-01",  "severity": "low"}
]"""
owners = {"web-01": "platform"}

logins = [{"user": "dana", "country": "US"}, {"user": "dana", "country": "BR"}]
baseline = {"dana": ["US"]}

alert = {"id": 1, "severity": "low", "user": "dana", "src_ip": "1.1.1.1"}
reply = '{"verdict": "benign", "confidence": 0.95, "evidence": ["src_ip"]}'     # text from the AI

decisions = {1: "auto_close", 2: "auto_close", 3: "escalate"}    # alert id -> decision
truth = {1: False, 2: True, 3: True}                             # alert id -> was it a real attack?
```

What your functions should return for this data:

```python
process_batch(raw, owners)
# [{'id': 1, 'rule': 'malware', 'host': 'web-01', 'severity': 'critical', 'count': 2, 'owner': 'platform'},
#  {'id': 3, 'rule': 'scan', 'host': 'db-01', 'severity': 'low', 'count': 1, 'owner': 'unknown'}]
print(summary(process_batch(raw, owners)))
# 2 unique alerts: 1 critical, 1 low
# [CRITICAL] malware on web-01 x2 (owner: platform)
# [LOW] scan on db-01 x1 (owner: unknown)
new_country_logins(logins, baseline)   # [{'user': 'dana', 'country': 'BR'}]
parse_verdict(reply, alert)   # {'verdict': 'benign', 'confidence': 0.95, 'evidence': ['src_ip']}
parse_verdict("Looks fine to me!", alert)   # None
decide(alert, parse_verdict(reply, alert))   # "auto_close"
measure(decisions, truth)   # {'auto_closed': 2, 'missed_attacks': 1}
```

## Write-up

- What would you show leadership to prove AI triage is safe?
- After launch, `missed_attacks` goes from 0 to 2 in a week. What do you do first?
