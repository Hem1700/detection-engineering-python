# Level 20: The full final loop

This level is a rehearsal of a full final interview. You need a timer, a notebook and a way to record yourself.

| File | Use it for |
|---|---|
| [problems.py](problems.py) | Round 1, coding: 8 problems with tests. Number 4 and number 8 are full interview problems |
| [mock_loop.md](mock_loop.md) | Study plans, the timed loop with rounds 2 to 5, rapid fire questions and the scorecard |
| [../solutions/level_20_final_loop.md](../solutions/level_20_final_loop.md) | Model answers. Open them only after you have answered |
| [../solutions/level_20.py](../solutions/level_20.py) | Model code for `problems.py` |

## How a final loop usually works

Often it is three to six interviews of 45 to 60 minutes, on one day or spread over several. Each interviewer covers a
different area, writes notes on their own, and the group then compares them. A weak round can be offset by strong
ones, so never give up on the day because one round went badly.

**Formats vary a lot.** The rounds in this level are a sensible guess at what such a role tests. They are not any
company's real questions. Ask the recruiter:

1. How many rounds, how long is each, and what does each one test?
2. Is coding live? In which language and editor? Can I run the code and look things up?
3. May I use AI tools? Assume no until someone says yes.
4. Is system design about security systems or general systems?
5. Who will I meet, and what level is this role?

These are normal questions. Asking them is not a weakness.

## What changes at senior level

A mid-level answer is often correct. A senior answer is also **owned**. It includes the parts that hurt later:
cost, failure, people, and how you would know that it stopped working.

| Topic | Mid-level | Senior |
|---|---|---|
| Unclear question | Starts solving | States an assumption, says what would change it, then starts |
| Threshold | Picks a number | Picks a starting number and says how a backtest will set it |
| False positives | Adds an exclusion | Adds a narrow exclusion and names the blind spot it creates |
| Failure | Mentions it if asked | Designs for it first: late logs, dead rules, a full queue |
| Trade-off | Says "it depends" | Says what it depends on, then chooses |
| Other teams | "I'd tell them" | Knows who decides, what they need, and by when |
| Being wrong | Defends the first idea | Says "that breaks my assumption" and changes the plan |

### Example 1: detection

*Question: how would you detect a stolen session cookie?*

> **Mid-level:** I'd alert when one session is used from two countries.

> **Senior:** I'd alert when one session ID changes both network owner and device fingerprint within a few minutes.
> Country alone is noisy because of VPNs, and it misses an attacker in the same country. I'd start with both signals
> together and check the volume on 30 days of logs. The gap is malware that uses the victim's own browser. Session
> logs can't show that, so I'd need endpoint data for it.

Why it is better: it names the noise, the gap and the source that covers the gap.

### Example 2: coding

*Question: your code works. What about 100 million events?*

> **Mid-level:** I'd use a faster language or more servers.

> **Senior:** It is one pass, so time is fine. Memory is the problem, because I keep one entry for each account
> forever. I'd expire entries older than the window. After that memory depends on active accounts, not on total
> events. If one machine still isn't enough, I'd split by account, because no rule here compares two accounts.

Why it is better: it finds the real limit first, and explains why the split is safe.

### Example 3: incident

*Question: a service key is used from an unknown network. What do you do?*

> **Mid-level:** I'd disable the key and investigate.

> **Senior:** First I'd check what it has done in the last hour and what breaks if I disable it. That takes about two
> minutes. If it has created credentials or touched secrets, I disable it now and accept the outage. I'd also check
> for sessions it already started, because disabling a key does not end those. I'd open an incident channel and tell
> the service owner while I do it.

Why it is better: it weighs the harm, has a clear trigger for acting, and knows the containment is incomplete.

### Example 4: disagreement

*Question: a product team refuses your new control. What do you do?*

> **Mid-level:** I'd explain the risk and escalate if they still refuse.

> **Senior:** I'd ask what the control costs them, since they may know something I don't. Then I'd offer a cheaper
> version, such as applying it only to risky payouts. If we still disagree, I'd write one page with the risk, the
> options and a named decision owner. If they accept the risk, I record it with a review date and add a detection
> for that gap.

Why it is better: the disagreement ends in a decision, not in a stalemate. In a real interview, replace this with
something you truly did.

## How to structure a system design answer (45 minutes)

| Minutes | Do this | Say something like |
|---|---|---|
| 0 to 5 | Ask about users, volume, delay, retention and what must never happen | "Is losing an event worse than a late alert?" |
| 5 to 10 | Do the arithmetic out loud | "6 billion a day is about 70,000 a second on average" |
| 10 to 20 | Draw the simplest full path, from source to human | "Here is one event, end to end" |
| 20 to 35 | Go deep on two hard parts | "The two risks are late data and rule quality" |
| 35 to 40 | Break it yourself | "If the queue is down for two hours, then..." |
| 40 to 45 | Trade-offs, rollout, and what you'd build first | "With three months, I would leave out..." |

**Useful numbers.** A day has 86,400 seconds, so 1 billion events a day is about 11,600 a second. 1 KB times
1 billion is 1 TB. Always give average **and** peak. Always say which numbers are assumptions.

**Little's law** is worth remembering: items in progress = arrival rate x time each one takes. If 2 alerts arrive
per second and each needs 30 seconds, about 60 are in progress at once.

**Security designs need four extra things.** Say who can change a rule, how you know it still works, what happens when
an attacker floods it, and what it does when it fails.

## How to structure an incident answer

Repeat this loop each time you get a new fact:

1. **Know:** facts, with their source. Keep them apart from guesses.
2. **Think:** at least two explanations. Name the evidence that would separate them.
3. **Do:** the next one to three actions, with an owner. Prefer actions you can undo.
4. **Tell:** who needs to know now, and when the next update is.

Then work through **scope, contain, remove, recover, learn**. These overlap. You often contain before you know the
full scope.

**Decide on containment by comparing two costs:** the harm of waiting ten more minutes, and the harm of the action if
you are wrong. When money or secrets are leaving, act early.

**Preserve evidence before you destroy it.** Deleting a container or rebuilding a laptop can remove the only proof.

**Expect to be contradicted.** Interviewers change the facts on purpose. A strong reply is: "That breaks my theory
that this was a password attack. The changes came from an internal tool, so I'm now looking at employee sessions."

**Know the limits of your authority.** Legal, privacy and compliance teams decide on notifying customers and
regulators. Your job is to give them accurate facts quickly.

## How to recover when you are stuck

| Situation | What to do |
|---|---|
| You don't understand the question | Repeat it in your own words and ask if that is right |
| Your mind goes blank | Say "let me take 30 seconds", then write down what you know |
| You don't know a fact | "I don't remember the exact event name. I'd look for the call that creates a key." Never invent one |
| The code fails | Read the error out loud, choose the smallest input that breaks, and trace it by hand |
| You're running out of time | Stop, describe the missing part, and say how you'd test it |
| You chose the wrong approach | "I'd change this. It fails when events arrive late. Here is the fix." |
| You get a hint | Use it. A hint is help, not a penalty you must argue with |
| One round went badly | Write one line about it, drink water, start the next one clean |

Two rules matter most. Don't go silent, and don't bluff. An interviewer can work with "I'm not sure, but I'd check
it this way". A confident wrong fact makes them doubt everything else.

## Coding tools for round 1

Each part below is a tool that you can use in `problems.py`. The examples are about other things on purpose.

### A class that remembers

A normal function forgets everything when it returns. A class keeps values between calls. `__init__` runs once, when
you make the object. `self.something` is a value that belongs to that object.

```python
class Doorbell:
    def __init__(self, limit):
        self.limit = limit
        self.rings = 0

    def press(self):
        self.rings += 1
        return self.rings > self.limit

bell = Doorbell(limit=2)
print(bell.press(), bell.press(), bell.press())   # False False True
print(bell.rings)                                 # 3
```

### Late events and the watermark

Data that comes over a network can arrive in the wrong order. If you judge each event at once, you may judge before an
earlier one has arrived. If you wait forever, you never judge at all. The **watermark** is the compromise: a moving
line in time. You no longer wait for anything older than that line.

The watermark is the highest time seen so far, minus the minutes that you are willing to wait.

```python
highest = 0
watermarks = []
for time in [30, 42, 35]:
    highest = max(highest, time)
    watermarks.append(highest - 5)
print(watermarks)                        # [25, 37, 37]
```

A longer wait loses fewer events, but every answer comes later.

### Sort by more than one thing

Let the key be a tuple. Python compares the first items, and looks at the second ones only if the first are equal. A
dictionary can turn a word into a position.

```python
RANK = {"gold": 0, "silver": 1, "bronze": 2}
medals = [("2024", "silver"), ("2020", "bronze"), ("2024", "gold")]
print(sorted(medals, key=lambda m: (m[0], RANK[m[1]])))   # [('2020', 'bronze'), ('2024', 'gold'), ('2024', 'silver')]
```

If the keys are completely equal, `sorted` keeps the order that the items had.

### A heap: always get the smallest item first

Sorting a list again after every new item is slow when the list is long. A **heap** is a list that keeps its smallest
item at position 0. `heappush` adds an item, and `heappop` takes the smallest one out.

```python
import heapq

waiting = []
for item in [(7, 1, "tea"), (3, 2, "jam"), (7, 0, "egg")]:
    heapq.heappush(waiting, item)
print(waiting[0])                        # (3, 2, 'jam')
print(heapq.heappop(waiting))            # (3, 2, 'jam')
print(heapq.heappop(waiting))            # (7, 0, 'egg')
```

Python compares tuples from left to right. If two tuples can be equal up to a dictionary, that is an error, because
dictionaries can't be compared. A counter in front of the dictionary prevents it. A sorted list is fine for a first
version. In an interview, say that a heap would be faster.

### Forget what you no longer need

A program that runs for months must not keep everything. A **deque** ("deck") is a list that is fast at both ends. Add
new items on the right, and remove the ones that are too old from the left.

```python
from collections import deque

recent = deque()
for time in [1, 4, 9, 12]:
    recent.append(time)
    while recent and time - recent[0] > 5:
        recent.popleft()
print(list(recent))                      # [9, 12]
```

Dictionaries grow too. Delete a key with `del d[key]` when its data can't matter any more.

### Nested fields that may be missing

`record["a"]["b"]` crashes if `"a"` is missing, and also if it is `None`. `record.get("a", {})` helps only when `"a"` is
missing. So check each level before you go deeper. `isinstance(value, dict)` asks "is this a dictionary?".

```python
record = {"owner": None}
print(record.get("owner", {}))           # None
print(isinstance(record.get("owner"), dict))   # False
print(isinstance({"name": "dana"}, dict))      # True
```

### Read a time, and survive a bad one

```python
from datetime import datetime

def read_time(text):
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None

print(read_time("2026-03-02T10:00:00Z")) # 2026-03-02 10:00:00+00:00
print(read_time("soon"))                 # None
print(read_time(None))                   # None
```

`"soon"` gives a `ValueError`. `None` has no `replace`, so it gives an `AttributeError`.

### Follow links with a to-do list

Some data is a **graph**: points with links between them, such as web pages, or keys that create keys. To find
everything that you can reach, keep a to-do list. Take one point from it, and add its neighbours that you haven't seen.
Without the "haven't seen" check, a loop in the data would run forever.

```python
from collections import deque

flights = {"Oslo": ["Rome", "Paris"], "Paris": ["Lima"], "Lima": ["Oslo"], "Cairo": ["Oslo"]}
stops = {"Oslo": 0}
todo = deque(["Oslo"])
while todo:
    city = todo.popleft()
    for neighbour in flights.get(city, []):
        if neighbour not in stops:
            stops[neighbour] = stops[city] + 1
            todo.append(neighbour)
print(stops)                             # {'Oslo': 0, 'Rome': 1, 'Paris': 1, 'Lima': 2}
```

Taking from the left visits near points before far ones, so the first way that you find is also a shortest one. This is
called **breadth-first search**.

## How to use this level

1. Read these notes, then pick a plan under [Study plans](mock_loop.md#study-plans).
2. Solve the smaller problems in [problems.py](problems.py): 1 to 3, and 5 to 7.
3. Run the loop in [mock_loop.md](mock_loop.md) with a timer. Speak out loud, even when alone. Round 1 is problems 4
   and 8.
4. Score yourself with the [scorecard](mock_loop.md#scorecard) **before** you read the solutions, then again after.
5. Review only the levels that the scorecard points to.

## Interview questions

These are the follow-ups for round 1. Answer them out loud after you have solved the problem. The answers are in
[the solutions](../solutions/level_20_final_loop.md).

### Problem A: payout takeover with late events (problem 4)

1. How does `lateness` trade speed against accuracy? How would you choose it?
2. One event arrives with a time in the year 2099. What happens to your detector, and how do you protect it?
3. What does your memory depend on? How would you run this on ten machines?
4. The process restarts. What is lost, and what would you do about it?
5. The thief waits 61 minutes. What now?

### Problem B: how far did the stolen key reach? (problem 8)

1. What is the time and memory cost?
2. Rule 1 trusts `since`. What if the key was stolen earlier than you think?
3. Which ways of keeping access does this function miss?
4. You disable the stolen key. Which of the other credentials still work?
5. How do you handle a year of logs that don't fit in memory?
