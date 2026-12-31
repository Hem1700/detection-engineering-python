# Level 10: "Build this detection" drills and mock interview

## The answer structure

1. **Threat:** what the attacker is doing and why, in one sentence.
2. **Data source:** which log, which fields, and what you'd check about coverage and delay.
3. **Logic:** pseudo-query with filter, group, window and threshold.
4. **False positives:** who does this legitimately, and how you tune without a blind spot.
5. **Testing:** known-bad and known-good events, a backtest on past logs, and a safe simulation.
6. **Response:** severity, what the alert shows, first triage step, what can be automated.
7. **Gaps:** how an attacker gets around it, and which other rule covers that.

Points 6 and 7 are what separate a senior answer from a correct one.

## Pseudo-query template

    FROM   <log source>
    WHERE  <event type and conditions>
    GROUP BY <who or what>, window <time>
    HAVING <count or distinct count> >= <threshold>
    EXCEPT <narrow, documented exclusions>

## Worked example: brute force that succeeded

- **Threat:** guessing one account's password until it works.
- **Data:** identity provider sign-in logs: user, source IP, result, MFA result, time.
- **Logic:** group by user and source IP over 10 minutes; at least 10 failures, then a success,
  from an IP not seen for that user in 30 days.
- **False positives:** stale saved passwords (usually a known IP), scanners (exclude by account
  **and** source host).
- **Testing:** unit tests at 9 and 10 failures, a 30-day backtest to estimate daily volume, and a
  simulation with a test account.
- **Response:** high severity. Check whether MFA was passed. If so, revoke sessions and reset the
  password.
- **Gaps:** a slow attack or many IPs. Cover it with a per-user daily count and a spray rule.
