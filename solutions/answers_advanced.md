# Answers for the advanced levels

Design answers list what a strong reply covers. There is more than one good design.

## Level 11
- **Q1: B.** Forty minutes of events arrive together and look like a burst. Use event time for the logic, and
  watch the delay between event and arrival.
- **Q2: C.** It limits repeat alerts. It doesn't change what is detected, and it needs a little extra state.
- **Q3: A.** Without sorted times, moving the left edge forward would drop events that still count.
- **Q4:** Split by `src_ip`, because the rule groups by it, so one worker sees all events for an IP. A rule that
  groups by user needs its own split. If one IP sends 40% of traffic, one worker is overloaded (a **hot key**).
  Options: count distinct users approximately, cap the stored failures per IP once it has alerted, or count in two
  stages by splitting on (IP, user) first and merging.

**Lab write-up**
- Impossible travel: require a new device or failed MFA too, leave out known VPN networks, and use it as a risk
  score instead of an alert.
- Restart: the memory is lost and the attack may be missed. Save the state regularly, or replay the last window
  of events on startup.
- 100,000 IPs: remove idle IPs, set a maximum, and alert when it is reached. Per-IP rules can't see this attack
  anyway, so add a company-wide failure rate rule.

## Level 12
- **Q1: C.** `.*` is greedy and runs to the last " port".
- **Q2: A.** Keep the records, make the loss visible and replay once the parser is fixed. 2% may be exactly the
  records that matter.
- **Q3: B.** Rules depend on the common schema, so a new source only needs a mapping. Keep the raw logs too.
- **Q4:** `r"^(\S+) - \w+ .* (\d{3})$"`. An attacker could request a path such as `/x 200`, so that a pattern
  without the `$` reads a fake status.

**Lab write-up**
- They can split and join text (`"Down"+"loadString"`), use variables or use another tool. PowerShell script block
  logging (Event ID 4104) records the code when it runs, and network and process data show the download itself.
- With no year, December logs read in January get the wrong year. With no timezone, events from different servers
  sort wrongly and windows break.

## Level 13
- **Q1: D.** The filter trusts a name that someone can choose. Exclude specific accounts, with a second condition.
- **Q2: A.** Replaying known-bad data tests behaviour. The others check only paperwork or format.
- **Q3: B.** Silence looks like safety. Check that needed fields are present in recent data.
- **Q4:** Schema check and unit tests in CI, a backtest that reports daily volume, review by a second engineer,
  silent mode for a week or two with a volume limit, then live. Roll back by reverting in git. Each rule has an
  owner, a runbook and a review date. Retire it when its threat or data source is gone, and record why.

**Lab write-up**
- Use Python when you need state, joins, statistics or lookups.
- Add `group_by`, `window` and `count` keys, and let the engine use the sliding window from level 11.
- Track how often each field is filled per source, and alert on a sudden drop. Replay test events daily.

## Level 14
- **Q1: C.** It is one signal repeated. You may want a separate rule for the sudden volume.
- **Q2: A.** Something common such as a proxy links unrelated alerts.
- **Q3: D.** Totals are harder to explain, so the alert must list the signals behind the score.
- **Q4:** Example: new country 20, MFA reset 30, first admin API use 25, mass download 40, impossible travel 15
  (noisy), threshold 70. The order and the reasons matter more than the numbers. Check by scoring 90 days of
  history: do past incidents pass the threshold, and how many normal users do?

**Lab write-up**
- Use a longer, cheaper window for the most serious signals, such as 7 days with a higher threshold.
- Ignore proxies, NAT addresses, scanners and shared service hosts. You lose real links through them, so still
  show them inside the incident.

## Level 15
- **Q1: B.** Slow growth trains the baseline. Add a fixed upper limit and compare with peers.
- **Q2: D.** Peers give a useful baseline from day one. New accounts are also a common attack target.
- **Q3: A.** Without the base rate you can't work out precision.
- **Q4:** Real alerts: 20 x 0.9 = 18. False: about 2,000,000 x 0.001 = 2,000. Total about 2,018 a day, and 0.9%
  real. Don't send that to people. Use it as a risk signal or combine it with another condition.

**Lab write-up**
- All `co.uk` domains would be counted together, giving false alerts and hiding real ones. Use the Public Suffix
  List.
- The variation rises well above 0.1 and `is_beacon` misses it. Add how rare the destination is, the steady
  size of the requests, and long-term contact count.
- Use a history that ends some days ago, leave out days that already alerted, and add fixed limits.

## Level 16
- **Q1: A.** The cursor has moved past the events, so nobody looks at them again.
- **Q2: D.** Only a test from end to end proves that every step works.
- **Q3: C.** Nothing is lost and urgent alerts still reach someone.
- **Q4:** Options: wait 6 hours (accurate, far too slow), run now and run again later over the same period (more
  cost, needs stable IDs), or keep windows open and update alerts (complex). A good choice: detect on arrival, run
  again after 6 hours, and drop repeats by ID.

**Lab write-up**
- After several failures, move that alert to a **dead letter** store, alert on it, and continue. Then the cursor can
  advance without losing anything.
- Severity and enrichment can change between runs. The ID would change too, and duplicates would get through.
- Both read the same cursor and send the same alerts, and the slower one may move the cursor backwards. Use a lock.
  Stable IDs limit the harm.

## Level 17
- **Q1: B.** The proposal is useful and the control sits outside the model. Confidence can be manipulated, and a log
  only tells you afterwards.
- **Q2: C.** Rule of three: 3 / 15 = 20%.
- **Q3: A.** Going from 98% to 91% means missing 9% of attacks instead of 2%, over four times as many.
- **Q4:** No complaints isn't evidence, because nobody complains about an attack they haven't noticed. Ask how many
  of the 10,000 were re-checked. Offer: review a random sample, send in simulated attacks, report missed attacks
  with their uncertainty, and widen auto-closing one alert type at a time with an off switch.

**Lab write-up**
- It's a strict measure. Also report "attacks closed without a human", which is the real harm, and how much work
  goes to people.
- Log the redacted input, the full trace with model and prompt version, and the decision with who or what made it.
  Keep it as long as your incident records.
- Everything goes to `needs_human`, sorted by plain rule severity. The rules must work without the model.

## Level 18

- **Q1: C.** It removes the attacker's access in minutes and keeps deployments working. A teaches you something,
  but the attacker keeps reading data. B is right if a new key would take hours, or if damage is happening now,
  but then warn the team. D fails as soon as the attacker changes IP.
- **Q2: B.** It says what the log proves, and anyone can check it. A counts repeated reads as files. C sounds
  careful, but the number is wrong. D hides a fact that you have.
- **Q3: D.** One shared IP links everyone who works behind it. A does happen, but check the simple cause first. B
  adds a few wrong IPs, seldom most of the company. C changes counts, not the number of different people.
- **Q4, a good answer covers:**
  - Sources: identity provider, cloud, code host, VPN, endpoints. Link by identity, IP, credential ID, session ID
    and device ID.
  - Limits: a list of shared IPs, only values that are new for the identity, a time limit, and a maximum number of
    steps. Stop and ask a human if one step adds more than about 5 identities.
  - Weight: a shared session or key is strong evidence. A shared IP is weak evidence.
  - Without a human: collect data, build the timeline, add context, close sessions of the one confirmed account.
  - With a human: disabling service keys, locking many accounts, contacting customers.
  - Measure: replay old incidents. Compare the accounts found with the final report (missed and wrongly accused),
    and compare the time to a full scope before and after.

**Lab write-up, spoken questions:**

- **Cleared IPs:** the office, the approved scanner, the traveller's IP and the second spray IP. For the traveller,
  a "no, that wasn't me" would change the verdict. For the scanner, a success on an account that isn't its own. For
  the second spray, any success, or a shared key or session with the attacker.
- **How `pivot` goes wrong:** it accuses an innocent person if they share a hotel, mobile or home network with the
  attacker, or if the victim moves to a new IP. It misses an attacker who uses an IP that the victim used before,
  such as the company VPN, or who moves to a new account from a new IP. A stolen key ID would link the second case.
- **The second account:** no, the logs don't prove how its key was stolen. They prove that the key was used from an
  IP that the attacker used 25 minutes earlier. Tell legal: "Files were read. We can show which, when and with
  which key. We believe the key came from a cloned repository, and we are checking that now."

The model report is in `solutions/level_18_report.md`. Yours can look different and still be right. Check that you
have both IPs, both accounts, both keys, five repositories, 55 objects, and a clear "is it over?".

## Level 19
- **Q1: C.** It tells you in minutes whether the rule is blind. B may find the cause, so do it second. A hides
  the problem, and D leaves you blind for another week.
- **Q2: B.** If a user or an attacker can choose the name, the exclusion is an off switch. The other questions
  are fair, but they come after this one.
- **Q3: D.** It proves that the test sees the bug, and it stops the bug from coming back. The others pass on the
  broken code too.
- **Q4:** a strong answer covers these, in order:
  1. **Prove it.** Replay the missed attack through the old rule, shrink it to a small case, and name the cause.
  2. **Tell people early.** The incident lead and your manager hear today that there was a blind spot, with its
     dates. Don't wait for the full picture.
  3. **Fix it.** The smallest change, a test that fails on the old code, a review, and a quick release.
  4. **Look back.** Run the fixed rule over all six months. Triage the results as live. If the logs are gone,
     say which period can't be checked.
  5. **Look sideways.** Search the other 300 rules for the same pattern. Add a CI check for that kind of bug,
     and replay a known attack through every rule on a schedule.
  6. **Write it up without blame.** Ask why the review, the tests and the monitoring all let it through.

### Every bug in the file

There are 12. `load_events`, `parse_time` and `nightly_run` were correct.

| Function | Symptom | Cause | Lesson |
|---|---|---|---|
| `build_timeline` | Events from different offices are in the wrong order | Times were compared as text, so the offset was ignored | Parse to UTC first, then compare |
| `brute_force_logins` | Exactly 5 failures raised nothing | `>` instead of `>=` | Test at the limit and one below it |
| `too_many_resets` | One admin reset was allowed, though the limit is 0 | `or` treats 0 as "not set" | Use `is None` when 0 is a real value |
| `build_rules` | Every rule looked for the last rule's actions | A function made in a loop reads the loop variable when it runs | Save the value: `lambda event, actions=actions:` |
| `run_rules` | A crashed rule looked like a quiet rule | A bare `except` with `pass` | Catch `Exception`, record it, and alert on it |
| `is_allowlisted` | `10.0.0.50` was trusted because of `10.0.0.5` | `in` between two pieces of text finds parts | Compare whole values, and use `ipaddress` for ranges |
| `summarise_source` | The list of users was always empty | A generator was read twice, and it was already used up | Use a list if you need the data more than once |
| `attach_verdicts` | Addresses without a verdict disappeared | `zip` stops at the shorter list | Compare the number in and out, and show "unknown" |
| `mask_secrets` | The stored evidence lost its token | `dict(event)` copies only the outer level | Use `copy.deepcopy` for nested data |
| `start_case` | Lee's case contained Dana's events | A default list is created once and shared by all calls | Use `None` as the default, and make the list inside |
| `dedupe` | The second victim was dropped | The key had no user in it | The key must hold everything that makes two alerts different |
| `triage_queue` | Low came before medium | Severity was sorted alphabetically | Give severity an explicit order |

**Why the attack was missed.** Three bugs each hid it, or part of it. The threshold ignored exactly 5 failures.
The allowlist treated the attacker as our scanner. The dedupe key would have dropped Lee's alert. Fixing one or
two is not enough, which is why you rerun the whole attack after each fix.

**Which three first?** One good answer is the allowlist, the closure in `build_rules`, and the bare `except`.
The first two hide attacks completely, and the third hides the fact that a rule is dead. The threshold is a
strong choice too. What matters is that you rank by "attack hidden" before "analyst slowed down".

**What would have shown it earlier?** Replay a known attack every day and alert if it stays quiet. Track errors
per rule, and alerts per rule against its normal level. Compare the number of items going in and out of each
step.
