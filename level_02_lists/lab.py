# Lab 2: IP blocklist matching. Replace each "return None".


def is_blocked(ip, blocklist):
    """True if ip is in blocklist."""
    if ip in blocklist:
        return True
    return False


def should_alert(ip, blocklist, allowlist):
    """True if ip is in blocklist and NOT in allowlist."""
    if ip in blocklist and ip not in allowlist:
        return True
    return False


def add_ip(ip, blocklist):
    """Return a NEW list with ip added at the end. Do not change blocklist."""
    if ip not in blocklist:
        return blocklist + [ip]
    return blocklist
        


def first_and_last(events):
    """Return a list holding the first and the last event."""
    return [events[0], events[-1]]



def unique_count(ips):
    """Return how many different IPs there are."""
    return len(set(ips))


def summary(ips):
    """Return the IPs sorted and joined, such as "Blocked: 1.1.1.1, 2.2.2.2"."""
    return "Blocked: " + ", ".join(sorted(ips))

