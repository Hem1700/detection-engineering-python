import ipaddress
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

PASSWORD = "user.authentication.password"
PUSH = "user.mfa.push"


def load_context(folder):
    """Provided. Return the dict in context.json: github_logins, shared_ips, approved_scanners."""
    return json.loads((Path(folder) / "context.json").read_text())


def iso(seconds):
    """Provided. iso(0) gives "1970-01-01T00:00:00Z"."""
    return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _get(record, *path):
    for key in path:
        if not isinstance(record, dict):
            return None
        record = record.get(key)
    return record


def _parse_iso(text):
    try:
        when = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except (AttributeError, ValueError):        # not text, or not a time
        return None
    if when.tzinfo is None:
        return None                             # no offset, so we can't know the real time
    return int(when.timestamp())


def _short_name(name):
    return name.strip().lower().split("@")[0] if name else None


def _valid_ip(text):
    try:
        ipaddress.ip_address(text or "")
        return text
    except ValueError:
        return None                             # such as "cloudtrail.amazonaws.com"


def normalise(source, record, logins):
    if source not in ("idp", "aws", "github"):
        raise ValueError(f"unknown source: {source}")
    identity = ip = target = key = None
    if source == "idp":
        when = _parse_iso(_get(record, "published"))
        action = _get(record, "eventType")
        identity = _short_name(_get(record, "actor", "alternateId"))
        ip = _get(record, "client", "ipAddress")
        success = _get(record, "outcome", "result") == "SUCCESS"
    elif source == "aws":
        when = _parse_iso(_get(record, "eventTime"))
        action = _get(record, "eventName")
        name = _get(record, "userIdentity", "userName")
        principal = _get(record, "userIdentity", "principalId")
        if not name and _get(record, "userIdentity", "type") == "AssumedRole" and principal:
            name = principal.split(":")[-1]     # "AROAEXAMPLE:dana.reyes@..." holds the person
        identity = _short_name(name)
        ip = _get(record, "sourceIPAddress")
        success = not _get(record, "errorCode")
        key = _get(record, "userIdentity", "accessKeyId")
        if action == "GetObject":
            bucket = _get(record, "requestParameters", "bucketName")
            name = _get(record, "requestParameters", "key")
            target = f"{bucket}/{name}" if bucket and name else None
        elif action == "CreateAccessKey":
            target = _get(record, "responseElements", "accessKey", "accessKeyId")
    else:
        millis = _get(record, "@timestamp")
        when = millis // 1000 if type(millis) is int else None   # type(), as True is also an int
        action = _get(record, "action")
        login = _get(record, "actor")
        if login:
            identity = logins.get(login.lower(), login.lower())
        ip = _get(record, "actor_ip")
        success = True
        target = _get(record, "repo")
    if when is None or not action:
        return None
    return {"time": when, "source": source, "identity": identity, "ip": _valid_ip(ip),
            "action": action, "success": success, "target": target, "key": key}


def load_all(folder):
    logins = load_context(folder)["github_logins"]
    events, bad = [], 0
    for source in ("idp", "aws", "github"):
        with open(Path(folder) / f"{source}.jsonl", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    event = normalise(source, json.loads(line), logins)
                except json.JSONDecodeError:
                    event = None
                if event is None:
                    bad += 1
                else:
                    events.append(event)
    events.sort(key=lambda e: e["time"])        # sort is stable, so ties keep their order
    return events, bad


def spray_starts(timeline, min_users, minutes):
    failures = defaultdict(list)
    for e in timeline:
        if e["action"] == PASSWORD and not e["success"] and e["ip"] and e["identity"]:
            failures[e["ip"]].append((e["time"], e["identity"]))
    starts = {}
    for ip, items in failures.items():
        items.sort()
        users = Counter()                       # failures per identity inside the window
        right = 0
        for time, identity in items:            # try each failure as the start of a window
            while right < len(items) and items[right][0] <= time + minutes * 60:
                users[items[right][1]] += 1
                right += 1
            if len(users) >= min_users:
                starts[ip] = time
                break
            users[identity] -= 1                # this failure leaves the window
            if users[identity] == 0:
                del users[identity]
    return starts


def spray_hits(timeline, starts, approved):
    hits = defaultdict(set)
    for e in timeline:
        ip = e["ip"]
        if ip not in starts or ip in approved or not e["identity"]:
            continue
        if e["action"] == PASSWORD and e["success"] and e["time"] >= starts[ip]:
            hits[ip].add(e["identity"])
    return {ip: sorted(names) for ip, names in hits.items()}


def compromised(timeline, starts, hits):
    result = {}
    for ip, names in hits.items():
        for name in names:
            mine = [e for e in timeline if e["ip"] == ip and e["identity"] == name]
            password_at = min(e["time"] for e in mine
                              if e["action"] == PASSWORD and e["success"] and e["time"] >= starts[ip])
            pushes = [e for e in mine if e["action"] == PUSH and e["time"] >= password_at]
            approvals = [e["time"] for e in pushes if e["success"]]
            if not approvals:
                continue                        # password known, but nobody got in
            approved_at = min(approvals)
            denied = sum(not e["success"] and e["time"] <= approved_at for e in pushes)
            if name not in result or password_at < result[name]["password_at"]:
                result[name] = {"password_at": password_at, "approved_at": approved_at, "denied": denied}
    return result


def pivot(timeline, seeds, shared_ips):
    first_use = {}                              # (identity, ip) -> first successful event
    for e in timeline:
        if e["success"] and e["identity"] and e["ip"] and e["ip"] not in shared_ips:
            pair = (e["identity"], e["ip"])
            first_use[pair] = min(e["time"], first_use.get(pair, e["time"]))
    since, ips = dict(seeds), set()
    changed = True
    while changed:
        changed = False
        for (identity, ip), first in first_use.items():
            if ip not in ips and identity in since and first >= since[identity]:
                ips.add(ip)                     # new for this identity, so attacker controlled
                changed = True
            if ip in ips and first < since.get(identity, float("inf")):
                since[identity] = first         # joins, or was compromised earlier than we knew
                changed = True
    return {"identities": since, "ips": sorted(ips)}


def blast_radius(timeline, identities, ips):
    repos, keys, objects = set(), set(), defaultdict(set)
    for e in timeline:
        if not e["success"] or not e["target"]:
            continue
        if e["identity"] not in identities or e["ip"] not in ips:
            continue
        if e["action"] == "git.clone":
            repos.add(e["target"])
        elif e["action"] == "CreateAccessKey":
            keys.add(e["target"])
        elif e["action"] == "GetObject":
            bucket, name = e["target"].split("/", 1)
            objects[bucket].add(name)
    return {"repos": sorted(repos), "buckets": {b: len(names) for b, names in objects.items()},
            "new_keys": sorted(keys)}


def attack_timeline(timeline, identities, ips):
    groups = defaultdict(list)
    for e in timeline:
        if e["identity"] in identities and e["ip"] in ips:
            groups[(e["identity"], e["action"], e["success"])].append(e["time"])
    rows = [{"first": iso(min(times)), "identity": who, "action": action, "success": success,
             "count": len(times)} for (who, action, success), times in groups.items()]
    return sorted(rows, key=lambda r: (r["first"], r["identity"], r["action"], r["success"]))
