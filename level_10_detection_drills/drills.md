# Drills

10 minutes each. Write your answer under the threat, then compare it with
`solutions/level_10_drills.md` and score it with the rubric below.

| Points | For |
|---|---|
| 2 | Right data source, with useful fields named |
| 3 | Logic is clear: filter, grouping, window, threshold |
| 2 | Realistic false positives, tuned without a blind spot |
| 2 | Testing covers bad, good and boundary cases, plus a backtest |
| 1 | Response or known gaps mentioned |

8 or more out of 10 is a strong answer.

## What to do

Each drill names one attack. Your task is to describe, in words, a detection that would find it. You don't write
Python here. A pseudo-query, as in [notes.md](notes.md), is enough. Nobody can look up your company's logs for you, so
say what you assume.

A complete answer has these seven parts, in this order:

| Part | What to write |
|---|---|
| 1. Threat | One sentence: what the attacker does, and why |
| 2. Data source | Which log you need, which fields in it, and how you would check that the log is complete and on time |
| 3. Logic | Which events you keep, what you group them by, over what stretch of time, and which number triggers the alert |
| 4. False positives | Who does the same thing for a good reason, and how you reduce those alerts without hiding attacks |
| 5. Testing | An example that must alert, one that must not, one exactly at the limit, and a run over old logs |
| 6. Response | How serious it is, what the alert shows, and the first thing the analyst does |
| 7. Gaps | How an attacker could avoid your rule, and what else would catch them |

Words that every drill uses:

| Word | Meaning |
|---|---|
| Filter | The condition that decides which events you look at |
| Grouping | What you count together, such as "for each user" |
| Window | The stretch of time you count in, such as 10 minutes |
| Threshold | The number that must be reached before the rule alerts |
| False positive | An alert about something harmless |
| Blind spot | An attack that you can no longer see, often because of an exclusion that is too wide |
| Boundary case | A test exactly at the limit, or one step below it |
| Backtest | Running the new rule over old logs, to see what it would have found |

## Drill 1: password spray against single sign-on

**What is being asked:** An attacker takes one or two common passwords and tries them on many accounts. Each account
gets only a few tries, so none of them is locked. Design a rule that notices this on the company's login system.

- **Single sign-on (SSO):** one login that opens many company applications.
- **Brute force:** the related attack, with many passwords on **one** account. Your rule must be about spray.

**A complete answer contains:** all seven parts. In the logic, say exactly what you count and for whom. In the tests,
include one user who fails many times, and say whether your rule should fire.

## Drill 2: MFA fatigue (push bombing)

**What is being asked:** An attacker already has the password. They sign in again and again, so the victim's phone keeps
asking for approval. They hope that the victim gets tired and taps "approve". Design a rule that notices this.

- **MFA:** multi-factor authentication. You need a second proof besides the password.
- **Push:** the message on the phone with the buttons "approve" and "deny".

**A complete answer contains:** all seven parts. In the logic, say which results you count, in which order events must
happen, and what you do if the victim never approves.

## Drill 3: a user approves a malicious OAuth app

**What is being asked:** An attacker builds an app that looks useful. A user clicks "allow", and the app can now read
company data with that user's permissions. The attacker never needs the password. Design a rule that notices the
approval.

- **OAuth:** the standard behind "allow this app to access your account".
- **Consent, or grant:** the moment when the user clicks "allow", and the permission that this creates.
- **Scope:** one permission that the app asks for, such as "read your calendar".

**A complete answer contains:** all seven parts. In the logic, say what makes an approval suspicious rather than
normal. In the response, say how you take the access away again.

## Drill 4: a stolen AWS access key is used from outside

**What is being asked:** A key for the company's Amazon cloud has leaked, and someone uses it from their own computer.
The key is valid, so AWS accepts the calls. Design a rule that notices that somebody else is using it.

- **AWS access key:** an ID and a secret that let a program use AWS, like a username and password.
- **CloudTrail:** the AWS log of who did what.
- **From outside:** from a network that the real owner of the key doesn't use.

**A complete answer contains:** all seven parts. In the logic, say how you know what is normal for a key, and how far
back you look. In the response, say what you check besides the key itself.

## Drill 5: an attacker turns off cloud logging

**What is being asked:** An attacker in a cloud account switches off the activity log, so that nobody can see what
comes next. Design a rule that notices this.

- **Cloud logging:** the record of every action in the cloud account. In AWS it is CloudTrail.
- **Management event:** a log record about changing the cloud setup, not about reading data.

**A complete answer contains:** all seven parts. In the logic, name the actions you look for, and say how many of them
it takes to alert and why. In the data part, say how you can still trust the log.

## Drill 6: a shell is opened inside a production Kubernetes container

**What is being asked:** Someone opens a command line inside a running production program. They can now type commands
there, read its secrets and reach other systems. Engineers sometimes do this for repairs, and attackers do it too.
Design a rule that notices it.

- **Container:** a program packed together with everything that it needs to run.
- **Kubernetes:** the system that starts and manages many containers.
- **Shell:** a command line where you type commands.
- **Production:** the systems that real customers use.
- **Namespace:** a named section of a Kubernetes cluster, often one for each team or environment.

**A complete answer contains:** all seven parts. In the logic, say how you recognise this action and how you know that
it is production. In the false positives, say how a real repair is handled.

## Drill 7: data smuggled out through DNS

**What is being asked:** An attacker controls a computer in the company, but normal ways out are blocked. They hide
stolen data inside the names that the computer looks up, piece by piece. Design a rule that notices this.

- **DNS:** the internet's phone book. It turns a name such as `www.shop.example` into an address.
- **Query:** one lookup of one name.
- **Subdomain:** the part in front of the main name. In `www.shop.example` it is `www`.
- **Exfiltration:** taking data out of the company without permission.

**A complete answer contains:** all seven parts. In the logic, say what makes these lookups look different from normal
ones, and what you group by. In the false positives, name honest services that look similar.

## Drill 8: passwords dumped from LSASS memory on Windows

**What is being asked:** An attacker is on a Windows computer with high permissions. They copy the memory of the process
that handles logins, and take passwords or password hashes from it. With these they move to other computers. Design a
rule that notices this.

- **LSASS:** the Windows process that checks logins and keeps login secrets in memory.
- **Process:** a running program.
- **Memory dump:** a copy of everything that a process holds in memory.
- **EDR:** endpoint detection and response. It is a security tool that records what programs do on a computer.

**A complete answer contains:** all seven parts. In the logic, say which program does what to which other program. In
the false positives, say how you recognise trusted software safely. In the tests, say where it is safe to try this.

## Drill 9: a stolen token clones many private repositories

**What is being asked:** An attacker has a credential for the company's code host and downloads as much private code as
possible. Design a rule that notices this.

- **Token:** a text that works like a password for programs.
- **Repository, repo:** one project's folder of code. Private means that only members may see it.
- **Clone:** download a full copy of a repository.

**A complete answer contains:** all seven parts. In the logic, say exactly what you count, and how you handle people
and programs that normally clone a lot. In the response, say what you do about the code that has already gone.

## Drill 10: a support employee looks up customer records they have no reason to see

**What is being asked:** A real employee uses a tool that they are allowed to use, but opens records out of curiosity or
to sell the data. Nothing is hacked. Design a rule that tells this apart from normal support work.

- **Insider:** a person with real access who misuses it.
- **Support ticket:** the record of a customer's question or problem.
- **Audit log:** the tool's own record of who opened what.

**A complete answer contains:** all seven parts. In the logic, say how a computer can know that there was no reason. In
the response, say who should see this alert, because it is about a colleague.
