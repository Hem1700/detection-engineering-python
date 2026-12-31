# Level 4: Conditions and loops

## if / elif / else

Python checks from the top and runs the **first** block that is true, then skips the rest.
The indented lines (4 spaces) belong to the block.

```python
failed = 12
if failed >= 50:
    severity = "high"
elif failed >= 10:
    severity = "medium"
else:
    severity = "low"
print(severity)                          # medium
```

**Trap:** order matters. With `failed >= 10` first, 60 failures would be only "medium".

## for loops

A loop runs its block once per item.

```python
events = [
    {"user": "dana", "result": "fail"},
    {"user": "lee", "result": "ok"},
    {"user": "dana", "result": "fail"},
]
count = 0
for event in events:
    if event["result"] == "fail":
        count = count + 1
print(count)                             # 2
```

`count += 1` is a shorter way to write `count = count + 1`.

## Building a list

```python
failed_users = []
for event in events:
    if event["result"] != "fail":
        continue                         # skip to the next event
    failed_users.append(event["user"])
print(failed_users)                      # ['dana', 'dana']
```

`continue` skips one item, and `break` ends the whole loop.

The same thing as a **list comprehension**, read as "user, for each event, if it failed":

```python
print([e["user"] for e in events if e["result"] == "fail"])   # ['dana', 'dana']
```

## Looping over a dict

```python
owners = {"web-01": "platform", "db-01": "data"}
for host, owner in owners.items():
    print(host, owner)
```

## Remembering state

Many detections need memory of earlier events, such as "failures in a row".

```python
streak = 0
for result in ["fail", "fail", "ok", "fail"]:
    if result == "fail":
        streak += 1
    else:
        streak = 0
print(streak)                            # 1
```

## any and all

```python
print(any(e["result"] == "ok" for e in events))    # True
print(all(e["result"] == "ok" for e in events))    # False
```

## while

`while` repeats as long as something is true. You'll meet it in API paging. Always make sure
it can end.
