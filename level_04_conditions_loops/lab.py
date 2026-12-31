# Lab 4: severity scoring and failure streaks. Replace each "return None".


def severity(alert):
    """Apply the table in lab.md. Keys: critical_asset, bad_ip, failed (all present)."""
    if alert["critical_asset"] and alert["bad_ip"] == True:
        severity = "critical"
    elif alert["critical_asset"] or alert["bad_ip"] == True:
        severity = "high"
    elif alert["failed"] >=10:
        severity = "medium"
    else:
        severity = 'low'
    return severity
 

def count_failures(events, user):
    """Count events where "user" matches and "result" is "fail"."""
    count = 0
    for event in events:
        if event["user"] == user and event["result"] == "fail":
            count +=1
    return count


def ids_with_severity(alerts, wanted):
    """Return a list of the "id" of every alert whose severity(alert) equals wanted."""
    ids = []
    for i in range(len(alerts)):
        if severity(alerts[i]) == wanted:
            ids.append(alerts[i]["id"])
    return ids


def success_after_failures(results, threshold):
    """results is a list of "fail" / "ok" for one user, oldest first.
    True if any "ok" comes right after at least `threshold` failures in a row."""
    count = 0
    for result in results:
        if result == "fail":
            count +=1
        else:
            if count >= threshold:
                return True 
            count = 0
    return False
