import hashlib
import json
import os
import time


class RetryableError(Exception):
    def __init__(self, message="", retry_after=None):
        super().__init__(message)
        self.retry_after = retry_after


def with_retry(func, tries=3, sleep=time.sleep):
    for attempt in range(tries):
        try:
            return func()
        except RetryableError as error:
            if attempt == tries - 1:
                raise
            # "is not None", because a retry_after of 0 is a real value
            sleep(error.retry_after if error.retry_after is not None else 2 ** attempt)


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


def load_cursor(path):
    try:
        with open(path) as f:
            return json.load(f)["cursor"]
    except FileNotFoundError:
        return None
    # A corrupt file raises an error on purpose. Starting again silently would hide it.


def save_cursor(path, cursor):
    temporary = f"{path}.tmp"
    with open(temporary, "w") as f:
        json.dump({"cursor": cursor}, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temporary, path)


def alert_id(alert):
    # JSON of a list keeps the fields apart, so "ab"+"c" differs from "a"+"bc".
    text = json.dumps([alert["rule"], alert["entity"], alert["time"]])
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def run_once(client, path, detect, send, sleep=time.sleep):
    events, cursor = fetch_all(client, load_cursor(path), sleep)
    alerts = detect(events)
    for alert in alerts:
        send({**alert, "id": alert_id(alert)})
    save_cursor(path, cursor)  # last on purpose: at-least-once
    return len(alerts)
