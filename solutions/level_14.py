from collections import defaultdict


def find_sequence(events, steps, minutes):
    by_user = defaultdict(list)
    for event in sorted(events, key=lambda e: e["time"]):  # sorted keeps ties in input order
        by_user[event["user"]].append(event)

    def has_chain(items):
        for i, first in enumerate(items):
            if first["type"] != steps[0]:
                continue
            step = 0
            for event in items[i:]:
                if event["time"] - first["time"] > minutes:
                    break
                if event["type"] == steps[step]:
                    step += 1
                    if step == len(steps):
                        return True
        return False

    return sorted(user for user, items in by_user.items() if has_chain(items))


def risk_alerts(signals, threshold, minutes):
    by_entity = defaultdict(list)
    for signal in signals:
        by_entity[signal["entity"]].append(signal)
    result = {}
    for entity, items in by_entity.items():
        highest = 0
        for first in items:  # the best window always begins at some signal
            best = {}
            for s in items:
                if 0 <= s["time"] - first["time"] <= minutes:
                    best[s["rule"]] = max(best.get(s["rule"], 0), s["score"])
            highest = max(highest, sum(best.values()))
        if highest >= threshold:
            result[entity] = highest
    return result
    # This is O(n^2) per entity. For big volumes, sort and slide the window as in level 11.


def group_incidents(alerts, ignore=()):
    ignore = set(ignore)
    entities = {a["id"]: set(a["entities"]) - ignore for a in alerts}
    ids_by_entity = defaultdict(list)
    for alert_id, names in entities.items():
        for name in names:
            ids_by_entity[name].append(alert_id)
    incidents, seen_ids, used_entities = [], set(), set()
    for start in entities:
        if start in seen_ids:
            continue
        group, todo = [], [start]
        seen_ids.add(start)
        while todo:
            current = todo.pop()
            group.append(current)
            for name in entities[current] - used_entities:
                used_entities.add(name)
                for other in ids_by_entity[name]:
                    if other not in seen_ids:
                        seen_ids.add(other)
                        todo.append(other)
        incidents.append(sorted(group))
    return sorted(incidents)
