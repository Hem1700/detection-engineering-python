# Level 18: Running an investigation

A take-home or live investigation gives you logs and a vague question. You are graded on how you think, what you can
prove, and how clearly you write it down. Code is only the tool.

Plan about 2 hours for `problems.py` and 1 hour for the report. The case is described at the top of `problems.py`.

## Words you need

| Word | Meaning |
|---|---|
| Identity | One account in one common spelling, for a person or a program, such as `dana.reyes` |
| Identity provider (`idp`) | The system where staff sign in. It checks the password and the second factor |
| MFA push | A message on your phone that asks "is this you?". You approve or reject it |
| Service account | An account for a program, not for a person |
| CloudTrail | The log of who did what in an AWS account. AWS is Amazon's cloud |
| Role | A set of AWS permissions that someone borrows for a while |
| Access key ID | The public name of an AWS credential, like a username. The secret half is never logged |
| Bucket, object | In AWS storage (S3), a bucket is like a top folder, and an object is one file in it |
| Repository, clone | A project's folder of code on GitHub, and a full copy of it |
| Shared IP | An address that many people use, such as the office or the VPN |
| Security scanner | A tool that the company pays for. It attacks the company's own systems to find weak spots |
| Compromised | An attacker really got into this account |
| Seed | An account that you already know is compromised. The search starts there |
| Containment | The steps that stop an attack from continuing |

## Step 1: scope first

Before you open a log, write down:

- **The question.** "Did someone get in, and what did they reach?" is a question. "Look at the logs" isn't.
- **The sources.** What does each one record, and what does it **not** record?
- **The time range.** Check the first and last event in each source. A gap may look like silence.
- **The known good.** Office IPs, scanners, service accounts, people who are travelling.

In a live interview, ask for these out loud. If nobody answers, state your assumption and go on.

## Step 2: hypotheses

A hypothesis is a claim that the data can **disprove**. Keep at least two, or you will only see what fits your first
idea.

| Hypothesis | What would disprove it |
|---|---|
| This IP sprayed passwords and got in | No successful password from that IP |
| These failures are only typing mistakes | Many accounts, one try each, in a few minutes |
| This user is travelling | A trip, a normal MFA approval, normal work afterwards |

Write down the ideas you rejected too. A reader wants to know why the scary-looking IP is harmless.

## Step 3: make one timeline

### Reading a time

Each source has its own time format. Convert them all to UTC, the one world time, before you compare anything. The
**offset** at the end of a time says how far it is from UTC. Sorting the text goes wrong when the offsets differ.

```python
from datetime import datetime

raw = ["2026-01-05T09:30:00+02:00", "2026-01-05T08:00:00+00:00"]
times = [datetime.fromisoformat(text) for text in raw]
print(sorted(raw)[0])   # 2026-01-05T08:00:00+00:00
print(min(times))   # 2026-01-05 09:30:00+02:00
```

Sorting the text picks the wrong event as the earliest. 09:30 at `+02:00` is 07:30 in UTC.

`timestamp()` gives UTC seconds since the start of 1970, with parts of a second. `int` drops those parts. In Python 3.9,
`fromisoformat` doesn't accept a `Z` at the end, so replace it with `+00:00`.

```python
from datetime import datetime

when = datetime.fromisoformat("1970-01-01T00:00:07.800Z".replace("Z", "+00:00"))
print(when.timestamp(), int(when.timestamp()))   # 7.8 7
print(7800 // 1000)   # 7

print(when.tzinfo is None)   # False
print(datetime.fromisoformat("1970-01-01T00:00:07").tzinfo is None)   # True

try:
    datetime.fromisoformat("last week")
except ValueError:
    print("not a time")   # not a time
```

**Trap:** a time without an offset has `tzinfo` None. Don't guess. Python would silently use the time zone of your own
computer. Set the record aside and count it.

### Fields inside fields

Records hold dictionaries inside dictionaries. Any level can be missing or None, and `None.get(...)` crashes.
`x or {}` gives an empty dictionary if x is None, and `.get` on that is safe.

```python
def city_of(person):
    address = person.get("address") or {}
    return address.get("city")

print(city_of({"address": {"city": "Oslo"}}))   # Oslo
print(city_of({"address": None}), city_of({}))   # None None
```

Before the first `.get`, check that the record is a dictionary at all: `isinstance(record, dict)`.

### Cleaning up names and IPs

```python
import ipaddress

print("Team:Ana.Li".split(":")[-1].lower())   # ana.li
print("ana.li".split("@")[0])   # ana.li

for text in ("192.0.2.7", "backup.example.com"):
    try:
        ipaddress.ip_address(text)
        print(text, "is an IP")
    except ValueError:
        print(text, "is not an IP")
# 192.0.2.7 is an IP
# backup.example.com is not an IP
```

### Lines that are broken

One bad line must not stop the rest. Catch the error inside the loop, count the line, and go on. The word `null` is valid
JSON and becomes None.

```python
import json

good, bad = [], 0
for line in ['{"n": 1}', '{"n": ', "", "null"]:
    if not line.strip():
        continue
    try:
        good.append(json.loads(line))
    except json.JSONDecodeError:
        bad += 1
print(good, bad)   # [{'n': 1}, None] 1
```

### Sorting

Python's sort is **stable**: items with the same key stay in the order they had.

```python
events = [(5, "b"), (3, "x"), (5, "a")]
print(sorted(events, key=lambda e: e[0]))   # [(3, 'x'), (5, 'b'), (5, 'a')]
print(sorted([("ana", True), ("ana", False)]))   # [('ana', False), ('ana', True)]
```

The second line sorts by the whole tuple. `False` comes before `True`.

## Step 4: find the entry point

### Sliding windows

In a **password spray**, one IP tries many different accounts. A fixed 10-minute block can cut an attack in two. A
sliding window doesn't have this problem, as a window can begin at any event. Try each event as the beginning, and look
at what falls inside.

```python
visits = [(0, "ana"), (90, "ben"), (100, "ben"), (150, "cy")]    # (second, name)

for start, _ in visits:
    names = {name for time, name in visits if start <= time <= start + 60}
    print(start, sorted(names))
# 0 ['ana']
# 90 ['ben', 'cy']
# 100 ['ben', 'cy']
# 150 ['cy']
```

Both ends are included here. The set keeps each name once.

### A password isn't an entry

Keep three groups apart:

- **Target:** the attacker tried this account, and the password was wrong.
- **Password known:** the password worked, but the MFA push was never approved.
- **Compromised:** the password worked, and then a push was approved for the same login.

An attacker can send push after push, until the user approves one to make it stop. This is called **MFA fatigue**.

## Step 5: pivoting

A **pivot** takes one fact and asks what else shares it. Three kinds matter most:

| You have | Ask | Danger |
|---|---|---|
| Identity | Which IPs and keys did it use? | The real person is active too |
| IP | Which identities worked from it? | An office or VPN IP joins everyone |
| Credential | Where was this key used, and who made it? | The real service still uses it |

Ask what is **new**. An IP that the user had before the compromise is probably the user. An IP that first appears after
it is a lead.

Each answer can start another pivot. Repeat until nothing new appears. That state is called a **fixpoint**.

```python
used = {("ana", "ip1"), ("ben", "ip1"), ("ben", "ip2"), ("cy", "ip2"), ("di", "ip9")}
people, ips = {"ana"}, set()
rounds = 0
while True:
    new_ips = {ip for who, ip in used if who in people}
    new_people = {who for who, ip in used if ip in new_ips}
    if new_ips == ips and new_people == people:
        break
    ips, people = new_ips, new_people
    rounds += 1
print(sorted(people), sorted(ips))   # ['ana', 'ben', 'cy'] ['ip1', 'ip2']
print(rounds)   # 2
```

This example ignores time and shared IPs. With an office IP in the data it would accuse the whole company.

A failed login from an attacker IP doesn't make that user compromised. It makes them a target. Report targets and
victims separately.

A denied cloud call is different. The key had to be valid for the service to say "access denied". So a denied call can
still prove that a key is stolen.

## Step 6: blast radius

List what the attacker **reached**, not what they tried. Count different objects, not requests.

```python
reads = [("a.csv", True), ("a.csv", True), ("b.csv", True), ("c.csv", False)]
print(len(reads))   # 4
print(len({name for name, worked in reads if worked}))   # 2
print("top/2026/a.csv".split("/", 1))   # ['top', '2026/a.csv']
```

Then list what they **could** have reached with the same access. Every secret in a cloned repository must be treated as
stolen, even if you never see it used.

## Step 7: confidence

Say how sure you are, and why.

| Word | Meaning | Example |
|---|---|---|
| Confirmed | A log record shows it directly | "The key read this object at 14:02 UTC" |
| Likely | Several facts fit, and other causes are weak | "The user clicked the link in the email" |
| Possible | It fits, but so do other causes | "The same group attacked us last year" |
| Unknown | The logs can't answer | "What was done with the data afterwards" |

"We saw no evidence of X" is only useful if you add whether your logs **would** have shown X.

## Step 8: write the report

When all problems are solved, look at your own results. Start Python inside the level folder:

    cd level_18_capstone
    python3
    >>> from problems import *
    >>> events, bad = load_all("data")

The functions don't answer everything, so go back to the raw logs too. Write the report **before** you open
`solutions/level_18_report.md`. Use this template, on one page:

    # Incident report: <short title>
    Status, severity, author, time range examined

    ## Summary
    Three to five sentences. What happened, how bad is it, is it over?

    ## Timeline (UTC)
    | Time | Event | Source | Confidence |

    ## Impact
    What was reached. What was tried and failed. What the logs can't tell you.

    ## Containment
    Ordered steps. For each one: the reason, and what it may break.

    ## Detection gaps
    What should have alerted, and when? Why didn't it help?

    ## New detections
    For each: the logic, the data source, likely false positives.

    ## Ruled out, and open questions

What makes a write-up senior:

- The first three sentences answer: what happened, how bad is it, is it over?
- Every claim has a time in UTC, an identity and a source. Anyone can check it.
- Facts and guesses are kept apart.
- Containment covers every way back in: sessions, passwords, MFA devices, old keys **and new keys**. Removing one stolen
  key while the attacker holds a second one changes nothing.
- It names the cost. Turning off a service key may stop deployments, so say who must agree and how fast.
- Detection gaps come with a fix: the rule, its data source, its likely false positives.
- It lists open questions, with who can answer them.

**If time is short**, use this order: one timeline, one confirmed entry point, the pivot, the blast radius, then the
write-up. Keep the last quarter of the time for writing. A finished report on half the data beats perfect code with no
report.

## Check yourself

Answers are in `solutions/answers_advanced.md`.

### Q1: a stolen service key is also used by the real deploy job. What do you do first?

- A) Watch the key for a day, to learn what the attacker is looking for
- B) Delete the key at once, and let the deploy team find out from errors
- C) Give the job a new key now, and disable the stolen one in minutes
- D) Block the attacker's IP, as the key is then useless to the attacker

### Q2: a log shows 500 reads, but only 80 different files. Which report line is best?

- A) "500 files were stolen", as each read is a separate copy of the data
- B) "80 different files were read", with the times, the key and the bucket
- C) "Up to 500 files were read", as it is safer to give the higher number
- D) "Some files were read", as exact numbers may change later on

### Q3: your pivot from one stolen account now lists 60 of the 70 employees. What is most likely?

- A) The attacker has moved widely, as a stolen account often leads to more
- B) The start time is set too early, so that normal activity looks new
- C) The logs hold duplicate records, so that each person is counted again
- D) The pivot went through a shared IP, such as an office, VPN or proxy

## Interview questions

Answer these out loud after you have written the report. Take two minutes for each, and ten for Q4.

- **Q4, design.** You must build a tool that runs this kind of pivot automatically for every confirmed account takeover.
  Which sources and keys would you link? How do you stop it from accusing the whole company? What may it do without a
  human, and what must wait for one? How would you measure whether it helps?
- Which suspicious IPs did you clear, and what evidence would change your mind?
- `pivot` can be wrong in both directions. Give one way it accuses an innocent person, and one way it misses the
  attacker.
- For each account in your report: can you prove how it was stolen? What do you tell the legal team?
