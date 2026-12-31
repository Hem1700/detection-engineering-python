# Lab 11: streaming spray detector and impossible travel. The rules are in lab.md.
# See "Your data" in lab.md for sample inputs and the result of each function.
import math
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone


def distance_km(lat1, lon1, lat2, lon2):
    """Provided: distance between two points on Earth in km."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def parse_time(text):
    """Parse ISO text into an aware UTC datetime. Accept a final "Z" and any offset. Treat text with
    no timezone as UTC. Return None if it cannot be parsed or is not text."""
    return None


def max_in_window(times, minutes):
    """times: datetimes in any order. Return the most events inside any window of that length
    (both edges included). Return 0 for no events. Do better than O(n^2)."""
    return None


class SprayDetector:
    def __init__(self, min_users=5, window_minutes=10, cooldown_minutes=60):
        pass

    def process(self, event):
        """event: {"time": datetime, "user": ..., "src_ip": ..., "result": ...}"""
        return None


def impossible_travel(logins, max_kmh=900, min_km=500):
    """logins: {"user", "time" (datetime), "lat", "lon"} for many users, in any order.
    Return a list of (user, earlier_time, later_time), sorted."""
    return None
