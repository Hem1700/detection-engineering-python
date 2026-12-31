# Level 14: Correlation, risk scoring and incidents

One weak signal is noise. Several weak signals on one user within an hour may be an attack. This level turns
many small alerts into a few good ones.

## Sequences

"MFA reset, then login from a new device, then mail rule created" is far stronger than any single step.
Order matters, and so does time.

**Trap:** taking only the first "step 1" you see. If a user had an old, harmless MFA reset, the real chain may
begin at the second one. Try each possible start.

```python
events = [(0, "reset"), (300, "reset"), (310, "login")]
starts = [t for t, kind in events if kind == "reset"]
print([s for s in starts if any(k == "login" and 0 <= t - s <= 60 for t, k in events)])   # [300]
```

## Risk-based alerting

Each rule adds points to an **entity** (user or host). You alert when an entity's total passes a threshold in
a time window.

**Trap:** one noisy rule firing 30 times shouldn't reach the threshold alone. Count each **distinct rule**
once, using its highest score.

```python
signals = [("new_country", 20), ("new_country", 20), ("mfa_reset", 40)]
best = {}
for rule, score in signals:
    best[rule] = max(best.get(rule, 0), score)
print(sum(best.values()))                # 60
```

## Grouping alerts into incidents

Alert 1 involves dana and web-01. Alert 2 involves web-01 and db-01. They share web-01, so they are one
incident. Alert 3, with db-01, joins too, although it shares nothing with alert 1. Following such links is
finding **connected components** in a graph.

```python
links = {"a": ["b"], "b": ["a", "c"], "c": ["b"], "d": []}
seen, todo = set(), ["a"]
while todo:
    node = todo.pop()
    if node not in seen:
        seen.add(node)
        todo.extend(links[node])
print(sorted(seen))                      # ['a', 'b', 'c']
```

**Production trap:** a shared entity such as a VPN IP or a domain controller joins everything into one giant
incident. Leave out very common entities.
