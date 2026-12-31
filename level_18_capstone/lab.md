# Lab 18: capstone investigation

Target time: 3 hours. About 2 hours for the code and 1 hour for the report. Run `python3 check.py 18`.

## Scenario

You are on call at Larkfield, a fictional software company. It is the evening of Wednesday 11 March 2026. A
stranger has emailed the finance team and claims to have "customer files". There is no proof attached.

You have logs from 9 to 11 March 2026 in `data/`. Find out whether someone got in, how, and what they reached.
All names, IPs and keys are invented.

What you know: staff work from the office, from home or through the VPN. The company pays for a security scanner.
Some staff travel. Service accounts have names that start with `svc-`.

## The goal

You turn three different logs into one shared format, sort them into one timeline and follow an intruder through it.
Each function answers one question that an investigator asks: who was attacked, who was really entered, where did it
spread, and what was reached? A security team needs these answers before it can remove an attacker completely. The
code finds the facts, and your report explains them.

## Words you need

| Word | Meaning |
|---|---|
| Capstone | A final project that uses everything from the earlier levels |
| Identity | One account in one common spelling, for a person or a program. Example: `dana.reyes` |
| Identity provider (`idp`) | The system where staff sign in. It checks the password and the second factor |
| MFA push | A message on your phone that asks "is this you?". You approve or reject it |
| Session | The time that you stay signed in after a login |
| AWS | Amazon Web Services, a cloud provider |
| CloudTrail | The AWS log of who did what in an AWS account |
| ARN | The full, unique AWS name of a user, role or other thing |
| IAM user | An AWS account for one person or program, with its own long-lasting credentials |
| Role, `AssumedRole` | A set of permissions that someone borrows for a while. The log then shows the role, not the person |
| `principalId` | A text that says who used the role. It looks like `AROA1:dana.reyes@example.com` |
| Access key ID | The public name of an AWS credential, like a username. The secret half is never logged |
| `CreateAccessKey` | The AWS call that makes a new access key |
| `errorCode` | A field that AWS adds only when a call failed, such as `AccessDenied` |
| S3, bucket, object | S3 is file storage in AWS. A bucket is like a top folder, and an object is one file in it |
| `GetObject` | The AWS call that reads one object from a bucket |
| Object key | The name of an object, such as `a/b.txt`. It has nothing to do with an access key |
| GitHub audit log | GitHub's record of who did what |
| Repository, repo | A project's folder of code on GitHub, written as `owner/name` |
| `git.clone` | Downloading a full copy of a repository |
| VPN | A private connection into the company network. Many people share its IP address |
| Shared IP | An address that many people use, such as the office or the VPN |
| Service account | An account for a program, not a person |
| Security scanner | A tool the company pays for. It attacks its own systems on purpose, to find weak spots |
| UTC | The one world time that logs are compared in. `Z` at the end of a time means UTC |
| Offset | The difference between a local time and UTC, such as `+01:00` |
| Password spray | One source tries passwords on many different accounts |
| Window | A stretch of time of a fixed length |
| Compromised | An attacker really got into this account |
| Seed | An account that you already know is compromised. The search starts there |
| Pivot | Use one fact to find the next: from an account to an IP, from that IP to another account |
| Blast radius | Everything that the attacker reached |
| Containment | The steps that stop an attack from continuing |

## Files

| File | Content |
|---|---|
| `idp.jsonl` | Identity provider: passwords, MFA pushes, sessions |
| `aws.jsonl` | AWS CloudTrail for account 111122223333 |
| `github.jsonl` | GitHub audit log |
| `context.json` | GitHub login names, shared IPs, approved scanner IPs |

Each log has one JSON record per line. Some lines are broken, some fields are missing or null, and records are
out of order.

- Identity provider actions: `user.authentication.password`, `user.mfa.push`, `user.session.start`. A push event
  has the IP of the **login that asked for it**, not of the phone.
- A push that isn't approved, because it was rejected or timed out, has the result `FAILURE`.

## Your data

One raw record from each source, and what `normalise` returns for it:

```python
idp_record = {'uuid': 'idp-059b806e',
 'published': '2026-03-09T01:00:00.306Z',
 'eventType': 'user.authentication.password',
 'actor': {'alternateId': 'test-user-01@larkfield.example'},
 'client': {'ipAddress': '192.0.2.200'},
 'outcome': {'result': 'FAILURE', 'reason': 'INVALID_CREDENTIALS'}}
normalise("idp", idp_record, logins)
# {'time': 1773018000,
#  'source': 'idp',
#  'identity': 'test-user-01',
#  'ip': '192.0.2.200',
#  'action': 'user.authentication.password',
#  'success': False,
#  'target': None,
#  'key': None}

aws_record = {'eventTime': '2026-03-09T02:17:29Z',
 'eventSource': 's3.amazonaws.com',
 'eventName': 'GetObject',
 'awsRegion': 'eu-west-1',
 'sourceIPAddress': '10.20.0.8',
 'userIdentity': {'type': 'IAMUser',
                  'userName': 'svc-reports',
                  'arn': 'arn:aws:iam::111122223333:user/svc-reports',
                  'accountId': '111122223333',
                  'accessKeyId': 'AKIAEXAMPLEREPORT001'},
 'requestParameters': {'bucketName': 'larkfield-customer-exports',
                       'key': '2026/03/customers-018.csv'},
 'responseElements': None}
normalise("aws", aws_record, logins)
# {'time': 1773022649,
#  'source': 'aws',
#  'identity': 'svc-reports',
#  'ip': '10.20.0.8',
#  'action': 'GetObject',
#  'success': True,
#  'target': 'larkfield-customer-exports/2026/03/customers-018.csv',
#  'key': 'AKIAEXAMPLEREPORT001'}

github_record = {'@timestamp': 1773025278264,
 'action': 'git.clone',
 'actor': 'Svc-CI',
 'actor_ip': '10.20.0.5',
 'repo': 'larkfield/mobile-app',
 'visibility': 'private'}
normalise("github", github_record, logins)
# {'time': 1773025278,
#  'source': 'github',
#  'identity': 'svc-ci',
#  'ip': '10.20.0.5',
#  'action': 'git.clone',
#  'success': True,
#  'target': 'larkfield/mobile-app',
#  'key': None}

```

In these calls, `logins` is the `github_logins` dict from `context.json`. It maps a GitHub login in lower case to an
identity.

## Function by function

`load_context` and `iso` are already written. Use them. The examples below are invented and have nothing to do with
the real logs. In them, short names such as `A` or `HOME` stand for IP addresses, and times are small numbers of
seconds.

After `normalise`, every function works with **events**: dicts in the common format. A **timeline** is a list of
events.

When a function returns a dict, return a plain `dict`. The checker also compares types, so a `defaultdict` or a
`Counter` fails.

### `normalise`

**Job:** Translate one raw record into the common format, like filling in the same form for three different offices.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `source` | text: `"idp"`, `"aws"` or `"github"` | `"idp"` |
| `record` | anything that can come out of JSON. Usually a dict | see "Your data" |
| `logins` | dict of GitHub login in lower case to identity | `{"dana-codes": "dana.reyes"}` |

**You return:** A dict with exactly the eight keys below. Return `None` if the record is bad.

This table shows which raw field each value comes from. A dot means one level deeper: `client.ipAddress` is the field
`ipAddress` inside the dict `client`.

| Key | `idp` | `aws` | `github` |
|---|---|---|---|
| `time` | `published` | `eventTime` | `@timestamp`, in **milliseconds** |
| `source` | `"idp"` | `"aws"` | `"github"` |
| `identity` | `actor.alternateId` | see rule 5 | `actor`, through `logins` |
| `ip` | `client.ipAddress` | `sourceIPAddress` | `actor_ip` |
| `action` | `eventType` | `eventName` | `action` |
| `success` | `True` if `outcome.result` is `SUCCESS`, otherwise `False` | `True` if there is no `errorCode`, otherwise `False` | always `True` |
| `target` | `None` | see rule 7 | `repo` |
| `key` | `None` | `userIdentity.accessKeyId` | `None` |

**Rules:**

1. A `source` that isn't one of the three raises `ValueError`.
2. A missing field and a null field are the same thing. Any level may be missing or null, including the outer dict such
   as `client`. The value in the event is then `None`, and nothing crashes.
3. **Bad records.** Return `None` when any of these is true:
   - the record isn't a dict
   - the action is missing or null
   - the time is missing, null or can't be read
   - an `idp` or `aws` time has no offset. `Z` and `+01:00` are both offsets
   - a `github` time isn't an `int`
4. **`time`** is an `int`: UTC seconds since the start of 1970. Drop parts of a second. Never round up.
5. **`identity`** is lower case. Remove an `@` and everything after it.
   - `idp`: use `actor.alternateId`.
   - `aws`: use `userIdentity.userName`. If there is none **and** `userIdentity.type` is `AssumedRole`, use the part of
     `userIdentity.principalId` after the colon. Otherwise it is `None`.
   - `github`: look up the lower-case login in `logins`. If it isn't there, keep the lower-case login.
6. **`ip`** is the address as text if it is a valid IP address. Otherwise it is `None`. AWS sometimes puts the name of a
   service there. The `ipaddress` module can test this.
7. **`target`** for `aws` depends on the action:
   - `GetObject`: the text `bucket/key`, from `requestParameters.bucketName` and `requestParameters.key`
   - `CreateAccessKey`: the ID of the new key, from `responseElements.accessKey.accessKeyId`
   - any other action, or when a part is missing: `None`

A record with an unknown identity, IP or target is **not** bad. Keep it, with `None` in that place.

This builds on `normalise` from level 12. The rules here are different, so don't copy it unchanged.

**Examples.** Each row changes one thing in the matching record from "Your data":

| Record | Change | What is different in the result |
|---|---|---|
| `idp_record` | `published` is `"1970-01-01T01:00:05.900+01:00"` | `time` is `5` |
| `idp_record` | `published` is `"2026-03-09T01:00:00"` | the whole result is `None` |
| `idp_record` | `client` is null | `ip` is `None` |
| `aws_record` | `errorCode` is `"AccessDenied"` | `success` is `False` |
| `aws_record` | `userIdentity` is `{"type": "AssumedRole", "principalId": "AROA9:Ana.Li@corp.example"}` | `identity` is `'ana.li'`, `key` is `None` |
| `aws_record` | `sourceIPAddress` is `"config.amazonaws.com"` | `ip` is `None` |
| `github_record` | `@timestamp` is `5999` | `time` is `5` |
| `github_record` | `actor` is `"New-Person"` | `identity` is `'new-person'` |

**Watch out:**

- The event field `key` is the access key that made the call. The key ID that a call **created** goes in `target`.
- A refused `CreateAccessKey` has no `responseElements`. It is still a good event, with `target` set to `None`.
- An object key can contain slashes. Keep all of them.

### `load_all`

**Job:** Read the three log files and make one sorted timeline from them.

**You get:** `folder`, text or a `Path`, such as `"data"`. It holds `idp.jsonl`, `aws.jsonl`, `github.jsonl` and
`context.json`.

**You return:** A tuple: `(events, bad)`. `events` is a list of common events. `bad` is a whole number.

**Rules:**

1. Read `idp` first, then `aws`, then `github`. Each line is one record.
2. The `logins` for `normalise` are the `github_logins` in the same folder's `context.json`.
3. Skip blank lines. They aren't bad.
4. Add 1 to `bad` for each line that isn't valid JSON.
5. Add 1 to `bad` for each record where `normalise` returns `None`.
6. Sort the events by `time`, oldest first. Events with equal times stay in the order in which you read them.

This builds on `normalise`, and on reading JSON lines from level 6.

**Examples.** Suppose the files hold these lines:

| File | Lines |
|---|---|
| `idp.jsonl` | a good event at second 50, then a blank line |
| `aws.jsonl` | a line cut off in the middle, then a good event at second 50 |
| `github.jsonl` | the word `null`, then a good event at second 20 |

The result has three events, in the order `github` (20), `idp` (50), `aws` (50). `bad` is `2`.

**Watch out:**

- `null` is valid JSON, but it isn't a dict. So it is a bad record.
- One bad line must not stop the rest of the file.

### `spray_starts`

**Job:** Find the addresses that tried many different accounts in a short time, like one person trying every door in a
street.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `timeline` | list of events | from `load_all` |
| `min_users` | whole number: how many different identities are needed | `3` |
| `minutes` | whole number: the length of the window | `10` |

**You return:** A dict of IP to start time: `{ip: start}`. If there is no spray, return `{}`.

**Rules:**

1. Use only events with the action `user.authentication.password` that failed (`success` is `False`), and that have both
   an IP and an identity.
2. Look at each IP separately.
3. A window begins at one of the IP's failures and lasts `minutes` minutes. Both edges are included. With 10 minutes,
   a failure exactly 600 seconds after the first one still counts.
4. The IP is a sprayer if some window holds failures for at least `min_users` **different** identities.
5. `start` is the time of the failure that begins the **earliest** such window, in seconds.

This builds on the sliding windows from level 11 and the spray rule from level 7.

**Examples.** All of these are failed password events from IP `A`:

| time | identity | ip | action | success | target |
|---|---|---|---|---|---|
| 0 | ana | A | user.authentication.password | False | None |
| 2000 | ben | A | user.authentication.password | False | None |
| 2060 | cy | A | user.authentication.password | False | None |
| 2600 | dee | A | user.authentication.password | False | None |

| Input | Result |
|---|---|
| `spray_starts(events, 3, 10)` | `{'A': 2000}` |
| `spray_starts(events, 3, 9)` | `{}` |
| `spray_starts(events, 2, 1)` | `{'A': 2000}` |

**Watch out:**

- One person who fails twenty times is one identity, not twenty.
- An old, lonely failure isn't the start. In the first example, the start isn't 0.

### `spray_hits`

**Job:** For each spraying address, list the accounts whose password it found.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `timeline` | list of events | from `load_all` |
| `starts` | dict of IP to start time, from `spray_starts` | `{"A": 100}` |
| `approved` | list of IPs that are allowed to do this | `["S"]` |

**You return:** A dict of IP to a sorted list of identities: `{"A": ["ana", "ben"]}`. If there are none, return `{}`.

**Rules:**

1. Use only events with the action `user.authentication.password` that succeeded and that have an identity.
2. The event's IP must be in `starts`.
3. Its time must be at or after that IP's start. Exactly at the start counts.
4. Leave out every IP in `approved`.
5. Leave out an IP with no such success. Don't give it an empty list.
6. Each identity appears once in the list, in alphabetical order.

**Examples:**

| time | identity | ip | action | success | target |
|---|---|---|---|---|---|
| 40 | zoe | A | user.authentication.password | True | None |
| 100 | ben | A | user.authentication.password | True | None |
| 150 | ana | A | user.authentication.password | True | None |
| 160 | ana | A | user.authentication.password | True | None |
| 170 | cy | S | user.authentication.password | True | None |

| Input | Result |
|---|---|
| `spray_hits(events, {"A": 100, "S": 100}, ["S"])` | `{'A': ['ana', 'ben']}` |
| `spray_hits(events, {"A": 155}, [])` | `{'A': ['ana']}` |
| `spray_hits(events, {"A": 500}, [])` | `{}` |

**Watch out:**

- A successful MFA push isn't a successful password. Only the password action counts here.

### `compromised`

**Job:** Separate "the attacker knows the password" from "the attacker got in". Getting in needs an approved push too.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `timeline` | list of events | from `load_all` |
| `starts` | dict of IP to start time, from `spray_starts` | `{"A": 100}` |
| `hits` | dict of IP to identities, from `spray_hits` | `{"A": ["ana"]}` |

**You return:** A dict with one entry for each account that was entered. If there are none, return `{}`.

    {identity: {"password_at": int, "approved_at": int, "denied": int}}

**Rules:**

1. Look at each pair of IP and identity in `hits`. Use only events with **that** identity **and** that IP.
2. `password_at` is the time of the first successful `user.authentication.password` at or after the IP's start.
3. `approved_at` is the time of the first successful `user.mfa.push` at or after `password_at`.
4. If there is no such push, leave the identity out.
5. `denied` is the number of failed `user.mfa.push` events from `password_at` to `approved_at`, both times included.
6. If an identity was entered from two IPs, keep only the entry with the earliest `password_at`.

This is close to the MFA fatigue rule from level 5.

**Examples:**

| time | identity | ip | action | success | target |
|---|---|---|---|---|---|
| 100 | ana | A | user.authentication.password | True | None |
| 110 | ana | A | user.mfa.push | False | None |
| 130 | ana | A | user.mfa.push | True | None |
| 140 | ana | A | user.mfa.push | False | None |
| 150 | ben | A | user.authentication.password | True | None |
| 160 | ben | A | user.mfa.push | False | None |
| 170 | ben | B | user.mfa.push | True | None |

| Input | Result |
|---|---|
| `compromised(events, {"A": 50}, {"A": ["ana", "ben"]})` | `{'ana': {'password_at': 100, 'approved_at': 130, 'denied': 1}}` |
| `compromised(events, {"A": 50}, {"A": ["ben"]})` | `{}` |

**Watch out:**

- An approved push from another IP belongs to another login. In the example it doesn't count for `ben`.
- A denied push after the approval isn't counted.
- `denied` can be `0`.

### `pivot`

**Job:** Start from the accounts you know are compromised, and follow shared addresses to find the rest.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `timeline` | list of events, in **any** order | from `load_all` |
| `seeds` | dict of identity to time of compromise | `{"ana": 500}` |
| `shared_ips` | list of IPs to ignore | `["OFFICE"]` |

**You return:** A dict with exactly two keys:

    {"identities": {identity: time of compromise}, "ips": sorted list of attacker IPs}

The seeds are always in `identities`. If you find no attacker IP, `ips` is `[]`.

**Rules:**

1. Use only successful events that have an identity and an IP. Ignore events from `shared_ips` completely.
2. The **first use** of an IP by an identity is the time of the earliest such event with both of them.
3. An IP is an **attacker IP** if a compromised identity's first use of it is at or after that identity's time of
   compromise. Exactly at that time counts.
4. Every identity that used an attacker IP is compromised.
5. The time of compromise of such an identity is its first use of **any** attacker IP. If it already has an earlier
   time, keep the earlier one.
6. A new identity can reveal new IPs, and a new IP can reveal new identities. A time that moves back can reveal more
   too. Repeat rules 3 to 5 until nothing changes.

**Examples.** `HOME` is an address that Ana used before she was compromised:

| time | identity | ip | action | success | target |
|---|---|---|---|---|---|
| 100 | ana | HOME | login | True | None |
| 500 | ana | A | login | True | None |
| 600 | ana | HOME | login | True | None |
| 650 | cy | HOME | login | True | None |
| 700 | ben | A | login | True | None |
| 750 | dee | A | login | False | None |
| 800 | ben | B | login | True | None |
| 850 | ana | OFFICE | login | True | None |
| 860 | eli | OFFICE | login | True | None |

| Input | Result |
|---|---|
| `pivot(events, {"ana": 500}, ["OFFICE"])` | `{'identities': {'ana': 500, 'ben': 700}, 'ips': ['A', 'B']}` |
| `pivot(events, {"cy": 9000}, ["OFFICE"])` | `{'identities': {'cy': 9000}, 'ips': []}` |

**Watch out:**

- Ana used `HOME` again after the compromise, but her **first** use was before it. So `HOME` isn't an attacker IP, and
  Cy isn't accused.
- Dee's login failed, so Dee was a target and not a victim.
- You may find a person through one IP and later see that they used another attacker IP even earlier. The earlier time
  is the right one.

### `blast_radius`

**Job:** List what the attacker really reached, without counting anything twice.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `timeline` | list of events | from `load_all` |
| `identities` | list or dict of identities. `in` works for both | `["ana"]` |
| `ips` | list of attacker IPs | `["A"]` |

**You return:** A dict with exactly these three keys:

| Key | Value | If nothing was found |
|---|---|---|
| `repos` | sorted list of the different targets of `git.clone` | `[]` |
| `buckets` | dict of bucket name to the number of **different** objects read with `GetObject` | `{}` |
| `new_keys` | sorted list of the different targets of `CreateAccessKey` | `[]` |

**Rules:**

1. Use only successful events.
2. The identity must be in `identities` **and** the IP must be in `ips`. One of the two isn't enough.
3. Skip events without a target.
4. The target of a `GetObject` is `bucket/key`. The bucket is the part before the **first** slash. Everything after it
   is the object.
5. Reading the same object twice counts as one object.

**Examples:**

| time | identity | ip | action | success | target |
|---|---|---|---|---|---|
| 10 | ana | A | git.clone | True | corp/web |
| 20 | ana | HOME | git.clone | True | corp/docs |
| 30 | ana | A | GetObject | True | photos/2025/a.png |
| 40 | ana | A | GetObject | True | photos/2025/a.png |
| 50 | ana | A | GetObject | True | photos/2026/b.png |
| 60 | ana | A | GetObject | False | payroll/jan.csv |

| Input | Result |
|---|---|
| `blast_radius(events, ["ana"], ["A"])` | `{'repos': ['corp/web'], 'buckets': {'photos': 2}, 'new_keys': []}` |
| `blast_radius(events, ["ben"], ["A"])` | `{'repos': [], 'buckets': {}, 'new_keys': []}` |

**Watch out:**

- A refused read reached nothing, so its bucket doesn't appear at all.

### `attack_timeline`

**Job:** Shrink hundreds of events into a short story: who did what, since when and how often.

**You get:** The same three arguments as `blast_radius`.

**You return:** A list of dicts, one for each different combination of identity, action and success. If nothing
matches, return `[]`. Each dict has exactly these keys:

| Key | Value |
|---|---|
| `first` | the time of the earliest event in the group, as text from `iso` |
| `identity` | the identity |
| `action` | the action |
| `success` | `True` or `False` |
| `count` | how many events are in the group |

**Rules:**

1. The identity must be in `identities` **and** the IP must be in `ips`.
2. Keep failed events too. Failures and successes of the same action are two separate rows.
3. Sort the rows by `first`, then `identity`, then `action`, then `success`. `False` comes before `True`.

**Examples:**

| time | identity | ip | action | success | target |
|---|---|---|---|---|---|
| 60 | ana | A | login | False | None |
| 65 | ana | A | login | False | None |
| 70 | ana | A | login | True | None |
| 80 | ana | HOME | login | True | None |

`attack_timeline(events, ["ana"], ["A"])` gives two rows:

| `first` | `identity` | `action` | `success` | `count` |
|---|---|---|---|---|
| `"1970-01-01T00:01:00Z"` | `"ana"` | `"login"` | `False` | 2 |
| `"1970-01-01T00:01:10Z"` | `"ana"` | `"login"` | `True` | 1 |

**Watch out:**

- The same action from two attacker IPs goes into one row. The IP isn't part of the group.

## Order of work

This order follows the data, because the "real logs" checks need the earlier functions.

1. `normalise`: do one source at a time, `github` first. It has the fewest special cases.
2. `load_all`: short once `normalise` works.
3. `spray_hits`: the simplest filter. The small cases don't need `spray_starts`.
4. `blast_radius` and `attack_timeline`: filter and count. Their small cases don't need the others either.
5. `compromised`: several times to compare.
6. `spray_starts`: a sliding window.
7. `pivot`: the hardest one. Work through the example on paper first.

## How the check works

The small cases show expected values. The checks named "real logs" say only right or wrong, so that they don't
give the answer away. They use 10 users, 30 minutes and `password_at` as the seed time. Each one uses your earlier
functions, so **fix the first failure first**.

Look at your own results as you go. Write a small script, or run this from the `level_18_capstone` folder:

    python3 -i lab.py
    >>> events, bad = load_all("data")

## Write-up: a one-page incident report

Write it before you open `solutions/level_18_report.md`. The functions don't answer everything, so go back to the
raw logs. Use this template:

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

Then answer these aloud, in two minutes each:

- Which suspicious IPs did you clear, and what evidence would change your mind?
- `pivot` can be wrong in both directions. Give one way it accuses an innocent person, and one way it misses the
  attacker.
- Can you prove how the second account was stolen? What do you tell the legal team?
