# Lab 16: a restartable detection job

Target time: 2 hours. The tests use fake clients that fail on purpose. Run `python3 check.py 16`.

## The goal

You build a small job that downloads log events, looks for attacks and sends alerts. It must survive problems: a
busy server, a crash, or Slack being down. When it starts again, it continues where it stopped. Security teams want
this because an alert that gets lost is an attack that nobody sees. Sending the same alert twice is acceptable.
Losing one is not.

## Words you need

| Word | Meaning |
|---|---|
| Event | One record from a log, such as one login |
| Alert | A dict that describes something suspicious. Here it has `rule`, `entity` and `time` |
| Rule | The name of the detection that made the alert, such as `"spray"` |
| Entity | Who or what the alert is about, such as an IP address |
| Spray | Password spray: trying a few common passwords on many accounts. Here it is only a sample rule name |
| API | A way for one program to ask another program for data |
| Client | The object that talks to the API. Yours has one method, `get(cursor)` |
| Page | One part of a long answer. The API sends events one page at a time |
| Cursor | A bookmark. It tells the API which page you want next. `None` means "start at the beginning" |
| Retry | Try the same call again after it failed |
| `RetryableError` | A problem that may go away, such as a busy server. The class is already in `lab.py` |
| `retry_after` | A value on that error: how many seconds the server asks you to wait, or `None` if it didn't say |
| Status 429 | A web server's answer for "too many requests, slow down" |
| Raise, let the error out | The function stops with an error, and the code that called it receives the error |
| JSON | A text format for data. A JSON file can hold a dict |
| Temporary file | A file that exists only for a moment while you save |
| `os.replace` | A Python function that moves one file over another in a single step |
| SHA-256 | A function that turns any text into a fixed fingerprint. The same text always gives the same one |
| Hex characters | The digits `0` to `9` and the letters `a` to `f` |
| Severity, enrichment | How serious an alert is, and extra details added to it later. Used in the write-up |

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

## Function by function

Keep the function names and the order of the arguments. Some functions receive other functions as arguments. The
`notes.md` file shows how that works.

### `with_retry`

**Job:** Call a function, and try again if it fails for a reason that may go away. It is like redialling when a
phone line is busy.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `func` | function that takes no arguments | `lambda: "done"` |
| `tries` | whole number, 1 or more: the most calls you may make | `3` |
| `sleep` | function that takes a number of seconds | `time.sleep` |

**You return:** Whatever `func()` returned. If it never works, you return nothing: the last error comes out.

**Rules:**

1. If `func()` works, return its result at once. Don't wait.
2. If it raises `RetryableError` and you have calls left, wait and then call it again.
3. `tries` counts **all** calls, including the first. With `tries` of 4, `func` is called at most 4 times.
4. The wait after the first failure is 1 second, after the second 2, after the third 4. It doubles each time.
5. If the error's `retry_after` is not `None`, wait exactly that many seconds instead.
6. After the last allowed call fails, don't wait. Let that `RetryableError` out.
7. Any other kind of error comes out at once. No wait and no second call.
8. Do every wait by calling the `sleep` function you were given. The tests use a fake one that only writes down the
   numbers.

**Examples:**

| What `func` does | `tries` | Result | Calls | Waits |
|---|---|---|---|---|
| Works at once | 3 | `"done"` | 1 | none |
| Fails once with `RetryableError`, then works | 3 | `"done"` | 2 | 1 |
| Always fails with `RetryableError` | 3 | `RetryableError` comes out | 3 | 1, 2 |
| Fails once with `retry_after` of 5, then works | 3 | `"done"` | 2 | 5 |
| Fails with `ValueError` | 3 | `ValueError` comes out | 1 | none |

**Watch out:**

- A `retry_after` of `0` is a real answer from the server. It means a wait of 0 seconds, not "no value". `sleep` is
  still called, with `0`.
- There is always one wait fewer than there are failed calls when the function gives up.

### `fetch_all`

**Job:** Collect the events from every page, like reading a book from your bookmark to the last page.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `client` | object with a `get(cursor)` method | `Client()` |
| `cursor` | text, or `None` for the beginning | `"c1"` |
| `sleep` | function that takes a number of seconds | `time.sleep` |

Each call to `client.get(cursor)` returns a dict with three fields:

| Field | Meaning |
|---|---|
| `events` | The list of events on this page. It can be empty |
| `next` | The cursor for the page after this one |
| `more` | `True` if there are more pages, `False` if this is the last one |

**You return:** A tuple of two things: `(all events, last cursor)`. The events are one flat list in the order they
arrived. The last cursor is the `next` value of the final page. If there are no events, the list is `[]`.

**Rules:**

1. Start with the `cursor` you were given.
2. After each page, ask for the page named in its `next`. Continue until a page has `more` set to `False`.
3. The events of the last page count too.
4. Get every page through `with_retry`, with 3 tries for **each** page. Pass on the `sleep` function.
5. If `more` is `True` but `next` is the same cursor you just asked with, raise `RuntimeError`.

This function builds on `with_retry`.

**Examples** (with the `Client` from "Your data"):

| Input | Result |
|---|---|
| `fetch_all(Client(), None)` | `([1, 2, 3], 'c2')` |
| `fetch_all(Client(), "c1")` | `([3], 'c2')` |
| A client that always answers `"next": "same", "more": True` | `RuntimeError` |

**Watch out:**

- An empty page is not the end. Only `more` tells you whether to stop.
- On the last page, `next` may equal the cursor you asked with. That is normal when there is nothing new. It is only
  an error when `more` is `True`.

### `load_cursor`

**Job:** Read the saved bookmark from its file.

**You get:** `path`, the place of the file. It is text or a `Path` object, such as `"cursor.json"`.

**You return:** The saved cursor, such as `"c9"`. If the file doesn't exist, return `None`.

**Rules:**

1. The file holds JSON with one field: `{"cursor": "c9"}`. Return the value of `cursor`.
2. A missing file is not an error. It means that the job has never finished a run.

**Examples:**

| File | Result |
|---|---|
| Contains `{"cursor": "c9"}` | `'c9'` |
| Doesn't exist | `None` |

**Watch out:**

- A file that exists but is damaged is different from a missing file. Let that error out, so that somebody notices.
  The tests don't check this.

### `save_cursor`

**Job:** Write the bookmark to its file, so that a crash halfway through can't damage it.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `path` | text or a `Path` object | `"cursor.json"` |
| `cursor` | text | `"c9"` |

**You return:** Nothing. The result is the file.

**Rules:**

1. The finished file at `path` holds exactly `{"cursor": <the cursor>}` as JSON.
2. Write to a temporary file in the **same folder** first. Then use `os.replace` to put it in place of the real file.
3. Afterwards the folder holds the cursor file and no temporary file.
4. `load_cursor` must be able to read back what you saved.

**Examples:**

| Input | Afterwards |
|---|---|
| `save_cursor("cursor.json", "c9")` | The file holds `{"cursor": "c9"}`, and `load_cursor("cursor.json")` gives `'c9'` |
| Then `save_cursor("cursor.json", "c10")` | The old value is replaced. `load_cursor("cursor.json")` gives `'c10'` |

**Watch out:**

- `path` may be a `Path` object, and you can't join that to text with `+`.
- The old cursor file may already exist. Saving replaces it.

### `alert_id`

**Job:** Give each finding a fixed ID, like a passport number, so that the receiver can recognise a repeat.

**You get:** `alert`, a dict. It always has `rule`, `entity` and `time`, and may have other fields.
Sample: `{"rule": "spray", "entity": "1.1.1.1", "time": 5}`.

**You return:** Text of exactly 16 characters: the first 16 hex characters of a SHA-256.

**Rules:**

1. Use **only** the values of `rule`, `entity` and `time`. Ignore every other field.
2. The same three values always give the same ID. The order of the keys in the dict doesn't matter.
3. If any of the three values is different, the ID is different.
4. The three values must stay separate. Rule `"ab"` with entity `"c"` is not the same finding as rule `"a"` with
   entity `"bc"`, although the letters are the same in a row. These need different IDs.

The tests don't expect one particular ID. They check its type, its length and rules 1 to 4.

**Examples:**

| Compare this alert | With this one | IDs |
|---|---|---|
| rule `"spray"`, entity `"1.1.1.1"`, time 5 | the same, plus `"severity": "high"` | same |
| rule `"spray"`, entity `"1.1.1.1"`, time 5 | the same keys, written in another order | same |
| rule `"spray"`, entity `"1.1.1.1"`, time 5 | the same, but time 6 | different |
| rule `"ab"`, entity `"c"`, time 1 | rule `"a"`, entity `"bc"`, time 1 | different |

**Watch out:**

- The ID must be the same after the program restarts. The notes explain which built-in function fails here.
- `time` is a number, not text.

### `run_once`

**Job:** Do one complete run of the job: read the bookmark, fetch, detect, send, and then move the bookmark.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `client` | object with a `get(cursor)` method | `Client()` |
| `path` | text or a `Path` object: where the cursor is stored | `"cursor.json"` |
| `detect` | function: list of events in, list of alerts out | see "Your data" |
| `send` | function: takes one alert. It may raise an error | see "Your data" |
| `sleep` | function that takes a number of seconds | `time.sleep` |

**You return:** A whole number: how many alerts you sent in this run. With no alerts, return `0`.

**Rules:**

1. Start from the cursor saved at `path`. If nothing is saved, start from the beginning.
2. Fetch all new events and give the full list to `detect`.
3. Send every alert that `detect` returns, one at a time and in order. What you send has all the fields of the alert
   plus `"id"`, which comes from `alert_id`.
4. Save the new cursor only after **every** alert was sent.
5. Save the new cursor when there were no alerts, too.
6. If anything fails, let that error out. The saved cursor stays as it was before the run. If there was no file,
   there is still no file.

This function builds on all the others.

**Examples** (`Client` from "Your data", and a `detect` that makes one alert for each event):

| Situation | Result | Saved cursor afterwards |
|---|---|---|
| First run, `send` works | `3` | `'c2'` |
| First run, `send` raises `OSError` on the second alert | `OSError` comes out | none |
| Next run after that failure, `send` works again | `3` | `'c2'` |

**Watch out:**

- In the last example the first alert is sent a second time. That is correct. Its ID is the same both times, so the
  receiver can drop the repeat.
- A second run when nothing is new returns `0` and sends nothing.

## Order of work

1. `load_cursor`: a few lines, and it already passes one check.
2. `save_cursor`: test it together with `load_cursor`.
3. `alert_id`: small, but read rule 4 twice.
4. `with_retry`: the hardest single function. Write down the expected waits on paper first.
5. `fetch_all`: needs `with_retry`.
6. `run_once`: needs everything above.

The first failed check isn't always the first function you should write. Follow this list instead.

## Write-up

- One poisoned alert always makes `send` fail. With this design the job is stuck forever. How do you fix that
  without losing the alert?
- Why shouldn't `alert_id` include the severity or the enrichment?
- Two copies of the job run at the same time. What goes wrong?
