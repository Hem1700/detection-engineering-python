# Lab 5: MFA fatigue, with your own tests

**Threat:** the attacker already has the password. They send push after push until the tired
user taps Approve (MITRE ATT&CK T1621, Multi-Factor Authentication Request Generation).

**Part 1.** Write the functions in `lab.py`.

**Part 2.** Fill in `MY_CASES` with your own tests. The checker runs them against four
**deliberately broken** copies of the detection. Your tests must catch every one, and must
agree with the correct version. This shows whether your tests are any good, not only your code.

Run `python3 check.py 5`.

## Function by function

### `normalise_user(raw)`
- **Job:** clean up a name, so that `" Dana "` and `"dana"` count as the same person.
- **You return:** the text without spaces at the start and end, in lower case.

### `to_int(value, default=0)`
- **Job:** turn a value into a whole number without ever crashing.
- **You return:** the number. If the value can't be converted (such as `"n/a"` or `None`), return `default`.

### `detect_mfa_fatigue(events, threshold=5, window=10)`
- **Job:** did the user approve a push after being bombarded with them?
- **You get:** a list of events, a number of denials, and a number of minutes.
- **You return:** `True` if there is an `"approved"` event with at least `threshold` `"denied"` events **before** it,
  each at most `window` minutes earlier. Otherwise `False`.
- Exactly `window` minutes earlier still counts. Denials after the approval don't count. Without an approval, the
  answer is always `False`.

### `MY_CASES`
- **Job:** write tests that would notice if someone broke this detection.
- **What it is:** a list of pairs. Each pair is `(a list of events, the answer you expect)`.
- **You need** at least one test that catches each of these mistakes:
  1. using "more than 5" instead of "5 or more"
  2. ignoring the 10-minute window
  3. firing when nothing was approved
  4. counting denials that came after the approval

## Your data

Each **event** is one MFA push sent to the same user:

```python
events = [
    {"minute": 1, "result": "denied"},
    {"minute": 2, "result": "denied"},
    {"minute": 3, "result": "denied"},
    {"minute": 4, "result": "denied"},
    {"minute": 5, "result": "denied"},
    {"minute": 6, "result": "approved"},
]
```

What your functions should return for this data:

```python
normalise_user("  Dana ")   # "dana"
to_int("14")   # 14
to_int("n/a")   # 0
to_int(None, -1)   # -1
detect_mfa_fatigue(events)   # True
detect_mfa_fatigue(events[:4])   # False
```

- `events[:4]` is only the first four events, so nothing was approved.
- One entry in `MY_CASES` is a pair: `(a list of events, the answer you expect)`, such as `(events, True)`.

## Write-up

- Which log source shows push requests and their results?
- What should happen automatically when this fires, and what should a human decide?
- Number-matching MFA makes this attack much harder. Is the rule still worth keeping?
