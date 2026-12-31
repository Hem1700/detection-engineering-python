# Level 14: Correlation, risk scoring and incidents

One weak signal is noise. Several weak signals on one user within an hour may be an attack. **Correlation** means
connecting separate facts that belong together. This level turns many small alerts into a few good ones.

## Sequences

A **sequence** is a list of steps that happen in a certain order. "MFA reset, then login from a new device, then
mail rule created" is far stronger than any single step. Order matters, and so does time.

### Two steps: try every start

**Trap:** taking only the first "step 1" you see. If a user had an old, harmless MFA reset, the real chain may
begin at the second one. Try each possible start.

```python
events = [(0, "reset"), (300, "reset"), (310, "login")]
starts = [t for t, kind in events if kind == "reset"]
print([s for s in starts if any(k == "login" and 0 <= t - s <= 60 for t, k in events)])   # [300]
```

`any(...)` is True if at least one item passes the test. The start at 0 fails, because the login is 310 minutes later.

### Many steps: remember where you are

To check an order, you don't have to compare everything. Keep one number: how many steps are done. It is also the
position of the step you are waiting for. Here is one move, by hand:

```python
recipe = ["boil", "pour", "stir"]
done = 0
print(recipe[done])                      # boil
done += 1                                # we saw "boil"
print(recipe[done])                      # pour
print(done == len(recipe))               # False
```

Anything other than the step you are waiting for is skipped. It doesn't break the chain.

**Trap:** `recipe[3]` is an IndexError here. When all the steps are done, there is no next one to look at.

### The time limit

Measure from the **first** step to the **last** one, not from each step to the next. With a limit of 60, steps at
0, 50 and 100 are too slow, although each gap is only 50. "Inclusive" means that the limit itself still counts.

```python
times = [0, 50, 100]
print(times[-1] - times[0] <= 60)        # False
```

### Sort first

Logs often arrive out of order. `sorted` with a key puts them right. Items with the same key keep their old order.

```python
log = [(9, "c"), (5, "b"), (0, "a"), (5, "x")]
print(sorted(log, key=lambda item: item[0]))   # [(0, 'a'), (5, 'b'), (5, 'x'), (9, 'c')]
```

## Risk-based alerting

Each rule adds points to an **entity**, which is a user or a computer. You alert when an entity's total reaches a
limit (the **threshold**) within a time window.

### Count each rule once

**Trap:** one noisy rule firing 30 times shouldn't reach the threshold alone. Count each **distinct rule**
once, using its highest score.

```python
signals = [("new_country", 20), ("new_country", 20), ("mfa_reset", 40)]
best = {}
for rule, score in signals:
    best[rule] = max(best.get(rule, 0), score)
print(best)                              # {'new_country': 20, 'mfa_reset': 40}
print(sum(best.values()))                # 60
```

`best.get(rule, 0)` gives 0 when the rule isn't in the dictionary yet.

### Dictionaries inside a dictionary

If you need such a `best` for each entity, use one dictionary per entity.

```python
from collections import defaultdict

stock = defaultdict(dict)                # a new key starts as an empty dictionary
stock["shop-1"]["apples"] = 5
stock["shop-2"]["apples"] = 9
print(stock["shop-1"])                   # {'apples': 5}
```

### Windows

A window can begin at any time, but you don't have to try every minute. The best window can always be moved so that
it begins at one of its signals. So try each signal as the beginning.

```python
times = [0, 50, 100]
print([[t for t in times if 0 <= t - start <= 60] for start in times])   # [[0, 50], [50, 100], [100]]
```

Work out the total for each window and keep the highest. Don't stop at the first window that is good enough,
because a later one may be better.

## Grouping alerts into incidents

An **incident** is a group of alerts that belong to the same story. Alert 1 involves dana and web-01. Alert 2 involves
web-01 and db-01. They share web-01, so they are one incident. Alert 3, with db-01, joins too, although it shares
nothing with alert 1.

### What do two lists share?

Turn both into sets. `&` keeps what is in both, and `-` takes things away. An empty set counts as False.

```python
first = set(["ann", "bus"])
second = set(["bob", "bus"])
print(first & second)                    # {'bus'}
print(first - {"bus"})                   # {'ann'}
print(bool(set()))                       # False
```

### Follow links

Following links until nothing new appears is called finding **connected components**. Keep two things: what you have
seen, and what you still have to visit.

```python
links = {"a": ["b"], "b": ["a", "c"], "c": ["b"], "d": []}
seen, todo = set(), ["a"]
while todo:
    node = todo.pop()                    # take one from the list
    if node not in seen:
        seen.add(node)
        todo.extend(links[node])         # visit its neighbours later
print(sorted(seen))                      # ['a', 'b', 'c']
```

`seen` matters: without it, a and b would send you to each other forever. `d` is not reached, so it is a group by
itself. To find all groups, begin again at something you haven't seen.

This uses a loop. A function that calls itself also works for small data, but Python stops it after about 1,000
levels.

### Make it fast

Comparing 5,000 alerts with 5,000 others is 25 million comparisons. It is faster to build a lookup once: which
items does each name belong to?

```python
from collections import defaultdict

books = {"b1": ["cats", "dogs"], "b2": ["dogs"], "b3": ["fish"]}
books_by_topic = defaultdict(list)
for book, topics in books.items():
    for topic in topics:
        books_by_topic[topic].append(book)
print(books_by_topic["dogs"])            # ['b1', 'b2']
```

Now you find everything about dogs in one step, without looking at each book again.

**Production trap:** a shared entity such as a VPN IP or a domain controller joins everything into one giant
incident. Leave out very common entities.

## Check yourself

Answers are in `solutions/answers_advanced.md`.

### Q1: a rule fires 30 times at 5 points on one user. The threshold is 100. What should happen?

- A) Alert, as the total reaches 150 points
- B) Alert, as thirty events cannot be chance
- C) No alert, as one repeated rule is one signal
- D) No alert, as each one is below the threshold

### Q2: all incidents suddenly merge into one with 400 alerts. Most likely cause?

- A) A shared entity, such as a proxy IP, links them
- B) A large attack, as real campaigns link that way
- C) A short time window, which joins separate events
- D) A duplicate alert ID, which overwrites the others

### Q3: what is the biggest cost of moving from single rules to risk scoring?

- A) It needs more storage, as all signals are kept
- B) It cannot use existing rules, so all are rewritten
- C) It raises alert volume, as more signals are used
- D) It is harder to explain and tune why an alert fired

## Interview questions

Answer these out loud after solving the problems. The answers are in the same file, under "Lab write-up" and Q4.

- An attacker waits 25 hours between steps. Your window is 24. What else would catch them?
- Which entities would you put in `ignore`, and what do you lose?
- Q4, design (10 minutes, spoken): Set scores for: login from a new country, MFA reset, first use of an admin API,
  mass file download, and impossible travel. Defend each number. How would you check them with data?
