# Level 18: Running an investigation

A take-home or live investigation gives you logs and a vague question. You are graded on how you think, what
you can prove, and how clearly you write it down. Code is only the tool.

## Scope first

Before you open a log, write down:

- **The question.** "Did someone get in, and what did they reach?" is a question. "Look at the logs" isn't.
- **The sources.** What does each one record, and what does it **not** record?
- **The time range.** Check the first and last event in each source. A gap may look like silence.
- **The known good.** Office IPs, scanners, service accounts, people who are travelling.

In a live interview, ask for these out loud. If nobody answers, state your assumption and go on.

## Hypotheses

A hypothesis is a claim that the data can **disprove**. Keep at least two, or you will only see what fits your
first idea.

| Hypothesis | What would disprove it |
|---|---|
| This IP sprayed passwords and got in | No successful password from that IP |
| These failures are only typing mistakes | Many accounts, one try each, in a few minutes |
| This user is travelling | A trip, a normal MFA approval, normal work afterwards |

Write down the ideas you rejected too. A reader wants to know why the scary-looking IP is harmless.

## Make one timeline

Each source has its own time format. Convert them all to UTC before you compare anything. Sorting the text
goes wrong when the offsets differ.

```python
from datetime import datetime, timezone

raw = ["2026-01-05T09:30:00+02:00", "2026-01-05T08:00:00+00:00"]
utc = [datetime.fromisoformat(t).astimezone(timezone.utc) for t in raw]
print(sorted(raw)[0])                    # 2026-01-05T08:00:00+00:00
print(min(utc).strftime("%H:%M"))        # 07:30
```

The first line picks the wrong event as the earliest. In Python 3.9, `fromisoformat` also refuses a `Z` at the
end, so replace it with `+00:00`.

**Trap:** a time without an offset. Don't guess. Set the record aside and count it.

## Pivoting

A **pivot** takes one fact and asks what else shares it. Three kinds matter most:

| You have | Ask | Danger |
|---|---|---|
| Identity | Which IPs and keys did it use? | The real person is active too |
| IP | Which identities worked from it? | An office or VPN IP joins everyone |
| Credential | Where was this key used, and who made it? | The real service still uses it |

Ask what is **new**. An IP that the user had before the compromise is probably the user. An IP that first
appears after it is a lead.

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
print(sorted(people), sorted(ips))       # ['ana', 'ben', 'cy'] ['ip1', 'ip2']
print(rounds)                            # 2
```

This example ignores time and shared IPs. With an office IP in the data it would accuse the whole company.

A failed login from an attacker IP doesn't make that user compromised. It makes them a **target**. Report
targets and victims separately.

A denied cloud call is different. The key had to be valid for the service to say "access denied". So a denied
call can still prove that a key is stolen.

## Blast radius

List what the attacker **reached**, not what they tried. Count different objects, not requests.

```python
reads = [("a.csv", True), ("a.csv", True), ("b.csv", True), ("pay.csv", False)]
print(len(reads))                                    # 4
print(len({name for name, worked in reads if worked}))   # 2
```

Then list what they **could** have reached with the same access. Every secret in a cloned repository must be
treated as stolen, even if you never see it used.

## Confidence

Say how sure you are, and why.

| Word | Meaning | Example |
|---|---|---|
| Confirmed | A log record shows it directly | "The key read this object at 14:02 UTC" |
| Likely | Several facts fit, and other causes are weak | "The key came from the cloned repository" |
| Possible | It fits, but so do other causes | "The two campaigns are the same group" |
| Unknown | The logs can't answer | "What was done with the data afterwards" |

"We saw no evidence of X" is only useful if you add whether your logs **would** have shown X.

## What makes a write-up senior

- The first three sentences answer: what happened, how bad is it, is it over?
- Every claim has a time in UTC, an identity and a source. Anyone can check it.
- Facts and guesses are kept apart.
- Containment covers every way back in: sessions, passwords, MFA devices, old keys **and new keys**. Removing
  one stolen key while the attacker holds a second one changes nothing.
- It names the cost. Turning off a service key may stop deployments, so say who must agree and how fast.
- Detection gaps come with a fix: the rule, its data source, its likely false positives.
- It lists open questions, with who can answer them.

## If time is short

Use this order: one timeline, one confirmed entry point, the pivot, the blast radius, then the write-up. Keep
the last quarter of the time for writing. A finished report on half the data beats perfect code with no report.
