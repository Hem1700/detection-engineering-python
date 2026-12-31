# Lab 14: sequences, risk scores and incidents. The rules are in lab.md.
# See "Your data" in lab.md for sample inputs and the result of each function.


def find_sequence(events, steps, minutes):
    """events: {"time": 5, "user": "dana", "type": "mfa_reset"}. Return sorted user names."""
    return None


def risk_alerts(signals, threshold, minutes):
    """signals: {"time": 5, "entity": "dana", "rule": "new_country", "score": 20}.
    Return {entity: highest total} for entities that reach the threshold."""
    return None


def group_incidents(alerts, ignore=()):
    """alerts: {"id": 1, "entities": ["dana", "web-01"]}.
    Return a list of incidents, each a sorted list of ids. Sort the incidents by first id."""
    return None
