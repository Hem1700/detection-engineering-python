"""Level 20 model answers for problems.py. The reasoning is in level_20_final_loop.md."""
import heapq
from collections import deque
from datetime import datetime

STAGE = {"login": 0, "payout_changed": 1, "withdrawal": 2}
NEW_KEY_PATH = {
    "AssumeRole": ["responseElements", "credentials", "accessKeyId"],
    "GetSessionToken": ["responseElements", "credentials", "accessKeyId"],
    "GetFederationToken": ["responseElements", "credentials", "accessKeyId"],
    "CreateAccessKey": ["responseElements", "accessKey", "accessKeyId"],
}


# --- Problem A and the problems that lead up to it ---

def dropped_times(times, lateness):
    dropped = []
    clock = None
    for time in times:
        clock = time if clock is None else max(clock, time)
        if time < clock - lateness:
            dropped.append(time)
    return dropped


class EventBuffer:
    def __init__(self, lateness):
        self.lateness = lateness
        self.clock = None
        self.dropped = 0
        self.waiting = []               # a plain list. TakeoverDetector uses a faster heap

    def add(self, event):
        time = event["time"]
        self.clock = time if self.clock is None else max(self.clock, time)
        watermark = self.clock - self.lateness
        if time < watermark:
            self.dropped += 1
            return []
        if any(other["id"] == event["id"] for other in self.waiting):
            return []
        self.waiting.append(event)
        return self._release(watermark)

    def flush(self):
        return self._release(float("inf"))

    def _release(self, watermark):
        ready = [event for event in self.waiting if event["time"] < watermark]
        self.waiting = [event for event in self.waiting if event["time"] >= watermark]
        # sorted keeps the order of arrival for equal keys.
        return sorted(ready, key=lambda event: (event["time"], STAGE[event["type"]]))


def find_takeovers(events, window):
    logins = {}                         # account -> latest login from a new device
    changes = {}                        # (account, payout) -> the login before the latest change
    alerts = []
    for event in events:
        account = event["account"]
        if event["type"] == "login":
            if event["new_device"]:
                logins[account] = event
        elif event["type"] == "payout_changed":
            changes[(account, event["payout"])] = logins.get(account)
        else:
            login = changes.get((account, event["payout"]))
            if login and event["time"] - login["time"] <= window:
                alerts.append({"account": account, "device": login["device"], "payout": event["payout"],
                               "amount": event["amount"], "time": event["time"]})
                del changes[(account, event["payout"])]     # one alert for each change
    return alerts


class TakeoverDetector:
    def __init__(self, window, lateness):
        self.window = window
        self.lateness = lateness
        self.clock = None
        self.dropped = 0
        self.arrived = 0            # tie-breaker, so the heap never compares two dicts
        self.waiting = []           # heap of (time, stage, arrival number, event)
        self.waiting_ids = set()
        self.accounts = {}          # account -> latest new-device login and payout changes
        self.logins = deque()       # (time, account), oldest first, used to expire accounts

    # ---- ordering ----

    def process(self, event):
        time = event["time"]
        self.clock = time if self.clock is None else max(self.clock, time)
        watermark = self.clock - self.lateness
        if time < watermark:
            self.dropped += 1
            return []
        if event["id"] in self.waiting_ids:
            return []
        self.waiting_ids.add(event["id"])
        self.arrived += 1
        heapq.heappush(self.waiting, (time, STAGE[event["type"]], self.arrived, event))
        return self._release(watermark)

    def flush(self):
        return self._release(float("inf"))

    def _release(self, watermark):
        alerts = []
        while self.waiting and self.waiting[0][0] < watermark:
            event = heapq.heappop(self.waiting)[3]
            self.waiting_ids.discard(event["id"])
            alert = self._judge(event)
            if alert:
                alerts.append(alert)
        return alerts

    # ---- the rule: events are in time order here ----

    def _judge(self, event):
        time, account = event["time"], event["account"]
        self._expire(time)

        if event["type"] == "login":
            if event["new_device"]:
                state = self.accounts.setdefault(account, {"changes": {}})
                state["login"] = (time, event["device"])
                state["changes"] = {payout: change for payout, change in state["changes"].items()
                                    if time - change["login"][0] <= self.window}
                self.logins.append((time, account))
            return None

        state = self.accounts.get(account)
        if state is None:                       # no recent login from a new device
            return None

        if event["type"] == "payout_changed":
            state["changes"][event["payout"]] = {"login": state["login"], "alerted": False}
            return None

        change = state["changes"].get(event["payout"])
        if change is None or change["alerted"]:
            return None
        login_time, device = change["login"]
        if time - login_time > self.window:
            return None
        change["alerted"] = True
        return {"account": account, "device": device, "payout": event["payout"],
                "amount": event["amount"], "time": time}

    def _expire(self, now):
        while self.logins and now - self.logins[0][0] > self.window:
            old_time, account = self.logins.popleft()
            state = self.accounts.get(account)
            if state and state["login"][0] == old_time:     # no newer login has replaced it
                del self.accounts[account]


# --- Problem B and the problems that lead up to it ---

def get_nested(record, path):
    value = record
    for name in path:
        if not isinstance(value, dict):
            return None
        value = value.get(name)
    return value


def created_key(record):
    path = NEW_KEY_PATH.get(record.get("eventName"))
    return get_nested(record, path) if path else None


def key_paths(links, start):
    children = {}
    for old, new in links:
        children.setdefault(old, []).append(new)
    paths = {start: [start]}
    todo = deque([start])
    while todo:
        key = todo.popleft()
        for new in children.get(key, []):
            if new not in paths:            # already reached: a loop must not run forever
                paths[new] = paths[key] + [new]
                todo.append(new)
    return paths


def parse_time(text):
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None


def blast_radius(events, stolen_key, since):
    start = parse_time(since)
    actions = {}                            # eventID -> (time, eventID, caller key)
    links = []
    for event in events:
        event_id = event.get("eventID")
        key = get_nested(event, ["userIdentity", "accessKeyId"])
        time = parse_time(event.get("eventTime"))
        if not key or not event_id or time is None or event_id in actions:
            continue
        if key == stolen_key and time < start:
            continue
        actions[event_id] = (time, event_id, key)
        if created_key(event):
            links.append((key, created_key(event)))
    paths = key_paths(links, stolen_key)
    reached = sorted(action for action in actions.values() if action[2] in paths)
    return {"credentials": paths, "events": [event_id for _, event_id, _ in reached]}
