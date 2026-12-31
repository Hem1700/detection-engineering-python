# Level 15: Baselines and statistics

A fixed threshold treats everyone the same. 500 downloads is normal for a backup job and alarming for a
recruiter. A **baseline** is what is normal for one user or computer. It compares each one with its own past or with
its peers.

You need no maths beyond plus, minus, times and divide. Python does the rest.

## Base rates: how many alerts are real?

- **Recall** is the share of attacks that a detector catches.
- The **false positive rate** is the share of harmless events that cause an alert by mistake.
- **Precision** is the share of alerts that are real.

Start small. Out of 100 events, 10 are attacks. The detector catches half of them (recall 0.5) and wrongly flags 10%
of the 90 harmless events.

```python
true_alerts = 10 * 0.5
false_alerts = (100 - 10) * 0.1
print(true_alerts, false_alerts)         # 5.0 9.0
print(round(true_alerts / (true_alerts + false_alerts), 3))   # 0.357
```

There are 14 alerts and 5 are real, so the precision is about 36%.

Now a detector that sounds excellent. It catches 99% of attacks and has only a 1% false positive rate. Out of
1,000,000 events, 10 are attacks. You get about 10 true alerts and 10,000 false ones.

```python
attacks, events = 10, 1_000_000
true_alerts = attacks * 0.99
false_alerts = (events - attacks) * 0.01
print(round(true_alerts / (true_alerts + false_alerts), 4))   # 0.001
```

Only 0.1% of the alerts are real, because attacks are so rare. This is the most useful piece of maths in detection
work.

## Rarity

Something that only one computer does deserves a look. Count **different** computers, not events. As in level 7, a
set for each key does this. Make names lower case first, or `Tool.exe` and `tool.exe` look like two programs.

```python
from collections import defaultdict

seen = [("lap-1", "Tool.exe"), ("lap-1", "tool.exe"), ("lap-2", "word.exe"), ("lap-3", "word.exe")]
hosts = defaultdict(set)
for host, program in seen:
    hosts[program.lower()].add(host)
print(len(hosts["tool.exe"]), len(hosts["word.exe"]))   # 1 2
```

## Why the average misleads

The **mean** is the average: add everything up and divide by how many there are. The **median** is the middle value
after sorting. With an even number of values, it is halfway between the two in the middle.

```python
from statistics import mean, median

print(median([9, 1, 5]))                 # 5
print(median([1, 5, 7, 9]))              # 6.0
history = [10, 12, 11, 9, 10, 900]       # one old attack is still in the history
print(round(mean(history)), median(history))   # 159 10.5
```

One extreme day drags the mean up and hides the next attack. The median hardly moves.

## Robust z-score

How unusual is a value, measured in normal-sized steps?

1. `med` = median of the history
2. `MAD` = median of the distances from `med` (**median absolute deviation**). This is the size of a normal step.
3. `score = 0.6745 * (value - med) / MAD`

By hand, for the history 20, 22, 24, 26, 28 and the new value 34:

| Step | Numbers | Result |
|---|---|---|
| Median | 20, 22, **24**, 26, 28 | 24 |
| Distances from 24 | 4, 2, 0, 2, 4 | |
| Their median | 0, 2, **2**, 4, 4 | MAD = 2 |
| How far is 34? | 34 - 24 | 10 |
| In normal steps | 10 / 2 | 5 |
| Score | 0.6745 * 5 | about 3.37 |

```python
print(abs(20 - 24))                      # 4
print(round(0.6745 * (34 - 24) / 2, 2))  # 3.37
```

`abs` removes the minus sign, so a distance is never negative. The score itself can be negative. That means the
value is below normal.

Above about 3.5 is often treated as unusual. The 0.6745 makes the scale similar to standard deviations.

**Edge cases that break real detections:** too little history (a new employee), and MAD of 0 (a value that
never changes), which would divide by zero. Python has a value for infinity that you can return instead:

```python
import math

print(math.inf > 1_000_000)              # True
print(-math.inf < 0)                     # True
```

MAD can be 0 even if not all values are equal. In 5, 5, 5, 5, 9 the distances are 0, 0, 0, 0, 4, and the middle one
is 0.

## Beaconing

Malware often checks in on a timer. This is a **beacon**. People don't act like that. Measure how regular the gaps
are. A **gap** is the time between one connection and the next.

`zip(a, a[1:])` pairs each item with the next one:

```python
times = [0, 10, 20, 31]
print(list(zip(times, times[1:])))       # [(0, 10), (10, 20), (20, 31)]
print([b - a for a, b in zip(times, times[1:])])   # [10, 10, 11]
```

Sort the times first, or some gaps come out negative.

The **standard deviation** says how much values spread around the mean. `pstdev` works it out. Compare two lists
that both have a mean of 10:

```python
from statistics import mean, pstdev

print(pstdev([10, 10, 10]))              # 0.0
print(pstdev([8, 12, 8, 12]))            # 2.0
print(pstdev([8, 12, 8, 12]) / mean([8, 12, 8, 12]))   # 0.2
```

In the second list every number is 2 away from the mean, so the spread is 2. The last line divides by the mean. That is
the **coefficient of variation** (CV). A spread of 2 seconds is a lot for gaps of 10 seconds, and nothing for gaps of an
hour. The CV takes care of that. Near 0 means machine-like.

`statistics` also has `stdev`, for samples. It gives slightly higher numbers. This level uses `pstdev`.

Software updaters are regular as well, so combine this with how rare the destination is. Small random changes in the
timing are called **jitter**.

## Entropy: how random does text look?

Tunnelled data in DNS names looks random. **Shannon entropy** measures that in bits per character.

First, `log2`. `math.log2(8)` asks: how many times must I double 1 to get 8? Three times. For numbers below 1 the
answer is negative, because you halve instead.

```python
import math

print(math.log2(8))                      # 3.0
print(math.log2(1 / 2), math.log2(1 / 4))   # -1.0 -2.0
```

Now the entropy of `xxyz` by hand:

| Character | Share | log2(share) | Share times log2 |
|---|---|---|---|
| x | 2 of 4 = 0.5 | -1 | -0.5 |
| y | 1 of 4 = 0.25 | -2 | -0.5 |
| z | 1 of 4 = 0.25 | -2 | -0.5 |

The sum is -1.5. Change the sign, and the entropy is 1.5 bits per character. `Counter` gives you the counts:

```python
from collections import Counter

counts = Counter("xxyz")
print(counts["x"] / len("xxyz"))         # 0.5
print(list(counts.values()))             # [2, 1, 1]
```

One repeated letter gives 0. The more different characters, the higher the number: 4 different ones give 2, 8 give 3,
16 give 4.

Short text can't score high, and CDNs (services that deliver web content) use random names too. Use entropy as one
signal, never alone.

## DNS tunnels

DNS turns names into IP addresses. Almost every network lets DNS out. In a **DNS tunnel**, malware looks up names such
as `a8f3k2q9.evil.example`. The attacker owns `evil.example`, so the lookup reaches them, and the first part carries the
stolen data. Each piece of data is different, so you see **many different** subdomains that **look random**.

### Split and join

`split` cuts text into a list, and `join` puts it back together. A position from the end is negative.

```python
parts = "home/dana/notes/today.txt".split("/")
print(parts[-2:])                        # ['notes', 'today.txt']
print(parts[:-2])                        # ['home', 'dana']
print("/".join(parts[:-2]))              # home/dana
print("Evil.Example".lower())            # evil.example
```

### A function that may return None

If a function returns a tuple or None, check for None before you unpack it.

```python
def first_and_last(items):
    if not items:
        return None
    return items[0], items[-1]

for items in [[4, 5, 6], []]:
    pair = first_and_last(items)
    if pair is not None:
        first, last = pair
        print(first, last)               # 4 6
```

## Check yourself

Answers are in `solutions/answers_advanced.md`.

### Q1: an attacker slowly raises their downloads by 5% a week. What happens to a 30-day baseline?

- A) It fires early, as any growth looks unusual
- B) It adapts, so the attack becomes the new normal
- C) It ignores it, as medians never change at all
- D) It fires late, once 30 days of data have passed

### Q2: a new employee has two days of history. Best approach?

- A) Skip them until they have thirty days of data
- B) Use a company-wide average for every new person
- C) Alert on everything they do in their first month
- D) Compare them with peers in the same role for now

### Q3: a rule has 99% recall and a 0.5% false positive rate. What else do you need for precision?

- A) How common real attacks are among the events
- B) How long the rule has been running in production
- C) How many different users the events come from
- D) How severe the attacks are that the rule finds

## Interview questions

Answer these out loud after solving the problems. The answers are in the same file, under "Lab write-up" and Q4.

- "The last two labels" is wrong for `example.co.uk`. What is the effect, and how do you fix it?
- Malware adds 50% random delay. What happens to `is_beacon`, and what would you add?
- How do you stop an attacker from training your baseline?
- Q4, calculate: 2,000,000 logins a day, 20 of them malicious. A rule catches 90% and wrongly flags 0.1% of the
  harmless ones. How many alerts a day, and what share are real? Would you ship it?
