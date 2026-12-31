# Level 15: Baselines and statistics

A fixed threshold treats everyone the same. 500 downloads is normal for a backup job and alarming for a
recruiter. A **baseline** compares each entity with its own past or with its peers.

## Why the average misleads

```python
from statistics import mean, median

history = [10, 12, 11, 9, 10, 900]       # one old attack is still in the history
print(round(mean(history)), median(history))   # 159 10.5
```

One extreme day drags the mean up and hides the next attack. The **median** hardly moves.

## Robust z-score

How unusual is a value, measured in normal-sized steps?

1. `med` = median of the history
2. `MAD` = median of the distances from `med`
3. `score = 0.6745 * (value - med) / MAD`

Above about 3.5 is often treated as unusual. The 0.6745 makes the scale similar to standard deviations.

**Edge cases that break real detections:** too little history (a new employee), and MAD of 0 (a value that
never changes), which would divide by zero.

## Entropy: how random does text look?

Tunnelled data in DNS names looks random. **Shannon entropy** measures that in bits per character.

```python
import math
from collections import Counter

def entropy(text):
    counts = Counter(text)
    return -sum(c / len(text) * math.log2(c / len(text)) for c in counts.values())

print(round(entropy("aabb"), 2), round(entropy("a8f3k2q9"), 2))   # 1.0 3.0
```

Short text can't score high, and CDNs use random names too. Use entropy as one signal, never alone.

## Beaconing

Malware often checks in on a timer. People don't. Measure how regular the gaps are: standard deviation
divided by the mean, called the **coefficient of variation**. Near 0 means machine-like. Software updaters
are regular as well, so combine this with how rare the destination is.

## Base rates

A detector catches 99% of attacks and has only a 1% false positive rate. Out of 1,000,000 events, 10 are
attacks. You get about 10 true alerts and 10,000 false ones.

```python
attacks, events = 10, 1_000_000
true_alerts = attacks * 0.99
false_alerts = (events - attacks) * 0.01
print(round(true_alerts / (true_alerts + false_alerts), 4))   # 0.001
```

Only 0.1% of the alerts are real. This is the most useful piece of maths in detection work.
