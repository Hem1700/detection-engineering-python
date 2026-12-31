# Lab 16: a restartable detection job

Target time: 2 hours. The tests use fake clients that fail on purpose. Run `python3 check.py 16`.

- **`with_retry(func, tries, sleep)`**: call `func()`. On `RetryableError`, wait and try again, up to `tries`
  calls in total. Wait 1, 2, 4... seconds, or `error.retry_after` if it isn't `None`. Don't wait after the last
  failure; raise the error. Never retry any other error.
- **`fetch_all(client, cursor, sleep)`**: `client.get(cursor)` returns
  `{"events": [...], "next": "c2", "more": True}`. Follow pages until `more` is `False`. Use `with_retry` with 3
  tries for each page. Return `(all events, last "next")`. If `more` is `True` but the cursor didn't change, raise
  `RuntimeError`.
- **`load_cursor` / `save_cursor`**: a JSON file `{"cursor": ...}`. A missing file gives `None`. Save through a
  temporary file in the same folder and `os.replace`.
- **`alert_id(alert)`**: first 16 hex characters of a SHA-256, based **only** on `rule`, `entity` and `time`.
- **`run_once(client, path, detect, send, sleep)`**: load the cursor, fetch, run `detect(events)`, send every
  alert with an added `"id"`, and only then save the cursor. Return the number of alerts sent. If anything fails,
  let the error out and leave the cursor unchanged.

## Your data

The checker supplies a fake **client**. It behaves like this one:

```python
class Client:
    def get(self, cursor):
        if cursor is None:                                        # the first page
            return {"events": [1, 2], "next": "c1", "more": True}
        return {"events": [3], "next": "c2", "more": False}       # the last page

alert = {"rule": "spray", "entity": "1.1.1.1", "time": 5}
```

What your functions should return for this data:

```python
with_retry(lambda: "done")   # "done"
fetch_all(Client(), None)   # ([1, 2, 3], 'c2')
len(alert_id(alert))   # 16
```

- `detect` is a function: it gets a list of events and returns a list of alerts like the one above.
- `send` is a function: it gets one alert and returns nothing. It raises an error if Slack is down.
- `path` is where the cursor file is stored. `sleep` is a function that gets a number of seconds.

## Write-up

- One poisoned alert always makes `send` fail. With this design the job is stuck forever. How do you fix that
  without losing the alert?
- Why shouldn't `alert_id` include the severity or the enrichment?
- Two copies of the job run at the same time. What goes wrong?
