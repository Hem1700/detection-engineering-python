# Lab 19: the detection file that "works"

Target time: 2 hours, plus time for the reviews. Run `python3 check.py 19`.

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

## The situation

You joined the team last week. The person who wrote `lab.py` has left. It runs every night, it has never
crashed, and the dashboard is green.

Yesterday an employee reported a strange login. The logs show that `10.0.0.50` guessed the passwords of two
people, Dana and Lee, with 5 failures and then a success for each. The job read those logs and raised nothing.

Your manager asks two questions: "Why did we miss it?" and "What else are we missing?"

`lab.py` is full of broken code, and this time you don't write it from nothing. Find the bugs and fix them. Some
functions are correct. Keep the function names and the arguments that callers use.

## How to work

1. **Before you run the checker**, read `lab.py` for 20 minutes. Compare each function with the rules below, and
   write down every bug you suspect. In an interview there is no checker.
2. Run the checker and compare it with your list.
3. For each failure, reproduce it yourself in a few lines. Say the cause in one sentence, then fix it.
4. Fix one thing at a time, and run the checker after each fix.

A failed check shows a symptom. The end-to-end check at the bottom needs several fixes before it passes.

## Correct behaviour

An event looks like `{"time": "2026-01-05T10:00:00Z", "user": "dana", "src_ip": "10.0.0.50", "result": "fail"}`.
The result is `ok` or `fail`. Some functions use events with other fields, as described.

**`load_events(lines)`** returns `(events, bad)`. Blank lines are skipped. `bad` counts the lines that are not
valid JSON, and the lines after a bad one are still read.

**`parse_time(text)`** returns an aware UTC datetime. It accepts a final `Z`, any offset, or no timezone, which
means UTC. Bad text raises `ValueError`.

**`build_timeline(events)`** returns a new list, ordered by when each event really happened, oldest first. Our
offices write times with different offsets. Events at the same moment keep their order.

**`brute_force_logins(events, threshold=5, minutes=10)`** looks at each `ok` event. It counts the same user's
`fail` events from the `minutes` before it (exactly that old still counts). With at least `threshold` failures,
it adds `{"rule_id": "brute-force", "severity": "high", "user", "src_ip", "time"}`, using the `ok` event's
values.

**`too_many_resets(resets, settings)`** is `True` when `resets` is above the group's `max_mfa_resets`. If the
setting is missing or `None`, the limit is 3. The admin group's limit is 0, so one reset is already too many.

**`build_rules(watchlist)`** takes `{rule name: set of actions}` and returns `{rule name: function}`. Each
function takes one event, and is `True` when `event["action"]` is in that rule's own set.

**`run_rules(rules, events)`** returns `{"alerts": [...], "errors": [...]}`:

- alert: `{"rule_id", "event"}`, ordered by rule and then event
- error: `{"rule_id", "error"}` with the exception's class name, such as `KeyError`. A rule stops at its first
  error and keeps the alerts it already raised. The next rule still runs.

**`is_allowlisted(ip, allowlist)`** is `True` only when `ip` is exactly one of the addresses in the list.
Entries are single addresses, never ranges.

**`summarise_source(events, ip)`** returns `{"src_ip", "failures", "users"}`: the number of `fail` events from
that address, and the sorted, unique names of every user it tried, whatever the result.

**`attach_verdicts(ips, verdicts)`** returns one `{"ip", "verdict"}` for **every** address, in order. The
reputation service answers in order and stops early when it reaches its limit. An address with no answer gets
`"unknown"`. The service never returns more verdicts than addresses.

**`mask_secrets(event)`** returns a copy where the values of secret headers are `***`. Header names ignore case,
and `headers` can be absent. The event you pass in is evidence and must not change.

**`start_case(user, event, timeline)`** returns `{"user", "status": "open", "timeline"}`. Without a timeline,
the case starts with this event only. With one, the event is added to the end of that list.

**`dedupe(alerts)`** drops an alert when an earlier one has the same rule, the same user and the same address.
It keeps the original order.

**`triage_queue(alerts)`** orders alerts as critical, high, medium, low. Alerts with the same severity keep
their order.

**`nightly_run(lines, allowlist)`** runs the whole job and returns `{"alerts", "bad_lines"}`.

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
