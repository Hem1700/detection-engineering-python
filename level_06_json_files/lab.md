# Lab 6: detections over a CloudTrail log

## The goal

AWS keeps a diary of everything people do in an account. It is called **CloudTrail**. You will read that diary from
a file, check each entry against four rules, and save what you find. This is what a real cloud detection does.

`cloudtrail.jsonl` is the diary: one entry per line, 10 good lines, 1 broken line and 1 blank line. Open it and look
through it first. Then complete `lab.py` and run `python3 check.py 6`.

## Words you need

| Word | Meaning |
|---|---|
| Event | One entry in the diary: one action that somebody did or tried |
| `StopLogging` | Pauses CloudTrail, so later actions are not written down |
| `DeleteTrail` | Deletes the CloudTrail setup |
| `ConsoleLogin` | Somebody signs in to the AWS website |
| `AttachUserPolicy` | Gives a user a set of permissions |
| `CreateAccessKey` | Makes a new key, used to reach AWS from code |
| Policy | A set of permissions. `AdministratorAccess` allows everything |
| `arn` | The full official name of something in AWS |
| Role | An identity that people or programs borrow for a while. It often has an `arn` but no `userName` |
| Actor | The person or role that did the action |
| JSONL | A text file with one JSON object on each line |

## Where to find things in an event

Any of these can be missing, and the ones marked * can also be `None`.

| You want to know | Look in |
|---|---|
| What happened | `eventName` |
| Who did it | `userIdentity`, then `userName` or `arn` inside it |
| From which IP | `sourceIPAddress` |
| When | `eventTime` |
| What it was done to | `requestParameters` *, for example `userName` or `policyArn` inside it |
| Did AWS refuse it? | `errorCode`. If it's there, such as `"AccessDenied"`, the action **failed**. If it's missing, it worked |
| Did a console login work? | `responseElements` *, then `ConsoleLogin` inside it: `"Success"` or `"Failure"` |
| Was MFA used at login? | `additionalEventData`, then `MFAUsed` inside it: `"Yes"` or `"No"` |

## Function by function

### 1. `load_events(path)`
- **Job:** read the file and turn each line into a dictionary.
- **You get:** the location of the file.
- **You return:** two things, `events, bad`: a list of dictionaries, and how many lines were broken.
- **Rules:** skip blank lines without counting them. If a line isn't valid JSON, add 1 to `bad` and carry on.

### 2. `get_actor(event)`
- **Job:** who did this?
- **You return:** text. Use `userName` from inside `userIdentity`. If there is none, use `arn` from the same place. If
  there is neither, return `"unknown"`.

### 3. `check_event(event)`
- **Job:** look at **one** event and say which rule it breaks, if any. Like a guard with a list of four descriptions.
- **You get:** one event (a dictionary). You don't need a loop.
- **You return:** the **rule name** as text, or `None` if no rule matches. The rule name is your own label. It isn't
  stored in the event.

| `eventName` is | And all of these are true | Return |
|---|---|---|
| `StopLogging` or `DeleteTrail` | nothing more, it counts **even if refused** | `"cloudtrail_tampering"` |
| `ConsoleLogin` | the login result is `"Success"`, and `MFAUsed` is `"No"` | `"console_login_without_mfa"` |
| `AttachUserPolicy` | it was not refused, and `policyArn` ends with `/AdministratorAccess` | `"admin_policy_attached"` |
| `CreateAccessKey` | it was not refused, `requestParameters` has a `userName`, and that name is different from the actor | `"access_key_for_other_user"` |
| anything else | | `None` |

- `"some text".endswith("text")` tells you whether text ends in a certain way.
- For `CreateAccessKey`: with no `userName` in `requestParameters`, people are making a key for themselves. That's
  normal.

### 4. `detect(events)`
- **Job:** run `check_event` on **every** event and collect the ones that match.
- **You get:** a list of events.
- **You return:** a list of findings, in the same order. Events that match no rule are left out. Each finding is a
  dictionary with exactly these four keys:

| Key | Value |
|---|---|
| `"rule"` | the answer from `check_event` |
| `"actor"` | the answer from `get_actor` |
| `"src_ip"` | the event's `sourceIPAddress` |
| `"time"` | the event's `eventTime` |

### 5. `save_findings(findings, path)`
- **Job:** write the findings to a new file, so that another program can read them.
- **You get:** the list from `detect`, and the location of the file to write.
- **You return:** nothing. The result is the file: one finding per line, each as JSON text.
- It is the opposite of `load_events`. The Level 6 notes show `json.dumps` and how to write to a file.

## Your data

Each **event** is one AWS API call. These are two simplified examples, shown as Python:

```python
event = {
    "eventTime": "2026-01-05T09:08:00Z",
    "eventName": "CreateAccessKey",
    "userIdentity": {"type": "IAMUser", "userName": "lee"},
    "sourceIPAddress": "203.0.113.50",
    "requestParameters": {"userName": "svc_backup"},
}
harmless = {
    "eventTime": "2026-01-05T09:20:00Z",
    "eventName": "DescribeInstances",
    "userIdentity": {"type": "IAMUser", "userName": "dana"},
    "sourceIPAddress": "198.51.100.7",
    "requestParameters": None,
}
```

What your functions should return for this data:

```python
get_actor(event)   # "lee"
check_event(event)   # "access_key_for_other_user"
check_event(harmless)   # None
detect([event, harmless])
# [{'rule': 'access_key_for_other_user', 'actor': 'lee', 'src_ip': '203.0.113.50', 'time': '2026-01-05T09:08:00Z'}]
```

- `lee` (in `userIdentity`) did it. `svc_backup` (in `requestParameters`) is who it was done to.
- `load_events(path)` gets a file path and returns two things: the list of events and the number of broken lines.

## Write-up

- People who sign in through single sign-on can show `MFAUsed: No` because MFA happened at the
  identity provider. How would you tune the login rule?
- A deployment role attaches policies all day. How do you exclude it without a blind spot?
- How else could an attacker gain admin rights that rule 3 would miss?
