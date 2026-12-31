import ipaddress
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

PASSWORD = "user.authentication.password"
PUSH = "user.mfa.push"


def load_context(folder):
    """Provided. Return the dictionary in context.json: github_logins, shared_ips, approved_scanners."""
    return json.loads((Path(folder) / "context.json").read_text())


def iso(seconds):
    """Provided. iso(0) gives "1970-01-01T00:00:00Z"."""
    return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(record, *path):
    """get(record, "client", "ipAddress") is None if any level is missing or null."""
    for name in path:
        if not isinstance(record, dict):
            return None
        record = record.get(name)
    return record


def parse_time(text):
    """Return UTC seconds, or None if the text isn't a time with an offset."""
    try:
        when = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except (AttributeError, ValueError):        # not text, or not a time
        return None
    if when.tzinfo is None:
        return None
    return int(when.timestamp())


def short_name(name):
    return name.lower().split("@")[0] if name else None


def valid_ip(text):
    try:
        ipaddress.ip_address(text)
        return text
    except ValueError:                          # such as "cloudtrail.amazonaws.com"
        return None


def make_event(time, source, identity, ip, action, success, target=None, key=None):
    if time is None or action is None:
        return None
    return {"time": time, "source": source, "identity": identity, "ip": ip, "action": action,
            "success": success, "target": target, "key": key}


def normalise_github(record, logins):
    millis = get(record, "@timestamp")
    if not isinstance(millis, int):
        return None
    login = get(record, "actor")
    identity = logins.get(login.lower(), login.lower()) if login else None
    return make_event(millis // 1000, "github", identity, get(record, "actor_ip"),
                      get(record, "action"), True, target=get(record, "repo"))


def normalise_idp(record):
    return make_event(parse_time(get(record, "published")), "idp",
                      short_name(get(record, "actor", "alternateId")),
                      get(record, "client", "ipAddress"), get(record, "eventType"),
                      get(record, "outcome", "result") == "SUCCESS")


def aws_identity(record):
    name = get(record, "userIdentity", "userName")
    principal = get(record, "userIdentity", "principalId")
    if not name and principal and get(record, "userIdentity", "type") == "AssumedRole":
        name = principal.split(":")[-1]         # "AROA1:dana.reyes@..." holds the person
    return short_name(name)


def aws_target(record):
    action = get(record, "eventName")
    if action == "CreateAccessKey":
        return get(record, "responseElements", "accessKey", "accessKeyId")
    if action == "GetObject":
        bucket = get(record, "requestParameters", "bucketName")
        name = get(record, "requestParameters", "key")
        if bucket and name:
            return f"{bucket}/{name}"
    return None


def normalise_aws(record):
    return make_event(parse_time(get(record, "eventTime")), "aws", aws_identity(record),
                      valid_ip(get(record, "sourceIPAddress")), get(record, "eventName"),
                      get(record, "errorCode") is None, target=aws_target(record),
                      key=get(record, "userIdentity", "accessKeyId"))


def load_all(folder):
    logins = load_context(folder)["github_logins"]
    events, bad = [], 0
    for source in ("idp", "aws", "github"):
        with open(Path(folder) / f"{source}.jsonl", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    bad += 1
                    continue
                if source == "idp":
                    event = normalise_idp(record)
                elif source == "aws":
                    event = normalise_aws(record)
                else:
                    event = normalise_github(record, logins)
                if event is None:
                    bad += 1
                else:
                    events.append(event)
    events.sort(key=lambda e: e["time"])        # equal times keep their order
    return events, bad


def spray_starts(timeline, min_users, minutes):
    failures = defaultdict(list)
    for e in timeline:
        if e["action"] == PASSWORD and not e["success"] and e["ip"] and e["identity"]:
            failures[e["ip"]].append(e)
    starts = {}
    for ip, items in failures.items():
        for i, first in enumerate(items):       # try each failure as the start of a window
            end = first["time"] + minutes * 60
            users = {e["identity"] for e in items[i:] if e["time"] <= end}
            if len(users) >= min_users:
                starts[ip] = first["time"]
                break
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
                ips.add(ip)                     # new for this identity, so it is the attacker's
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
