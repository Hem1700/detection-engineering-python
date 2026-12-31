import ipaddress

SEVERITIES = ("low", "medium", "high", "critical")
MODIFIERS = ("", "contains", "startswith", "endswith", "gte", "cidr")


def get_field(event, path):
    for key in path.split("."):
        if not isinstance(event, dict):
            return None
        event = event.get(key)
    return event


def is_equal(value, expected):
    if value is None:
        return False
    if isinstance(value, str) and isinstance(expected, str):
        return value.lower() == expected.lower()
    return value == expected


def match_text(value, modifier, expected):
    if not isinstance(value, str) or not isinstance(expected, str):
        return False
    value, expected = value.lower(), expected.lower()
    if modifier == "contains":
        return expected in value
    if modifier == "startswith":
        return value.startswith(expected)
    return value.endswith(expected)


def at_least(value, expected):
    return isinstance(value, (int, float)) and value >= expected


def ip_in_range(value, expected):
    if not isinstance(value, str):  # ipaddress would accept a plain number
        return False
    try:
        return ipaddress.ip_address(value) in ipaddress.ip_network(expected)
    except ValueError:
        return False


def match_value(value, modifier, expected):
    if modifier not in MODIFIERS:
        raise ValueError(f"unknown modifier: {modifier}")
    if isinstance(expected, list):
        return any(match_value(value, modifier, item) for item in expected)
    if modifier == "":
        return is_equal(value, expected)
    if modifier == "gte":
        return at_least(value, expected)
    if modifier == "cidr":
        return ip_in_range(value, expected)
    return match_text(value, modifier, expected)


def every_line_matches(block, event):
    for key, expected in block.items():
        path, _, modifier = key.partition("|")
        if not match_value(get_field(event, path), modifier, expected):
            return False
    return True


def matches(rule, event):
    if not every_line_matches(rule["selection"], event):
        return False
    exclusions = rule.get("filter")
    if not exclusions:
        return True
    return not every_line_matches(exclusions, event)


def run_rule_tests(rule):
    return [i for i, test in enumerate(rule["tests"]) if matches(rule, test["event"]) != test["match"]]


def validate(rule):
    problems = set()
    for key in ("id", "title", "severity", "selection", "tests"):
        if not rule.get(key):
            problems.add(f"missing {key}")
    if rule.get("severity") and rule["severity"] not in SEVERITIES:
        problems.add("bad severity")
    for block in ("selection", "filter"):
        for key in rule.get(block) or {}:
            modifier = key.partition("|")[2]
            if modifier not in MODIFIERS:
                problems.add(f"unknown modifier: {modifier}")
    if rule.get("tests") and {test["match"] for test in rule["tests"]} != {True, False}:
        problems.add("needs a matching and a non-matching test")
    return sorted(problems)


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
