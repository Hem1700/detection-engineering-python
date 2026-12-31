# Lab 3: read and enrich an alert. Replace each "return None".
#
# An alert looks like:
#   {"id": 1, "user": "dana", "host": "web-01", "geo": {"country": "BR"}}
# The assets table looks like:
#   {"web-01": {"owner": "platform", "critical": True}}


def get_user(alert):
    """Return the user, or "unknown" if the field is missing."""
    return alert.get("user" , "unknown")


def get_country(alert):
    """Return geo -> country, or "unknown". geo may be missing or None."""
    country = alert.get("geo") or {}
    return country.get("country" , "unknown")


def get_owner(alert, assets):
    """Return the owner of the alert's hßost, or "unknown"."""
    host_name = alert.get("host")
    owner = assets.get(host_name) or {}
    return owner.get("owner" , "unknown")
    return None


def enrich(alert, assets):
    """Return a NEW dict: the alert plus "owner" and "critical" (default False).
    Do not change the original alert."""
    new_dict = dict(alert)
    new_dict["owner"] = get_owner(alert , assets)
    host = alert.get("host")
    critical = assets.get(host) or {}
    new_dict["critical"] = critical.get("critical", False)
    return new_dict


def one_line(alert):
    """Return text such as "[1] dana on web-01". All three keys always exist."""
    return f'[{alert.get("id")}] {alert.get("user")} on {alert.get("host")}'
