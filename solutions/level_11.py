import math
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone


def distance_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def minutes_between(first, second):
    return abs((second - first).total_seconds()) / 60


def parse_time(text):
    if not isinstance(text, str):
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def max_in_window(times, minutes):
    times = sorted(times)
    window = timedelta(minutes=minutes)
    start = best = 0
    for end in range(len(times)):
        while times[end] - times[start] > window:
            start += 1
        best = max(best, end - start + 1)
    return best


class NewAddressWatcher:
    def __init__(self):
        self.seen = set()

    def check(self, user, ip):
        is_new = (user, ip) not in self.seen
        self.seen.add((user, ip))
        return is_new


class WindowCounter:
    def __init__(self, window_minutes):
        self.window = timedelta(minutes=window_minutes)
        self.times = deque()

    def add(self, time):
        self.times.append(time)
        while time - self.times[0] > self.window:
            self.times.popleft()
        return len(self.times)


class SprayWatcher:
    def __init__(self, min_users, window_minutes):
        self.min_users = min_users
        self.window = timedelta(minutes=window_minutes)
        self.failures = defaultdict(deque)   # ip -> (time, user), oldest first

    def process(self, event):
        if event["result"] != "fail":
            return None
        recent = self.failures[event["src_ip"]]
        recent.append((event["time"], event["user"]))
        while event["time"] - recent[0][0] > self.window:
            recent.popleft()
        users = {user for _, user in recent}
        return sorted(users) if len(users) >= self.min_users else None


class SprayDetector:
    def __init__(self, min_users=5, window_minutes=10, cooldown_minutes=60):
        self.min_users = min_users
        self.window = timedelta(minutes=window_minutes)
        self.cooldown = timedelta(minutes=cooldown_minutes)
        self.failures = defaultdict(deque)   # ip -> (time, user), oldest first
        self.last_alert = {}                 # ip -> time

    def process(self, event):
        if event["result"] != "fail":
            return None
        ip, now = event["src_ip"], event["time"]
        recent = self.failures[ip]
        recent.append((now, event["user"]))
        while now - recent[0][0] > self.window:
            recent.popleft()
        users = {user for _, user in recent}
        if len(users) < self.min_users:
            return None
        if ip in self.last_alert and now - self.last_alert[ip] < self.cooldown:
            return None
        self.last_alert[ip] = now
        return {"src_ip": ip, "users": sorted(users), "time": now}
        # In production, also remove IPs that have been idle longer than the window.


def is_too_fast(earlier, later, max_kmh, min_km):
    km = distance_km(earlier["lat"], earlier["lon"], later["lat"], later["lon"])
    hours = (later["time"] - earlier["time"]).total_seconds() / 3600
    # km > speed * hours avoids dividing by zero when hours is 0.
    return km >= min_km and km > max_kmh * hours


def impossible_travel(logins, max_kmh=900, min_km=500):
    found = []
    previous = {}                            # user -> their latest login so far
    for login in sorted(logins, key=lambda x: x["time"]):
        before = previous.get(login["user"])
        if before is not None and is_too_fast(before, login, max_kmh, min_km):
            found.append((login["user"], before["time"], login["time"]))
        previous[login["user"]] = login
    return sorted(found)
