# Level 3 exercises

## Q1: `e = {"user": "dana"}`. What does `e.get("ip", "none")` do?

- A) Returns `"none"`, since the key is missing
- B) Returns `None`, since the key is missing
- C) Raises `KeyError`, since the key is missing
- D) Adds `"ip"` to `e`, then returns `"none"`

## Q2: `a = {"n": 1}`, then `b = a`, then `b["n"] = 2`. What is `a["n"]`?

- A) `1`, because `b` was made as a separate copy
- B) An error, because `a` was replaced by `b`
- C) `1`, because dicts cannot be changed later
- D) `2`, because both names point to one dict

## Q3: `e = {"device": None}`. What does `e.get("device", {}).get("os")` do?

- A) Returns `None`, as the default dict is empty
- B) Returns `{}`, as that is the default we gave
- C) Crashes, as `None` does not have a `.get()`
- D) Crashes, as `"device"` is missing from `e`

## Q4: write it

Build a dict for an alert with an id, user and source IP, then print one sentence from it.

Answers: `solutions/answers.md`
