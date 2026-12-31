# Lab 19: the detection file that "works"

Target time: 2 hours, plus time for the reviews. Run `python3 check.py 19`.

## The situation

You joined the team last week. The person who wrote `lab.py` has left. It runs every night, it has never
crashed, and the dashboard is green.

Yesterday an employee reported a strange login. The logs show that `10.0.0.50` guessed the passwords of two
people, Dana and Lee, with 5 failures and then a success for each. The job read those logs and raised nothing.

Your manager asks two questions: "Why did we miss it?" and "What else are we missing?"

`lab.py` is full of broken code, and this time you don't write it from nothing. Find the bugs and fix them. Some
functions are correct. Keep the function names and the arguments that callers use.

## The goal

You repair a nightly job that reads login events and creates alerts. It runs without errors, but it missed a real
attack. This lab trains you to compare what code **does** with what it **should do**. Security teams need this skill,
because a detection that is silently broken looks the same as a quiet night.

You don't write new functions. Everything in `lab.py` already exists. This page says what each function should do, and
your job is to find where the code disagrees.

## Words you need

| Word | Meaning |
|---|---|
| Event | One record from a log. Here it is mostly a login attempt |
| Alert | A dict that tells an analyst about something suspicious |
| Detection, rule | Code that looks at events and decides whether to raise an alert |
| Brute force | Trying many passwords on one account until one works |
| Threshold | The number that must be reached before a rule alerts |
| Window | A stretch of time of a fixed length, such as 10 minutes |
| MFA reset | Removing someone's second login factor so that they can set up a new one. Attackers ask for this too |
| Allowlist | A list of things that are allowed. Alerts about them are removed |
| Scanner | The company's own tool that attacks its systems on purpose, to find weak spots |
| Watchlist | Here, a dict that names the actions each rule looks for |
| Reputation service, verdict | An outside service that says whether an IP address is known to be bad, and its answer |
| Header | A named extra field of a web request, such as `Host` |
| `Authorization`, `Cookie`, `X-Api-Key` | Headers that can hold passwords or keys. Anyone who sees them could sign in |
| Mask | Replace a secret value with `***` |
| Evidence | Stored records that must stay exactly as they were |
| Case | The file that an analyst keeps about one user during an investigation |
| Dedupe | Remove repeats |
| Triage queue | The list of alerts in the order in which an analyst should open them |
| Severity | How serious an alert is: critical, high, medium or low |
| UTC, `Z` | The one world time. A `Z` at the end of a time means UTC |
| Offset | The difference from UTC, such as `+02:00` |
| Aware datetime | A Python time that knows its timezone |
| `StopLogging`, `DeleteTrail` | AWS actions that turn off the activity log. Used in the tests |
| `CreateAccessKey`, `DeactivateMFADevice` | AWS actions that make a new credential, and that turn off a second factor |
| `root` | The most powerful account of a system. Used in the tests |
| End to end | A test of the whole job from input to output |

## Your data

Most functions use login events and alerts. These are the other shapes:

```python
event = {"time": "2026-01-05T10:00:00Z", "user": "dana", "src_ip": "10.0.0.50", "result": "fail"}

alert = {"rule_id": "brute-force", "severity": "high", "user": "dana", "src_ip": "10.0.0.50",
         "time": "2026-01-05T10:05:00Z"}

settings = {"max_mfa_resets": 5}                                  # one group's limit
watchlist = {"mfa-off": {"DeactivateMFADevice"}, "new-key": {"CreateAccessKey"}}
request = {"user": "dana", "headers": {"Authorization": "Bearer abc", "Host": "vpn.example"}}
```

What your functions should return for this data:

```python
too_many_resets(6, settings)   # True
build_rules(watchlist)["new-key"]({"action": "CreateAccessKey"})   # True
is_allowlisted("10.0.0.5", ["10.0.0.5"])   # True
summarise_source([event], "10.0.0.50")   # {'src_ip': '10.0.0.50', 'failures': 1, 'users': ['dana']}
attach_verdicts(["1.1.1.1"], ["clean"])   # [{'ip': '1.1.1.1', 'verdict': 'clean'}]
mask_secrets(request)   # {'user': 'dana', 'headers': {'Authorization': '***', 'Host': 'vpn.example'}}
```

- `rules` in `run_rules` is what `build_rules` returns: a dictionary of rule name to function.

## How to work

1. **Before you run the checker**, read `lab.py` for 20 minutes. Compare each function with the rules below, and
   write down every bug you suspect. In an interview there is no checker.
2. Run the checker and compare it with your list.
3. For each failure, reproduce it yourself in a few lines. Say the cause in one sentence, then fix it.
4. Fix one thing at a time, and run the checker after each fix.

A failed check shows a symptom. The end-to-end check at the bottom needs several fixes before it passes.

## Function by function

This is the correct behaviour. Every function has the same sections, whether its code is right or wrong, so the length
of a section tells you nothing. The examples show what the function **should** return. `lab.py` may return something
else.

A login event looks like
`{"time": "2026-01-05T10:00:00Z", "user": "dana", "src_ip": "10.0.0.50", "result": "fail"}`. The `result` is `ok` or
`fail`. Some functions use events with other fields, as described.

### `load_events`

**Job:** Turn the lines of a log file into events, and count the lines that can't be read.

**You get:** `lines`, a list of text. Each item is one line, such as `'{"a": 1}'`.

**You return:** A tuple `(events, bad)`: the list of parsed events and a whole number.

**Rules:**

1. Each line holds one event as JSON. Keep the order of the lines.
2. Skip blank lines. They don't count as bad.
3. Add 1 to `bad` for each line that isn't valid JSON.
4. A bad line doesn't stop the reading. Lines after it are still read.

**Examples:**

| Input | Result |
|---|---|
| `load_events(['{"a": 1}', 'broken', '{"a": 3}'])` | `([{'a': 1}, {'a': 3}], 1)` |
| `load_events(['', '   '])` | `([], 0)` |

**Watch out:**

- A line with only spaces is blank.

### `parse_time`

**Job:** Turn the text of a time into a real point in time, in UTC.

**You get:** `text`, a time such as `"2026-01-05T10:00:00Z"`.

**You return:** An aware `datetime` in UTC.

**Rules:**

1. A final `Z` means UTC.
2. Any offset is accepted. The result is converted to UTC.
3. A time without a timezone means UTC.
4. Text that isn't a time raises `ValueError`.

**Examples:**

| Input | Result, shown as text |
|---|---|
| `parse_time("2026-01-05T10:00:00Z")` | `2026-01-05 10:00:00+00:00` |
| `parse_time("2026-01-05T10:00:00+03:00")` | `2026-01-05 07:00:00+00:00` |
| `parse_time("2026-01-05T10:00:00")` | `2026-01-05 10:00:00+00:00` |
| `parse_time("soon")` | `ValueError` |

**Watch out:**

- Converting to UTC can move a time to another day.

### `build_timeline`

**Job:** Put events in the order in which they really happened.

**You get:** `events`, a list of dicts. Each has a `time` as text.

**You return:** A **new** list with the same events, oldest first. An empty list gives `[]`.

**Rules:**

1. Order the events by the real moment they happened. Our offices write times with different offsets.
2. Events at the same moment keep the order they had.
3. The events themselves don't change. Their `time` keeps its original text.

**Examples.** The result is shown as the order of the events:

| Times of the events | Correct order |
|---|---|
| a: `2026-01-05T09:00:00Z`, b: `2026-01-05T08:00:00Z` | b, a |
| a: `2026-01-05T09:00:00Z`, b: `2026-01-05T10:00:00+02:00` | b, a |
| a: `2026-01-05T09:00:00Z`, b: `2026-01-05T10:00:00+01:00` | a, b |

**Watch out:**

- In the last example both events happened at the same moment, so they keep their order.

### `brute_force_logins`

**Job:** Find successful logins that came right after many failures for the same user.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `events` | list of login events | see "Your data" |
| `threshold` | whole number: how many failures are needed. The default is 5 | `5` |
| `minutes` | whole number: how far to look back. The default is 10 | `10` |

**You return:** A list of alerts, one for each suspicious `ok` event, in the order of those events. If there are none,
return `[]`.

**Rules:**

1. Look at each event with the result `ok`.
2. Count the `fail` events of the **same user** in the `minutes` before it. A failure exactly that old still counts,
   and so does one at the same moment as the login.
3. If the count is `threshold` or more, add an alert.
4. The failures may come from any address.
5. An alert has exactly these fields:

| Field | Value |
|---|---|
| `rule_id` | `"brute-force"` |
| `severity` | `"high"` |
| `user` | the user of the `ok` event |
| `src_ip` | the address of the `ok` event |
| `time` | the time text of the `ok` event, unchanged |

**Examples,** with the default `minutes` of 10. All failures are for the same user as the login at 10:20:

| Failures | `threshold` | Alerts |
|---|---|---|
| 2 failures, at 10:15 and 10:16 | 3 | 0 |
| 3 failures, at 10:15, 10:16 and 10:17 | 3 | 1 |
| 3 failures, at 10:10, 10:16 and 10:17 | 3 | 1 |
| 3 failures, at 10:09, 10:16 and 10:17 | 3 | 0 |

**Watch out:**

- Failures without a later success don't raise this alert.
- Failures of another user never count.

### `too_many_resets`

**Job:** Say whether a user had more MFA resets today than their group allows.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `resets` | whole number | `4` |
| `settings` | dict with the group's settings. It may be empty | `{"max_mfa_resets": 5}` |

**You return:** `True` or `False`.

**Rules:**

1. The limit is the value of `max_mfa_resets` in `settings`.
2. If that setting is missing or `None`, the limit is 3.
3. Return `True` only when `resets` is **above** the limit. Exactly the limit is still allowed.
4. A limit of 0 is a real limit. The admin group uses it, so one reset is already too many.

**Examples:**

| Input | Result |
|---|---|
| `too_many_resets(3, {})` | `False` |
| `too_many_resets(4, {"max_mfa_resets": None})` | `True` |
| `too_many_resets(2, {"max_mfa_resets": 2})` | `False` |
| `too_many_resets(2, {"max_mfa_resets": 0})` | `True` |
| `too_many_resets(0, {"max_mfa_resets": 0})` | `False` |

**Watch out:**

- A group can have a limit above or below the standard limit of 3.

### `build_rules`

**Job:** Make one small test function for each rule name on the watchlist.

**You get:** `watchlist`, a dict of rule name to a set of actions, such as `{"new-key": {"CreateAccessKey"}}`.

**You return:** A dict of rule name to function, with the same names in the same order.

**Rules:**

1. Each function takes one event. The event is a dict with an `action`.
2. It returns `True` when that action is in the set of **its own** rule, and `False` otherwise.

**Examples,** with the watchlist from "Your data", which has the rules `mfa-off` and `new-key`:

| Action of the event | `mfa-off` | `new-key` |
|---|---|---|
| `DeactivateMFADevice` | `True` | `False` |
| `CreateAccessKey` | `False` | `True` |
| `ListUsers` | `False` | `False` |

**Watch out:**

- The result holds functions, not answers. Nothing is tested until someone calls one of them with an event.

### `run_rules`

**Job:** Run every rule on every event, and report both the alerts and the rules that broke.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `rules` | dict of rule name to function, from `build_rules` | `{"new-key": <function>}` |
| `events` | list of dicts | `[{"action": "CreateAccessKey"}]` |

**You return:** `{"alerts": [...], "errors": [...]}`. Both lists can be empty.

**Rules:**

1. Take the rules in order. For each rule, go through all events in order.
2. When a rule returns `True` for an event, add `{"rule_id": <rule name>, "event": <the event>}` to `alerts`.
3. When a rule raises an error, add `{"rule_id": <rule name>, "error": <class name of the error>}` to `errors`. The
   class name is text, such as `"KeyError"`.
4. That rule then stops. It doesn't look at the remaining events, so it adds one error at most.
5. The alerts that it raised before the error stay in the report.
6. The next rule still runs.

**Examples.** The rule `new-key` crashes with `KeyError` on an event without an `action`. The rule `any` is always
`True`:

| Rules | Events | Alerts | Errors |
|---|---|---|---|
| `new-key` | one `CreateAccessKey` | 1 from `new-key` | none |
| `new-key` | one `CreateAccessKey`, then one without an `action` | 1 from `new-key` | `KeyError` from `new-key` |
| `new-key`, then `any` | one without an `action` | 1 from `any` | `KeyError` from `new-key` |

**Watch out:**

- A rule can appear in both lists, if it raised an alert before it broke.

### `is_allowlisted`

**Job:** Say whether an address is one of our own scanners.

**You get:** `ip`, text such as `"10.0.0.5"`, and `allowlist`, a list of text such as `["10.0.0.5", "192.0.2.9"]`.

**You return:** `True` or `False`.

**Rules:**

1. Return `True` only when `ip` is **exactly** one of the addresses in the list.
2. The entries are single addresses, never ranges.

**Examples:**

| Input | Result |
|---|---|
| `is_allowlisted("192.0.2.9", ["10.0.0.5", "192.0.2.9"])` | `True` |
| `is_allowlisted("192.0.2.90", ["10.0.0.5", "192.0.2.9"])` | `False` |
| `is_allowlisted("192.0.2.9", [])` | `False` |

**Watch out:**

- Two addresses that look alike are still two different machines.

### `summarise_source`

**Job:** Describe in a few numbers what one address did.

**You get:** `events`, a list of login events, and `ip`, the address to describe.

**You return:** A dict with exactly these keys:

| Key | Value |
|---|---|
| `src_ip` | the address you were given |
| `failures` | how many `fail` events came from it |
| `users` | the names of all users it tried, each one once, in alphabetical order |

**Rules:**

1. Use only events whose `src_ip` equals `ip`.
2. `users` includes everyone it tried, whether the result was `ok` or `fail`.
3. For an address that isn't in the events, `failures` is `0` and `users` is `[]`.

**Examples.** The events are: `b` fails for lee, `b` succeeds for ana, `c` fails for sam:

| Input | Result |
|---|---|
| `summarise_source(events, "b")` | `{'src_ip': 'b', 'failures': 1, 'users': ['ana', 'lee']}` |
| `summarise_source(events, "x")` | `{'src_ip': 'x', 'failures': 0, 'users': []}` |

**Watch out:**

- `failures` counts events, but `users` counts each name once.

### `attach_verdicts`

**Job:** Put each address next to the answer that the reputation service gave for it.

**You get:** `ips`, a list of addresses, and `verdicts`, a list of answers such as `["clean", "bad"]`.

**You return:** A list with one `{"ip": ..., "verdict": ...}` for **every** address, in the order of `ips`.

**Rules:**

1. The service answers in order: the first verdict belongs to the first address, and so on.
2. The service stops early when it reaches its limit, so there can be fewer verdicts than addresses.
3. An address without an answer gets the verdict `"unknown"`.
4. There are never more verdicts than addresses.

**Examples:**

| Input | Result |
|---|---|
| `attach_verdicts(["1.1.1.1"], ["clean"])` | `[{'ip': '1.1.1.1', 'verdict': 'clean'}]` |
| `attach_verdicts(["1.1.1.1", "2.2.2.2"], ["bad"])` | `[{'ip': '1.1.1.1', 'verdict': 'bad'}, {'ip': '2.2.2.2', 'verdict': 'unknown'}]` |
| `attach_verdicts([], [])` | `[]` |

**Watch out:**

- The result always has as many items as `ips`.

### `mask_secrets`

**Job:** Make a copy of an event that is safe to post in a chat.

**You get:** `event`, a dict. It may have `headers`, a dict of header name to value.

**You return:** A copy of the event, with secret header values replaced by `***`.

**Rules:**

1. The secret headers are `authorization`, `cookie` and `x-api-key`. `SECRET_HEADERS` in `lab.py` lists them.
2. Capital letters in a header name don't matter: `Cookie` and `COOKIE` are both secret.
3. Keep the header names as they were written. Only the values change.
4. Everything else in the event stays the same.
5. `headers` can be absent. Then the copy equals the event.
6. The event you were given is evidence. After the call it must be exactly as it was before, including its headers.

**Examples:**

| Input | Result |
|---|---|
| `mask_secrets({"id": 7, "headers": {"COOKIE": "a=b", "Accept": "text"}})` | `{'id': 7, 'headers': {'COOKIE': '***', 'Accept': 'text'}}` |
| `mask_secrets({"id": 8})` | `{'id': 8}` |

**Watch out:**

- A header that isn't secret, such as `Host`, keeps its value.

### `start_case`

**Job:** Open a case for a user, or continue one that already has a history.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `user` | text | `"dana"` |
| `event` | the event that belongs in the case. Any type | `"dana logged in"` |
| `timeline` | list of earlier events. The caller may leave it out | `["old"]` |

**You return:** `{"user": <user>, "status": "open", "timeline": <list of events>}`.

**Rules:**

1. Without a `timeline`, the case holds this one event and nothing else.
2. With a `timeline`, the event is added to the end of that list.
3. Every case that starts without a timeline is independent of all other cases.

**Examples:**

| Input | Result |
|---|---|
| `start_case("ana", "reset")` | `{'user': 'ana', 'status': 'open', 'timeline': ['reset']}` |
| `start_case("ana", "login", ["reset"])` | `{'user': 'ana', 'status': 'open', 'timeline': ['reset', 'login']}` |

**Watch out:**

- An empty case doesn't exist. A new case always holds the event that opened it.

### `dedupe`

**Job:** Remove repeated alerts, so that the analyst reads each finding once.

**You get:** `alerts`, a list of dicts. Each has at least `rule_id`, `user` and `src_ip`.

**You return:** A list of the alerts to keep, in their original order. An empty list gives `[]`.

**Rules:**

1. Two alerts are repeats when they have the same `rule_id`, the same `user` **and** the same `src_ip`.
2. Of each group of repeats, keep the first one.
3. If any of the three values is different, keep both alerts.
4. Other fields, such as `time`, don't matter for this comparison.

**Examples.** All alerts have the same rule:

| Alerts, as user and address | Kept |
|---|---|
| ana from `x`, ana from `x` | the first |
| ana from `x`, ana from `y` | both |
| ana from `x`, ben from `x`, ana from `x` | the first two |

**Watch out:**

- Repeats don't have to be next to each other.

### `triage_queue`

**Job:** Put the most serious alerts at the top.

**You get:** `alerts`, a list of dicts. Each has a `severity`.

**You return:** A list with the same alerts in the new order. An empty list gives `[]`.

**Rules:**

1. The order is critical, high, medium, low.
2. Alerts with the same severity keep the order they had.

**Examples:**

| Severities that go in | Severities that come out |
|---|---|
| medium, critical | critical, medium |
| low, high, medium | high, medium, low |

**Watch out:**

- No alert is added or removed here.

### `nightly_run`

**Job:** Run the whole job, from the lines of the log to the list for the analyst.

**You get:** `lines`, a list of text as in `load_events`, and `allowlist`, the list of our scanners' addresses.

**You return:** `{"alerts": [...], "bad_lines": <whole number>}`.

**Rules:**

1. Read the lines. `bad_lines` is the number of lines that couldn't be read.
2. Put the events in time order and look for brute force, with the default threshold and window.
3. Leave out alerts whose `src_ip` is on the allowlist.
4. Remove repeated alerts.
5. Return the rest in the order of the triage queue.

It uses `load_events`, `build_timeline`, `brute_force_logins`, `is_allowlisted`, `dedupe` and `triage_queue`.

**Examples.** The allowlist is `["192.0.2.9"]`, and each attack is 5 failures and then a success within a few minutes:

| Lines | Alerts for | `bad_lines` |
|---|---|---|
| An attack on ana from `198.51.100.1`, and one broken line | ana | 1 |
| An attack on ana from `198.51.100.1`, then one on ben from the same address | ana, ben | 0 |
| An attack on ana from `192.0.2.9` | nobody | 0 |

**Watch out:**

- One wrong step anywhere in the chain makes the final answer wrong. Check the smaller functions first.

## Order of work

This order goes from short and independent functions to the ones that depend on others. It says nothing about where the
bugs are.

1. `is_allowlisted`, `too_many_resets`, `triage_queue`: one decision each.
2. `load_events`, `parse_time`, `build_timeline`: reading and ordering.
3. `dedupe`, `attach_verdicts`, `summarise_source`: lists in, lists out.
4. `start_case`, `mask_secrets`: one user or one event at a time.
5. `brute_force_logins`, `build_rules`, `run_rules`: the detections.
6. `nightly_run`: last, because it uses many of the others.

## Write-up

- Answer your manager: why did we miss this attack? Use five sentences or fewer, with no Python words.
- Which bugs could have hidden other attacks, and which only made the analyst's work worse? Pick the three you
  would fix first if you could ship only three today.
- The job has been broken for months. What do you run now, over which logs, and who do you tell?
- The dashboard was green. Which two or three numbers or checks would have shown the problem earlier?
- `brute_force_logins` compares every login with every event. When does that become a problem, and what would
  you change?

## Second half: reviews

Now do `review.md`. Spend about 10 minutes on each pull request, without help.
