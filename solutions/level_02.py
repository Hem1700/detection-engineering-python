def is_blocked(ip, blocklist):
    return ip in blocklist


def should_alert(ip, blocklist, allowlist):
    return ip in blocklist and ip not in allowlist


def add_ip(ip, blocklist):
    return blocklist + [ip]


def first_and_last(events):
    return [events[0], events[-1]]


def unique_count(ips):
    return len(set(ips))


def summary(ips):
    return f"Blocked: {', '.join(sorted(ips))}"
