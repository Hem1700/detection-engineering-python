"""
Level 16: A Pipeline That Doesn't Lose Alerts

Read notes.md first. Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_16_reliable_pipeline/problems.py       run, and stop at the first unsolved problem
    python3 level_16_reliable_pipeline/problems.py 3     run only problem 3

You build a small job that downloads events, looks for attacks and sends alerts. It must survive a busy
server, a crash, and Slack being down. Sending an alert twice is acceptable. Losing one is not.

An alert is a dictionary with at least these three fields:

    {"rule": "spray", "entity": "1.1.1.1", "time": 5}

    rule     the name of the detection that made the alert
    entity   who or what it is about, such as an IP address
    time     when it happened, a whole number

Events come from a server, one page at a time. The client is the object that talks to it. It has one
method, client.get(cursor). A cursor is a bookmark that says which page you want. None means the first
page. The answer is a dictionary:

    {"events": [1, 2], "next": "c1", "more": True}

    events   the list of events on this page. It can be empty.
    next     the cursor to use for the next request
    more     True if there are more pages, False if this is the last one

The tests use the fake clients below, so you need no network. FakeClient has these pages:

    cursor    events    next    more
    None      [1, 2]    "c1"    True
    "c1"      []        "c2"    True
    "c2"      [3]       "c3"    False
    "c3"      []        "c3"    False
"""
import hashlib
import json
import os
import time


# Provided. Do not change.
class RetryableError(Exception):
    """A problem that may go away, such as a busy server. retry_after is how many seconds the
    server asks you to wait, or None if it didn't say."""

    def __init__(self, message="", retry_after=None):
        super().__init__(message)
        self.retry_after = retry_after


# Provided. Do not change.
class FakeClient:
    """A server with the four pages from the table above. Each page fails fail_times times
    with RetryableError before it works."""

    pages = {None: ([1, 2], "c1", True), "c1": ([], "c2", True), "c2": ([3], "c3", False), "c3": ([], "c3", False)}

    def __init__(self, fail_times=0):
        self.fail_times = fail_times
        self.asked = []

    def get(self, cursor):
        self.asked.append(cursor)
        if len(self.asked) > 50:
            raise AssertionError("You asked for more than 50 pages. Does your loop ever stop?")
        if self.asked.count(cursor) <= self.fail_times:
            raise RetryableError("the server is busy")
        events, following, more = self.pages[cursor]
        return {"events": list(events), "next": following, "more": more}


# Provided. Do not change.
class StuckClient:
    """A broken server. It always says that there is more, and always gives the same cursor."""

    def __init__(self):
        self.asked = 0

    def get(self, cursor):
        self.asked += 1
        if self.asked > 50:
            raise AssertionError("You asked for more than 50 pages. Does your loop ever stop?")
        return {"events": [1], "next": "same", "more": True}


# Provided. Do not change.
def one_alert_each(events):
    """A simple detection: it makes one alert for each event."""
    return [{"rule": "demo", "entity": str(event), "time": event} for event in events]


# =============================================================================
# 1. Read the Bookmark                                                    Easy
#
# The job saves its cursor in a file, so that the next run knows where to continue.
# The file holds JSON with one field: {"cursor": "c9"}
#
# You are given path, the place of the file.
# Return the value of "cursor". If the file doesn't exist, return None: the job has never
# finished a run.
# If the file exists but is damaged, let the error out. Somebody must notice that.
#
# Example 1
#     Input:   path = a file that contains {"cursor": "c9"}
#     Output:  "c9"
#
# Example 2
#     Input:   path = a file that doesn't exist
#     Output:  None
#
# Example 3
#     Input:   path = a file that contains {"cur
#     Result:  JSONDecodeError comes out of your function.
#     Why:     returning None would quietly start from the beginning and hide the problem.
#
# Good to know
#     - Opening a missing file raises FileNotFoundError. Catch only that one.
# =============================================================================
def load_cursor(path):
    return None  # Write your code here


# =============================================================================
# 2. Save the Bookmark Safely                                           Medium
#
# If a program dies halfway through writing a file, the file is damaged. So never write
# directly into the real file.
#
# You are given path (text or a Path object) and cursor (text).
#     1. Write {"cursor": <the cursor>} as JSON to a temporary file in the SAME folder.
#     2. Use os.replace to move the temporary file over the real one.
# Afterwards the folder holds the real file and no temporary file. An older cursor file is
# replaced. Return nothing.
#
# Example 1
#     Input:   path = "cursor.json", cursor = "c9"
#     Result:  cursor.json contains {"cursor": "c9"}
#
# Example 2
#     Input:   the same path, cursor = "c10"
#     Result:  cursor.json contains {"cursor": "c10"}
#     Why:     the old file is replaced.
#
# Good to know
#     - os.replace(old, new) moves a file in one step. See "Saving a file safely" in notes.md.
#     - You can't join a Path to text with +. An f-string works for both.
# =============================================================================
def save_cursor(path, cursor):
    return None  # Write your code here


# =============================================================================
# 3. Give Each Alert a Fixed ID                                         Medium
#
# The same alert may be sent twice. With a fixed ID, the receiver can drop the repeat.
# SHA-256 is a function that turns text into a fingerprint. The same text always gives the
# same one. It is written in hex characters: 0 to 9 and a to f.
#
# You are given alert. It has rule, entity and time, and may have other fields.
# Return the first 16 hex characters of a SHA-256, as text.
#     - Use only the values of rule, entity and time. Ignore other fields and the key order.
#     - If one of the three values is different, the ID must be different.
#     - Keep the three values apart. Rule "ab" with entity "c" is not the same as rule "a"
#       with entity "bc". Values may contain any character, also "|", "," or a space.
#     - Don't use Python's hash(). It gives a new result each time the program starts.
# The tests don't expect one certain ID. They compare the IDs of two alerts.
#
# Example 1
#     Input:   {"rule": "spray", "entity": "1.1.1.1", "time": 5} and
#              {"time": 5, "entity": "1.1.1.1", "rule": "spray", "severity": "high"}
#     Result:  the same ID
#     Why:     the severity and the key order don't matter.
#
# Example 2
#     Input:   {"rule": "ab", "entity": "c", "time": 1} and
#              {"rule": "a", "entity": "bc", "time": 1}
#     Result:  different IDs
#
# Good to know
#     - json.dumps turns a list into text and keeps the values apart.
#       See "Stable IDs" in notes.md.
# =============================================================================
def alert_id(alert):
    return None  # Write your code here


# =============================================================================
# 4. How Long to Wait?                                                    Easy
#
# When a server is busy, you wait before you try again, and each wait is longer than the last.
# This is called backoff.
#
# You are given failures, how often the call has failed so far (1 or more), and retry_after,
# the number of seconds the server asks you to wait, or None if it didn't say.
# Return the number of seconds to wait:
#     - If retry_after is not None, return retry_after. 0 is a real answer too.
#     - Otherwise 1 after the first failure, 2 after the second, 4 after the third. It doubles
#       each time.
#
# Example 1
#     Input:   failures = 3, retry_after = None
#     Output:  4
#
# Example 2
#     Input:   failures = 1, retry_after = 30
#     Output:  30
#     Why:     the server knows best.
#
# Example 3
#     Input:   failures = 2, retry_after = 0
#     Output:  0
#     Why:     the server says: come back at once. That is not the same as None.
#
# Good to know
#     - 2 ** 3 is 2 * 2 * 2, and 2 ** 0 is 1.
# =============================================================================
def wait_seconds(failures, retry_after):
    return None  # Write your code here


# =============================================================================
# 5. Try One More Time                                                    Easy
#
# You are given func, a function without arguments. Call it with func().
#     - If it works, return its result.
#     - If it raises RetryableError, call it a second time, at once. Return that result.
#     - If the second call fails too, let that error out.
#     - Any other kind of error comes out at once, without a second call.
#
# Example 1
#     Input:   func raises RetryableError the first time, and then returns "done"
#     Output:  "done"
#     Why:     the second call worked. func was called 2 times.
#
# Example 2
#     Input:   func raises KeyError
#     Result:  KeyError comes out. func was called 1 time.
#     Why:     this kind of problem doesn't go away by itself.
#
# Good to know
#     - "Let the error out" means that you don't catch it. See "Catching errors" in notes.md.
# =============================================================================
def try_twice(func):
    return None  # Write your code here


# =============================================================================
# 6. Retry With Waiting                                                   Hard
#
# This is problem 5 with more tries, and with waits in between.
#
# You are given:
#     func    a function without arguments
#     tries   the most calls you may make, 1 or more. The first call counts too.
#     sleep   a function that takes a number of seconds and waits
#
#     - If func() works, return its result at once.
#     - If it raises RetryableError and you have tries left, wait, and then call it again.
#       How long to wait: see problem 4. Use retry_after from the error.
#     - If the last allowed call fails, don't wait. Let that RetryableError out.
#     - Any other kind of error comes out at once, without a wait or a second call.
#     - Do every wait by calling sleep(seconds), also for 0 seconds. The tests give you a fake
#       sleep that only writes the numbers down.
#
# Example 1
#     Input:   func fails twice with RetryableError and then returns "done", tries = 3
#     Output:  "done"
#     Why:     3 calls. The waits were 1 and 2.
#
# Example 2
#     Input:   func always raises RetryableError, tries = 4
#     Result:  RetryableError comes out.
#     Why:     4 calls. The waits were 1, 2 and 4, with no wait after the last call.
#
# Example 3
#     Input:   func fails once with a retry_after of 30 and then returns "done", tries = 3
#     Output:  "done"
#     Why:     2 calls. The only wait was 30.
#
# Good to know
#     - In an except block, a plain `raise` lets the same error out again.
#     - After `except RetryableError as error:` you can read error.retry_after.
#     - You may call your wait_seconds from problem 4. If you do, problem 4 must work first.
# =============================================================================
def with_retry(func, tries=3, sleep=time.sleep):
    return None  # Write your code here


# =============================================================================
# 7. Read All Pages                                                     Medium
#
# You are given client and cursor, the place to start. The top of this file explains both.
# Ask for the page at cursor. While a page says "more": True, ask for the page at its "next".
# Return a tuple (events, last cursor):
#     events        the events of all pages in one flat list, in the order they arrived.
#                   The last page counts too. [] if there are none.
#     last cursor   the "next" of the last page
# The server never fails in this problem.
#
# Example 1
#     Input:   client = FakeClient(), cursor = None
#     Output:  ([1, 2, 3], "c3")
#     Why:     the second page is empty, but it says that there is more.
#
# Example 2
#     Input:   client = FakeClient(), cursor = "c2"
#     Output:  ([3], "c3")
#     Why:     start from the bookmark, not from the beginning.
#
# Good to know
#     - all_events.extend(page_events) adds every item of one list to another.
# =============================================================================
def read_pages(client, cursor):
    return None  # Write your code here


# =============================================================================
# 8. Read All Pages, Even on a Bad Day                                    Hard
#
# This is problem 7 with a server that has problems.
#
# You are given client, cursor and sleep. Return the same tuple as in problem 7.
#     - Get every page through your with_retry from problem 6, with 3 tries for EACH page.
#       Give it the sleep function that you were given.
#     - If "more" is True but "next" is the same cursor that you just asked for, raise
#       RuntimeError. Otherwise the loop would never end.
#     - If "more" is False, the same cursor is normal. It means that nothing is new.
# Problem 6 must work first.
#
# Example 1
#     Input:   client = FakeClient(fail_times=2), cursor = None
#     Output:  ([1, 2, 3], "c3")
#     Why:     each page works at the third try.
#
# Example 2
#     Input:   client = StuckClient(), cursor = None
#     Result:  RuntimeError comes out.
#     Why:     the second page says "next" is "same", and that is what you asked for.
#
# Example 3
#     Input:   client = FakeClient(), cursor = "c3"
#     Output:  ([], "c3")
#     Why:     nothing is new. This is not an error, because "more" is False.
#
# Good to know
#     - with_retry needs a function without arguments. A lambda can make one.
#       See "Passing functions" in notes.md.
# =============================================================================
def fetch_all(client, cursor, sleep=time.sleep):
    return None  # Write your code here


# =============================================================================
# 9. Send the Alerts                                                      Easy
#
# You are given alerts, a list, and send, a function that takes one alert and sends it.
# Send every alert, one at a time and in order. What you send has all fields of the alert and
# one more: "id", which comes from your alert_id. Problem 3 must work first.
# Return how many alerts you sent.
#     - Don't change the alerts that you were given.
#     - If send raises an error, let it out at once. Don't send the rest.
#
# Example 1
#     Input:   alerts = [{"rule": "spray", "entity": "1.1.1.1", "time": 5}]
#     Output:  1
#     Why:     send was called once, with the same three fields and an "id".
#
# Example 2
#     Input:   alerts = []
#     Output:  0
#
# Good to know
#     - {**alert, "id": "x"} makes a copy with one more field.
# =============================================================================
def send_all(alerts, send):
    return None  # Write your code here


# =============================================================================
# 10. Run the Whole Job                                                   Hard
#
# You are given:
#     client   as in problem 8
#     path     where the cursor is saved, as in problems 1 and 2
#     detect   a function: it takes a list of events and returns a list of alerts
#     send     a function that sends one alert, as in problem 9
#     sleep    a function that waits, as in problem 6
#
# Do one complete run, and return how many alerts you sent:
#     - Start from the saved cursor. If nothing is saved, start from the beginning.
#     - Fetch all new events, as in problem 8, and pass on sleep.
#     - Call detect once, with the full list of events.
#     - Send every alert, as in problem 9.
#     - Save the new cursor only after EVERY alert was sent. Also save it if there were no
#       alerts.
#     - If anything fails, let the error out. The saved cursor stays as it was. If there was
#       no file, there is still no file.
# You need your functions from problems 1, 2, 3, 6, 8 and 9.
#
# Example 1
#     Input:   client = FakeClient(), detect = one_alert_each, no saved cursor
#     Output:  3
#     Why:     events 1, 2 and 3 make one alert each. The saved cursor is now "c3".
#
# Example 2
#     Input:   the same job, run a second time
#     Output:  0
#     Why:     nothing is new after "c3".
#
# Example 3
#     Input:   the same job without a saved cursor, but send raises OSError at the second alert
#     Result:  OSError comes out, and no cursor is saved.
#     Why:     the next run starts again and sends all 3. The first alert is sent twice, but
#              with the same ID, so nothing is lost.
#
# Good to know
#     - See 'The order of "save" and "send"' in notes.md.
# =============================================================================
def run_once(client, path, detect, send, sleep=time.sleep):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import sys
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from unittest.mock import patch
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    def use_right_error():
        # The model answers have their own copy of RetryableError. Raise the copy that they catch.
        globals()["RetryableError"] = with_retry.__globals__["RetryableError"]

    def client(kind=FakeClient, **options):
        use_right_error()
        return kind(**options)

    def catch(name, run):
        """Return the result of run(), or the name of the error if it is the expected one."""
        try:
            return run()
        except Exception as error:
            if type(error).__name__ != name:
                raise
            return f"{name} came out"

    def in_folder(test):
        """Run a test with the path of a cursor file in a temporary folder."""
        def run():
            with TemporaryDirectory() as folder:
                return test(Path(folder) / "cursor.json")
        return run

    def saved(path):
        return json.loads(path.read_text()) if path.exists() else "no file"

    # Problem 1
    def load_text(text):
        def test(path):
            path.write_text(text)
            return catch("JSONDecodeError", lambda: load_cursor(path))
        return in_folder(test)

    # Problem 2
    def save(as_text, *cursors):
        def test(path):
            for cursor in cursors:
                save_cursor(str(path) if as_text else path, cursor)
            return saved(path), sorted(os.listdir(path.parent))
        return in_folder(test)

    @in_folder
    def save_crash(path):
        path.write_text('{"cursor": "c1"}')
        moved = []

        def broken_replace(source, target, **options):
            moved.append(Path(source).parent == path.parent and Path(target) == path)
            raise OSError("crash")
        with patch("os.replace", broken_replace):
            try:
                save_cursor(path, "c2")
            except OSError:
                pass
        return {"cursor file": saved(path), "os.replace was called for a file in the same folder": moved == [True]}

    # Problem 3
    spray = {"rule": "spray", "entity": "1.1.1.1", "time": 5}

    def alert(rule, entity, minute):
        return {"rule": rule, "entity": entity, "time": minute}

    def compare(first, second):
        return lambda: "same ID" if alert_id(dict(first)) == alert_id(dict(second)) else "different IDs"

    def id_shape():
        answer = alert_id(dict(spray))
        return type(answer).__name__, len(answer), set(answer) <= set("0123456789abcdef")

    def id_without_hash():
        def no_hash(value):
            raise AssertionError("hash() gives a new result each time the program starts")
        with patch("builtins.hash", no_hash):
            return len(alert_id(dict(spray)))

    # Problems 5 and 6
    def attempt(retry, times, name="RetryableError", retry_after=None):
        """Call the retry function with a func that fails `times` times and then returns "done"."""
        def run():
            use_right_error()
            calls, waits = [], []

            def func():
                calls.append(1)
                if len(calls) <= times:
                    raise RetryableError("busy", retry_after) if name == "RetryableError" else KeyError("x")
                return "done"
            result = catch(name, lambda: retry(func, waits.append))
            return {"result": result, "calls": len(calls), "waits": waits}
        return run

    def twice(*args):
        def run():
            answer = attempt(lambda func, sleep: try_twice(func), *args)()
            return {"result": answer["result"], "calls": answer["calls"]}
        return run

    def retry(tries, *args):
        return attempt(lambda func, sleep: with_retry(func, tries, sleep), *args)

    def outcome(result, calls, waits):
        return {"result": result, "calls": calls, "waits": waits}

    # Problems 7 and 8
    def fetch(cursor, error=None, **options):
        def run():
            waits = []
            server = client(**options)
            return catch(error, lambda: fetch_all(server, cursor, waits.append)), waits
        return run

    # Problem 9
    def send_three():
        sent = []
        count = send_all(one_alert_each([1, 2, 3]), sent.append)
        ids_right = all(len(a["id"]) == 16 and a["id"] == alert_id(a) for a in sent)
        fields = [{key: value for key, value in a.items() if key != "id"} for a in sent]
        return count, fields == one_alert_each([1, 2, 3]), ids_right

    def send_unchanged():
        alerts = one_alert_each([1])
        send_all(alerts, lambda item: None)
        return alerts

    def failing_send(sent, bad="2"):
        def send(item):
            if item["entity"] == bad:
                raise OSError("Slack is down")
            sent.append(item)
        return send

    def send_failure():
        sent = []
        result = catch("OSError", lambda: send_all(one_alert_each([1, 2, 3]), failing_send(sent)))
        return result, [a["entity"] for a in sent]

    # Problem 10
    def no_wait(seconds):
        pass

    def names(sent):
        return [a["entity"] for a in sent]

    @in_folder
    def job_first(path):
        sent = []
        return run_once(client(), path, one_alert_each, sent.append, no_wait), names(sent), saved(path)

    @in_folder
    def job_second(path):
        sent = []
        run_once(client(), path, one_alert_each, sent.append, no_wait)
        return run_once(client(), path, one_alert_each, sent.append, no_wait), names(sent), saved(path)

    @in_folder
    def job_send_fails(path):
        sent = []
        result = catch("OSError", lambda: run_once(client(), path, one_alert_each, failing_send(sent), no_wait))
        return result, names(sent), saved(path)

    @in_folder
    def job_after_failure(path):
        sent = []
        catch("OSError", lambda: run_once(client(), path, one_alert_each, failing_send(sent), no_wait))
        count = run_once(client(), path, one_alert_each, sent.append, no_wait)
        return count, names(sent), len({a["id"] for a in sent})

    @in_folder
    def job_no_alerts(path):
        seen = []

        def detect(events):
            seen.append(events)
            return []
        return run_once(client(), path, detect, None, no_wait), seen, saved(path)

    @in_folder
    def job_keeps_old_cursor(path):
        path.write_text('{"cursor": "c1"}')
        result = catch("OSError", lambda: run_once(client(), path, one_alert_each, failing_send([], "3"), no_wait))
        return result, saved(path)

    @in_folder
    def job_waits(path):
        waits = []
        return run_once(client(fail_times=1), path, one_alert_each, [].append, waits.append), waits

    main([
        ("Read the Bookmark", "load_cursor", [
            Check('the file contains {"cursor": "c9"}', load_text('{"cursor": "c9"}'), "c9"),
            Check("the file doesn't exist", in_folder(lambda path: load_cursor(path)), None),
            Check('the file is damaged: it contains {"cur', load_text('{"cur'), "JSONDecodeError came out"),
        ]),
        ("Save the Bookmark Safely", "save_cursor", [
            Check('save "c9". Checked: the content of the file, and the names of all files in the folder',
                  save(False, "c9"), ({"cursor": "c9"}, ["cursor.json"])),
            Check('save "c9", then "c10", with the same path', save(False, "c9", "c10"),
                  ({"cursor": "c10"}, ["cursor.json"])),
            Check("path is text, not a Path object", save(True, "c9"), ({"cursor": "c9"}, ["cursor.json"])),
            Check('the file holds "c1". You save "c2", but os.replace fails on purpose, as in a crash. '
                  'The old file must be unharmed', save_crash,
                  {"cursor file": {"cursor": "c1"}, "os.replace was called for a file in the same folder": True}),
        ]),
        ("Give Each Alert a Fixed ID", "alert_id", [
            Check("compare an alert with one that has another key order and a severity",
                  compare(spray, {"time": 5, "entity": "1.1.1.1", "rule": "spray", "severity": "high"}), "same ID"),
            Check('compare rule "ab", entity "c" with rule "a", entity "bc"',
                  compare(alert("ab", "c", 1), alert("a", "bc", 1)), "different IDs"),
            Check("the ID of one alert: its type, its length, and whether it has only hex characters",
                  id_shape, ("str", 16, True)),
            Check("compare time 5 with time 6", compare(spray, {**spray, "time": 6}), "different IDs"),
            Check('compare entity "1", time 23 with entity "12", time 3',
                  compare(alert("a", "1", 23), alert("a", "12", 3)), "different IDs"),
            Check('compare rule "a|b", entity "c" with rule "a", entity "b|c"',
                  compare(alert("a|b", "c", 1), alert("a", "b|c", 1)), "different IDs"),
            Check('compare rule "a, b", entity "c" with rule "a", entity "b, c"',
                  compare(alert("a, b", "c", 1), alert("a", "b, c", 1)), "different IDs"),
            Check("the length of an ID that is made without Python's hash()", id_without_hash, 16),
        ]),
        ("How Long to Wait?", "wait_seconds", [
            ([3, None], 4),
            ([1, 30], 30),
            ([2, 0], 0),
            ([1, None], 1),
            ([2, None], 2),
            ([5, None], 16),
        ]),
        ("Try One More Time", "try_twice", [
            Check('func fails once with RetryableError, then returns "done"', twice(1), {"result": "done", "calls": 2}),
            Check("func raises KeyError", twice(9, "KeyError"), {"result": "KeyError came out", "calls": 1}),
            Check("func works the first time", twice(0), {"result": "done", "calls": 1}),
            Check("func always raises RetryableError", twice(9), {"result": "RetryableError came out", "calls": 2}),
        ]),
        ("Retry With Waiting", "with_retry", [
            Check('func fails twice, then returns "done" (tries = 3)', retry(3, 2), outcome("done", 3, [1, 2])),
            Check("func always raises RetryableError (tries = 4)", retry(4, 9),
                  outcome("RetryableError came out", 4, [1, 2, 4])),
            Check("func fails once with retry_after = 30 (tries = 3)", retry(3, 1, "RetryableError", 30),
                  outcome("done", 2, [30])),
            Check("func fails once with retry_after = 0 (tries = 3)", retry(3, 1, "RetryableError", 0),
                  outcome("done", 2, [0])),
            Check("func works the first time (tries = 3)", retry(3, 0), outcome("done", 1, [])),
            Check("func raises KeyError (tries = 3)", retry(3, 9, "KeyError"), outcome("KeyError came out", 1, [])),
            Check("func always raises RetryableError (tries = 1)", retry(1, 9),
                  outcome("RetryableError came out", 1, [])),
        ]),
        ("Read All Pages", "read_pages", [
            Check("client = FakeClient(), cursor = None", lambda: read_pages(client(), None), ([1, 2, 3], "c3")),
            Check('client = FakeClient(), cursor = "c2"', lambda: read_pages(client(), "c2"), ([3], "c3")),
            Check('client = FakeClient(), cursor = "c3"', lambda: read_pages(client(), "c3"), ([], "c3")),
        ]),
        ("Read All Pages, Even on a Bad Day", "fetch_all", [
            Check("client = FakeClient(fail_times=2), cursor = None. Checked: the answer, and all waits",
                  fetch(None, fail_times=2), (([1, 2, 3], "c3"), [1, 2, 1, 2, 1, 2])),
            Check("client = StuckClient(), cursor = None. Checked: the error, and all waits",
                  fetch(None, "RuntimeError", kind=StuckClient), ("RuntimeError came out", [])),
            Check('client = FakeClient(), cursor = "c3". Checked: the answer, and all waits',
                  fetch("c3"), (([], "c3"), [])),
            Check('client = FakeClient(), cursor = "c2". Checked: the answer, and all waits',
                  fetch("c2"), (([3], "c3"), [])),
            Check("client = FakeClient(fail_times=3), cursor = None. Three tries are not enough",
                  fetch(None, "RetryableError", fail_times=3), ("RetryableError came out", [1, 2])),
        ]),
        ("Send the Alerts", "send_all", [
            Check("send 3 alerts. Checked: the number you return, whether all fields were sent in the right "
                  "order, and whether each id is the one from alert_id", send_three, (3, True, True)),
            Check("no alerts", lambda: send_all([], None), 0),
            Check("the alerts you were given are not changed", send_unchanged, one_alert_each([1])),
            Check("send fails at the second of 3 alerts. Checked: the error, and the entities that were sent",
                  send_failure, ("OSError came out", ["1"])),
        ]),
        ("Run the Whole Job", "run_once", [
            Check("first run. Checked: the number you return, the entities that were sent, the saved file",
                  job_first, (3, ["1", "2", "3"], {"cursor": "c3"})),
            Check("a second run sends nothing new. Checked: the number from the second run, the entities sent by "
                  "both runs together, the saved file", job_second, (0, ["1", "2", "3"], {"cursor": "c3"})),
            Check("send fails at the second alert. Checked: the error, the entities that were sent, the saved file",
                  job_send_fails, ("OSError came out", ["1"], "no file")),
            Check("one more run after that failure. Checked: the number you return, the entities sent by both runs "
                  "together, the number of different IDs", job_after_failure, (3, ["1", "1", "2", "3"], 3)),
            Check("detect finds no alerts. Checked: the number you return, what detect was given in each call, "
                  "the saved file", job_no_alerts, (0, [[1, 2, 3]], {"cursor": "c3"})),
            Check('the saved cursor is "c1" and send fails. Checked: the error, the saved file',
                  job_keeps_old_cursor, ("OSError came out", {"cursor": "c1"})),
            Check("each of the 3 pages fails once. Checked: the number you return, all waits", job_waits,
                  (3, [1, 1, 1])),
        ]),
    ])
