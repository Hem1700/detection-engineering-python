# Level 20 model answers

These are examples of strong answers, not the only correct ones. Every threshold here is a **starting point**. Set the
real one from a backtest on your own logs. Capacity numbers use the prompt's figures, and extra assumptions are marked.

Back to [the loop](../level_20_final_loop/mock_loop.md),
[rapid fire](../level_20_final_loop/mock_loop.md#rapid-fire-30-questions) or
[the scorecard](../level_20_final_loop/mock_loop.md#scorecard).

# Round 1: coding

Problem A is number 4 in [problems.py](../level_20_final_loop/problems.py), and Problem B is number 8. The code for all
eight problems is in [level_20.py](level_20.py). There, Problem B reuses the smaller functions.

## Problem A: payout takeover with late events

**Say this first:** "Two separate problems are mixed here: putting events in order, and judging them. I'll keep them
apart. A heap holds events until they are old enough that nothing earlier can still arrive. Then a simple rule sees
them in order."

```python
import heapq
from collections import deque

STAGE = {"login": 0, "payout_changed": 1, "withdrawal": 2}


class TakeoverDetector:
    def __init__(self, window, lateness):
        self.window = window
        self.lateness = lateness
        self.clock = None
        self.dropped = 0
        self.arrived = 0            # tie-breaker, so the heap never compares two dicts
        self.waiting = []           # heap of (time, stage, arrival number, event)
        self.waiting_ids = set()
        self.accounts = {}          # account -> latest new-device login and payout changes
        self.logins = deque()       # (time, account), oldest first, used to expire accounts

    # ---- ordering ----

    def process(self, event):
        time = event["time"]
        self.clock = time if self.clock is None else max(self.clock, time)
        watermark = self.clock - self.lateness
        if time < watermark:
            self.dropped += 1
            return []
        if event["id"] in self.waiting_ids:
            return []
        self.waiting_ids.add(event["id"])
        self.arrived += 1
        heapq.heappush(self.waiting, (time, STAGE[event["type"]], self.arrived, event))
        return self._release(watermark)

    def flush(self):
        return self._release(float("inf"))

    def _release(self, watermark):
        alerts = []
        while self.waiting and self.waiting[0][0] < watermark:
            event = heapq.heappop(self.waiting)[3]
            self.waiting_ids.discard(event["id"])
            alert = self._judge(event)
            if alert:
                alerts.append(alert)
        return alerts

    # ---- the rule: events are in time order here ----

    def _judge(self, event):
        time, account = event["time"], event["account"]
        self._expire(time)

        if event["type"] == "login":
            if event["new_device"]:
                state = self.accounts.setdefault(account, {"changes": {}})
                state["login"] = (time, event["device"])
                state["changes"] = {payout: change for payout, change in state["changes"].items()
                                    if time - change["login"][0] <= self.window}
                self.logins.append((time, account))
            return None

        state = self.accounts.get(account)
        if state is None:                       # no recent login from a new device
            return None

        if event["type"] == "payout_changed":
            state["changes"][event["payout"]] = {"login": state["login"], "alerted": False}
            return None

        change = state["changes"].get(event["payout"])
        if change is None or change["alerted"]:
            return None
        login_time, device = change["login"]
        if time - login_time > self.window:
            return None
        change["alerted"] = True
        return {"account": account, "device": device, "payout": event["payout"],
                "amount": event["amount"], "time": time}

    def _expire(self, now):
        while self.logins and now - self.logins[0][0] > self.window:
            old_time, account = self.logins.popleft()
            state = self.accounts.get(account)
            if state and state["login"][0] == old_time:     # no newer login has replaced it
                del self.accounts[account]
```

**Why each part is there**

- `waiting_ids` holds only events that still wait. A repeat of an older event is below the watermark, so it is dropped
  anyway. The set can't grow forever. (Such a repeat also adds 1 to `dropped`, so name that metric carefully.)
- Events are judged only when their time is **strictly** below the watermark. One at exactly the watermark may still
  get company from the same minute.
- The change stores the login that came before it. A newer login after the change must not count.
- An account is deleted when its latest new-device login is too old, because no alert can come from it any more. An
  account that keeps signing in from new devices also has its old payout changes removed.

**Cost:** each event enters and leaves the heap once, so time is O(n log w), where w is the number waiting. Memory
depends on the events inside `lateness`, plus the new-device logins and payout changes inside `window`.

**Edge cases to test out loud:** exactly 60 and 61 minutes, a repeat, the withdrawal arriving first, a new device
login *after* the change, all three in the same minute, two accounts, an event exactly at the watermark, no events.

**Follow-ups**

1. **Lateness:** a bigger value gives fewer dropped events but later alerts. Every alert waits at least that long.
   Measure the delay of each source and pick a value that covers, for example, 99.9% of events. Alternatively send an
   early alert at once and correct it later. For payouts I'd check quickly at withdrawal time and use the slower, more
   complete version as a second check.
2. **The year 2099:** the clock jumps, all waiting events are released, and every normal event after that is dropped.
   This is a silent failure that an attacker might cause. Set aside events that are more than a few minutes ahead of
   the server's own time, count them, and alert when `dropped` rises.
3. **Memory and ten machines:** split by `account`, because no rule compares two accounts. All events of one account
   must reach the same machine. Each machine needs a watermark that still moves when its own accounts are quiet.
4. **Restart:** the waiting events and the account state are lost. Save the state together with the queue position,
   or read back `window + lateness` minutes on start. Reading back repeats alerts, so give alerts a stable ID.
5. **61 minutes:** the rule misses it. A longer window costs memory and adds false alerts. Better is a lasting mark on
   the account: "payout changed from a new device, not yet confirmed by the customer". Check that mark at withdrawal
   time, however long it takes.

## Problem B: how far did the stolen key reach?

**Say this first:** "This is a graph. Keys are points, and a call that returns a new key is a link from old to new. I
need everything reachable from the stolen key. I won't do it in one pass over sorted events, because two events in the
same second could be in the wrong order."

```python
from collections import deque
from datetime import datetime

NEW_KEY_FIELD = {
    "AssumeRole": "credentials",
    "GetSessionToken": "credentials",
    "GetFederationToken": "credentials",
    "CreateAccessKey": "accessKey",
}


def dig(value, *names):
    """Follow nested keys. Return None as soon as one is missing."""
    for name in names:
        if not isinstance(value, dict):
            return None
        value = value.get(name)
    return value


def parse_time(text):
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None


def blast_radius(events, stolen_key, since):
    start = parse_time(since)
    by_key = {}                                  # caller key -> its events
    seen_ids = set()
    for event in events:
        key = dig(event, "userIdentity", "accessKeyId")
        event_id = dig(event, "eventID")
        time = parse_time(dig(event, "eventTime"))
        if not key or not event_id or time is None or event_id in seen_ids:
            continue
        if key == stolen_key and time < start:
            continue
        seen_ids.add(event_id)
        by_key.setdefault(key, []).append((time, event_id, event))

    paths = {stolen_key: [stolen_key]}
    actions = []
    todo = deque([stolen_key])
    while todo:
        key = todo.popleft()
        for time, event_id, event in sorted(by_key.get(key, []), key=lambda item: item[:2]):
            actions.append((time, event_id))
            field = NEW_KEY_FIELD.get(event.get("eventName"))
            new_key = dig(event, "responseElements", field, "accessKeyId") if field else None
            if new_key and new_key not in paths:
                paths[new_key] = paths[key] + [new_key]
                todo.append(new_key)

    return {"credentials": paths, "events": [event_id for _, event_id in sorted(actions)]}
```

**Points to make:** `fromisoformat` in Python 3.9 doesn't accept a final `Z`, so it is replaced. `key=item[:2]` stops
the sort from comparing two dicts. `paths` is also the "already visited" list, so a loop in bad data can't run forever.

**Edge cases to test out loud:** no events, stolen key never used, created and used in the same second, an old session
from before `since`, a denied call, a repeated record, `userIdentity` set to `None`, a chain of three.

**Follow-ups**

1. **Cost:** O(n log n) time because of the sorts, O(n) memory. In production, keep only a few fields of each event.
2. **`since` is a guess.** Run it again with an earlier time and compare. The old session `ASIA-OLD` in Example 1 is
   the risk: if the theft was at 08:55, it belongs to the thief. Treat `since` as a theory, and look for the first use
   that doesn't fit the key's normal pattern.
3. **What it misses:** `CreateLoginProfile` (a console password), `CreateUser`, a changed role trust policy
   (`UpdateAssumeRolePolicy`), new permissions (`AttachUserPolicy`, `PutUserPolicy`), access through a new Lambda
   function or instance, federated sign-in, and secrets that were read and used outside AWS. It finds credentials. It
   does not find every way back in.
4. **After disabling the stolen key:** role sessions that were already issued by `AssumeRole` keep working until they
   expire, unless you deny them. Attach a policy to the role that denies requests whose `aws:TokenIssueTime` is before
   now. Sessions from `GetSessionToken` and `GetFederationToken` depend on the user's own permissions, so put a deny on
   the user. Any key made with `CreateAccessKey` is independent and must be disabled itself.
5. **A year of logs:** put them in a store partitioned by date and searchable by access key. Then run one query for
   each step: "events by this key", collect new keys, repeat. A key's life is limited, so each query covers a small
   time range.

# Round 2: detection design

Each answer uses the seven points from Level 10. The table of stages comes first, because the best answer to a
multi-stage threat is a choice: which stage do you catch, and what do you do with the weaker ones?

## Threat 1: payout account takeover

**Threat:** someone with a customer's password wants the balance to reach a bank account they control.

| Stage | Signal | Alone, is it enough? |
|---|---|---|
| Sign-in with a leaked password | New device, new network, many accounts tried from one source | No, people buy new phones |
| Hide | Email or phone number changed, notifications off | Weak, but rare |
| Change the payout account | New bank account, holder name doesn't match the customer | Weak, but this is the stage they can't skip |
| Withdraw | To the new account, often most of the balance | Late, but the last chance to stop it |

**Detect first:** the payout change, because nearly every version of this attack needs it and no money has left yet.
**Act** at the withdrawal, because a short hold there costs an honest customer little.

- **Data:** sign-in log (customer, device ID, IP, network owner, MFA result), profile change log (field, session ID,
  time, whether re-authentication was asked for), withdrawal log (amount, destination, share of balance). Check that
  all three share a customer ID and a session ID, and measure how late each one arrives.
- **Logic:** score each payout change, then use the score at withdrawal time.

```text
FROM   payout_changes C
JOIN   the login L of the session that made the change
SCORE  +40 device of L first seen for this customer less than 24 hours before C
       +20 network owner of L never seen for this customer
       +30 email or phone changed less than 7 days before C
       +30 holder name of the new account doesn't match the customer
       +40 the new bank account is already linked to 2 or more unrelated customers
MARK   the change as "unconfirmed" until the customer confirms it on an older device
ALERT  score >= 70 and a withdrawal to that account while it is unconfirmed
```

  A second rule looks for campaigns: one bank account added to 3 or more customers in 24 hours, or one network with
  many failed sign-ins and several successes followed by payout changes.
- **False positives:** a new phone and a new bank in the same week, marriage and name changes, shared family accounts,
  business accounts with several users. Don't exclude all business accounts. Give them their own baseline instead.
- **Testing:** unit tests at scores just below and at 70, a change with no later withdrawal, a confirmed change. Backtest
  on 90 days with confirmed fraud cases as labels. Then run the whole path with a test customer. Report the fraud
  caught, honest customers affected, and money lost before the hold.
- **Response:** hold the withdrawal, end sessions, contact the customer through details that are **older** than the
  suspicious change, and restore the payout account after confirmation. The alert should show the timeline, the
  signals that scored, and other customers linked to the same bank account.
- **Gaps:** malware on the customer's own phone, or a customer who is tricked into making the change. The device looks
  normal in both cases. The bank account and the withdrawal pattern are then the only signals.

**Follow-ups**

1. **3% a year:** for every 1,000,000 customers that is 30,000 changes a year, or about 82 a day. An alert on each
   one is useless. Confirming the change on an existing device costs the honest customer a few seconds. Only the
   high-scoring ones reach a person.
2. **Eight days:** a time window fails, but the "unconfirmed" mark has no time limit. That is why the state belongs to
   the bank account and not to a window.
3. **Block, delay or alert:** delay by default, because it can be undone. Block only when the bank account is
   confirmed as fraudulent. The fraud and product owners set the limits, with legal and compliance input. Security
   brings the numbers for both kinds of mistake.
4. **Why security:** the fraud model sees transactions. Security sees sessions, attack tools and leaked passwords
   across many accounts. The best result is to send our signals into their model, not to build a second one. Agree on
   one owner for each alert type.

## Threat 2: API key abuse by a partner

**Threat:** someone holding a real partner key uses it to learn about customers or to send money, while each request
looks valid.

| Stage | Signal |
|---|---|
| The key is used from somewhere new | Network owner, country, user agent or TLS fingerprint new for this key |
| Exploring | Endpoints this partner never used, more 401, 403 and 404 answers |
| Checking recipients | Many different recipients checked, few payouts afterwards |
| Testing | Several very small payouts to new recipients |
| Cashing out | Payouts to new recipients, at unusual hours, just below a limit |

**Detect first:** the change in the ratio between recipient checks and payouts, and a new source for the key. Both
appear before large amounts move.

- **Data:** API gateway log with partner ID, key ID, source IP, route, status code, request ID, a hash of the recipient,
  amount and user agent. Confirm that bodies with personal data are **not** logged, and that both keys are visible when
  a partner has two.
- **Logic:** always compare a partner with its own history, not with other partners.

```text
A. New source     key used from a network owner not seen for that key in 30 days
B. Checking       GROUP BY partner, 1 hour: distinct recipients checked is far above the usual level for this hour
                  of the week, AND payouts / checks is below half of the usual ratio
C. Cash-out       GROUP BY partner, 1 hour: share of payouts to recipients first seen today >= 3 x usual
                  AND at least 20 such payouts
ALERT  medium for one of these, high for A with B or C, critical for all three
```

- **False positives:** a new partner server, a marketing campaign, a yearly payroll run, a partner that cleans its
  recipient list. Keep a contact and a list of planned changes for each partner. A planned change lowers severity for a
  limited time. It never turns off rule C.
- **Testing:** replay a normal week, then add synthetic checks at 1, 2 and 5 times the normal level. Test a partner
  with little history: it needs fixed limits until a baseline exists. Use a test partner key for the end-to-end run.
- **Response:** first compare with the partner's known changes. Then reach their security contact through a number you
  already have, not one from a recent email. Steps in order of harm: lower the rate limit, hold payouts to new
  recipients, replace the key, disable the key.
- **Gaps:** an attacker inside the partner's own server has the right network and fingerprint. A slow attacker stays
  close to the baseline. Add daily and weekly counts, and per-partner money limits that don't depend on detection.

**Follow-ups**

1. **30% of volume:** I wouldn't start by turning the key off, unless large amounts are leaving. I'd hold payouts to
   new recipients and keep known ones flowing. Then I'd replace the key together with the partner. This decision needs
   a business owner, so the runbook should name one before it ever happens.
2. **Traffic triples:** use ratios as well as counts. In honest growth, checks and payouts grow together. In abuse,
   checks grow alone. Ask partner managers to record launches.
3. **Only checking:** yes. It confirms who is a customer, can reveal names, and prepares later fraud. It may also be a
   privacy matter, so involve that team. Prevention: rate limits on distinct recipients, and answers that reveal less.
4. **Evidence for the partner:** key ID (not the secret), exact UTC times, source addresses, request IDs, routes and
   counts, next to a normal day. Request IDs let them search their own logs. Share only what the contract and the
   privacy team allow.

**Prevention to propose:** short-lived credentials or signed requests, mutual TLS (both sides show a certificate), an
allowlist of addresses, separate keys for checking and for paying, and a limit per key.

## Threat 3: SIM swap, then account recovery

**Threat:** the attacker controls the phone number, so every control based on text messages now works for them.

| Stage | Signal |
|---|---|
| The number moves to a new SIM | Recent SIM change or port, from a carrier data service, if you have one |
| Recovery starts | "Forgot password" from a new device or network |
| Code accepted | Recovery by text message, although the customer normally uses the app or a passkey |
| Take over | Old devices removed, email changed, new MFA method added |
| Money leaves | New payout account or a large transfer |

**Detect first:** a recovery by text message on a new device that is followed by a sensitive action.

- **Data:** recovery log (method, device, IP, result), device history, MFA changes, messages from customers saying "my
  phone has no signal", and the date of the last SIM change from a carrier service. That service doesn't cover every
  country or carrier, so treat "no answer" as unknown and not as safe.
- **Logic:**

```text
FROM   recovery_completed R where method = "sms"
WHERE  device of R is new for this customer
FOLLOWED BY, within 72 hours, on the same account
       payout added, email changed, MFA method changed, or transfer above the customer's usual size
SEVERITY  high; critical if the SIM changed less than 7 days before R
ALSO   one device or network completing recovery for 3 or more customers in 24 hours: critical
```

- **False positives:** people who really lost a phone get a new SIM **and** a new device **and** need recovery. That is
  exactly the attack pattern. Don't try to tell them apart from the login alone. Add a cooling-off period for risky
  actions after recovery, and a stronger identity check for anyone who can't wait.
- **Testing:** recovery with and without a sensitive action, at 71, 72 and 73 hours, with SIM data "changed", "not
  changed" and "unknown". Backtest on confirmed takeover cases. Simulate with a test account.
- **Response:** pause payouts, end the new sessions, and contact the customer by a channel that isn't the phone
  number. Don't send another code by text message. Tell the customer to call their phone company.
- **Gaps:** an attacker who waits longer than 72 hours, a phone company employee who helps them, an email account
  that was already taken over. The rule "new payout account must be confirmed" from Threat 1 covers the first case.

**Follow-ups**

1. **Signals you still have:** new device, new network, recovery method never used before, old devices suddenly silent,
   several recoveries from one device, and a customer who reports lost signal.
2. **Difference from a lost phone:** often none at the start. Later, an honest customer usually does normal things. An
   attacker goes quickly to email, payout account and transfers. So act on what happens **after** recovery.
3. **Resets by support:** this is a second door to the same room. Log each reset with the agent, ticket and proof used.
   Apply the same cooling-off period. Alert on many resets by one agent, and on callers who fail and try another agent.
   Use a call back to a number that was on file before the request, and remember that this number may be the stolen one.
4. **Product change:** stop accepting a text message as the only proof. Offer passkeys or confirmation in the app on
   an existing device, and delay risky actions after any recovery. NIST SP 800-63B, the US guideline on
   authentication, treats phone-network codes as a restricted method and names SIM change as a risk to consider.

## Threat 4: a build pipeline used to reach production

**Threat:** the attacker uses the trust between the code host and the cloud. There is no password to steal and no
malware on a laptop.

| Stage | Where you see it |
|---|---|
| Workflow file changed | Push event from the code host, which lists the changed files |
| The job gets cloud credentials | CloudTrail `AssumeRoleWithWebIdentity` |
| Credentials used from another place | Same `accessKeyId`, different `sourceIPAddress` |
| Secrets read | `ListSecrets`, `GetSecretValue`, perhaps `Decrypt` in KMS (Key Management Service) |
| Permanent access | `CreateUser`, `CreateAccessKey`, `UpdateAssumeRolePolicy` |

**Detect first:** credentials used outside the runner. It has few honest causes, and it comes before most of the harm.

- **Data:** CloudTrail management events, push and pull request events from the code host, and CI job logs. To link
  them: `responseElements.credentials.accessKeyId` in the `AssumeRoleWithWebIdentity` event equals
  `userIdentity.accessKeyId` in every later call. The token's subject shows the repository and often the branch.
- **Logic:**

```text
A. Moved credentials   for each accessKeyId issued to a CI role:
                       it is used from a network owner other than the one that requested it
B. New behaviour       a CI role calls an eventName or service not seen for that role in 60 days,
                       in particular ListSecrets, CreateUser, CreateAccessKey or UpdateAssumeRolePolicy
C. Context             a workflow file changed on that branch in the last 24 hours, not yet reviewed
SEVERITY  A: high. A or B with a call that creates access: critical. C raises severity, never alerts alone
```

- **False positives:** traffic through a VPC endpoint can show a private address. Calls that an AWS service makes for the
  role show a service name such as `cloudformation.amazonaws.com` as the source. Large companies may leave through
  several networks. List these per role. Don't exclude the whole role.
- **Testing:** the same key from one and from two networks, a service name as the source, a private address, a role
  with no history. Backtest 60 days for each CI role.
- **Response:** deny the role's existing sessions, stop the workflow and the repository's access to the cloud, disable any
  new keys, and list every secret that was read. Replace those secrets. Keep the workflow run and its logs as evidence.
- **Gaps:** see follow-up 2. Reads of S3 objects are missing unless data events are turned on.

**Follow-ups**

1. **Changing addresses:** don't compare with a fixed list. Compare each credential with the address that **requested
   it**. The runner's address changes from job to job, but normally not in the middle of one job.
2. **Everything inside the job:** rule A is blind. Rule B still sees unusual calls. Add outbound network control and
   logs on runners, review of workflow changes, and an alert when a job runs much longer or contacts a new domain.
3. **One preventive control:** restrict the role's trust policy to one repository and a protected branch or environment,
   where workflow changes need a second person. After that, a changed branch can't get the credentials at all. Next,
   reduce the role: a build job rarely needs to list secrets or create users.
4. **End-to-end test:** a test repository, a test role in a separate account, and a fake secret. Run a job that uses its
   credentials from a second network, reads the fake secret and calls `CreateAccessKey` for a test user. Check that
   the alert arrives, and measure how long it took. Repeat on a schedule.

# Round 3: system design

## Prompt 1: a detection platform

**Questions to ask first:** Is a late alert better than a lost event? (Assume yes.) How late do sources deliver? Which
regions must keep their data local? What do we already pay for?

### The arithmetic

| Item | Calculation | Result |
|---|---|---|
| Average events | 6,000,000,000 / 86,400 | about 69,400 a second |
| Peak | 3 x average | about 208,300 a second |
| Raw data | 6 billion x 1 KB | 6 TB a day |
| Peak bandwidth | 208,300 x 1 KB | about 208 MB a second |
| Queue, 3 days, 3 copies | 6 x 3 x 3 = 54 TB, compressed 4:1 | 13.5 TB |
| Queue partitions | 208 / 10 MB a second each = 21, doubled for growth | 42, so choose 48 |
| Detection workers | 208,300 / 5,000 a second each = 41.7, plus 30% | 55 |
| Fast search, 30 days | 6 x 30 = 180 TB raw, half of that after indexing and compression, 2 copies | 180 TB |
| Cheap storage, 1 year | 6 / 8 = 0.75 TB a day x 365 | about 274 TB |
| Alert budget | 6 analysts x 25 | 150 a day, or 0.375 for each rule |

**Assumptions to say out loud:** compression 4:1 in the queue and 8:1 in object storage, 10 MB a second for each
partition, 5,000 events a second for each worker. I'd measure all of them with real logs before buying anything.

**What the numbers tell you**

- The hard limit is people. 400 rules share 150 alerts a day, so a new rule needs an alert budget.
- 208,300 events x 400 rules is about 83 million checks a second. If each event goes only to the rules for its type, say
  8 on average, it is about 1.7 million. So route events by type first.
- 99.99% delivery sounds good, but it loses 600,000 events a day. Measure loss for each source instead of trusting one
  average.

### The design

```text
sources -> collectors (each region) -> durable queue -> parse and normalise -> split into:
             a) raw, unchanged  -> object storage, 1 year, write-once
             b) stream rules    -> alerts
             c) search store    -> 30 days -> scheduled rules -> alerts
alerts -> remove repeats -> enrich -> group into incidents -> route -> ticket or page
rules in git -> review -> tests and backtest -> silent mode -> live
health checks and test events run through all of it
```

1. **Collect.** Each region has its own collectors and queue. A collector saves its position only after the queue
   confirmed the write. Raw data is stored **before** parsing, so a parser bug can be repaired by replaying.
2. **Two kinds of rules.** Stream rules for urgent and simple cases. Scheduled queries for long windows and
   baselines. Most rules don't need 2 minutes, and scheduled ones are cheaper and easier to test.
3. **Time budget for critical alerts:** collect 60 s, queue 10 s, parse and detect 20 s, enrich and send 10 s. Total
   100 s, inside the 120 s limit. Some sources deliver later than 60 s whatever you do. CloudTrail delivery to S3, for
   example, typically takes minutes. For such a source, use a faster feed or agree on a different target.
4. **State.** 5 million active keys x 500 bytes is about 2.5 GB, which is small. Split it by key, save it regularly, and
   limit how many keys one source can create.
5. **Enrich alerts, not events.** 150 lookups a day are free. 208,300 a second are not. Load small tables, such as
   asset owners, into memory.

### Deep part 1: rule quality

Each rule has an owner, a severity, tests, a runbook and an alert budget. CI runs unit tests and a backtest on 30 days,
and shows the reviewer the expected alerts a day. New rules run in silent mode first. A rule that goes over budget for a
week returns to its owner. It isn't quietly turned off: a named person decides, and the decision is written down.

### Deep part 2: silent failure

Watch each source for volume, delay, share of unparsed records and presence of key fields. Send a harmless test event
through each source on a schedule, and page someone if its alert doesn't come out. A rule whose required field
disappears must raise a health alert, not simply match nothing.

### Follow-ups

1. **Two hours down.** Nothing is lost, because the queue keeps 3 days. At average load the backlog is
   69,444 x 7,200 = 500 million events. 55 workers handle 275,000 a second, so 205,556 a second are spare, and catching
   up takes about 41 minutes. If the failure **and** the recovery both happen at peak, it is 1.5 billion events with
   66,667 a second spare: about 6 hours 15 minutes. So add workers during recovery, and process critical sources first.
   Rules must use event time, not arrival time.
2. **Renamed field.** The check "share of events with `src_ip`" drops from about 99% to 0 and pages the on-call person.
   The parser keeps unknown fields. After the fix, replay from raw storage and run the affected rules over the gap.
3. **A rule that matches everything.** The backtest in CI should block it. If it gets through, each rule has a limit:
   after, for example, 100 alerts in an hour, the rest are stored and counted, one summary alert is sent and the owner
   is paged. Other rules continue, because each rule runs apart from the others.
4. **40% cheaper.** First measure cost for each source and what each source has ever been used for. Fast search is the
   largest part, so keep noisy, rarely searched sources only in cheap storage. Then drop fields and repeated records.
   Last, shorten fast search from 30 to 14 days for some sources. Keep the raw copy, because you can't get it back.
   Write down which detections become weaker.
5. **An attacker with cloud administrator rights.** Logs leave at once for a separate account with other
   administrators, in write-once storage. Alert on `StopLogging`, `DeleteTrail` and `PutEventSelectors`, and on a source
   that goes silent. Changes to rules need a second person. Changes to the platform go to a log that its own
   administrators can't edit.

**Build order:** two important sources end to end with ten good rules, then health checks, then CI for rules, then more
sources. **Leave for later:** a custom search interface and machine learning.

## Prompt 2: an AI triage service

**Start with the need:** 600 alerts x 10 minutes is 100 hours a day. The team has 8 x 6 = 48 hours. So 312 of 600 alerts
get no proper look today. That already is a risk, and it is the fair comparison for the service.

### The arithmetic

| Item | Calculation | Result |
|---|---|---|
| Capacity today | 48 hours x 60 / 10 | 288 alerts a day |
| Closed by the service (goal) | 40% of 600 | 240 a day |
| Left for people | 360 x 7 minutes, with a prepared summary | 42 hours |
| Quality check | 10% of 240 = 24, x 10 minutes | 4 hours |
| Total human time | 42 + 4 | 46 of 48 hours |
| Time for one alert | 5 model calls x 6 s + 4 lookups x 2 s | 38 s |
| Busy time | 100 in 10 minutes = 0.167 a second x 38 s | about 6 at once |
| Storm | 2,000 in 10 minutes = 3.33 a second x 38 s | about 127 at once |
| Input tokens | 600 x 5 x 8,000 | 24 million a day |
| Output tokens | 600 x 5 x 600 | 1.8 million a day |

Tokens are the pieces of text that a model reads and writes, and providers charge for them. With invented prices of 3
dollars for each million in and 15 for each million out, a day costs 72 + 27 = 99 dollars. Use the provider's real price
list. The assumptions are 40%, 7 minutes, 5 calls, 4 lookups and the token counts. The plan has only 2 hours of slack, so
40% is needed, not just nice to have. I'd say that openly.

Limit it to about 20 alerts at once. In a storm, group alerts by rule and entity first. 2,000 alerts are usually a few
causes. Critical ones go straight to people and never wait for the model.

### The design

```text
alert -> group repeats -> code check: may the AI look at this type?
      -> redact -> agent loop (read-only lookups, step limit, timeout) -> strict check of the answer
      -> decision in CODE -> close | person with summary | escalate
      -> store everything -> daily sample to people -> quality numbers -> allowlist changes
```

### Each safety requirement needs a control in code

| Requirement | Control |
|---|---|
| Never closes a critical alert | Code decides, from the original severity in the rule, not from the model's text. Tested in CI |
| Never changes production | The service has its own identity with read-only rights. No write tools exist |
| No card data or secrets sent | Redaction before each call, for the alert **and** for each lookup result. A second check blocks the call if a pattern remains |
| Explained a year later | Store the input after redaction, versions of the model, prompt and code, each lookup, the answer and the decision. Write-once, 1 year or more |
| At most 0.5% wrong closes | Labelled tests before release, a review sample every day, automatic stop |

The model may recommend. Code allows closing only when **all** of these are true: the rule is on a short list, severity is
low or medium, the entity isn't a sensitive one, the answer has the right format, and every claim points to a lookup that
succeeded. Everything else goes to a person.

### Rollout

1. **Shadow:** it writes a verdict, but people do all the work. Compare.
2. **Assist:** people see the summary. For a sample, hide the verdict until they have decided, to measure how much it
   influences them.
3. **Close one alert type** with little risk and many examples. Review every close at first.
4. **Extend type by type.** Each type needs its own evidence.

### Follow-ups

1. **The username trick.** The text is marked as data, but assume the model believes it. What can happen? It has no
   tool that changes anything. Its claim "approved test" must point to a lookup, for example an open change ticket found
   by code. There is none, so the answer is rejected and a person sees it. A pattern check also flags instructions inside
   log fields, which is an alert in itself. If the type is on the closing list and all other evidence looks benign, a
   wrong close is still possible. That is why the list is short and closes are sampled.
2. **Evidence for 0.5%.** With the **rule of three**, zero mistakes in n reviewed closes means the true rate is probably
   below 3/n (95% confidence). 3 / 0.005 = 600. So I need 600 reviewed closes without a single real attack. If all
   240 a day are reviewed, that is 2.5 days. At 24 a day it is 25 days. One mistake means that I need more cases or must
   narrow the list. The sample must be random, and must cover each alert type. Also test separately with known attacks,
   because real ones are rare in normal traffic.
3. **The provider changes the model.** Use a fixed version where possible. Treat a new version like new code: run the
   labelled set, compare case by case, then shadow mode, then release. If you can't fix the version, run a small known
   set every day and stop closing when results change.
4. **People approve everything.** Watch the share of agreements, time spent for each alert, and planted test cases with
   a wrong suggestion. To fix it, show evidence before the verdict, ask for a reason on some cases, and share the misses
   without blame.
5. **Provider down.** Alerts go to the normal human queue, sorted by severity. 4 hours is about 100 alerts on average, or
   17 hours of work. So have a plan: critical and high first, group repeats, call in help. When the provider returns,
   don't let it close old alerts in bulk without checks.
6. **Turn it off** for closing when: a real attack was closed, the sample shows more than 0.5%, redaction failed, or
   decisions can't be stored. Anyone on call may use the switch without asking first. It returns to assist mode, so
   people keep the summaries, except after a redaction failure. In that case all calls stop.

## Prompt 3: automatic payout holds

### The arithmetic

| Item | Calculation | Result |
|---|---|---|
| Average rate | 2,000,000 / 86,400 | about 23 a second |
| Peak rate | 5 x average | about 116 a second |
| Decisions in progress at peak | 116 x 0.3 s | about 35 |
| Flagged | 0.05% of 2,000,000 | 1,000 a day |
| Fraud and honest customers | 1 in 5 | 200 and 800 |
| Review work | 1,000 x 5 minutes | about 83 hours |
| Review capacity | 10 x 6 hours x 60 / 5 | 720 a day |
| Backlog | 1,000 - 720 | grows by 280 a day |

The traffic is small. The hard parts are the 300 ms limit, the review team and the 800 honest customers.

### The design

```text
withdrawal request -> decision service (rules + prepared features, 300 ms)
   -> allow
   -> hold -> message to the customer -> confirm on an old device -> release or send to review
   -> review queue -> release | reject | escalate to an account takeover case
every decision -> stored with reasons and rule version -> labels -> backtest
```

- **Prepare features in advance:** device age, date of the last payout change, number of customers sharing the bank
  account. Update them from the event stream, so the decision needs only a few fast reads.
- **Time budget:** read features 50 ms, rules 20 ms, store the decision 50 ms, network and reserve 180 ms.
- **Hold, don't reject.** A hold can be undone. It ends by itself at a time agreed with product and compliance, unless a
  reviewer extends it.
- **Same request, same answer.** Clients retry, so use the withdrawal ID to return the first decision again.
- **Service rights:** it can hold and release. It can't move money, change accounts or change its own rules. A new
  rule needs a second person.

### Follow-ups

1. **Can the team keep up?** No. 83 hours of work meets 60 hours of capacity. Suppose a backtest shows that a higher
   limit flags 600 a day with 30% fraud (invented numbers):

   | | First version | Higher limit |
   |---|---|---|
   | Flagged | 1,000 | 600 |
   | Fraud stopped | 200 | 180 |
   | Honest customers held | 800 | 420 |
   | Review hours | 83 | 50 |
   | Fraud value stopped (900 dollars each) | 180,000 | 162,000 |

   It gives up about 18,000 dollars a day and spares 380 honest customers a day. It is also the only one of the two that
   the team can really review: a queue that never empties makes the first version worse than it looks. Better still, let
   customers confirm on an existing device, so that fewer cases need a reviewer. The business owner chooses, and I
   bring this table.
2. **Service down.** Neither "stop everything" nor "allow everything". Agree on it beforehand: small withdrawals to an
   account that was used before go through. Withdrawals to a newly added account wait in a queue. All that went through
   is checked afterwards. An attacker may cause the failure on purpose, so an outage is also a security event.
3. **A bad rule holds 20%.** That would be 400,000 a day. The normal level is about 42 an hour. Give each rule a limit,
   for example 125 holds an hour, about 3 times normal. Above it, the rule stops holding, goes to alert-only and pages
   the owner. New rules first run in silent mode, then on 1%, then 10%. Prepare a tested script that releases all holds
   of one rule. The limit is a weakness too: a real attack could trigger it, so the page must be answered fast.
4. **An angry customer.** Support sees the state, the start time, the next step and an approved text. They don't see the
   exact rule, because the caller may be the criminal. They can't release a hold alone. They can start an identity check
   and mark the case as urgent. Ask legal what must be told to the customer, and what must not be said.
5. **Testing your limits.** Look at groups, not single withdrawals: many small amounts to one bank account, one device
   on many accounts, amounts just below a limit. Don't explain in error messages why something was held. Change limits
   for risky groups, and check a small random share of withdrawals that passed, to learn what you miss.

# Round 4: live incident

A strong answer to each update has four parts: **know, think, do, tell**. Yours can differ in order. It shouldn't miss
the point marked **Key**.

## Scenario A: the vendor's key

**First alert, 14:05**

- **Know:** a key was used from a new network. `GetCallerIdentity` asks "who am I?", and the list calls look around.
- **Think:** (a) stolen key, (b) the owner moved the job or gave the key to someone, (c) a security test. What separates
  them: does the owner recognise the address, and does the job need `ListUsers`?
- **Do:** read **all** calls by this key for the last 24 hours, not only those in the alert. Check what the user is
  allowed to do and what breaks if the key is disabled. Contact the owner. Open a case with a timeline.
- **Trigger for acting without an answer:** the key created credentials, read secrets or changed permissions.

**Update 1, 14:11: "please close it"**

**Key:** a known address explains *where*, not *what*. Don't close it yet. A report job doesn't need `ListUsers`. Ask the
vendor, through a contact you already had, what their job calls. Keep reading CloudTrail. Note two other problems: a
long-lived key was shared with another company, and the security team wasn't told.

**Update 2, 14:18: a role and a new key**

- **Changed:** "harmless vendor job" is over. This is an incident with high severity. Either the vendor is breached or
  someone there is misusing the key. For containment, it doesn't matter which one.
- **Do, in this order, within two minutes:** disable the new `svc-backup` key, disable the `svc-report-export` key, and
  deny existing sessions of `reporting-admin`. Someone else tells the owners what will break.
- **Then:** list everything that the role session did. Ask why a report user was allowed to assume an admin role.
- **Tell:** incident lead, service owner, vendor's security contact. Next update in 15 minutes.

**Update 3, 14:31: it goes on**

**Key:** disabling an access key doesn't end role sessions that were already issued. `ASIA` marks temporary credentials.
They stay valid until they expire: one hour by default for `AssumeRole`, and up to 12 hours if the role allows it.

- **Do:** attach a policy to the role that denies everything when `aws:TokenIssueTime` is earlier than now. The IAM
  console offers this as "revoke active sessions". Honest users of the role must sign in to it again. Check that the
  calls now fail, by watching for `AccessDenied` from that address.
- **Also:** list which secrets were read. Replace them, most powerful first. A secret that was read is lost, even if
  nobody has used it yet.
- **Honest point:** disabling only the key at 14:25 was incomplete containment. Say so in the timeline.

**Update 4, 14:50: "was data taken?"**

**Key:** no log is not the same as no event. `GetObject` is a **data event**, and CloudTrail doesn't record those unless
you turn them on. First check whether data events were on for this bucket at that time.

- **If they were off:** say "we can't confirm it yet". Look for other evidence: S3 server access logs, if enabled, S3
  request metrics if enabled, storage and transfer figures in the billing data, and the vendor's own server and network
  logs. Check what the key and the role were **able** to read.
- **Say to the director:** "The attacker had access to this bucket for about an hour. We can't yet say if files were
  copied, because that log wasn't enabled. We're checking three other sources, and I'll update you at 15:30." State the
  hour only after you have checked the first and last suspicious call.
- **Tell legal and privacy now.** They decide about notifications, and some deadlines may start early.

**Update 5, 15:40: nine days**

- **Changed:** the start isn't this morning. For the vendor's server it is nine days ago. For your AWS key it is still
  this morning. Keep these two times apart.
- **Scope grows** to everything that this vendor holds. Disable the SFTP password, and read that system's logs for the
  last nine days and a margin before them. "Nine days" is what the vendor has found so far, so ask what it is based on.
- **Ask the vendor** in writing for their timeline, addresses and evidence, and ask them not to rebuild the server
  before a copy is saved.
- Don't give the vendor new credentials until they show that the server is clean.

**Closing questions**

1. "An attacker used a vendor's access to reach our AWS account today. All access we know of is closed, and we're
   replacing the secrets that were read. We can't yet confirm whether customer data was copied, and I'll update you at
   16:30." The parts that matter are: what happened, what is done, what is unknown, and when they hear more.
2. **Detections:** a new credential created by a role session that started from a long-lived key, and a key used from
   a new network owner together with a call that is new for it. **Prevention:** vendors get a role of their own with
   short sessions and access to one bucket, and `svc-report-export` loses the right to assume an admin role. Also turn on
   data events for buckets with customer data.
3. Read the full key history at once. The `AssumeRole` call at 13:52 and the new key at 13:58 were already in the past
   when the first alert came. CloudTrail events can arrive some minutes late, so read again a little later.

## Scenario B: 37 payout changes

**First alert, 09:10**

- **Know:** 37 changes in 25 minutes, about 9 times normal. The name in the alert is a **theory**, not a fact.
- **Think:** (a) leaked passwords, (b) an internal tool or employee account, (c) a bug or a planned migration. What
  separates them: did these customers sign in first, and which system made the change?
- **Do:** ask for a hold on withdrawals to these 37 new bank accounts. It is cheap and can be undone. Look at the source of
  the changes, the bank accounts used, and sign-ins before each change.
- **Tell:** fraud and payments teams now, because money can leave within minutes.

**Update 1, 09:16: no sign-ins**

**Key:** the theory breaks. Leaked passwords would need sign-ins, and there are none among the customers you checked. The
change came from inside. Say it out loud: "I was looking at customers. Now I'm looking at employees and at the console."

- **Do:** group the 37 by employee account, session, address and ticket number. Check the remaining customers too, since
  only some were checked. Reduce the group of people who know, because an employee may be involved.

**Update 2, 09:24: `m.ortiz`**

- **Think:** three explanations: she did it, someone has her session, or someone has her laptop. The session was started
  with MFA from her laptop, but today's requests come from another network. That fits a **stolen session cookie** well. It
  doesn't prove it. She could be on vacation with another network.
- **Tell the manager:** "We're blocking the account right now, because the account is being misused. We don't know yet who
  is behind it. Please don't contact her or draw conclusions. I'll involve HR and legal in the normal way."
- **Do:** suspend the account, end sessions, and save the console and SSO logs. Compare device, browser and address of
  today's requests with those from two days ago.

**Key:** contain the **account** and don't accuse the **person**.

**Update 3, 09:36: four more**

**Key:** ending SSO sessions doesn't always end the session inside an application. The console gave out its own cookie
two days ago and still accepts it.

- **Do:** ask the console team to end her sessions on the server side, and to disable her account in the console itself. If
  this takes more than a few minutes, turn off payout changes in the console for everyone. This stops honest work, but
  each minute costs customers money. Then check that new attempts fail.
- Add the four new customers to the hold: 34 + 4 = 38 suspicious changes.
- **Record it:** "sessions ended at 09:32" was not true for the console.

**Update 4, 09:55: the PDF converter**

- **Confirms:** a program that had no reason to do so read the browser's cookie files. The laptop was off this morning, so
  the requests didn't come from it. Together with the new network, a stolen cookie is now the best explanation.
- **Doesn't confirm:** that this program sent the cookies out, that she knew nothing, or that only the console was
  affected. The browser held cookies and maybe passwords for other systems too.
- **Do:** treat **every** session and password in that browser as stolen. Search all company laptops for the same file
  hash, signer, download address and network contacts. Keep the laptop off and collect it as evidence. Look for actions
  by her account in email, code and cloud since two days ago.

**Update 5, 10:10: "reverse all 41"**

**Key:** no. 3 of the 41 are real customer requests with tickets. Reversing those sends their money to an old account,
which may be closed. For the others, separate by state:

| Group | Number | Action |
|---|---|---|
| Real changes, other employee | 3 | Leave them. Check the tickets and calls quickly |
| Suspicious, withdrawal pending | 5 | **First.** Stop the withdrawal, then restore the old bank account |
| Suspicious, withdrawal completed | 9 | Contact the receiving bank at once to try to get the money back. Restore the account |
| Suspicious, no withdrawal | 24 | Restore the old bank account, keep the hold until this is done |

9 + 5 + 24 = 38, and 38 + 3 = 41. Save the current values before changing anything. Test the script on one case, have a
second person check the list, and log each change with the incident number.

**Closing questions**

1. **Fraud and payments:** the list of accounts and states, at once. **Legal, privacy and compliance:** what customer data
   the console showed, who is affected, what is known. **HR:** that an employee's account was misused, with no conclusion
   about her. **Customer support:** an approved text and the list of affected customers. **Leadership:** impact, state,
   next update. **The 38 customers:** through contact details from before the changes.
2. The rule grouped by customer and guessed the cause in its name. Name it after what it **sees**: "unusual number of
   payout changes". Show the source system, the employee and whether tickets exist. Add a rule for each employee: distinct
   customers with payout changes in an hour, compared with colleagues in the same role. Add a rule for a console session
   whose network and device change after it began.
3. Short console sessions that end when the SSO session ends. A new confirmation with a phishing-resistant key for each
   payout change. A second person for each change, or confirmation by the customer. No change without a ticket. A limit for
   each employee and hour. Access only from managed devices.

## Scenario C: the miner in the cluster

**First alert, 08:20**

- **Know:** a process with that name ran in one production pod. The name alone doesn't prove what the program does.
- **Think:** (a) a hole in a web application, (b) a bad image or dependency, (c) someone with cluster access.
- **Key: ask the developer not to delete the pod.** It holds the running process, its files and its network
  connections. Isolate it instead: a network policy that blocks its traffic, if the cluster's network plugin enforces
  those. Remove the label that sends traffic to it. Note that this may start a replacement pod.
- **Do:** save the pod definition, image digest, process list and logs, and a copy of the node's disk if you can. Find out
  which service account it uses and what that account may do. Read the audit log for that account.

**Update 1, 08:27: not on the internet**

- **Changed:** the web hole theory is now unlikely. More important, a pod that lists the secrets of the **payments**
  namespace isn't a mining problem. Severity goes to critical.
- A `list` on secrets returns their **contents**, not only their names. Treat all secrets in that namespace as read. The
  audit log shows who asked. It normally doesn't show the contents.
- **Next question:** 403 at 02:05, 200 at 02:20. Who gave it the permission in those 15 minutes?
- **Do:** remove that permission now. Tell the payments team, and start replacing its secrets.

**Update 2, 08:35: "it came from the pipeline"**

**Key:** no. The pipeline's identity did it. That shows **which credentials** were used, not that a person approved it. An
approved change has a commit and a review, and there is none. So the CI identity or a runner is probably misused.

- **Do:** list all that the CI identity did since at least the day before, in **all** namespaces and clusters. Prepare to
  stop deployments. Save the CI job logs, because they are often deleted quickly.

**Update 3, 08:44: the pod is gone**

- **Lost:** memory, running processes, open connections and files inside the container. Record what happened and by whom.
  Don't blame the developer. Ask clearly now that nobody deletes anything.
- **Learned:** the problem is in the **image**, since it returns with each new pod. The digest isn't the one that CI built, so
  someone replaced the image after the build, or a second build did it. A tag can be moved to another image. A digest
  can't, because it is calculated from the content.
- **Do:** search all clusters for pods with the bad digest. Set the deployment to the known good digest, or to zero copies.
  Keep a copy of the bad image for analysis.

**Update 4, 09:05: the shared runner**

- **Best explanation now:** 01:50 a contractor's branch runs on the shared runner. 01:58 the image tag is overwritten with
  the CI registry token. 02:00 the pods restart with the bad image. 02:05 the pod is refused. 02:14 the CI identity creates the RoleBinding. 02:20 the pod reads the secrets. It fits, but it
  isn't proven that the job took the tokens, or that the contractor did it. That account may be stolen too.
- **Contain:** stop the runner and save its disk. Replace the registry token, the cluster credentials and every other
  secret that the runner could reach. Pause deployments, or allow them only from a clean runner. Block the contractor's
  account while you ask questions. Check **all** images that were pushed with that token, not only this one.

**Update 5, 09:40: "the database is safe now"**

**Key:** no. Many databases check a password only when a connection opens. An open session continues after the change.

- **Do:** end that session now, then all sessions of that database user that began before the change. The application must
  connect again with the new password. Block the pod network's access to the database, except from the pods that need it.
- **Check:** which queries ran and how many rows were read, from database logs, if they are on. Which other pods run on
  that node? A node address can stand for several pods, so confirm which one it is.
- **Tell privacy and legal:** a table with recipients was read. That is personal data, and possibly payment data.

**Closing questions**

1. "We don't know. Mining may have been the goal, a cover, or the work of someone else with the same access. What we can
   show is that payment secrets were readable and that a recipients table was read. So we treat it as a data incident."
2. Timeline:
   - 01:50 contractor branch runs on the shared runner (CI log)
   - 01:58 image tag overwritten with the CI token (registry log)
   - 02:05 service account tries to list secrets in `payments`, answer 403 (Kubernetes audit log)
   - 02:14 RoleBinding created in `payments` by the CI identity (Kubernetes audit log)
   - 02:20 the same request gets 200 (Kubernetes audit log)

   Then add 08:20 miner seen (runtime sensor), 08:44 pod deleted, and the time at which the old database session began, once you have it.
3. Separate runners for untrusted branches, with no deployment credentials. This breaks the first step. Next: tags that
   can't be overwritten, deployments by digest with signature checks, and a CI identity that can't create RoleBindings.

# Round 5: experience and leadership

There are no model stories here on purpose. **Use only what you really did.** Good interviewers ask three or four
questions deep, and the truth is the only thing that holds up.

## Build each story

Fill this in with short notes, not full sentences, so that you don't sound as if you are reading.

| Part | Time | Write down |
|---|---|---|
| Situation | 20 s | Where, when, why it mattered |
| Your part | 10 s | "I did...", and what others did |
| Hard choice | 60 s | The options, what you chose and why |
| Result | 30 s | What changed, and how you know |
| Lesson | 20 s | What you do differently today |

**Check your numbers.** Use a number only if you can explain where it came from. "I don't have the exact figure. It was
roughly half" is fine. Don't share confidential details of an employer. "A payment system" is enough.

**If you haven't done it:** "I haven't owned that yet. The closest I've done is ... . Here is how I would approach it."
This is a good answer. Smaller true work, such as a home lab or this course, is fine if you call it that.

## What each question looks for

| Question | They listen for | Warning signs |
|---|---|---|
| 1. Owned from idea to production | You stayed after launch: tuning, breakage, users | The story ends at "deployed" |
| 2. Wrong first assumption | The exact fact that changed your mind, and how fast you said so | "I suspected it all along" |
| 3. Disagreement about risk | You can explain the other side fairly. A clear decision | The others are the fools |
| 4. Noisy alert | A cause, a narrow fix, a check that real attacks still fire | "I raised the threshold", with no check |
| 5. AI-assisted triage | Shadow mode, limits in code, missed attacks as the main number, respect for doubt | "The model is very accurate" |
| 6. A mistake | A real one, told early, with a change afterwards | A hidden boast, or blaming someone |
| 7. Helping someone | You adapted to the person. They can now do it without you | Only "I answered questions" |
| 8. First 90 days with 400 rules | An order of work, evidence before deleting | "I'd rewrite everything" |
| 9. Choosing what not to do | A clear reason, and you told the people it affected | "I worked more hours" |
| 10. Under pressure | Handing over work, calm updates, rest | A lone hero |

## Questions 5 and 8 can be answered as plans

**Question 5, one possible outline:** ask the team what they fear, and take it seriously. Agree on the numbers before
you begin, first of all real attacks closed by mistake. Run in shadow mode and show results weekly, misses included.
Let analysts choose the first alert type to automate. Automate last: critical alerts and any action that affects
customers or production. Stop when a real attack was closed, or when the reviewed sample goes over the agreed limit.

**Question 8, one possible outline:**

| Days | Do |
|---|---|
| 1 to 30 | List rules with owner, last alert, alerts a month and share of real ones. Check which rules still receive the logs they need. Talk to analysts. Change little |
| 31 to 60 | Test the 20 rules that cover the worst risks with simulated attacks. Fix broken ones. Tune the 10 noisiest |
| 61 to 90 | Retire rules with no logs, no owner and no purpose, after a silent period and with a written note. Start tests and owners for all new rules |

On day 90, show: which main threats are covered and proven, how many alerts a day fell away without losing test attacks,
and what you still don't know. Say clearly that this is a plan and not a story.

**Follow-ups to expect everywhere:** What was your own part? What would you do differently? Who disagreed? How did you
measure it? What happened later? Have a true answer to these five for each story.

# Rapid fire answers

Short versions. A good spoken answer has the fact, its use in detection and one limit.

## Easier (1 to 10)

1. **Management events** are actions on resources, such as `CreateUser` or `RunInstances`. **Data events** are actions on
   the data inside, such as S3 `GetObject` or invoking a Lambda function. Data events are off by default and cost extra. So
   "no `GetObject` events" may only mean that nobody was recording.
2. **4624** is a successful logon, **4625** a failed logon, **4688** a new process. 4688 contains the command line only
   if a separate policy setting is on. Check that before you write a rule on it.
3. **FIDO2 security keys and passkeys.** The browser ties the login to the real website address, so a fake site gets
   nothing it can use. Codes and push approvals can be passed on by a fake site. Number matching helps against push
   bombing but doesn't fully stop such a relay.
4. **Precision:** share of alerts that are real. **Recall:** share of real attacks that raised an alert. Analysts feel low
   precision every day. Low recall is silent, so you must go and measure it.
5. `ASIA` marks **temporary** credentials from STS (Security Token Service). `AKIA` marks a long-lived access key. Temporary ones
   expire. You can't disable them like a key, so you deny the role's sessions instead.
6. They show addresses, ports, protocol, bytes, packets, time, and whether the traffic was accepted or rejected. They don't show
   content, domain names or the process. They suit scans, odd destinations and large transfers.
7. It records requests to the **API server**: user, verb, resource, namespace, source address and result. How much is
   recorded depends on the audit policy. It misses what happens inside a container, such as a shell started through a
   hole in the application. You need a runtime sensor for that.
8. Review by a second person, history, tests that run on each change, easy rollback and the same rule everywhere. It
   doesn't make a rule good. A tested rule with a bad idea is still a bad rule.
9. **2** is interactive, at the machine. **3** is over the network, such as a file share. **10** is remote interactive, such as
   Remote Desktop. Failed Remote Desktop logons often appear as type 3 when Network Level Authentication is on.
10. A lost alert may be a missed attack. A repeat is only annoying. Send first, then save your position. Give each alert
    a stable ID made from rule, entity and time, so the receiver can drop repeats.

## Medium (11 to 20)

11. **Server-side request forgery (SSRF):** tricking an application into fetching a web address. With IMDSv1 one simple request
    could return the instance role's credentials. IMDSv2 needs a token from a `PUT` request with a special header first,
    which most SSRF bugs can't send. Someone who runs code on the instance can still get them.
12. An **access token** opens an API, usually for a short time. A **refresh token** gets new access tokens, so stealing it
    gives longer access. An **ID token** tells the application who signed in. In an incident, revoke refresh tokens too. A
    password change alone may not be enough.
13. Event **1102** in the Security log says that it was cleared and by which account. For other logs, such as System, look for
    event **104**. Copies that were already forwarded to a central system are still there, which is the main reason to
    forward them. Also alert when a host stops sending.
14. **4104** is script block logging: the text of the PowerShell code that ran, often after decoding. **4688** shows only that
    `powershell.exe` started, plus its command line if enabled. An attacker may use an old PowerShell version without this
    logging, or try to turn it off, so watch for both.
15. Any domain user may request a service ticket for an account that has a service name (SPN). Part of the ticket is encrypted
    with a key made from that account's password, so weak passwords can be guessed offline. Look at event **4769** for one user
    requesting many different services in a short time, and for RC4 encryption (type `0x17`) where it is unusual. The fix is
    long random passwords or group managed service accounts.
16. `privileged: true`, `hostPID`, `hostNetwork`, `hostIPC`, `hostPath` volumes (above all `/` or the container runtime's
    socket), and added capabilities such as `SYS_ADMIN`. They appear in the audit log under `requestObject` only if the policy
    records requests at level `Request` or `RequestResponse`. Pod Security Admission can block many of these.
17. It summarises how a client starts an encrypted connection, so you can recognise a tool without reading the content. It
    is good for grouping, and for "this key always came from one client type, and now it doesn't". It fails because many
    programs share a fingerprint and attackers can copy a browser's.
18. The fake page passes everything on to the real one. The victim approves the push, and the attacker keeps the resulting
    **session cookie**. Alert on a session that changes network and device soon after sign-in, on sign-ins from hosting
    providers, and on a new MFA device or mail rule soon after. Passkeys and managed-device rules prevent it.
19. Three checks. Do the logs still arrive with the same field names? Does a stored bad event still match? Does a safe
    simulated attack raise the alert all the way to the person on duty? Put the last one on a schedule.
20. Hostile instructions hidden in content that the model reads, not typed by the user. In triage it arrives through a
    username, user agent, file name, email subject or a web page that a tool fetched. Marking text as data helps but
    isn't enough. The real defence is what the agent is **able** to do.

## Hard (21 to 30)

21. **About 0.94%.** True alerts: 20 x 0.95 = 19. False alerts: 1,999,980 x 0.001 = about 2,000. Precision is
    19 / 2,019 = 0.0094. So about 1 alert in 106 is real. Lower the false positive rate or combine it with a second
    signal, because better recall hardly changes this.
22. The trust policy checks the provider and maybe the audience, but **not the subject** (`sub`), which names the
    repository and branch. Then any repository using that provider can assume the role. A very wide wildcard has the same
    effect. In CloudTrail you'd see `AssumeRoleWithWebIdentity` with a subject outside your organisation. Alert on
    every subject that isn't on the expected list.
23. A user with directory replication rights asks a domain controller for password hashes, as if they were another domain
    controller. Look at event **4662** with the replication rights `DS-Replication-Get-Changes` (GUID starts with
    `1131f6aa`) and `DS-Replication-Get-Changes-All` (`1131f6ad`), from an account that isn't a domain controller. This
    needs directory service access auditing. Replication traffic from an address that isn't a domain controller is a
    second signal. Some identity sync servers do this legitimately, so list those exactly.
24. `create` on **pods** (run as any service account in that namespace), `get`, `list` or `watch` on **secrets**, the verbs
    `escalate`, `bind` and `impersonate`, `create` on `serviceaccounts/token`, and `create` on `pods/exec`. Wildcards include
    all of them. Alert on new bindings that give these, and above all on new bindings to `cluster-admin`.
25. Gaps are spread evenly from 30 to 90 seconds. The mean is 60. The standard deviation of an even spread is its width
    divided by the square root of 12: 60 / 3.464 = 17.3. The coefficient is 17.3 / 60 = **0.29**, so a limit of 0.1
    **misses it**. Raising it to 0.3 lets in much normal traffic. Add other signals: a rare destination, equal sizes, many
    hours of activity, a process that normally doesn't use the network.
26. The threshold was fitted to that data, including its accidents. This is **overfitting**. Choose it on older data, then
    test it on later data that you haven't looked at. Check that the test period has real or simulated attacks. "No false
    alerts" in a month without attacks says nothing about recall.
27. **Not very.** By chance alone they would agree on 0.9 x 0.9 + 0.1 x 0.1 = 0.82 of alerts. **Cohen's kappa** corrects for
    this: (0.90 - 0.82) / (1 - 0.82) = **0.44**, often called moderate. Look at the alerts they disagree on, and make the
    guidance clearer. These labels also limit how well you can judge an AI.
28. Access to **private data**, contact with **untrusted content**, and a way to **send data out**. With all three, a hidden
    instruction can make the agent read a secret and send it away. Remove at least one. For triage, that usually means
    no free web requests and no messages to addresses the model chose. Even an image link in its answer can carry data out.
29. The number is only text from the model. It may not match how often the model is right, and an attacker's text can push it
    up. Check it on labelled alerts: of those with 95% confidence, how many were right? Even if it matches on average,
    the 5% may be the real attacks. Limits by alert type, severity and checked evidence must be in code.
30. Compare **case by case** on the same labelled alerts, not only the totals. The same accuracy can hide new missed
    attacks that are balanced by fewer false alarms. Look at each case that got worse, attacks first. Consider only cases
    where the two versions differ. If they are few, say that the evidence is weak (**McNemar's test** is made for such
    pairs). Repeat runs, because answers vary. Then use shadow mode and keep the old version ready. A newly missed attack
    blocks the release until it is understood.
