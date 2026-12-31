from collections import Counter, defaultdict


def top_sources(events, n):
    counts = Counter(e["src_ip"] for e in events if e["result"] == "fail")
    return counts.most_common(n)


def failed_users_by_ip(events):
    users = defaultdict(set)
    for e in events:
        if e["result"] == "fail":
            users[e["src_ip"]].add(e["user"])
    return dict(users)


def detect_spray(events, min_users=5, window=10):
    users = defaultdict(set)
    for e in events:
        if e["result"] == "fail":
            users[(e["src_ip"], e["minute"] // window)].add(e["user"])
    hits = {ip for (ip, _bucket), names in users.items() if len(names) >= min_users}
    return sorted(hits)


def dedupe(alerts):
    merged = {}
    for alert in alerts:
        key = (alert["rule"], alert["user"], alert["src_ip"])
        if key not in merged:
            merged[key] = {**alert, "count": 0}
        merged[key]["count"] += 1
    return list(merged.values())
