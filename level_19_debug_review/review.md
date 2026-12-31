# Review five detection pull requests

Each author is a capable teammate who wants to merge today. Spend about 10 minutes on each one. Write your
comments as you would send them. Then score yourself with `solutions/level_19_review.md`.

For each one, decide: **approve**, **approve after changes**, or **block**. Name the biggest problem first. Also
say what is good.

The queries are pseudo-code. Don't spend time on the syntax.

---

## PR 1: Quiet the "access key from a new network" rule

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

---

## PR 2: Reduce noise from container shells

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

---

## PR 3: Detect attackers creating permanent access in AWS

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

---

## PR 4: Password spray rule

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

---

## PR 5: Mass download from the document store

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

---

## When you finish

- Which PR was hardest to argue against, and why?
- Read your comments again as the author. Which one would you rewrite?
- Write three questions that belong in your team's pull request template, so that a reviewer never has to ask.
