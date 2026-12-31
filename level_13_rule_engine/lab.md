# Lab 13: a Sigma-like rule engine

Target time: 2 hours. Run `python3 check.py 13`.

## The goal

You build a small engine that reads detection rules and checks log events against them. The rules are
plain dictionaries, not code. Security teams like this because a person can review, test and share a rule
without reading Python. The engine also checks that each rule is well written, and it keeps running when one rule
is broken.

## Words you need

| Word | Meaning |
|---|---|
| Rule | A dictionary that describes what to look for |
| Engine | The code that runs rules against events |
| Sigma | A public format for detection rules. This lab uses a simpler version of it. |
| Event | One log record, stored as a dictionary |
| `selection` | The part of a rule that says what to find |
| `filter` | The part of a rule that says what to leave out, such as logins from the office. It is optional. |
| Line | One key and its value inside `selection` or `filter` |
| Field | A name in the event, such as `eventName` |
| Path | A field name with dots. `userIdentity.type` means the key `type` inside `userIdentity`. |
| Modifier | A word that changes how values are compared, such as `endswith`. In a rule it comes after the field name and a vertical bar. |
| Expected value | The value written in the rule. The event's value is compared with it. |
| `gte` | "Greater than or equal": at least |
| CIDR | A short way to write a range of IP addresses. `10.1.0.0/16` means every address that begins with `10.1.` |
| Severity | How serious an alert is: low, medium, high or critical |
| Exception | Python's word for an error that stops the code unless you catch it |
| Class name | An exception's type as text, such as `"ValueError"` |
| `{**rule, "id": "r2"}` | A copy of the dictionary `rule` with `id` changed to `r2` |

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

## Function by function

The names `SEVERITIES` and `MODIFIERS` at the top of lab.py are already filled in for you to use.

### `get_field`

**Job:** Fetch one value from an event, even when it sits several levels deep, like following directions
to a room: building, floor, door.

**You get:**

- `event`: a dictionary, such as `event` in "Your data"
- `path`: text, such as `"ip"` or `"userIdentity.type"`. It has no modifier in it.

**You return:** the value found, whatever its type. Return `None` when it is not there.

**Rules:**

1. A path without a dot is a normal key.
2. Each dot goes one level deeper. Any number of levels is possible.
3. If any part is missing, return `None`.
4. If the path tries to go inside something that is not a dictionary, return `None`.

**Examples:**

| Call | Result |
|---|---|
| `get_field(event, "ip")` | `"10.1.0.5"` |
| `get_field(event, "userIdentity.type")` | `"Root"` |
| `get_field(event, "userIdentity.a.b")` | `None` |
| `get_field(event, "eventName.x")` | `None` |

**Watch out:**

- In the last example `eventName` exists, but its value is text. You cannot look inside it, and it must not crash.

This is the same idea as the nested fields in `normalise` from level 12.

### `match_value`

**Job:** Compare one value from an event with what the rule expects, and answer yes or no.

**You get:**

- `value`: the value from the event, such as `"Root"`, `7` or `None`
- `modifier`: text, the kind of comparison. `""` means no modifier.
- `expected`: the value from the rule, such as `"root"`, or a list of values, such as `["admin", "root"]`

**You return:** exactly `True` or `False`.

**Rules:**

1. The modifier must be one of these six. Any other raises `ValueError`, whatever the other two inputs are.

| Modifier | `True` when |
|---|---|
| `""` | `value` equals `expected`. Works for text and for numbers. |
| `"contains"` | the text `expected` is somewhere inside the text `value` |
| `"startswith"` | the text `value` begins with the text `expected` |
| `"endswith"` | the text `value` ends with the text `expected` |
| `"gte"` | `value` is a number (`int` or `float`) and is `expected` or more (inclusive) |
| `"cidr"` | `value` is an IP address inside the range `expected` |

2. Text comparisons ignore upper and lower case.
3. If `expected` is a list, the answer is `True` when **any** item in it matches, using the same modifier.
   An empty list matches nothing.
4. A `value` of `None` never matches. This is how a missing field arrives here.
5. A `value` of the wrong type gives `False` and does not crash. Examples: the text `"7"` with `gte`, or text
   that is not an IP address with `cidr`.

**Examples:**

| Call | Result |
|---|---|
| `match_value("Root", "", "root")` | `True` |
| `match_value(7, "", 7)` | `True` |
| `match_value("Root", "", ["admin", "root"])` | `True` |
| `match_value("Root", "", [])` | `False` |
| `match_value("Dana@corp.example", "contains", "CORP")` | `True` |
| `match_value("dana", "startswith", "x")` | `False` |
| `match_value("Dana@corp.example", "endswith", ".example")` | `True` |
| `match_value(7, "gte", 7)` | `True` |
| `match_value("7", "gte", 7)` | `False` |
| `match_value("10.1.0.5", "cidr", "10.1.0.0/16")` | `True` |
| `match_value("10.100.0.1", "cidr", "10.1.0.0/16")` | `False` |
| `match_value("AWS Internal", "cidr", "10.1.0.0/16")` | `False` |
| `match_value(None, "contains", "x")` | `False` |
| `match_value("a", "regexx", "a")` | raises `ValueError` |

**Watch out:**

- IP ranges are not text. `10.100.0.1` begins with `10.1` as text, but it is outside `10.1.0.0/16`.
- A wrong **value** is quiet (`False`), but a wrong **modifier** is loud (`ValueError`). Events are often
  messy. A wrong modifier is a mistake in the rule, and someone must fix it.

### `matches`

**Job:** Decide whether one rule fires on one event.

**You get:**

- `rule`: a dictionary with `selection` and perhaps `filter`, such as `rule` in "Your data"
- `event`: a dictionary, such as `event` in "Your data"

**You return:** exactly `True` or `False`.

**Rules:**

1. The key of each line is a path, or a path, a vertical bar and a modifier. In `ip|cidr` the path is `ip`
   and the modifier is `cidr`. With no bar, the modifier is `""`.
2. A line matches when the event's value at that path matches the line's expected value.
3. **Every** line in `selection` must match. If one does not, the answer is `False`.
4. If **every** line in `filter` matches, the event is left out and the answer is `False`. If only some of
   them match, the event is not left out.
5. A missing `filter` or an empty one (`{}`) leaves nothing out.
6. If a comparison raises `ValueError`, let the error continue. `run_rules` deals with it.

**Examples:**

```python
no_filter = {"selection": {"eventName": "ConsoleLogin"}}
empty_filter = {"selection": {"eventName": "ConsoleLogin"}, "filter": {}}
office = {"selection": {"eventName": "ConsoleLogin"}, "filter": {"ip|cidr": "10.1.0.0/16"}}
partial = {"selection": {"eventName": "ConsoleLogin"}, "filter": {"ip|cidr": "10.1.0.0/16", "user": "lee"}}
```

| Call | Result | Why |
|---|---|---|
| `matches(no_filter, event)` | `True` | the selection matches |
| `matches(empty_filter, event)` | `True` | an empty filter leaves nothing out |
| `matches(office, event)` | `False` | the only filter line matches |
| `matches(partial, event)` | `True` | the event has no `user`, so one filter line does not match |
| `matches(rule, {**event, "eventName": "x"})` | `False` | one selection line does not match |

**Watch out:**

- An empty filter needs care, because Python says that "all of nothing" is `True`. See "The empty filter
  trap" in notes.md.

This builds on `get_field` and `match_value`.

### `validate`

**Job:** Check that a rule is well written before anyone uses it, like a spell checker for rules.

**You get:**

- `rule`: a dictionary. It may be incomplete or even empty.

**You return:** a sorted list of problem texts. Return `[]` when the rule is good.

**Rules:** use exactly these texts.

1. `missing <key>` for each of `id`, `title`, `severity`, `selection` and `tests` that is not there or is
   empty. For example: `missing title`.
2. `bad severity` when `severity` is there but is not `low`, `medium`, `high` or `critical`.
3. `unknown modifier: <name>` for each modifier in `selection` or `filter` that is not one of the six in
   `match_value`. For example: `unknown modifier: like`. List each name once.
4. `needs a matching and a non-matching test` when `tests` has something in it, but does not include both a test
   with `match` set to `True` and a test with `match` set to `False`.

**Examples:**

```python
two_problems = {**rule, "severity": "huge", "filter": {"a|like": 1}}
one_test = {**rule, "tests": [{"event": event, "match": True}]}
```

| Call | Result |
|---|---|
| `validate(rule)` | `[]` |
| `validate({})` | `["missing id", "missing selection", "missing severity", "missing tests", "missing title"]` |
| `validate({**rule, "selection": {}})` | `["missing selection"]` |
| `validate(two_problems)` | `["bad severity", "unknown modifier: like"]` |
| `validate(one_test)` | `["needs a matching and a non-matching test"]` |

**Watch out:**

- A missing severity is only `missing severity`. It is not also `bad severity`.
- Missing tests are only `missing tests`. The text from rule 4 does not appear as well.
- A missing `filter` is not a problem, because it is optional.

### `run_rule_tests`

**Job:** Run the small tests that a rule carries with it, and say which ones fail.

**You get:**

- `rule`: a complete rule. Each item in its `tests` list is a dictionary with `event` (the event to try) and
  `match` (`True` or `False`, the answer the author expects).

**You return:** a list of positions (`int`) of the tests that fail, in order. The first test is position 0.
Return `[]` when all pass.

**Rules:**

1. A test passes when `matches` gives the same answer as the test's `match`.
2. A test fails when the two answers differ. Put its position in the list.

**Examples:**

```python
office_rule = {**rule, "filter": {"ip|cidr": "10.1.0.0/16"}}
```

| Call | Result | Why |
|---|---|---|
| `run_rule_tests(rule)` | `[]` | both tests pass |
| `run_rule_tests(office_rule)` | `[0]` | the new filter leaves out the event that test 0 expects to match |

**Watch out:**

- A test with `match` set to `False` passes when the rule does **not** fire.

This builds on `matches`.

### `run_rules`

**Job:** Run every rule on every event, and keep going when one rule is broken.

**You get:**

- `rules`: a list of rules
- `events`: a list of events

**You return:** a tuple of two lists, `(alerts, errors)`. Either list can be empty.

| List | Each item is a dictionary with exactly these keys |
|---|---|
| `alerts` | `rule_id` (the rule's `id`), `severity` (the rule's `severity`), `event` (the whole event) |
| `errors` | `rule_id` (the rule's `id`), `error` (the class name of the exception, as text) |

**Rules:**

1. Add one alert for each rule and event where `matches` says `True`.
2. Order the alerts by rule first, then by event. All alerts of the first rule come before those of the second.
3. If a rule raises any exception, add one item to `errors`, stop that rule, and go on with the next rule.
4. A rule never has more than one error, even with many events.
5. Keep any alerts that the rule already raised before its error.

**Examples:**

```python
broken = {**rule, "id": "bad", "selection": {"count|like": 1}}
```

| Call | Result |
|---|---|
| `run_rules([rule], [event])` | `([{"rule_id": "r1", "severity": "high", "event": event}], [])` |
| `run_rules([rule], [{}])` | `([], [])` |
| `run_rules([broken, rule], [event, {}])` | `([{"rule_id": "r1", "severity": "high", "event": event}], [{"rule_id": "bad", "error": "ValueError"}])` |

**Watch out:**

- `error` is only the class name, such as `"ValueError"`. It is not the full message.
- The same event twice in `events` gives two alerts.

This builds on `matches`. The notes show the pattern under "One bad rule must not stop the others".

## Order of work

1. `get_field`: short, and it needs no other function.
2. `match_value`: longer, but each modifier is one small step. Add them one at a time.
3. `matches`: joins the first two.
4. `run_rule_tests`: very short once `matches` works.
5. `run_rules`: adds error handling.
6. `validate`: needs no other function, but it has the most separate rules.

## Write-up

- When would you write a rule in Python instead of this format?
- How would you add "at least 5 in 10 minutes" to the format?
- How do you notice that a rule went blind because a field was renamed?
