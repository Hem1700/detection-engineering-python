# Lab 13: a Sigma-like rule engine. The rules are in lab.md.
# See "Your data" in lab.md for sample inputs and the result of each function.
import ipaddress

SEVERITIES = ("low", "medium", "high", "critical")
MODIFIERS = ("", "contains", "startswith", "endswith", "gte", "cidr")


def get_field(event, path):
    """get_field(e, "a.b") returns e["a"]["b"], or None if any part is missing or not a dict."""
    return None


def match_value(value, modifier, expected):
    """Compare one event value with one expected value, or with a list of them."""
    return None


def matches(rule, event):
    """True if every selection line matches and the filter does not exclude the event."""
    return None


def validate(rule):
    """Return a sorted list of problems. An empty list means the rule is good."""
    return None


def run_rule_tests(rule):
    """Return the positions (0, 1, ...) of the rule's own tests that fail."""
    return None


def run_rules(rules, events):
    """Return (alerts, errors)."""
    return None
