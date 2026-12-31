import math
from collections import Counter, defaultdict
from statistics import mean, median, pstdev


def alert_quality(events, attacks, recall, false_positive_rate):
    true_alerts = attacks * recall
    alerts = true_alerts + (events - attacks) * false_positive_rate
    if alerts == 0:
        return 0, None
    return round(alerts), round(true_alerts / alerts, 3)


def rare_processes(events, max_hosts=1):
    hosts = defaultdict(set)
    for event in events:
        hosts[event["process"].lower()].add(event["host"])
    return sorted(name for name, where in hosts.items() if len(where) <= max_hosts)


def median_distance(history):
    middle = median(history)
    return median(abs(x - middle) for x in history)


def distance_score(value, history):
    return 0.6745 * (value - median(history)) / median_distance(history)


def robust_z(value, history):
    if len(history) < 5:
        return None
    if median_distance(history) != 0:
        return distance_score(value, history)
    if value == median(history):
        return 0.0
    return math.inf if value > median(history) else -math.inf


def is_beacon(times, min_events=6, max_cv=0.1):
    if len(times) < min_events:
        return False
    times = sorted(times)
    gaps = [later - earlier for earlier, later in zip(times, times[1:])]
    average = mean(gaps)
    if average == 0:
        return False
    return pstdev(gaps) / average <= max_cv


def entropy(text):
    if not text:
        return 0.0
    shares = [count / len(text) for count in Counter(text).values()]
    return -sum(share * math.log2(share) for share in shares)


def split_name(name):
    labels = name.lower().split(".")
    if len(labels) < 3:
        return None
    return ".".join(labels[:-2]), ".".join(labels[-2:])


def collect_subdomains(queries):
    subdomains = defaultdict(set)
    for query in queries:
        parts = split_name(query["name"])
        if parts is not None:
            subdomain, parent = parts
            subdomains[(query["client"], parent)].add(subdomain)
    return dict(subdomains)


def dns_suspects(queries, min_unique=20, min_entropy=3.0):
    suspects = []
    for pair, names in collect_subdomains(queries).items():
        if len(names) >= min_unique and mean(entropy(name) for name in names) >= min_entropy:
            suspects.append(pair)
    return sorted(suspects)
