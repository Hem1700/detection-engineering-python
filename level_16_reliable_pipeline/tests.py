import json
import os
import tempfile
from pathlib import Path


def run(lab, check):
    waits = []

    def failing(times, error):
        calls = []
        def func():
            calls.append(1)
            if len(calls) <= times:
                raise error
            return "done"
        func.calls = calls
        return func

    def attempt(func, tries=3):
        waits.clear()
        try:
            result = lab.with_retry(func, tries, waits.append)
        except Exception as error:
            result = type(error).__name__
        return result, len(func.calls), list(waits)
    busy = lab.RetryableError if hasattr(lab, "RetryableError") else Exception
    check("works the first time", ("done", 1, []), attempt, failing(0, None))
    check("works the third time", ("done", 3, [1, 2]), attempt, failing(2, busy("x")))
    check("gives up, with no wait at the end", ("RetryableError", 4, [1, 2, 4]), attempt, failing(9, busy("x")), 4)
    check("server's wait time is used", ("done", 2, [30]), attempt, failing(1, busy("x", 30)))
    check("wait time of 0 is respected", ("done", 2, [0]), attempt, failing(1, busy("x", 0)))
    check("other errors are not retried", ("KeyError", 1, []), attempt, failing(1, KeyError("x")))

    class Client:
        def __init__(self, fail_first=False):
            self.pages = {None: ([1, 2], "c1", True), "c1": ([], "c2", True), "c2": ([3], "c3", False),
                          "c3": ([], "c3", False)}
            self.fail = fail_first
            self.asked = []
        def get(self, cursor):
            self.asked.append(cursor)
            if self.fail:
                self.fail = False
                raise busy("429")
            events, following, more = self.pages[cursor]
            return {"events": list(events), "next": following, "more": more}

    class Stuck:
        def get(self, cursor):
            return {"events": [1], "next": "same", "more": True}
    quiet = lambda seconds: None
    check("all pages, even past an empty one", ([1, 2, 3], "c3"), lab.fetch_all, Client(), None, quiet)
    check("continues from a cursor", ([3], "c3"), lab.fetch_all, Client(), "c2", quiet)
    check("page is retried", ([1, 2, 3], "c3"), lab.fetch_all, Client(True), None, quiet)

    def stuck():
        try:
            lab.fetch_all(Stuck(), None, quiet)
        except RuntimeError:
            return "RuntimeError"
    check("stuck cursor is noticed", "RuntimeError", stuck)

    folder = Path(tempfile.mkdtemp())
    path = folder / "cursor.json"
    check("no saved cursor yet", None, lab.load_cursor, path)

    def round_trip():
        lab.save_cursor(path, "c9")
        return lab.load_cursor(path), json.loads(path.read_text()), sorted(os.listdir(folder))
    check("save and load, no temporary file left", ("c9", {"cursor": "c9"}, ["cursor.json"]), round_trip)

    a = {"rule": "spray", "entity": "1.1.1.1", "time": 5, "severity": "high"}
    ident = lab.alert_id
    check("ID is 16 characters of text", (str, 16), lambda: (type(ident(a)), len(ident(a))))
    check("same finding, same ID", True, lambda: ident(a) == ident({"time": 5, "entity": "1.1.1.1", "rule": "spray"}))
    check("different time, different ID", False, lambda: ident(a) == ident({**a, "time": 6}))
    check("fields cannot run together", False, lambda: ident({"rule": "ab", "entity": "c", "time": 1})
          == ident({"rule": "a", "entity": "bc", "time": 1}))

    detect = lambda events: [{"rule": "r", "entity": str(e), "time": e} for e in events]

    def job(fail_on=None):
        store = Path(tempfile.mkdtemp()) / "c.json"
        sent = []
        def send(alert):
            if alert["entity"] == fail_on:
                raise OSError("Slack is down")
            sent.append(alert)
        def once(send=send):
            try:
                return lab.run_once(Client(), store, detect, send, quiet)
            except OSError:
                return "OSError"
        return once, sent, store

    def happy():
        once, sent, store = job()
        return once(), once(), [s["entity"] for s in sent], all(len(s["id"]) == 16 for s in sent)
    check("second run sends nothing new", (3, 0, ["1", "2", "3"], True), happy)

    def crash():
        once, sent, store = job(fail_on="2")
        first = once()
        saved = lab.load_cursor(store)
        second = once(sent.append)
        return first, saved, second, len(sent), len({s["id"] for s in sent})
    check("crash while sending: nothing lost, repeats share an ID", ("OSError", None, 3, 4, 3), crash)
