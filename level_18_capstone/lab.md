# Lab 18: capstone investigation

Target time: 3 hours. About 2 hours for the code and 1 hour for the report. Run `python3 check.py 18`.

## Scenario

You are on call at Larkfield, a fictional software company. It is the evening of Wednesday 11 March 2026. A
stranger has emailed the finance team and claims to have "customer files". There is no proof attached.

You have logs from 9 to 11 March 2026 in `data/`. Find out whether someone got in, how, and what they reached.
All names, IPs and keys are invented.

What you know: staff work from the office, from home or through the VPN. The company pays for a security scanner.
Some staff travel. Service accounts have names that start with `svc-`.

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

## The common event

`normalise(source, record, logins)` returns a dict with exactly these keys:

| Key | `idp` | `aws` | `github` |
|---|---|---|---|
| `time` | `published` | `eventTime` | `@timestamp`, in **milliseconds** |
| `source` | `"idp"` | `"aws"` | `"github"` |
| `identity` | `actor.alternateId` | see below | `actor`, through `logins` |
| `ip` | `client.ipAddress` | `sourceIPAddress` | `actor_ip` |
| `action` | `eventType` | `eventName` | `action` |
| `success` | `outcome.result` is `SUCCESS` | no `errorCode` | always `True` |
| `target` | `None` | see below | `repo` |
| `key` | `None` | `userIdentity.accessKeyId` | `None` |

- A missing field and a null field are the same thing. Any level of nesting may be missing or null.
- **`time`** is a whole number of UTC seconds since 1970. Drop parts of a second.
- **Bad records** return `None`: the record isn't a dict, the action is missing, or the time is missing or can't
  be read. An `idp` or `aws` time without an offset (`Z` or `+01:00`) is bad. A GitHub time that isn't an `int`
  is bad.
- An unknown source raises `ValueError`.
- **`identity`** is lower case, and any `@` and the text after it are removed. For `aws`, use
  `userIdentity.userName`. If there is none and `type` is `AssumedRole`, use the part of `principalId` after the
  colon. For `github`, look up the lower-case login in `logins`. Keep the lower-case login if it isn't there.
- **`ip`** is `None` unless it is a valid IP address. AWS sometimes puts a service name there. `ipaddress` can
  test this.
- **`target`** for `aws`: for `GetObject`, `"bucket/key"` from `requestParameters.bucketName` and
  `requestParameters.key`. For `CreateAccessKey`, the new key ID in `responseElements.accessKey.accessKeyId`.
  `None` for every other action, or when a part is missing.

## Functions

- **`load_all(folder)`**: returns `(events, bad)`. Read `idp`, `aws`, then `github`. Skip blank lines without
  counting them. `bad` counts lines that aren't JSON plus records where `normalise` returns `None`. Sort by
  `time`. Equal times keep the reading order.
- **`spray_starts(timeline, min_users, minutes)`**: use failed `user.authentication.password` events that have an
  IP and an identity. An IP counts if at least `min_users` **different** identities failed within some window of
  `minutes`, both edges included. Return `{ip: start}`. `start` is the first failure in the earliest such window.
- **`spray_hits(timeline, starts, approved)`**: `{ip: sorted identities}` with a successful password event from
  that IP at or after its start. Leave out `approved` IPs, and IPs with no success.
- **`compromised(timeline, starts, hits)`**: for each IP and identity in `hits`, using only that identity's events
  from that IP:
  - `password_at` is the first successful password at or after the start of the spray.
  - `approved_at` is the first successful `user.mfa.push` at or after `password_at`. Without one, leave the
    identity out.
  - `denied` counts failed pushes from `password_at` to `approved_at`, both included.
  - If an identity was entered from two IPs, keep the one with the earliest `password_at`.
- **`pivot(timeline, seeds, shared_ips)`**: use only successful events that have an identity and an IP. Ignore
  `shared_ips` completely. `seeds` is `{identity: time of compromise}`. Repeat both rules until nothing changes:
  1. An IP is an **attacker IP** if a compromised identity's **first** use of it is at or after that identity's
     time of compromise.
  2. Every identity that used an attacker IP is compromised. Its time is its first use of any attacker IP. If it
     already has an earlier time, keep the earlier one.

  Return `{"identities": {identity: time}, "ips": sorted list}`.
- **`blast_radius(timeline, identities, ips)`**: successful events only, where the identity is in `identities`
  **and** the IP is in `ips`. `repos` holds `git.clone` targets. `buckets` maps each bucket to its number of
  **different** objects read with `GetObject`. `new_keys` holds `CreateAccessKey` targets.
- **`attack_timeline(timeline, identities, ips)`**: the same identity and IP filter, but keep failures. Return one
  row for each different `(identity, action, success)`. See the docstring for the format and the order.

`identities` can be a list or a dict. `in` works for both.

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
