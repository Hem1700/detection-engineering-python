import ipaddress

SEVERITIES = ("low", "medium", "high", "critical")
MODIFIERS = ("", "contains", "startswith", "endswith", "gte", "cidr")


def get_field(event, path):
    for key in path.split("."):
        if not isinstance(event, dict):
            return None
        event = event.get(key)
    return event


def match_value(value, modifier, expected):
    if modifier not in MODIFIERS:
        raise ValueError(f"unknown modifier: {modifier}")
    if isinstance(expected, list):
        return any(match_value(value, modifier, item) for item in expected)
    if value is None:
        return False
    if modifier == "gte":
        return isinstance(value, (int, float)) and value >= expected
    if modifier == "cidr":
        if not isinstance(value, str):  # ipaddress would accept a plain number
            return False
        try:
            return ipaddress.ip_address(value) in ipaddress.ip_network(expected)
        except ValueError:
            return False
    if isinstance(value, str) and isinstance(expected, str):
        value, expected = value.lower(), expected.lower()
        if modifier == "contains":
            return expected in value
        if modifier == "startswith":
            return value.startswith(expected)
        if modifier == "endswith":
            return value.endswith(expected)
        return value == expected
    return modifier == "" and value == expected


def _all_match(block, event):
    for key, expected in block.items():
        path, _, modifier = key.partition("|")
        if not match_value(get_field(event, path), modifier, expected):
            return False
    return True


def matches(rule, event):
    if not _all_match(rule["selection"], event):
        return False
    exclusions = rule.get("filter")
    return not (exclusions and _all_match(exclusions, event))


def validate(rule):
    problems = {f"missing {key}" for key in ("id", "title", "severity", "selection", "tests")
                if not rule.get(key)}
    if rule.get("severity") and rule["severity"] not in SEVERITIES:
        problems.add("bad severity")
    for block in ("selection", "filter"):
        for key in rule.get(block) or {}:
            modifier = key.partition("|")[2]
            if modifier not in MODIFIERS:
                problems.add(f"unknown modifier: {modifier}")
    if rule.get("tests") and {t["match"] for t in rule["tests"]} != {True, False}:
        problems.add("needs a matching and a non-matching test")
    return sorted(problems)


def run_rule_tests(rule):
    return [i for i, test in enumerate(rule["tests"]) if matches(rule, test["event"]) != test["match"]]


def run_rules(rules, events):
    alerts, errors = [], []
    for rule in rules:
        try:
            for event in events:
                if matches(rule, event):
                    alerts.append({"rule_id": rule["id"], "severity": rule["severity"], "event": event})
        except Exception as error:  # isolation boundary: record it and go on
            errors.append({"rule_id": rule.get("id"), "error": type(error).__name__})
    return alerts, errors
