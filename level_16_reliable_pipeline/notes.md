# Level 16: A pipeline that doesn't lose alerts

Most missed attacks aren't clever evasion. The log stopped arriving, a job crashed or a retry gave up. This
level is about failure.

A **pipeline** is a job with several steps, one after the other. Here: download events, look for attacks, send alerts,
remember where you stopped.

## Catching errors

An error is also called an **exception**. To **raise** one means to stop with it. If you don't catch it, it goes to the
code that called you. That is what "let the error out" means. It is often the right thing to do.

```python
def read_age(text):
    try:
        return int(text)
    except ValueError:                   # catch only the kind you expect
        return None

print(read_age("42"))                    # 42
print(read_age("old"))                   # None
```

**Trap:** `except Exception:` catches everything, also your own typing mistakes. Then nobody notices them.

You can look at an error and still let it out. A plain `raise` in the except block does that.

```python
def divide(a, b):
    try:
        return a / b
    except ZeroDivisionError as error:
        print("noticed:", error)         # noticed: division by zero
        raise                            # the same error goes on

try:
    divide(1, 0)
except ZeroDivisionError:
    print("it came out")                 # it came out
```

### Your own kind of error

You can make a new kind of error, and it can carry extra information.

```python
class ShopClosed(Exception):
    def __init__(self, message="", opens_in=None):
        super().__init__(message)
        self.opens_in = opens_in

try:
    raise ShopClosed("closed", opens_in=0)
except ShopClosed as error:
    print(error.opens_in)                # 0
    print(error.opens_in is not None)    # True
    print(bool(error.opens_in))          # False
```

**Trap:** `if error.opens_in:` is False for 0, although 0 is a real answer. Write `is not None`.

`RetryableError` in `problems.py` works in the same way. It means: this problem may go away, so try again.

## Passing functions

Functions can be passed to other functions, like any other value. Without brackets you pass the function. With brackets
you call it.

```python
class RetryableError(Exception):
    pass

def flaky():
    raise RetryableError("busy")

def call(func):                          # functions can be passed like values
    try:
        return func()
    except RetryableError as error:
        return f"caught {error}"

print(call(flaky))                       # caught busy
```

What if the function needs an argument, but `call` gives it none? Wrap it in a `lambda`, a small function without a
name:

```python
def call(func):
    return func()

def greet(name):
    return f"hello {name}"

print(call(lambda: greet("dana")))       # hello dana
```

`call(greet("dana"))` would be wrong. It calls greet at once and passes on its result, not a function.

Passing in `sleep`, `client` or `send` as arguments is **dependency injection**. It lets tests run instantly,
without a network. A fake sleep can simply write the numbers down:

```python
waits = []
sleep = waits.append
sleep(1)
sleep(2)
print(waits)                             # [1, 2]
```

## Backoff

If a server is busy, asking again at once makes it worse. Wait 1, 2, 4 seconds and so on. This is called **backoff**.

```python
print([2 ** n for n in range(4)])        # [1, 2, 4, 8]
```

Web servers say "too many requests" with status 429, and sometimes how long to wait. In production add random
**jitter**, or a thousand clients will all retry at the same moment.

## Paging with a cursor

APIs return data in pages. Each reply holds a **cursor**, a bookmark for the next request. Save the last cursor
and the next run continues from there.

Here a dictionary plays the server. Each page says what comes next:

```python
book = {"p1": ("Once", "p2"), "p2": ("upon", "p3"), "p3": ("a time", None)}
place, words = "p1", []
while place is not None:
    word, place = book[place]
    words.append(word)
print(words)                             # ['Once', 'upon', 'a time']
```

`append` adds one item. `extend` adds every item of another list:

```python
items = [1]
items.extend([2, 3])
items.extend([])
print(items)                             # [1, 2, 3]
```

Two failure modes: stopping too early, after page 1 or at an empty page (silent data loss), and an API that keeps
returning the same cursor (an endless loop).

## Saving a file safely

If the process dies halfway through writing, the file is corrupt. Write to a temporary file, then rename it.
`os.replace` swaps files in one step, so a reader sees either the old one or the new one. Both files must be in the
same folder, because a move between two disks isn't one step.

```python
import json
import os
import tempfile

with tempfile.TemporaryDirectory() as folder:    # this folder is deleted at the end
    path = f"{folder}/colour.json"
    with open(f"{path}.new", "w") as f:
        json.dump({"colour": "red"}, f)          # write a dictionary as JSON
    print(os.listdir(folder))            # ['colour.json.new']
    os.replace(f"{path}.new", path)
    print(os.listdir(folder))            # ['colour.json']
    with open(path) as f:
        print(json.load(f)["colour"])    # red
```

## The order of "save" and "send"

| Order | Crash in between | Name |
|---|---|---|
| save the bookmark, then send | the alert is **lost** | at-most-once |
| send, then save the bookmark | the alert is sent **twice** | at-least-once |

For security, choose at-least-once. Then make duplicates harmless with a **stable ID**: the same finding always
gets the same ID, so the receiver can drop repeats. An operation that is safe to repeat is **idempotent**.

## Stable IDs

**SHA-256** turns any text into a fingerprint of 64 hex characters (`0` to `9` and `a` to `f`). The same text always
gives the same one. It works on bytes, so `.encode()` comes first.

```python
import hashlib

print(hashlib.sha256("hello".encode()).hexdigest()[:8])   # 2cf24dba
```

An alert is a dictionary, so turn it into text first. This version uses the whole dictionary:

```python
import hashlib
import json

def stable_id(alert):
    text = json.dumps(alert, sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:12]

print(stable_id({"a": 1, "b": 2}) == stable_id({"b": 2, "a": 1}))   # True
```

Without `sort_keys`, the key order changes the ID. Don't use Python's built-in `hash()`, because for text it
changes every time the program starts.

Often only some fields should count. Put them in a list, in a fixed order. `json.dumps` puts quotes around each text, so
the values can't run together:

```python
import json

print("ab" + "c" == "a" + "bc")          # True
print(json.dumps(["ab", "c"]))           # ["ab", "c"]
print(json.dumps(["a", "bc"]))           # ["a", "bc"]
```

## A copy with one more field

```python
alert = {"rule": "spray"}
bigger = {**alert, "id": "x1"}
print(bigger)                            # {'rule': 'spray', 'id': 'x1'}
print(alert)                             # {'rule': 'spray'}
```

## Watch the watcher

Alert when: a source sends nothing for longer than usual, the delay grows, a rule errors, or the count of
unparsed records jumps. Also send a fake "canary" event through the whole pipeline and page someone if its
alert doesn't come out.

## Check yourself

Answers are in `solutions/answers_advanced.md`.

### Q1: the job saves its cursor, then crashes before sending three alerts. After the restart?

- A) The alerts are lost, as the job moves past them
- B) The alerts are sent twice, as the job repeats
- C) The alerts are sent once, as the cursor is safe
- D) The job stops, as it sees that sends are missing

### Q2: which check best proves that the whole pipeline works right now?

- A) A dashboard with the CPU and memory of each job
- B) A daily report on how many alerts were created
- C) A log line each time that a job runs correctly
- D) A regular fake attack that must create an alert

### Q3: Slack is down for 30 minutes and alerts pile up. Best design?

- A) Drop the alerts, as they will be stale later on
- B) Retry each alert forever, holding up the pipeline
- C) Queue them, and page through a second channel
- D) Write them to a log file, and read it the next day

## Interview questions

Answer these out loud after solving the problems. The answers are in the same file, under "Lab write-up" and Q4.

- One poisoned alert always makes `send` fail. With this design the job is stuck forever. How do you fix that
  without losing the alert?
- Why shouldn't `alert_id` include the severity or the enrichment (extra details added to the alert later)?
- Two copies of the job run at the same time. What goes wrong?
- Q4, design (10 minutes, spoken): A source sends events up to 6 hours late. Your spray rule uses a 10-minute window.
  Describe your options and what each one costs.
