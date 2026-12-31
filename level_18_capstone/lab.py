# Lab 18: capstone investigation. The full rules are in lab.md.
import ipaddress
import json
from datetime import datetime, timezone
from pathlib import Path


def load_context(folder):
    """Provided. Return the dict in context.json: github_logins, shared_ips, approved_scanners."""
    return json.loads((Path(folder) / "context.json").read_text())


def iso(seconds):
    """Provided. iso(0) gives "1970-01-01T00:00:00Z"."""
    return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def normalise(source, record, logins):
    """Turn one raw record into a common event, or return None if the record is bad.

    source: "idp", "aws" or "github". record: any value that json.loads can return.
    logins: {"dana-codes": "dana.reyes"}, GitHub login (lower case) -> identity.
    The event has exactly these keys: time (int, UTC seconds), source, identity, ip, action,
    success (bool), target, key. Unknown values are None."""
    return None


def load_all(folder):
    """Read idp.jsonl, aws.jsonl and github.jsonl from folder, in that order.
    Return (events sorted by time, number of bad lines). Events with the same time keep
    the order in which they were read. Blank lines are skipped and are not bad."""
    return None


def spray_starts(timeline, min_users, minutes):
    """Return {ip: start} for each IP with failed passwords for at least min_users different
    identities within some window of that many minutes (both edges included).
    start is the time of the first failure in the earliest such window."""
    return None


def spray_hits(timeline, starts, approved):
    """starts: the result of spray_starts. approved: a list of IPs to leave out.
    Return {ip: sorted identities} whose password worked from that IP at or after its start.
    Leave out IPs where no password worked."""
    return None


def compromised(timeline, starts, hits):
    """hits: the result of spray_hits. Return a dict for accounts that were really entered:
    {identity: {"password_at": int, "approved_at": int, "denied": int}}.
    An account needs a working password and then an approved push, both from the spray IP."""
    return None


def pivot(timeline, seeds, shared_ips):
    """seeds: {identity: time of compromise}. Follow identity -> new IP -> identity until
    nothing changes. Return {"identities": {identity: time}, "ips": sorted list}."""
    return None


def blast_radius(timeline, identities, ips):
    """Count only successful events by one of identities AND from one of ips. Return
    {"repos": sorted list, "buckets": {bucket: number of different objects read},
    "new_keys": sorted list}."""
    return None


def attack_timeline(timeline, identities, ips):
    """Use all events, failed ones too, by one of identities AND from one of ips.
    Return one dict per different (identity, action, success):
    {"first": "2026-01-05T10:00:00Z", "identity": ..., "action": ..., "success": ..., "count": 3}
    sorted by first, then identity, then action, then success (False before True)."""
    return None
