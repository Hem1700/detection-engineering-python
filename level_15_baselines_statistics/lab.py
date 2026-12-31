# Lab 15: outliers, DNS tunnels, beacons and rarity. The rules are in lab.md.
# See "Your data" in lab.md for sample inputs and the result of each function.
import math
from collections import Counter, defaultdict
from statistics import mean, median, pstdev


def robust_z(value, history):
    """How unusual is value compared with history? Return a float, or None with fewer than 5 values."""
    return None


def entropy(text):
    """Shannon entropy in bits per character. Empty text gives 0.0."""
    return None


def dns_suspects(queries, min_unique=20, min_entropy=3.0):
    """queries: {"client": "10.0.0.5", "name": "a1b2.evil.example"}.
    Return a sorted list of (client, parent domain)."""
    return None


def is_beacon(times, min_events=6, max_cv=0.1):
    """times: seconds, any order. Return True if the gaps between them are machine-like regular."""
    return None


def rare_processes(events, max_hosts=1):
    """events: {"host": "lap-1", "process": "chrome.exe"}. Return sorted lower-case names."""
    return None


def alert_quality(events, attacks, recall, false_positive_rate):
    """Return (alerts per day, precision), both rounded: alerts to a whole number, precision to
    3 decimals. Precision is None if there are no alerts at all."""
    return None
