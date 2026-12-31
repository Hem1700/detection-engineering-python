import math
from collections import Counter, defaultdict
from statistics import mean, median, pstdev


def robust_z(value, history):
    if len(history) < 5:
        return None
    med = median(history)
    mad = median(abs(x - med) for x in history)
    if mad == 0:
        if value == med:
            return 0.0
        return math.inf if value > med else -math.inf
    return 0.6745 * (value - med) / mad


def entropy(text):
    if not text:
        return 0.0
    size = len(text)
    return -sum(n / size * math.log2(n / size) for n in Counter(text).values())


def dns_suspects(queries, min_unique=20, min_entropy=3.0):
    subdomains = defaultdict(set)
    for query in queries:
        labels = query["name"].lower().rstrip(".").split(".")
        if len(labels) < 3:
            continue
        parent = ".".join(labels[-2:])
        subdomains[(query["client"], parent)].add(".".join(labels[:-2]))
    return sorted(
        key for key, names in subdomains.items()
        if len(names) >= min_unique and mean(entropy(n) for n in names) >= min_entropy
    )


def is_beacon(times, min_events=6, max_cv=0.1):
    if len(times) < min_events:
        return False
    times = sorted(times)
    gaps = [later - earlier for earlier, later in zip(times, times[1:])]
    average = mean(gaps)
    if average == 0:
        return False
    return pstdev(gaps) / average <= max_cv


def rare_processes(events, max_hosts=1):
    hosts = defaultdict(set)
    for event in events:
        hosts[event["process"].lower()].add(event["host"])
    return sorted(name for name, where in hosts.items() if len(where) <= max_hosts)


def alert_quality(events, attacks, recall, false_positive_rate):
    true_alerts = attacks * recall
    alerts = true_alerts + (events - attacks) * false_positive_rate
    if alerts == 0:
        return 0, None
    return round(alerts), round(true_alerts / alerts, 3)
