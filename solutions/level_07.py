from collections import Counter, defaultdict


def count_failures_per_ip(events):
    return dict(Counter(e["src_ip"] for e in events if e["result"] == "fail"))


def top_sources(events, n):
    return Counter(count_failures_per_ip(events)).most_common(n)


def users_tried_by_ip(events):
    users = defaultdict(set)
    for event in events:
        if event["result"] == "fail":
            users[event["src_ip"]].add(event["user"])
    return dict(users)


def find_spray(events, min_users):
    return sorted(ip for ip, users in users_tried_by_ip(events).items() if len(users) >= min_users)


def find_spray_in_window(events, min_users, window):
    users = defaultdict(set)
    for event in events:
        if event["result"] == "fail":
            block = event["minute"] // window
            users[(event["src_ip"], block)].add(event["user"])
    # A set, because the same IP can reach the limit in several blocks.
    return sorted({ip for (ip, block), names in users.items() if len(names) >= min_users})


def merge_alerts(alerts):
    merged = {}
    for alert in alerts:
        key = (alert["rule"], alert["user"], alert["src_ip"])
        if key not in merged:
            merged[key] = {**alert, "count": 0}
        merged[key]["count"] += 1
    return list(merged.values())
