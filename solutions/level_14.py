from collections import defaultdict


def login_after_reset(events, minutes):
    for reset in events:
        for login in events:
            if reset["type"] == "mfa_reset" and login["type"] == "login":
                if 0 < login["time"] - reset["time"] <= minutes:
                    return True
    return False


def steps_in_order(types, steps):
    done = 0
    for kind in types:
        if done < len(steps) and kind == steps[done]:
            done += 1
    return done == len(steps)


def has_chain(events, steps, minutes):
    for i, first in enumerate(events):
        if first["type"] == steps[0]:
            in_time = [e["type"] for e in events[i:] if e["time"] - first["time"] <= minutes]
            if steps_in_order(in_time, steps):
                return True
    return False


def find_sequence(events, steps, minutes):
    by_user = defaultdict(list)
    for event in sorted(events, key=lambda e: e["time"]):  # sorted keeps ties in list order
        by_user[event["user"]].append(event)
    return sorted(user for user, items in by_user.items() if has_chain(items, steps, minutes))


def total_risk(signals):
    totals = defaultdict(int)
    for signal in signals:
        totals[signal["entity"]] += signal["score"]
    return dict(totals)


def distinct_risk(signals):
    best = defaultdict(dict)  # entity -> {rule: highest score}
    for signal in signals:
        rules = best[signal["entity"]]
        rules[signal["rule"]] = max(rules.get(signal["rule"], 0), signal["score"])
    return {entity: sum(rules.values()) for entity, rules in best.items()}


def risk_alerts(signals, threshold, minutes):
    by_entity = defaultdict(list)
    for signal in signals:
        by_entity[signal["entity"]].append(signal)
    result = {}
    for entity, items in by_entity.items():
        highest = 0
        for first in items:  # the best window always begins at some signal
            window = [s for s in items if 0 <= s["time"] - first["time"] <= minutes]
            highest = max(highest, distinct_risk(window)[entity])
        if highest >= threshold:
            result[entity] = highest
    return result
    # This compares every signal with every other one of the same entity.
    # For big volumes, sort and slide the window as in level 11.


def share_entity(first, second, ignore=()):
    shared = set(first["entities"]) & set(second["entities"])
    return bool(shared - set(ignore))


def index_alerts(alerts, ignore):
    """Return two dictionaries: id -> its entities, and entity -> the ids that have it."""
    entities = {alert["id"]: set(alert["entities"]) - set(ignore) for alert in alerts}
    ids = defaultdict(set)
    for number, names in entities.items():
        for name in names:
            ids[name].add(number)
    return entities, ids


def follow_links(start, entities, ids):
    group, used, todo = {start}, set(), [start]
    while todo:
        for name in entities[todo.pop()] - used:  # look at each entity only once
            used.add(name)
            todo.extend(ids[name] - group)
            group |= ids[name]
    return sorted(group)


def linked_alerts(alerts, start, ignore=()):
    entities, ids = index_alerts(alerts, ignore)
    return follow_links(start, entities, ids)


def group_incidents(alerts, ignore=()):
    entities, ids = index_alerts(alerts, ignore)
    incidents, seen = [], set()
    for start in sorted(entities):
        if start not in seen:
            group = follow_links(start, entities, ids)
            seen.update(group)
            incidents.append(group)
    return incidents
