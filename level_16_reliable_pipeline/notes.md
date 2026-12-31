# Level 16: A pipeline that doesn't lose alerts

Most missed attacks aren't clever evasion. The log stopped arriving, a job crashed or a retry gave up. This
level is about failure.

## Paging with a cursor

APIs return data in pages. Each reply holds a **cursor**, a bookmark for the next request. Save the last cursor
and the next run continues from there.

Two failure modes: stopping after page 1 (silent data loss), and an API that keeps returning the same cursor
(an endless loop).

## The order of "save" and "send"

| Order | Crash in between | Name |
|---|---|---|
| save the bookmark, then send | the alert is **lost** | at-most-once |
| send, then save the bookmark | the alert is sent **twice** | at-least-once |

For security, choose at-least-once. Then make duplicates harmless with a **stable ID**: the same finding always
gets the same ID, so the receiver can drop repeats. An operation that is safe to repeat is **idempotent**.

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

## Saving a file safely

If the process dies halfway through writing, the file is corrupt. Write to a temporary file, then rename it.
`os.replace` swaps files in one step, so a reader sees either the old one or the new one.

## Raising and passing functions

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

Passing in `sleep`, `client` or `send` as arguments is **dependency injection**. It lets tests run instantly,
without a network.

## Backoff

Wait 1, 2, 4 seconds and so on. In production add random **jitter**, or a thousand clients will all retry at
the same moment.

## Watch the watcher

Alert when: a source sends nothing for longer than usual, the delay grows, a rule errors, or the count of
unparsed records jumps. Also send a fake "canary" event through the whole pipeline and page someone if its
alert doesn't come out.
