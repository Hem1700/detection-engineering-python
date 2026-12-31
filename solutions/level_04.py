def severity(alert):
    if alert["critical_asset"] and alert["bad_ip"]:
        return "critical"
    elif alert["critical_asset"] or alert["bad_ip"]:
        return "high"
    elif alert["failed"] >= 10:
        return "medium"
    else:
        return "low"


def count_failures(events, user):
    count = 0
    for event in events:
        if event["user"] == user and event["result"] == "fail":
            count += 1
    return count


def ids_with_severity(alerts, wanted):
    return [alert["id"] for alert in alerts if severity(alert) == wanted]


def success_after_failures(results, threshold):
    streak = 0
    for result in results:
        if result == "fail":
            streak += 1
        else:
            if streak >= threshold:
                return True
            streak = 0
    return False
