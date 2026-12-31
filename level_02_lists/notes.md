# Level 2: Lists

A **list** holds many values in order. Security data is full of them: blocked IPs,
users in a group, events in a batch.

```python
blocklist = ["203.0.113.50", "198.51.100.9", "192.0.2.77"]
print(len(blocklist))        # 3
```

## Getting items out

Positions (indexes) start at **0**. Negative numbers count from the end.

```python
print(blocklist[0])          # 203.0.113.50
print(blocklist[-1])         # 192.0.2.77
print(blocklist[0:2])        # ['203.0.113.50', '198.51.100.9']
```

A slice `[0:2]` includes position 0 and stops **before** position 2.
Asking for a position that doesn't exist, such as `blocklist[9]`, gives `IndexError`.

## Is it in the list?

This is the simplest detection there is: matching an indicator of compromise (IOC).

```python
print("203.0.113.50" in blocklist)       # True
print("10.0.0.5" not in blocklist)       # True
```

## Changing a list

```python
blocklist.append("203.0.113.8")          # adds to the end, changes the list itself
print(len(blocklist))                    # 4
bigger = blocklist + ["203.0.113.9"]     # makes a NEW list, the original is unchanged
print(len(blocklist), len(bigger))       # 4 5
```

**Trap:** `append` returns `None`. Never write `blocklist = blocklist.append(...)`,
because that throws your list away.

## Sorting and joining

```python
users = ["omar", "dana", "lee"]
print(sorted(users))                     # ['dana', 'lee', 'omar']
print(", ".join(users))                  # omar, dana, lee
```

`sorted(x)` returns a new list. `x.sort()` changes `x` and returns `None`.

## Sets: unique values, fast lookups

```python
ips = ["10.0.0.5", "10.0.0.5", "10.0.0.6"]
print(len(ips), len(set(ips)))           # 3 2
```

A **set** drops duplicates and has no order. Checking `x in some_set` stays fast with
a million items, while a list gets slower as it grows. Use a set for big IOC feeds.
