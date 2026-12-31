# Lab 14: sequences, risk scores and incidents

Target time: 2 hours. Times are whole minutes. Run `python3 check.py 14`.

## The goal

One weak signal is usually noise, but several together can show an attack. You build three ways to
combine signals: steps that happen in a certain order, points that add up for each user, and alerts that belong to
the same incident. Security teams want this because analysts can handle a few strong cases, not thousands of
small alerts.

## Words you need

| Word | Meaning |
|---|---|
| Correlation | Connecting separate events that belong together |
| Sequence | Certain events in a certain order |
| Step | One event type in a sequence, such as `mfa_reset` |
| `mfa_reset` | Someone reset a user's second login factor (MFA). Attackers do this to add their own phone. |
| `mail_rule` | Someone made a rule that moves or forwards email. Attackers use this to hide messages. |
| Window | The longest time allowed between the first and the last event |
| Inclusive | The limit itself counts. A gap of exactly 60 fits in a 60-minute window. |
| Signal | A small sign of trouble from one detection rule. It has a score. |
| Score | Points that say how worrying a signal is |
| Entity | The thing a signal or an alert is about, such as a user or a computer |
| Threshold | The total that is needed before you alert |
| Alert | A result that someone should look at. Here it has an `id` and a list of entities. |
| Incident | A group of alerts that belong to the same story |
| Proxy | A server that passes on web traffic for many people. It appears in many unrelated alerts. |

## Your data

Times are whole minutes:

```python
events = [
    {"time": 0, "user": "dana", "type": "mfa_reset"},
    {"time": 5, "user": "dana", "type": "login"},
    {"time": 9, "user": "dana", "type": "mail_rule"},
]
steps = ["mfa_reset", "login", "mail_rule"]

signals = [
    {"time": 0, "entity": "dana", "rule": "new_country", "score": 40},
    {"time": 5, "entity": "dana", "rule": "mfa_reset",   "score": 60},
]

alerts = [
    {"id": 1, "entities": ["dana", "web-01"]},
    {"id": 2, "entities": ["web-01", "db-01"]},
    {"id": 3, "entities": ["lee"]},
]
```

What your functions should return for this data:

```python
find_sequence(events, steps, 60)   # ['dana']
find_sequence(events, steps, 5)   # []
risk_alerts(signals, threshold=100, minutes=60)   # {'dana': 100}
group_incidents(alerts)   # [[1, 2], [3]]
group_incidents(alerts, ignore=["web-01"])   # [[1], [2], [3]]
```

## Function by function

The examples use short helpers to make data. They are not part of the lab. `ev` makes an event, `sig` makes a
signal and `al` makes an alert:

```python
def ev(time, user, kind):
    return {"time": time, "user": user, "type": kind}

def sig(time, entity, rule, score):
    return {"time": time, "entity": entity, "rule": rule, "score": score}

def al(id, *entities):
    return {"id": id, "entities": list(entities)}
```

### `find_sequence`

**Job:** Find the users who did all the steps in the right order, quickly enough. It is like
checking that someone picked up a key, opened the door and then opened the safe.

**You get:**

- `events`: a list of dictionaries in **any order**. Each has `time` (whole minutes), `user` (text) and `type`
  (text), such as `{"time": 0, "user": "dana", "type": "mfa_reset"}`
- `steps`: a list of event types in the order they must happen, such as `["mfa_reset", "login", "mail_rule"]`
- `minutes`: a whole number, the longest time allowed from the first step to the last, such as `60`

**You return:** a sorted list of user names (text), each name once. Return `[]` when nobody matches.

**Rules:**

1. All the steps must be done by the **same** user.
2. The steps must happen in the order of `steps`. The order in time is what matters, not the order in the list.
3. Two events in the same minute keep the order they have in the input list.
4. The time from the first step to the last step must be `minutes` or less (inclusive).
5. Other events may happen in between. They do not break the chain, even when they are a repeat of an earlier
   step.
6. The chain may begin at any event of the first type, not only the earliest one.
7. One event can count as only one step. If a type is in `steps` twice, two separate events are needed.

**Examples:**

```python
first_try = ev(0, "a", "mfa_reset")
later_chain = [ev(300, "a", "mfa_reset"), ev(310, "a", "login"), ev(320, "a", "mail_rule")]
```

| Call | Result | Why |
|---|---|---|
| `find_sequence(events, steps, 9)` | `["dana"]` | 9 minutes from first to last, exactly the limit |
| `find_sequence(events, steps, 8)` | `[]` | one minute too slow |
| `find_sequence(events + [ev(6, "dana", "read"), ev(7, "dana", "mfa_reset")], steps, 60)` | `["dana"]` | extra events do no harm |
| `find_sequence([ev(0, "a", "mail_rule"), ev(1, "a", "login"), ev(2, "a", "mfa_reset")], steps, 60)` | `[]` | wrong order |
| `find_sequence([ev(0, "a", "mfa_reset"), ev(1, "b", "login"), ev(2, "a", "mail_rule")], steps, 60)` | `[]` | different users |
| `find_sequence([first_try] + later_chain, steps, 60)` | `["a"]` | the chain begins at minute 300 |
| `find_sequence([ev(0, "a", "login")], ["login", "login"], 60)` | `[]` | two logins are needed |
| `find_sequence([ev(0, "a", "login"), ev(3, "a", "login")], ["login", "login"], 60)` | `["a"]` | two separate logins |

**Watch out:**

- An old, harmless first step must not hide a real chain that begins later.
- The window is measured from the first step to the last step, not between neighbouring steps.

### `risk_alerts`

**Job:** Add up the points for each user or computer, and report those that collect enough points in a
short time.

**You get:**

- `signals`: a list of dictionaries in **any order**. Each has `time` (whole minutes), `entity` (text), `rule`
  (text) and `score` (a number), such as `{"time": 0, "entity": "dana", "rule": "new_country", "score": 40}`
- `threshold`: a number, the total needed, such as `100`
- `minutes`: a whole number, the length of the window, such as `60`

**You return:** a dictionary from entity name to its highest total, such as `{"dana": 100}`. It contains only
entities that reach the threshold. Return `{}` when none do.

**Rules:**

1. Work out each entity separately. Points never move from one entity to another.
2. The total of a window is the sum of the scores in it, but each different `rule` counts only **once**.
3. If a rule appears more than once in a window, use its highest score in that window.
4. The window can begin at any time. Both edges are included, so signals exactly `minutes` apart fit
   together.
5. An entity's result is the total of its **best** window, the one with the highest total.
6. Include the entity when that total is `threshold` or more (inclusive).

**Examples:**

| Call | Result | Why |
|---|---|---|
| `risk_alerts([sig(0, "d", "a", 20), sig(5, "d", "b", 40), sig(9, "d", "c", 40)], 100, 60)` | `{"d": 100}` | three rules add up to exactly 100 |
| `risk_alerts([sig(0, "d", "a", 50), sig(1, "d", "a", 50)], 100, 60)` | `{}` | one rule counts once |
| `risk_alerts([sig(0, "d", "a", 10), sig(1, "d", "a", 60), sig(2, "d", "b", 40)], 100, 60)` | `{"d": 100}` | rule `a` counts as 60 |
| `risk_alerts([sig(0, "d", "a", 60), sig(60, "d", "b", 60)], 100, 60)` | `{"d": 120}` | exactly 60 minutes apart |
| `risk_alerts([sig(0, "d", "a", 60), sig(61, "d", "b", 60)], 100, 60)` | `{}` | too far apart |
| `risk_alerts([sig(0, "d", "a", 50), sig(50, "d", "b", 50), sig(100, "d", "c", 60)], 100, 60)` | `{"d": 110}` | the second window (110) beats the first (100) |
| `risk_alerts([sig(0, "x", "a", 60), sig(0, "y", "b", 60)], 100, 60)` | `{}` | two different entities |

**Watch out:**

- Do not stop at the first window that reaches the threshold. A later one may have a higher total.
- One noisy rule that fires 30 times must not reach the threshold by itself.

The window works like the one in `max_in_window` from level 11.

### `group_incidents`

**Job:** Put alerts that belong together into one pile, like sorting papers that mention the same people.

**You get:**

- `alerts`: a list of dictionaries. Each has a unique `id` (a number) and `entities` (a list of names, perhaps
  empty), such as `{"id": 1, "entities": ["dana", "web-01"]}`
- `ignore`: a list or tuple of entity names that must not connect alerts. By default it is empty.

**You return:** a list of incidents. Each incident is a list of alert ids. Return `[]` when there are no alerts.

**Rules:**

1. Two alerts that share an entity are in the same incident.
2. Links pass through other alerts. If alert 1 is linked to 2, and 2 is linked to 3, then all three are in one
   incident, even when 1 and 3 share nothing.
3. A name in `ignore` never links alerts.
4. Every alert appears in exactly one incident. An alert with no links is an incident by itself. That includes an
   alert with no entities, and one whose entities are all ignored.
5. Sort the ids inside each incident, then sort the incidents by their first id.
6. The order of the alerts in the input must not change the result.
7. It must handle a chain of 5,000 linked alerts in under 3 seconds without crashing.

**Examples:**

| Call | Result |
|---|---|
| `group_incidents([al(1, "dana", "web"), al(3, "db"), al(2, "web", "db"), al(4, "lee")])` | `[[1, 2, 3], [4]]` |
| `group_incidents([al(1, "dana", "proxy"), al(2, "lee", "proxy")])` | `[[1, 2]]` |
| `group_incidents([al(1, "dana", "proxy"), al(2, "lee", "proxy")], ["proxy"])` | `[[1], [2]]` |
| `group_incidents([al(1), al(2)])` | `[[1], [2]]` |
| `group_incidents([])` | `[]` |

**Watch out:**

- In the first example, alert 3 comes before alert 2 in the input. The link between 1 and 3 is only clear
  after you have seen alert 2.
- Python stops a function that calls itself about 1,000 levels deep. A long chain breaks such a solution. The
  notes show a way without this problem under "Grouping alerts into incidents".
- Two alerts without entities do not share anything, so they stay apart.

## Order of work

1. `risk_alerts`: grouping and adding, as in level 7, plus a window. The three functions do not depend on each
   other.
2. `find_sequence`: get one user with one possible start working first. Then allow later starts.
3. `group_incidents`: the newest idea. Run the example in the notes before you begin.

## Write-up

- An attacker waits 25 hours between steps. Your window is 24. What else would catch them?
- Which entities would you put in `ignore`, and what do you lose?
