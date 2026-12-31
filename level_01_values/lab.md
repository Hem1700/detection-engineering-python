# Lab 1: brute force that succeeded

**Threat:** an attacker guesses passwords until one works, then logs in.

**Data:** each event summarises one user + source IP over 10 minutes.

| Field | Type | Meaning |
|-------|------|---------|
| `user` | str | account name |
| `src_ip` | str | where the logins came from |
| `failed` | str | number of failed logins (text!) |
| `succeeded` | bool | did a login then succeed? |
| `known_ip` | bool | has this user used this IP before? |

**Alert when all four are true:**

1. there were 10 or more failures
2. a login succeeded
3. the IP is not known for this user
4. it is not the approved scanner

**Do:** edit the three TODO lines in `lab.py`, then run
`python3 check.py 1` from the `python-dr` folder.

## Function by function

### `rule(user, src_ip, failed, succeeded, known_ip)`

- **Job:** look at one login summary and decide: alert or not? The checker calls it once for each event.
- **You return:** `True` to alert, `False` to stay quiet.
- **TODO 1:** `failed` arrives as text such as `"14"`. Turn it into a number, so that you can compare it.
- **TODO 2:** work out if this is the approved scanner. That means the user is `svc_vulnscan` **and** the IP is
  `10.0.5.20`. If only one of the two matches, it isn't the approved scanner.
- **TODO 3:** `is_alert` is `True` only when all four conditions above are true.

```python
rule("dana", "203.0.113.50", "14", True, False)   # True
rule("dana", "203.0.113.50", "14", True, True)   # False
rule("dana", "203.0.113.50", "9", True, False)   # False
```

`known_ip` is already a yes/no answer. It is not a list of IPs.

## Write-up (answer after the tests pass)

- Which real log source would supply these fields?
- What false positives remain?
- How could an attacker evade this rule?
