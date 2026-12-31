# Level 19: Debug and review broken detections

A detection that crashes gets fixed the same day. A detection that runs, looks healthy and finds nothing can
stay broken for a year. This level is about the second kind. Final interviews test it in two ways: "here is some
code, what is wrong with it?" and "here is a pull request, would you approve it?"

A **pull request** (PR) is a change that a teammate wants to add to the shared code. Somebody else reads it first.

**How to work through this level**

1. Read these notes and run the examples.
2. Read `problems.py` for 20 minutes and write down every bug you suspect. Only then run it.
3. When an answer is wrong, find the cause and say it in one sentence. Then fix it. Change one thing at a time.
4. Answer the questions at the end of this page, and review the five pull requests.

## The method

1. **Reproduce.** Run the code on input that shows the problem. No input means no proof.
2. **Shrink.** Remove input until the problem disappears, then put the last piece back.
3. **Guess.** Say one cause out loud, and what you would see if it were true. Then check that one thing.
4. **Fix.** Change the smallest part that explains the problem. One fix at a time.
5. **Test.** Add a test that fails on the old code and passes on the new code. Keep it forever.

A wrong answer is only a **symptom**. The **cause** is the line that made it wrong. They are often in different places.

Don't skip step 3. Changing lines until the output looks right often hides the bug instead of fixing it.

## Reproduce and shrink: an example

The rule should find users with an impossible number of downloads. Someone says it "misses people".

```python
def heavy_users(rows, limit):
    totals = {}
    for user, count in rows:
        totals[user] = count
    return [user for user, total in totals.items() if total >= limit]

rows = [("dana", 40), ("lee", 5), ("dana", 70), ("sam", 2), ("dana", 1)]
print(heavy_users(rows, 100))                           # []
print(heavy_users([("dana", 70), ("dana", 70)], 100))   # []
print(heavy_users([("dana", 140)], 100))                # ['dana']
```

Two rows fail and one row works. So the guess is: "the second row replaces the first instead of adding to it."
If that is true, the total after 70 and 70 is 70. That is quick to check, and it points at one line.

```python
def heavy_users(rows, limit):
    totals = {}
    for user, count in rows:
        totals[user] = totals.get(user, 0) + count
    return [user for user, total in totals.items() if total >= limit]

assert heavy_users([("dana", 70), ("dana", 70)], 100) == ["dana"]    # the new test
print(heavy_users(rows, 100))            # ['dana']
```

To look inside code, put `print(repr(value))` before the line you doubt. `repr` shows quotes and spaces, so you
can see that `'5'` is text and `'dana '` has a space at the end.

## Read a traceback from the bottom

```text
Traceback (most recent call last):
  File "job.py", line 9, in <module>
    print(count_by_country(events))
  File "job.py", line 4, in count_by_country
    country = event["geo"]["country"]
TypeError: 'NoneType' object is not subscriptable
```

1. **Last line:** what went wrong. Something was `None`, and the code used `[...]` on it.
2. **The lines just above it:** where. Line 4, in `count_by_country`.
3. **Further up:** how the program got there. Line 9 called it.

Here `event["geo"]` is `None`. If the key were missing, you would see `KeyError: 'geo'` instead. The place that
crashed is not always the place that is wrong. Ask where the bad value came from.

Sometimes the last frames are inside a library. Go up until you reach a file that you own.

## Silent bugs that matter most in detection code

Look for these first. Each one runs without any error.

| Kind | Question to ask |
|---|---|
| Errors hidden | If this rule crashes on every event, who finds out? |
| Edge of a limit | What happens at exactly the threshold, and exactly the window? |
| Time | Are these real times in UTC, or text? |
| Data lost | Is the number of items out the same as the number in? |
| Shared data | Does this function change something that its caller still uses? |
| Shared memory | Does anything survive from one call to the next? |
| Grouping | Can two victims, or two attackers, end up under one key? |
| Matching | Could a longer or different value also match this? |
| Falsy values | Are 0, `""` and `[]` treated as "not set"? |
| Order | What decides the order, and is it the order I want? |

## Python surprises, and the safe way to write each one

These surprise even people who know the syntax well. Run each example, and change it until you can predict the
result. Bugs of this kind don't crash, so you must recognise them by reading.

### `or` replaces 0 and empty values

`a or b` gives `b` when `a` is `None`, but also when `a` is `0`, `""` or `[]`. To ask "is it missing?", compare with
`None`.

```python
retries = 0
print(retries or 5)                      # 5
print(5 if retries is None else retries) # 0
```

### `in` means something else for text and for lists

In a text, `in` looks for a piece. In a list, it looks for a whole item.

```python
print("cat" in "concatenate")            # True
print("cat" in ["concatenate", "dog"])   # False
```

### Text sorts by its characters

Numbers, times and severity words that are stored as text don't sort by their meaning. Sort by a key that has the
meaning, such as a number, a real time, or the position in a list that you wrote yourself.

```python
print(sorted(["9", "10", "8"]))          # ['10', '8', '9']
print(sorted(["9", "10", "8"], key=int)) # ['8', '9', '10']

sizes = ["small", "medium", "large"]
shirts = ["large", "small", "medium"]
print(sorted(shirts))                    # ['large', 'medium', 'small']
print(sorted(shirts, key=sizes.index))   # ['small', 'medium', 'large']
print(sorted(shirts, key=sizes.index, reverse=True))   # ['large', 'medium', 'small']
```

Sorting never swaps items with an equal key. They keep the order they had, also with `reverse=True`.

### Times with an offset

An **offset** is the difference from UTC, such as `+02:00`. Two offices can write the same moment in different ways.
Python compares the real moments only after you turn the text into a `datetime` that knows its timezone.

```python
from datetime import datetime, timezone

tokyo = datetime.fromisoformat("2026-01-05T18:00:00+09:00")
london = datetime.fromisoformat("2026-01-05T10:00:00+00:00")
print(tokyo < london)                    # True
print("2026-01-05T18:00:00+09:00" < "2026-01-05T10:00:00+00:00")   # False
print(tokyo.astimezone(timezone.utc))    # 2026-01-05 09:00:00+00:00
```

In Python 3.9, `fromisoformat` doesn't accept a `Z` at the end. Replace the `Z` with `+00:00` first.

### `zip` stops at the shorter list

The rest is lost without an error. `zip_longest` keeps going and fills the gaps.

```python
from itertools import zip_longest

hosts = ["web1", "web2", "db1"]
owners = ["ana", "raj"]
print(list(zip(hosts, owners)))          # [('web1', 'ana'), ('web2', 'raj')]
print(list(zip_longest(hosts, owners, fillvalue="nobody")))   # [('web1', 'ana'), ('web2', 'raj'), ('db1', 'nobody')]
```

### A generator can be read only once

Round brackets around a `for` make a **generator**. It produces its items one at a time, and then it is empty. Square
brackets make a list, which you can read as often as you like.

```python
sizes = (n for n in [10, 20, 30])
print(sum(sizes))                        # 60
print(sum(sizes))                        # 0

sizes = [n for n in [10, 20, 30]]
print(sum(sizes), sum(sizes))            # 60 60
```

### A shallow copy shares what is inside

`dict(original)` makes a new outer dictionary, but the lists and dictionaries inside it are still the same ones.
`copy.deepcopy` copies every layer.

```python
import copy

original = {"user": "dana", "tags": ["vip"]}
shallow = dict(original)
shallow["tags"].append("test")
print(original["tags"])                  # ['vip', 'test']

deep = copy.deepcopy(original)
deep["tags"].append("extra")
print(original["tags"])                  # ['vip', 'test']
```

### A default value is made only once

Python creates it when it reads the `def` line, not at each call. So a list there is shared by all calls. The usual
safe way is to use `None` as the default and to make the list inside the function.

```python
def remember(item, box=[]):
    box.append(item)
    return box

print(remember("a"))                     # ['a']
print(remember("b"))                     # ['a', 'b']

def remember_safely(item, box=None):
    if box is None:
        box = []
    box.append(item)
    return box

print(remember_safely("a"))              # ['a']
print(remember_safely("b"))              # ['b']
```

### A function made in a loop

`lambda` makes a small function without a name. It looks up the loop variable when it **runs**, not when it is made.
By then the loop has finished, so every function sees the last value.

```python
greeters = [lambda: name for name in ["dana", "lee"]]
print([greet() for greet in greeters])   # ['lee', 'lee']

greeters = [lambda name=name: name for name in ["dana", "lee"]]
print([greet() for greet in greeters])   # ['dana', 'lee']
```

The second version uses "a default value is made only once" on purpose, to save each value.

### `except` can hide an error

`except: pass` throws the error away, and nobody ever hears about it. Catch it, record it, and then go on.

```python
problems = []
for text in ["5", "five", "6"]:
    try:
        int(text)
    except Exception as error:
        problems.append((text, type(error).__name__))
print(problems)                          # [('five', 'ValueError')]
```

`type(error).__name__` is the class name of the error, as text.

### The key decides what counts as "the same"

When you group or remove repeats, everything with the same key becomes one thing. Too few fields in the key merge
different things. Too many fields keep real repeats apart. A tuple can hold several fields.

```python
visits = [("ana", "paris"), ("ben", "paris"), ("ana", "paris")]
print(len({city for name, city in visits}))           # 1
print(len({(name, city) for name, city in visits}))   # 2
```

## After the fix: was this already used against us?

In detection work, a bug fix has a second half. The old code ran on real logs, so it may have missed real
attacks. After fixing it:

- Work out **when** the bug arrived, from the file's history.
- Run the fixed rule over the logs from that whole period.
- Triage what it finds as if it were new. It may be an old, live intrusion.
- Look for the same mistake in other rules.
- Tell people. "We were blind to this from March to June" is uncomfortable and necessary.

## Review a detection pull request

Read the description first and write down what it **claims**. Then check whether the code does that.

1. **Behaviour:** what would an attacker do, and does this logic see it?
2. **Coverage:** is there another API, tool or path to the same result?
3. **Fields:** who controls each field? A user agent, a hostname and a file name can all be chosen by an
   attacker.
4. **Exclusions:** what is the worst thing that could hide in here? Is it narrow, owned, and does it expire?
5. **Grouping:** does the key match the threat? One victim, one source and one session are different questions.
6. **Threshold:** which data supports the number? Ask for a backtest.
7. **Tests:** is there a real attack, a normal case, and a case at the edge? Would they fail if the rule broke?
8. **Operations:** who owns it, what does the analyst do first, and does the alert say who, what, where and
   when?

You won't find every problem, so put them in order. Say what **blocks** the merge, what should be fixed soon,
and what is only a preference.

## Write comments people can act on

A weak comment is "This exclusion is too broad."

A strong comment has the risk, an example and a way forward: "Anyone can set this header, so an attacker who
copies it is never seen. Could we match the job's role ID instead? I'm happy to pair on it."

Say what is good too. A person who feels attacked stops sending you pull requests, and then nobody reviews their
rules.

## Check yourself

Answers are in `solutions/answers_advanced.md`.

### Q1: after a code clean-up, a rule went from 20 alerts a week to none. Tests pass. What first?

- A) Lower the threshold until the rule fires once again
- B) Read the whole clean-up line by line for mistakes
- C) Replay a stored real attack through the new version
- D) Wait one more week, because quiet weeks do happen

### Q2: a PR excludes devices whose name starts with `corp-`. Which question matters most?

- A) How many alerts a week does the exclusion remove?
- B) Who can set the device name, and is it verified?
- C) Does the match ignore upper and lower case names?
- D) Has the device team agreed to this naming format?

### Q3: you fixed a bug that hid an attack. Which test is worth the most?

- A) One that runs the function on a normal log line
- B) One that checks the function still returns a list
- C) One that checks that the rule file loads in CI
- D) One that fails on the old code and passes on new

## Interview questions

Answer these out loud after solving the problems. Yesterday's missed attack is the one in problem 15.

- Answer your manager: why did we miss this attack? Use five sentences or fewer, with no Python words.
- Which bugs could have hidden other attacks, and which only made the analyst's work worse? Pick the three you
  would fix first if you could ship only three today.
- The job has been broken for months. What do you run now, over which logs, and who do you tell?
- The dashboard was green. Which two or three numbers or checks would have shown the problem earlier?
- `brute_force_logins` compares every login with every event. When does that become a problem, and what would
  you change?

### Q4: debugging story (3 minutes, spoken)

"A detection was running for six months and missed a real attack because of a bug. You find the bug today. Walk
me through the next 24 hours." Cover proof, the fix, the logs from those six months, who you tell, and how you
stop the same kind of bug in 300 other rules.

## Review these pull requests

There are five. Each author is a capable teammate who wants to merge today. Spend about 10 minutes on each one,
without help. Write your comments as you would send them, in the space below each one. Then score yourself with
`solutions/level_19_review.md`.

For each one, decide: **approve**, **approve after changes**, or **block**. Name the biggest problem first. Also
say what is good.

The queries are pseudo-code. Don't spend time on the syntax. A `+` at the start of a line means that the pull
request adds this line.

### PR 1: Quiet the "access key from a new network" rule

**Author's description:** This rule paged us 44 times in the last 30 days. I checked every one. 41 were our own
Terraform jobs, which run on build machines that change network often. This removes them. The other 3 alerts
still fire in my backtest. Volume drops by 93%.

```text
source:   cloudtrail
where:    userIdentity.accessKeyId is a long-lived key
          AND network_owner(sourceIPAddress) not seen for this key in 30 days
+         AND NOT userAgent CONTAINS "Terraform"
group by: userIdentity.accessKeyId
severity: high
```

**Your review**

- Decision:

- Biggest problem, with an example of how it fails:

- Other problems:

- What you would ask for instead:

- What is good:

### PR 2: Reduce noise from container shells

**Author's description:** The payments team opens shells in their containers for a nightly reconciliation job.
It makes about 30 alerts a week and on-call has stopped reading them. I spoke to the payments lead, who
confirmed that the job is expected. All other namespaces are still covered.

```text
source:   kubernetes audit log, production clusters
where:    objectRef.resource = "pods" AND objectRef.subresource = "exec"
+         AND NOT objectRef.namespace = "payments"
alert:    "{user.username} opened a shell in {objectRef.namespace}/{objectRef.name}"
severity: high
owner:    platform-detection
runbook:  runbooks/container-shell.md
```

**Your review**

- Decision:

- Biggest problem, with an example of how it fails:

- Other problems:

- What you would ask for instead:

- What is good:

### PR 3: Detect attackers creating permanent access in AWS

**Author's description:** After stealing a session, attackers create credentials that outlast it. This rule
catches an attacker who makes permanent access for themselves. It closes the "AWS persistence" gap on our
coverage map. I ran it on 90 days of logs: 6 results, all from the onboarding tool, which is now excluded by its
exact role ID.

```text
source:   cloudtrail
where:    eventName = "CreateAccessKey"
          AND errorCode is empty
          AND requestParameters.userName != userIdentity.userName
          AND userIdentity.sessionContext.sessionIssuer.principalId != "<onboarding tool role ID>"
alert:    "{userIdentity.arn} created an access key for {requestParameters.userName} from {sourceIPAddress}"
severity: high
owner:    cloud-detection
runbook:  runbooks/aws-new-key.md
```

**Your review**

- Decision:

- Biggest problem, with an example of how it fails:

- Other problems:

- What you would ask for instead:

- What is good:

### PR 4: Password spray rule

**Author's description:** Finds one address that tries a common password against many accounts. It has unit
tests for a hit and a miss, and both pass. I backtested 30 days and got 12 alerts. All 12 were staff who had
forgotten their password, so the false positives are harmless.

```python
from collections import Counter

def password_spray(events, threshold=10):
    """events: sign-ins from the last 30 minutes."""
    failures = Counter()
    for event in events:
        if event["result"] == "fail":
            failures[(event["src_ip"], event["user"])] += 1
    return [{"rule_id": "password-spray", "src_ip": ip, "user": user, "failures": count}
            for (ip, user), count in failures.items() if count >= threshold]

def fail(user):
    return {"src_ip": "198.51.100.7", "user": user, "result": "fail"}

assert len(password_spray([fail("dana")] * 10)) == 1
assert password_spray([fail("dana")] * 9) == []
```

**Your review**

- Decision:

- Biggest problem, with an example of how it fails:

- Other problems:

- What you would ask for instead:

- What is good:

### PR 5: Mass download from the document store

**Author's description:** Leadership asked for insider-threat coverage by Friday. This alerts when somebody
downloads a lot of files. 500 felt like a sensible number. I made it critical so that nobody misses it. I'll
write the runbook once we see what it finds.

```text
source:    document store audit log
where:     action = "download"
group by:  user, 1 hour window
threshold: count(events) >= 500
alert:     "Suspicious download activity detected"
severity:  critical (pages on-call, day and night)
owner:     TBD
runbook:   TBD
```

**Your review**

- Decision:

- Biggest problem, with an example of how it fails:

- Other problems:

- What you would ask for instead:

- What is good:

### When you finish

- Which PR was hardest to argue against, and why?
- Read your comments again as the author. Which one would you rewrite?
- Write three questions that belong in your team's pull request template, so that a reviewer never has to ask.
