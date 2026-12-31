def get_user(alert):
    return alert.get("user", "unknown")


def get_country(alert):
    return (alert.get("geo") or {}).get("country", "unknown")


def get_owner(alert, assets):
    return assets.get(alert.get("host"), {}).get("owner", "unknown")


def enrich(alert, assets):
    asset = assets.get(alert.get("host"), {})
    return {
        **alert,
        "owner": asset.get("owner", "unknown"),
        "critical": asset.get("critical", False),
    }


def one_line(alert):
    return f"[{alert['id']}] {alert['user']} on {alert['host']}"
