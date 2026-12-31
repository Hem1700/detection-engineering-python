# Level 19 model reviews

Other good answers exist. Give yourself the points if you made the same argument in different words. 7 or more
out of 10 on each review is a strong result. If you missed the biggest problem, the most you can score is 5.

## PR 1: access key from a new network

**Decision: block.** The noise is real, but this fix hands attackers an off switch.

> Thanks for checking all 44 alerts by hand. The noise needs fixing and I want to help get this merged.
>
> **Blocking:** `userAgent` is sent by the caller, so anyone can set it to any text. An attacker with a stolen
> key can add "Terraform" to it and this rule never fires. They may not even need to try, because an attacker
> who really uses Terraform is hidden too. The rule exists for stolen keys, so this is the exact case that we
> lose.
>
> **Instead:** exclude something the caller can't choose. If these jobs use a few known keys, match those exact
> key IDs **and** the build machines' known outgoing addresses. A build key used from anywhere else should still
> alert.
>
> **Also:** please add a test with a stolen key and a Terraform user agent, which must alert. Longer term, the
> build jobs should use short-lived credentials instead of long-lived keys. That removes the noise and the risk.

The backtest is weaker than it looks. It shows that the 3 old alerts survive. It can't show what an attacker
would do after learning about the exclusion.

If the build machines' addresses can't be known, lower the severity for those key IDs and send them to a daily
review. Don't drop them.

| Points | For |
|---|---|
| 4 | The user agent is controlled by the attacker, with a concrete way to abuse it |
| 2 | A narrow replacement based on key ID, role or known addresses |
| 1 | Combines two conditions, so a stolen build key still alerts |
| 1 | Asks for a test, or explains why the backtest doesn't settle it |
| 1 | Suggests fixing the cause: short-lived credentials |
| 1 | Credits the triage work, with a kind and clear tone |

## PR 2: container shells

**Decision: block this version.** A narrow version could merge today.

> Thanks for talking to the payments lead. An alert that on-call ignores protects nobody, so I agree we must
> act.
>
> **Blocking:** the noise comes from one job, but this hides **every** shell by **anyone** in the payments
> namespace. That is probably where an attacker most wants to be. If a developer's laptop is stolen and used to
> open a shell on a payments pod, we'd see nothing.
>
> **Instead:** exclude the job, not the place. Match its exact service account **and** the namespace **and**, if
> the log has it, the command. Everything else in payments still alerts. If people share that account, the job
> needs its own first.
>
> **Also:** please add an owner and an end date for the exclusion, plus two tests: the job (quiet) and a person
> in payments (alerts). A question for the payments team: why does a nightly job need a shell in production? A
> scheduled Kubernetes job would remove the noise completely.

"The lead confirmed it" covers the job. It doesn't cover everything else that the filter hides. A bonus point to
raise: `attach` is another way into a running container, and this rule only looks at `exec`. That gap was there
before this PR, so open a ticket for it rather than blocking on it.

| Points | For |
|---|---|
| 4 | The exclusion hides a whole sensitive namespace to silence one job, with an example |
| 2 | A narrow replacement: service account plus at least one other condition |
| 1 | Expiry date or named owner for the exclusion |
| 1 | Tests for both sides: the job is quiet and a person alerts |
| 1 | Asks why the job needs a shell, or raises `attach` |
| 1 | Accepts that the noise is a real problem, and credits the author |

## PR 3: permanent access in AWS

**Decision: approve after changes.** The rule is useful. The claim about coverage is wrong.

> Good work here: exact role ID for the exclusion, a 90-day backtest, a clear alert, an owner and a runbook.
>
> **Must change 1:** the description says this closes the AWS persistence gap, but it sees one API call. An
> attacker can get the same result with `CreateLoginProfile` or `UpdateLoginProfile` (a console password), or
> with `UpdateAssumeRolePolicy` (lets an outside account use a role). Creating a new user or attaching a
> stronger policy also helps them. Please add the closest ones now, or rename the rule to "access key created
> for another user" and leave the gap open on the map.
>
> **Must change 2:** the rule only fires when the two user names differ. If an attacker steals Dana's session
> and creates a second key **for Dana**, it stays quiet. That is a simple and likely path. This case will be
> noisier, so it could be a lower-severity rule, raised if the network or device is new. Please also test events
> where either user name is missing. Roles have no `userIdentity.userName`, and `requestParameters.userName` can
> be absent when a user makes their own key. We need to know what our query language does with an empty value
> here.
>
> **Later:** denied attempts are dropped by `errorCode is empty`. Someone trying and failing to create keys is
> worth a lower-severity alert.

Blocking completely is hard to defend, because the rule catches something real today with little noise. The
danger is the green box on the coverage map. It tells everyone to stop looking.

| Points | For |
|---|---|
| 3 | Names at least two other ways to create lasting access |
| 2 | Sees that a key made for the attacker's own stolen user is excluded |
| 2 | Challenges the claim on the coverage map |
| 1 | Asks what happens when a user name is missing |
| 1 | Mentions denied attempts, or splits the work into now and later |
| 1 | Doesn't block for everything, and says what is good |

## PR 4: password spray

**Decision: block.** The rule can't find the attack it is named after.

> Thanks for including tests and a backtest. They made the problem easy to find.
>
> **Blocking:** the count is per address **and** user. In a spray, one address tries many users once or twice
> each, so every count stays at 1 or 2 and never reaches 10. This finds many guesses against one account, which
> is brute force. Try 200 different users with one failure each: it returns nothing.
>
> **Instead:** group by `src_ip` and count **different** users:
>
> ```python
> users_by_ip[event["src_ip"]].add(event["user"])      # then compare len(users) with the threshold
> ```
>
> **The tests** both use one user, so they repeat the mistake. Please add 10 users with one failure each
> (alerts), 9 users (quiet) and one user failing 100 times (quiet).
>
> **The backtest** was the warning: 12 alerts, and all of them were one person who forgot a password. None
> looked like a spray. Please run it again after the change and choose the threshold from the result. Office and
> VPN addresses are shared, so expect noise there. Compare with each address's normal level rather than
> excluding it.

The alert should also list the number of users, some names, and whether any login from that address
**succeeded**. That last one decides how fast the analyst moves.

| Points | For |
|---|---|
| 4 | Wrong grouping key, explained with a spray that isn't detected |
| 2 | The fix: group by source and count different users |
| 2 | The tests pass because they test the wrong attack, with better ones suggested |
| 1 | Reads the backtest as evidence against the rule |
| 1 | Shared addresses, a new threshold, or successful logins in the alert |

## PR 5: mass download

**Decision: block as a paging alert.** Agree to run it silently from today, so that the deadline can still be
met.

> The behaviour is worth detecting, and grouping by user over a time window is a sensible start. It isn't ready
> to wake somebody up.
>
> **Blocking 1: the number has no data behind it.** 500 might fire every hour for a backup tool or a legal team,
> and never for someone who takes 400 important files. Please backtest 30 days: how many alerts a week at 100,
> 500 and 1,000, and who are they? Comparing each user with their own normal level, or their team's, is probably
> better than one number for all.
>
> **Blocking 2: nobody can act on it.** There is no owner and no runbook. An analyst who is paged at 03:00 with
> "Suspicious download activity detected" doesn't know who, how much, from where or what to do first. The alert
> needs the user, team, number of files, total size, time range, address, device, a few folder names, and the
> user's normal level.
>
> **Blocking 3: critical is wrong for an untested rule.** False pages teach people to ignore pages. Start
> silent, then low severity, and raise it when we know the precision.
>
> **Proposal for Friday:** merge it in silent mode today with a named owner. On Friday we show leadership two
> weeks of replayed results and a date for going live. I can help with the backtest.

Also worth raising: a slow download over several days stays under the limit, and so do sync clients or sharing
files with an outside account. Insider cases involve real employees, so agree with HR and legal who sees these
alerts and who contacts the person.

| Points | For |
|---|---|
| 2 | The threshold has no data behind it, and a specific backtest is requested |
| 2 | No owner and no runbook, and why that blocks |
| 2 | The alert text is missing context, with the fields listed |
| 1 | Critical paging is wrong for an untested rule |
| 1 | A staged release: silent, then low, then paging |
| 1 | Other paths, a per-user baseline, or the HR and legal side |
| 1 | Offers a way to meet the deadline instead of only saying no |

## Your comments, not only your findings

Read your five reviews again and check:

- Is the most important problem the first thing the author reads?
- Does each blocking comment have an example and a way forward?
- Can the author tell what blocks and what is optional?
- Did you ask questions where you weren't sure, instead of stating a guess as a fact?
