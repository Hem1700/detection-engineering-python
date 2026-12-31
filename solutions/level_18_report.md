# Incident report: stolen staff account led to customer file access in AWS

**Status:** open, containment not confirmed. **Severity:** critical. **Logs examined:** 9 to 11 March 2026, UTC
(identity provider, AWS CloudTrail, GitHub audit).

## Summary

On 10 March an attacker guessed the password of `noor.aziz` in a password spray, then sent push prompts until one
was approved. They cloned five private repositories. About 25 minutes after the last clone, the AWS key of
`svc-deploy` was used from the attacker's second IP. They made a second key and read 55 different files from two
S3 buckets, including 46 from `larkfield-customer-exports`. The last attacker event is at 10:53:08 on 10 March,
but nothing in the logs shows that the keys or sessions were turned off. Treat the access as **still open**.

## Timeline (10 March 2026, UTC)

| Time | Event | Source | Confidence |
|---|---|---|---|
| 08:12:07 | 198.51.100.23 starts a spray: 33 failures against 20 account names | idp | Confirmed |
| 08:52:19 | Correct password for `noor.aziz` from the same IP | idp | Confirmed |
| 08:52:41 to 09:02:33 | Six pushes fail: five rejected, one timed out | idp | Confirmed |
| 09:04:11 | Seventh push approved. Session starts at 09:04:13 | idp | Confirmed |
| 09:11:20 to 09:21:09 | Four private repositories cloned, `deploy-tools` twice | github | Confirmed |
| 09:35:40 | New session for `noor.aziz` from 192.0.2.77, with no password or push | idp | Confirmed |
| 09:37:28 | `customer-export` cloned from 192.0.2.77 | github | Confirmed |
| 10:02:14 | Key `AKIAEXAMPLEDEPLOY001` of `svc-deploy` used from 192.0.2.77 | aws | Confirmed |
| 10:03:01 to 10:05:50 | Lists buckets and trails. `ListUsers` is denied | aws | Confirmed |
| 10:09:40 | Creates a second key, `AKIAEXAMPLEDEPLOY002` | aws | Confirmed |
| 10:21:06 to 10:39:51 | 58 successful reads of 55 different objects, with the new key | aws | Confirmed |
| 10:47:05 to 10:47:32 | Four reads of `larkfield-payroll` denied | aws | Confirmed |
| 10:52:31 and 10:53:08 | `StopLogging` on `larkfield-main-trail` denied twice | aws | Confirmed |

One failed login for `info` came from 198.51.100.23 on 9 March at 22:47:16. It was likely a test.

## Impact

- **Accounts:** `noor.aziz` and `svc-deploy`. The other 19 sprayed names had no successful login from this IP.
- **Repositories (private):** `billing-service`, `customer-export`, `deploy-tools`, `infra-terraform`,
  `platform-api`. Treat every secret in them as stolen.
- **S3 objects read:** 46 in `larkfield-customer-exports`, 9 in `larkfield-db-backups`. The file names suggest
  customer lists and production database dumps. The logs don't show the content.
- **Tried and denied:** payroll files, the user list, stopping the logs. No trail was stopped.
- **Likely, not proven:** the `svc-deploy` key came from a cloned repository, probably `deploy-tools`. Search the
  repository history for the key to confirm it.
- **Possible:** the email to finance is from this attacker. The access makes the claim believable. Ask for a
  sample and compare it with the 46 files.

## Containment

1. **Disable `AKIAEXAMPLEDEPLOY002` now.** The real service never used it, so nothing should break.
2. **Replace, then disable `AKIAEXAMPLEDEPLOY001`.** The real deploy job uses it from 10.20.0.6 every day. Give the
   job a new key first, if that takes minutes. If it takes longer, disable the key and accept failed deployments.
3. **Close every session of `noor.aziz`**, reset the password, and check MFA devices, GitHub tokens and SSH keys.
   Call the user, because the account is also in normal use.
4. **Block 198.51.100.23 and 192.0.2.77.** This helps for a short time only, as attackers change IPs.
5. **Replace all secrets** in the five repositories. Start with those that reach production.
6. **Keep the evidence:** copy the logs to storage that `svc-deploy` can't reach.
7. **Tell legal and privacy now.** Notice periods for personal data can be short.

## Detection gaps

We have no alert records, so we can't say whether a rule fired. Nobody acted, and these moments were visible:

| Time | Signal | Time gained |
|---|---|---|
| 08:19:52 | Tenth different account fails from one IP | 32 minutes before the password worked |
| 08:55:12 | Third failed push in three minutes | 9 minutes before the approval |
| 10:02:14 | Service key used from a new IP | 7 minutes before the new key, 18 before the first read |

## New detections

| Rule | Source | Likely false positives |
|---|---|---|
| 10 accounts fail from one IP in 30 minutes. Page if a password then works | idp | Scanner, office sign-in fault |
| 3 failed pushes in 10 minutes. Page if a push is then approved | idp | A user with a lost or new phone |
| Service account key used outside its known IPs | aws | A moved build runner |
| Service account creates an access key | aws | Planned key rotation |
| `StopLogging`, `DeleteTrail` or `UpdateTrail`, **also when denied** | aws | Planned infrastructure work |
| One user clones 4 or more private repositories in 15 minutes | github | CI accounts, a new laptop |

Prevention matters more: phishing-resistant MFA or number matching, short-lived roles instead of stored keys, and
secret scanning on every push.

## Ruled out

- **203.0.113.10 (office):** 51 failures in three days, but never more than 2 accounts in 30 minutes.
- **203.0.113.145:** two real sprays, on 9 and 11 March, with 25 failures and no success. Hostile, but not part of
  the entry. A link to this attacker is possible, not shown.
- **192.0.2.200:** approved scanner. Its one success is its own account, `svc-scanner`.
- **192.0.2.140:** `priya.nair`, new IP, two wrong passwords and one rejected push. One account only, normal work
  afterwards, and no link to the attacker's IPs or keys. Likely travel. Confirm with her.
- **`svc-ci`:** clones 24 repositories every night, always from the build runner 10.20.0.5.
- **New key for `svc-reports` on 9 March:** made by `maya.okafor` from the office. Confirm the reason.

## Open questions

- Was the key in the repository history? (platform team)
- Did `noor.aziz` approve the push, and was there a phone call or message? (the user)
- How did a session start from 192.0.2.77 without a new login? A copied session cookie is possible. (identity team)
- What did the attacker do after 11 March? Our logs end there. Eight broken log lines were set aside. None of them
  names an attacker IP or a compromised account. (log team)
