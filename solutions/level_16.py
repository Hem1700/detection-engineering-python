import hashlib
import json
import os
import time


class RetryableError(Exception):
    def __init__(self, message="", retry_after=None):
        super().__init__(message)
        self.retry_after = retry_after


def load_cursor(path):
    try:
        with open(path) as f:
            return json.load(f)["cursor"]
    except FileNotFoundError:
        return None
    # A damaged file raises an error on purpose. Starting again silently would hide it.


def save_cursor(path, cursor):
    temporary = f"{path}.tmp"
    with open(temporary, "w") as f:
        json.dump({"cursor": cursor}, f)
        f.flush()
        os.fsync(f.fileno())  # make sure it is really on the disk
    os.replace(temporary, path)


def alert_id(alert):
    # JSON of a list keeps the fields apart, so "ab"+"c" differs from "a"+"bc".
    text = json.dumps([alert["rule"], alert["entity"], alert["time"]])
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def wait_seconds(failures, retry_after):
    if retry_after is not None:  # "is not None", because 0 is a real value
        return retry_after
    return 2 ** (failures - 1)


def try_twice(func):
    try:
        return func()
    except RetryableError:
        return func()


def with_retry(func, tries=3, sleep=time.sleep):
    for failures in range(1, tries + 1):
        try:
            return func()
        except RetryableError as error:
            if failures == tries:
                raise
            sleep(wait_seconds(failures, error.retry_after))


def read_pages(client, cursor):
    events = []
    while True:
        page = client.get(cursor)
        events.extend(page["events"])
        cursor = page["next"]
        if not page["more"]:
            return events, cursor


def fetch_all(client, cursor, sleep=time.sleep):
    events = []
    while True:
        page = with_retry(lambda: client.get(cursor), 3, sleep)
        events.extend(page["events"])
        if not page["more"]:
            return events, page["next"]
        if page["next"] == cursor:
            raise RuntimeError(f"cursor is stuck at {cursor}")
        cursor = page["next"]


def send_all(alerts, send):
    for alert in alerts:
        send({**alert, "id": alert_id(alert)})
    return len(alerts)


def run_once(client, path, detect, send, sleep=time.sleep):
    events, cursor = fetch_all(client, load_cursor(path), sleep)
    count = send_all(detect(events), send)
    save_cursor(path, cursor)  # last on purpose: at-least-once
    return count
