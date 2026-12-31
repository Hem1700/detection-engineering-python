# Level 10: Detection Design Problems

Read [notes.md](notes.md) first. These problems are answered in words, not in Python.

| Problem | Title | Difficulty |
|---|---|---|
| Example | Brute force that succeeded | Easy |
| 1 | Password Spray Against Single Sign-On | Medium |
| 2 | MFA Fatigue (Push Bombing) | Medium |
| 3 | A User Approves a Malicious OAuth App | Medium |
| 4 | A Stolen AWS Access Key Is Used From Outside | Hard |
| 5 | An Attacker Turns Off Cloud Logging | Easy |
| 6 | A Shell Is Opened Inside a Production Kubernetes Container | Medium |
| 7 | Data Smuggled Out Through DNS | Hard |
| 8 | Passwords Dumped From LSASS Memory on Windows | Hard |
| 9 | A Stolen Token Clones Many Private Repositories | Medium |
| 10 | A Support Employee Looks Up Customer Records Without a Reason | Hard |
| Mock interview | Four rounds and your own questions | Hard |

Take 10 minutes for each drill. Write your answer in the space under it, then compare it with the
[model answers](../solutions/level_10_drills.md).

## What to do

Each drill names one attack. Your task is to describe, in words, a detection that would find it. A pseudo-query, as in
[notes.md](notes.md#pseudo-query-template), is enough. Nobody can look up your company's logs for you, so say what you
assume.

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

## Scoring

| Points | For |
|---|---|
| 2 | Right data source, with useful fields named |
| 3 | Logic is clear: filter, grouping, window, threshold |
| 2 | Realistic false positives, tuned without a blind spot |
| 2 | Testing covers bad, good and boundary cases, plus a backtest |
| 1 | Response or known gaps mentioned |

8 or more out of 10 is a strong answer.

## About the sample logs

- The logs are invented and simplified. Real logs have more fields. The number at the start of a line is only there so
  that the text can point to it.
- They are short. A real attack often has many more lines, so don't take your threshold from the sample.
- All addresses are from ranges that are reserved for documentation. They stand for both company and outside addresses.

---

## Worked example: brute force that succeeded

**Difficulty:** Easy

**Scenario:** An attacker tries many passwords on **one** account until one works. Design a rule that notices this.

**Sample log:** the company's sign-in log

```
1  09:00:05  user=lee   src_ip=198.51.100.7   result=fail  mfa=none
2  09:00:21  user=lee   src_ip=198.51.100.7   result=ok    mfa=passed
3  09:01:02  user=dana  src_ip=203.0.113.50   result=fail  mfa=none
4  09:01:04  user=dana  src_ip=203.0.113.50   result=fail  mfa=none
             ... 9 more lines like line 4, a few seconds apart ...
5  09:01:31  user=dana  src_ip=203.0.113.50   result=ok    mfa=none
6  09:03:40  user=omar  src_ip=198.51.100.7   result=ok    mfa=passed
```

- **Attack:** lines 3 to 5. One account, 11 failures from an unknown address, then a success.
- **Normal:** lines 1 and 2. Lee mistyped the password once. Line 6 is an ordinary login.

**A complete answer:**

- **Threat:** guessing one account's password until it works.
- **Data:** identity provider sign-in logs: user, source IP, result, MFA result, time. (The identity provider is the
  system that checks the company's logins.)
- **Logic:** group by user and source IP over 10 minutes; at least 10 failures, then a success,
  from an IP not seen for that user in 30 days.
- **False positives:** stale saved passwords (usually a known IP), scanners (exclude by account
  **and** source host).
- **Testing:** unit tests at 9 and 10 failures, a 30-day backtest to estimate daily volume, and a
  simulation with a test account.
- **Response:** high severity. Check whether MFA was passed. If so, revoke sessions and reset the
  password.
- **Gaps:** a slow attack or many IPs. Cover it with a per-user daily count and a spray rule.

**Why this is a strong answer:** the logic has a filter, a grouping, a window and a threshold. The exclusion is narrow. The
tests are exactly at the limit. The answer also says what the rule can't see.

---

## Drill 1: Password Spray Against Single Sign-On

**Difficulty:** Medium

**Scenario:** An attacker takes one or two common passwords and tries them on many accounts. Each account
gets only a few tries, so none of them is locked. Design a rule that notices this on the company's login system.

- **Single sign-on (SSO):** one login that opens many company applications.
- **Brute force:** the related attack, with many passwords on **one** account. Your rule must be about spray.

**Sample log:** the single sign-on log

```
1  09:00:02  user=dana  src_ip=203.0.113.50   result=fail
2  09:00:09  user=lee   src_ip=203.0.113.50   result=fail
3  09:00:15  user=kim   src_ip=198.51.100.7   result=fail
4  09:00:17  user=omar  src_ip=203.0.113.50   result=fail
5  09:00:24  user=priya src_ip=203.0.113.50   result=fail
6  09:00:28  user=kim   src_ip=198.51.100.7   result=ok
7  09:00:31  user=sam   src_ip=203.0.113.50   result=ok
```

- **Attack:** lines 1, 2, 4, 5 and 7. One address tries five accounts, once each. The last one works.
- **Normal:** lines 3 and 6. Kim mistypes the password once and then logs in, from the office address.

**What to answer:** all seven parts. In the logic, say exactly what you count and for whom. In the tests,
include one user who fails many times, and say whether your rule should fire.

**Your answer:**

1. Threat:
2. Data source:
3. Logic:
4. False positives:
5. Testing:
6. Response:
7. Gaps:

**Your score:** data __/2, logic __/3, false positives __/2, testing __/2, response or gaps __/1, total __/10

[Model answer for drill 1](../solutions/level_10_drills.md#drill-1-password-spray)

---

## Drill 2: MFA Fatigue (Push Bombing)

**Difficulty:** Medium

**Scenario:** An attacker already has the password. They sign in again and again, so the victim's phone keeps
asking for approval. They hope that the victim gets tired and taps "approve". Design a rule that notices this.

- **MFA:** multi-factor authentication. You need a second proof besides the password.
- **Push:** the message on the phone with the buttons "approve" and "deny".

**Sample log:** the MFA log. The address is the one that the sign-in came from

```
1  22:10:04  user=dana  factor=push  result=denied    src_ip=203.0.113.50
2  22:10:50  user=dana  factor=push  result=denied    src_ip=203.0.113.50
3  22:11:12  user=lee   factor=push  result=timeout   src_ip=198.51.100.7
4  22:11:35  user=dana  factor=push  result=timeout   src_ip=203.0.113.50
5  22:11:40  user=lee   factor=push  result=approved  src_ip=198.51.100.7
6  22:12:20  user=dana  factor=push  result=denied    src_ip=203.0.113.50
7  22:13:05  user=dana  factor=push  result=denied    src_ip=203.0.113.50
8  22:13:44  user=dana  factor=push  result=approved  src_ip=203.0.113.50
```

- **Attack:** lines 1, 2, 4, 6, 7 and 8. Dana refuses or ignores five requests in under four minutes, then approves one.
- **Normal:** lines 3 and 5. Lee misses one request and approves the next one.

**What to answer:** all seven parts. In the logic, say which results you count, in which order events must
happen, and what you do if the victim never approves.

**Your answer:**

1. Threat:
2. Data source:
3. Logic:
4. False positives:
5. Testing:
6. Response:
7. Gaps:

**Your score:** data __/2, logic __/3, false positives __/2, testing __/2, response or gaps __/1, total __/10

[Model answer for drill 2](../solutions/level_10_drills.md#drill-2-mfa-fatigue)

---

## Drill 3: A User Approves a Malicious OAuth App

**Difficulty:** Medium

**Scenario:** An attacker builds an app that looks useful. A user clicks "allow", and the app can now read
company data with that user's permissions. The attacker never needs the password. Design a rule that notices the
approval.

- **OAuth:** the standard behind "allow this app to access your account".
- **Consent, or grant:** the moment when the user clicks "allow", and the permission that this creates.
- **Scope:** one permission that the app asks for, such as "read your calendar".

**Sample log:** the audit log of the company's mail and file service. `offline_access` means that the app keeps its access while the user is away

```
1  10:02:11  event=consent  user=lee   app_id=app-1001  app_name="Team Calendar"  scopes=calendar.read
2  10:15:40  event=consent  user=omar  app_id=app-1002  app_name="Video Meetings" scopes=calendar.read,profile
3  10:31:09  event=consent  user=dana  app_id=app-9377  app_name="Team Calendar"  scopes=mail.read,files.read,offline_access
4  10:33:52  event=consent  user=kim   app_id=app-9377  app_name="Team Calendar"  scopes=mail.read,files.read,offline_access
5  11:20:30  event=consent  user=priya app_id=app-1001  app_name="Team Calendar"  scopes=calendar.read
```

- **Attack:** lines 3 and 4. The name is copied from a real app, but the app ID is new. A calendar app has no reason to
  read mail and files.
- **Normal:** lines 1, 2 and 5. These are apps that the company uses, with small permissions.

**What to answer:** all seven parts. In the logic, say what makes an approval suspicious rather than
normal. In the response, say how you take the access away again.

**Your answer:**

1. Threat:
2. Data source:
3. Logic:
4. False positives:
5. Testing:
6. Response:
7. Gaps:

**Your score:** data __/2, logic __/3, false positives __/2, testing __/2, response or gaps __/1, total __/10

[Model answer for drill 3](../solutions/level_10_drills.md#drill-3-malicious-oauth-app)

---

## Drill 4: A Stolen AWS Access Key Is Used From Outside

**Difficulty:** Hard

**Scenario:** A key for the company's Amazon cloud has leaked, and someone uses it from their own computer.
The key is valid, so AWS accepts the calls. Design a rule that notices that somebody else is using it.

- **AWS access key:** an ID and a secret that let a program use AWS, like a username and password.
- **CloudTrail:** the AWS log of who did what.
- **From outside:** from a network that the real owner of the key doesn't use.
- **ASN:** the number of the network that an address belongs to, such as one internet provider.

**Sample log:** CloudTrail, with the ASN added. `KEY-A` and `KEY-B` stand for the access key IDs

```
1  08:00:03  key=KEY-A  src=198.51.100.20             asn=64500  agent=deploy-tool  event=PutObject          error=-
2  08:05:11  key=KEY-B  src=198.51.100.31             asn=64500  agent=aws-cli      event=DescribeInstances  error=-
3  08:07:45  key=KEY-B  src=cloudformation.amazonaws.com  asn=-  agent=cloudformation.amazonaws.com  event=CreateStack  error=-
4  08:41:02  key=KEY-A  src=203.0.113.50              asn=64511  agent=aws-cli      event=GetCallerIdentity  error=-
5  08:41:09  key=KEY-A  src=203.0.113.50              asn=64511  agent=aws-cli      event=ListBuckets        error=-
6  08:41:15  key=KEY-A  src=203.0.113.50              asn=64511  agent=aws-cli      event=ListUsers          error=AccessDenied
7  09:00:03  key=KEY-A  src=198.51.100.20             asn=64500  agent=deploy-tool  event=PutObject          error=-
```

- **Attack:** lines 4 to 6. The key is suddenly used from another network and with another tool. `GetCallerIdentity` asks
  "who am I?", and then the attacker looks around.
- **Normal:** lines 1 and 7 are the real deployment program. Line 2 is an engineer. In line 3, an AWS service makes the call for a
  user, so the source is a name and not an address.

**What to answer:** all seven parts. In the logic, say how you know what is normal for a key, and how far
back you look. In the response, say what you check besides the key itself.

**Your answer:**

1. Threat:
2. Data source:
3. Logic:
4. False positives:
5. Testing:
6. Response:
7. Gaps:

**Your score:** data __/2, logic __/3, false positives __/2, testing __/2, response or gaps __/1, total __/10

[Model answer for drill 4](../solutions/level_10_drills.md#drill-4-stolen-aws-key)

---

## Drill 5: An Attacker Turns Off Cloud Logging

**Difficulty:** Easy

**Scenario:** An attacker in a cloud account switches off the activity log, so that nobody can see what
comes next. Design a rule that notices this.

- **Cloud logging:** the record of every action in the cloud account. In AWS it is CloudTrail.
- **Management event:** a log record about changing the cloud setup, not about reading data.
- **Role:** a set of permissions that a person or a program can use for a while.
- **Trail:** the CloudTrail setting that says what is recorded and where it is stored.

**Sample log:** CloudTrail management events

```
1  13:00:10  who=role/deploy-pipeline  src=198.51.100.20  event=UpdateTrail     trail=main  error=-
2  13:20:44  who=user/lee              src=198.51.100.31  event=DescribeTrails  trail=-     error=-
3  13:41:02  who=user/dana             src=203.0.113.50   event=DescribeTrails  trail=-     error=-
4  13:41:20  who=user/dana             src=203.0.113.50   event=DeleteTrail     trail=main  error=AccessDenied
5  13:41:33  who=user/dana             src=203.0.113.50   event=StopLogging     trail=main  error=-
6  13:50:00  who=user/lee              src=198.51.100.31  event=ListBuckets     trail=-     error=-
```

- **Attack:** lines 3 to 5. Somebody with Dana's account looks for the trail, fails to delete it, and then stops it.
- **Normal:** in line 1, the deployment program makes a planned change. Lines 2 and 6 only read settings.

**What to answer:** all seven parts. In the logic, name the actions you look for, and say how many of them
it takes to alert and why. In the data part, say how you can still trust the log.

**Your answer:**

1. Threat:
2. Data source:
3. Logic:
4. False positives:
5. Testing:
6. Response:
7. Gaps:

**Your score:** data __/2, logic __/3, false positives __/2, testing __/2, response or gaps __/1, total __/10

[Model answer for drill 5](../solutions/level_10_drills.md#drill-5-cloud-logging-turned-off)

---

## Drill 6: A Shell Is Opened Inside a Production Kubernetes Container

**Difficulty:** Medium

**Scenario:** Someone opens a command line inside a running production program. They can now type commands
there, read its secrets and reach other systems. Engineers sometimes do this for repairs, and attackers do it too.
Design a rule that notices it.

- **Container:** a program packed together with everything that it needs to run.
- **Kubernetes:** the system that starts and manages many containers.
- **Shell:** a command line where you type commands.
- **Production:** the systems that real customers use.
- **Namespace:** a named section of a Kubernetes cluster, often one for each team or environment.
- **Pod:** one or more containers that run together. In the log, `exec` means "run a command inside a pod".

**Sample log:** the Kubernetes audit log

```
1  14:00:05  user=lee              verb=get     resource=pods  subresource=log   namespace=prod-shop  pod=cart-7   src_ip=198.51.100.31
2  14:02:19  user=omar             verb=create  resource=pods  subresource=exec  namespace=dev        pod=cart-1   src_ip=198.51.100.32
3  14:10:00  user=deploy-pipeline  verb=create  resource=pods  subresource=-     namespace=prod-shop  pod=cart-8   src_ip=198.51.100.20
4  14:31:47  user=dana             verb=create  resource=pods  subresource=exec  namespace=prod-shop  pod=pay-3    src_ip=203.0.113.50
5  14:32:30  user=dana             verb=create  resource=pods  subresource=exec  namespace=prod-shop  pod=cart-8   src_ip=203.0.113.50
6  15:05:12  user=kim              verb=create  resource=pods  subresource=exec  namespace=prod-shop  pod=pay-3    src_ip=198.51.100.33
```

- **Attack:** lines 4 and 5. Dana's account opens a command line in two production pods, from an unknown address.
- **Normal:** line 1 only reads a program's output. Line 2 is in the development section. Line 3 starts a new pod.
- **Looks the same:** line 6 is a real repair by the engineer on duty. The log alone doesn't tell you that. What would?

**What to answer:** all seven parts. In the logic, say how you recognise this action and how you know that
it is production. In the false positives, say how a real repair is handled.

**Your answer:**

1. Threat:
2. Data source:
3. Logic:
4. False positives:
5. Testing:
6. Response:
7. Gaps:

**Your score:** data __/2, logic __/3, false positives __/2, testing __/2, response or gaps __/1, total __/10

[Model answer for drill 6](../solutions/level_10_drills.md#drill-6-shell-in-a-container)

---

## Drill 7: Data Smuggled Out Through DNS

**Difficulty:** Hard

**Scenario:** An attacker controls a computer in the company, but normal ways out are blocked. They hide
stolen data inside the names that the computer looks up, piece by piece. Design a rule that notices this.

- **DNS:** the internet's phone book. It turns a name such as `www.shop.example` into an address.
- **Query:** one lookup of one name.
- **Subdomain:** the part in front of the main name. In `www.shop.example` it is `www`.
- **Exfiltration:** taking data out of the company without permission.
- **Record type:** the kind of answer that is wanted. `A` asks for an address, and `TXT` asks for text.

**Sample log:** the company's DNS log

```
1  11:00:01  client=192.0.2.15  type=A    query=www.shop.example
2  11:00:02  client=192.0.2.44  type=TXT  query=0001.4e616d652c4361726420.files-sync.example
3  11:00:03  client=192.0.2.44  type=TXT  query=0002.44616e612c3431313120.files-sync.example
4  11:00:03  client=192.0.2.15  type=A    query=img-03.cdn.example
5  11:00:04  client=192.0.2.44  type=TXT  query=0003.4c65652c353530302020.files-sync.example
6  11:00:05  client=192.0.2.44  type=TXT  query=0004.4b696d2c333730302020.files-sync.example
7  11:00:06  client=192.0.2.15  type=A    query=img-04.cdn.example
8  11:00:09  client=192.0.2.15  type=A    query=www.shop.example
```

- **Attack:** lines 2, 3, 5 and 6. One computer asks for many different, long names under one main name. Each name carries
  a numbered piece of data.
- **Normal:** lines 1, 4, 7 and 8. The names are short, and some are repeated. Lines 4 and 7 load pictures from a content
  delivery network (CDN), which also uses several subdomains.

**What to answer:** all seven parts. In the logic, say what makes these lookups look different from normal
ones, and what you group by. In the false positives, name honest services that look similar.

**Your answer:**

1. Threat:
2. Data source:
3. Logic:
4. False positives:
5. Testing:
6. Response:
7. Gaps:

**Your score:** data __/2, logic __/3, false positives __/2, testing __/2, response or gaps __/1, total __/10

[Model answer for drill 7](../solutions/level_10_drills.md#drill-7-dns-exfiltration)

---

## Drill 8: Passwords Dumped From LSASS Memory on Windows

**Difficulty:** Hard

**Scenario:** An attacker is on a Windows computer with high permissions. They copy the memory of the process
that handles logins, and take passwords or password hashes from it. With these they move to other computers. Design a
rule that notices this.

- **LSASS:** the Windows process that checks logins and keeps login secrets in memory.
- **Process:** a running program.
- **Memory dump:** a copy of everything that a process holds in memory.
- **EDR:** endpoint detection and response. It is a security tool that records what programs do on a computer.
- **Access:** what one program asks to do with another. `0x1000` is only basic information. `0x1410` and `0x1fffff`
  include reading its memory.

**Sample log:** process access events from the EDR. `source` opens `target`

```
1  16:00:02  host=lap-04  source=C:\Windows\System32\svchost.exe                target=lsass.exe    access=0x1000    signed=yes
2  16:01:10  host=lap-04  source=C:\Program Files\ExampleAV\scanner.exe         target=lsass.exe    access=0x1410    signed=yes
3  16:03:33  host=lap-09  source=C:\Windows\System32\taskmgr.exe                target=notepad.exe  access=0x1410    signed=yes
4  16:20:41  host=lap-09  source=C:\Users\dana\AppData\Local\Temp\scanner.exe   target=lsass.exe    access=0x1fffff  signed=no
5  16:25:07  host=srv-02  source=C:\Program Files\ExampleAV\scanner.exe         target=lsass.exe    access=0x1410    signed=yes
```

- **Attack:** line 4. A program in a temporary folder reads the memory of LSASS. It has the same name as the antivirus
  program, but another path and no signature.
- **Normal:** line 1 doesn't read memory. Lines 2 and 5 are the company's real antivirus. Line 3 is about another process.

**What to answer:** all seven parts. In the logic, say which program does what to which other program. In
the false positives, say how you recognise trusted software safely. In the tests, say where it is safe to try this.

**Your answer:**

1. Threat:
2. Data source:
3. Logic:
4. False positives:
5. Testing:
6. Response:
7. Gaps:

**Your score:** data __/2, logic __/3, false positives __/2, testing __/2, response or gaps __/1, total __/10

[Model answer for drill 8](../solutions/level_10_drills.md#drill-8-lsass-dump)

---

## Drill 9: A Stolen Token Clones Many Private Repositories

**Difficulty:** Medium

**Scenario:** An attacker has a credential for the company's code host and downloads as much private code as
possible. Design a rule that notices this.

- **Token:** a text that works like a password for programs.
- **Repository, repo:** one project's folder of code. Private means that only members may see it.
- **Clone:** download a full copy of a repository.
- **CI:** continuous integration. It is a program that builds and tests code automatically, so it clones all the time.

**Sample log:** the code host's audit log

```
1  02:00:01  actor=ci-bot  action=git.clone  repo=shop-web      private=yes  token=T-ci    src_ip=198.51.100.20
2  02:10:14  actor=dana    action=git.clone  repo=billing       private=yes  token=T-dana  src_ip=203.0.113.50
3  02:10:19  actor=dana    action=git.clone  repo=customer-api  private=yes  token=T-dana  src_ip=203.0.113.50
4  02:10:25  actor=dana    action=git.clone  repo=infra-config  private=yes  token=T-dana  src_ip=203.0.113.50
5  02:10:31  actor=dana    action=git.clone  repo=mobile-app    private=yes  token=T-dana  src_ip=203.0.113.50
6  02:30:01  actor=ci-bot  action=git.clone  repo=shop-web      private=yes  token=T-ci    src_ip=198.51.100.20
7  09:14:50  actor=lee     action=git.clone  repo=shop-web      private=yes  token=T-lee   src_ip=198.51.100.31
```

- **Attack:** lines 2 to 5. Dana's token downloads a different repo every few seconds, at night and from an unknown address.
- **Normal:** in lines 1 and 6, the CI program clones the same repo again and again. In line 7, Lee clones one repo.

**What to answer:** all seven parts. In the logic, say exactly what you count, and how you handle people
and programs that normally clone a lot. In the response, say what you do about the code that has already gone.

**Your answer:**

1. Threat:
2. Data source:
3. Logic:
4. False positives:
5. Testing:
6. Response:
7. Gaps:

**Your score:** data __/2, logic __/3, false positives __/2, testing __/2, response or gaps __/1, total __/10

[Model answer for drill 9](../solutions/level_10_drills.md#drill-9-mass-repository-cloning)

---

## Drill 10: A Support Employee Looks Up Customer Records Without a Reason

**Difficulty:** Hard

**Scenario:** A support employee looks up customer records they have no reason to see. They are a real employee and use a tool that
they are allowed to use, but they open records out of curiosity or to sell the data. Nothing is hacked. Design a rule
that tells this apart from normal support work.

- **Insider:** a person with real access who misuses it.
- **Support ticket:** the record of a customer's question or problem.
- **Audit log:** the tool's own record of who opened what.

**Sample log:** the support tool's audit log

```
1  10:00:12  employee=lee   action=view_record  customer=C-1041  ticket=T-501
2  10:04:40  employee=dana  action=view_record  customer=C-2001  ticket=-
3  10:05:02  employee=dana  action=view_record  customer=C-2002  ticket=-
4  10:05:21  employee=dana  action=view_record  customer=C-2003  ticket=-
5  10:05:44  employee=dana  action=view_record  customer=C-2004  ticket=-
6  10:09:30  employee=omar  action=view_record  customer=C-1077  ticket=-
7  10:21:05  employee=omar  action=link_ticket  customer=C-1077  ticket=T-502
8  10:30:18  employee=lee   action=view_record  customer=C-1090  ticket=T-503
```

- **Attack:** lines 2 to 5. Dana opens four customers in a row, a few seconds apart, and none of them has a ticket.
- **Normal:** lines 1 and 8 have a ticket. In lines 6 and 7, Omar answers a phone call first and adds the ticket
  about 12 minutes later.

**What to answer:** all seven parts. In the logic, say how a computer can know that there was no reason. In
the response, say who should see this alert, because it is about a colleague.

**Your answer:**

1. Threat:
2. Data source:
3. Logic:
4. False positives:
5. Testing:
6. Response:
7. Gaps:

**Your score:** data __/2, logic __/3, false positives __/2, testing __/2, response or gaps __/1, total __/10

[Model answer for drill 10](../solutions/level_10_drills.md#drill-10-insider-lookup-of-customer-records)

---

# Mock interview (about 2 hours)

**Difficulty:** Hard

Answer out loud and record yourself. When you have answered, read the [guidance](../solutions/level_10_drills.md#mock-interview-guidance).

This is a rehearsal with four rounds. Each round starts with a short explanation of what the interviewer wants. Use a
timer, and don't open the guidance before you have answered.

## Round 1: Coding (40 min)

**Scenario:** Write a small program from nothing, while you say what you are doing. Use Part A of level 9, which is
[problems 1 to 4 of level 9](../level_09_interview/problems.py): read a batch of alerts as text, remove repeats, add the
owner and build a summary.

- **Batch:** a group of items handled together.
- **Dedupe:** remove repeats.
- **Enrich:** add useful facts from another source.

**Your task:** Redo Level 9 Part A in an empty file, without notes. Then explain:

1. How would it cope with 10 million alerts?
2. How would you test it?

**What to answer:** working code, one or two runs on small data, and a spoken answer to both questions.
For question 1, say what becomes slow or full first and what you would change. For question 2, name the cases you would
test and the result you expect for each.

**Your notes:**

1. 10 million alerts:
2. Tests:

## Round 2: Detection Design (30 min)

**Scenario:** Design a detection out loud, then defend it. The drills are [above](#what-to-do). About 10
minutes for each answer and 5 for its follow-ups fits the time.

**Your task:** Pick two drills at random. After each answer, handle these follow-ups:

1. It fires 200 times a day. What do you do?
2. It hasn't fired for six months. Is it working?
3. The attacker knows your rule. What do they change?

**What to answer:** the seven parts from the drills. For each follow-up:

| Follow-up | What your answer needs |
|---|---|
| 1. Too many alerts | How you find the cause, what you change, and how you check that attacks are still found |
| 2. Silent for months | The possible explanations, and how you would prove which one is true |
| 3. The attacker knows the rule | How they would avoid it, and what you would still see |

**Your notes:**

1. Too many alerts:
2. Silent for months:
3. The attacker knows the rule:

**Your score:** use the [rubric](#scoring) for each of the two drills. First drill __/10, second drill __/10

## Round 3: System Design (30 min)

**Scenario:** Draw and explain a whole system, not one rule. There is no code to write.

- **Detection-as-code:** detection rules are kept, reviewed and tested like software.
- **Pipeline:** the steps that something passes through, one after another.
- **Slack:** a chat tool where the team receives alerts.
- **Triage:** the first look at an alert, to decide whether it is real.

**Your task:** Design a detection-as-code pipeline, from a new rule idea to an alert in Slack. Then add
AI-assisted triage to it.

**What to answer:** your questions or assumptions, a drawing with every step from the idea to the alert, how
a rule is checked before it is used, what happens when a step fails, how you know that the system works, and who owns a
rule. For the AI part, add what the AI may do, what it may never do, and how you measure its mistakes.

**Your notes:**

1. Questions and assumptions:
2. Steps from idea to alert:
3. How a rule is checked:
4. When a step fails:
5. How you know that it works, and who owns a rule:
6. AI triage:

## Round 4: Experience (20 min)

**Scenario:** Tell short, true stories about your own work. The interviewer wants to hear what **you** did and
what you learned. Four minutes for each story is enough.

- **Production:** in real use, not only in a test.
- **Automate:** let a program do work that a person did by hand.

**Your task:** Prepare a real story for each, as situation, action, result and lesson:

1. A noisy detection you fixed, with numbers.
2. An incident where something was missed.
3. A disagreement with another team about risk.
4. Something you owned from idea to production.
5. Work you automated, and how you made it safe.

Use only true stories. If you haven't done one of these, say so and explain how you'd do it.

**What to answer:** four parts for each story:

| Part | What to say |
|---|---|
| Situation | Where you were, what the problem was, and why it mattered |
| Action | What you did yourself, and why you chose it |
| Result | What changed, with a number if you have one |
| Lesson | What you would do the same or differently today |

**Your notes:**

1. Noisy detection:
2. Missed incident:
3. Disagreement:
4. Something you owned:
5. Work you automated:

## Questions to Ask Them

**Scenario:** At the end you ask the questions. This shows what you care about, and it helps you decide
whether you want the job. Pick two and listen for details.

1. How do you measure detection quality today?
2. What share of alerts is triaged with AI, and who reviews its mistakes?
3. What would make you say this hire went well after six months?
