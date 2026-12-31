# Lab 7: password spray, dedupe and top-N.
# See "Your data" in lab.md for sample inputs and the result of each function.
# An event: {"minute": 3, "user": "dana", "src_ip": "1.1.1.1", "result": "fail"}
from collections import Counter, defaultdict


def top_sources(events, n):
    """Return the n IPs with the most "fail" events as (ip, count) pairs, biggest first."""
    return None


def failed_users_by_ip(events):
    """Return a normal dict: ip -> set of users with a "fail" from that IP."""
    return None


def detect_spray(events, min_users=5, window=10):
    """Group failures by (src_ip, minute // window). Return a sorted list of the IPs that
    failed against at least min_users DIFFERENT users in one window. List each IP once."""
    return None


def dedupe(alerts):
    """Merge alerts that share "rule", "user" and "src_ip". Keep the first of each, in the
    original order, as a NEW dict with an added "count". Do not change the inputs."""
    return None
