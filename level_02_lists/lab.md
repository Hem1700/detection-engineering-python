# Lab 2: IP blocklist matching

**Threat:** traffic from a known bad IP address.

Replace each `return None` in `lab.py`. Every function needs only one line.
Then run `python3 check.py 2`.

## Function by function

In all of these, an IP is text and `blocklist`, `allowlist` and `ips` are lists of text.

### `is_blocked(ip, blocklist)`
- **Job:** is this IP on the list of bad IPs?
- **You return:** `True` or `False`.

### `should_alert(ip, blocklist, allowlist)`
- **Job:** the same question, but with a list of exceptions.
- **You return:** `True` only if the IP is in `blocklist` **and** that same IP is not in `allowlist`. Other IPs in
  the allowlist make no difference.

### `add_ip(ip, blocklist)`
- **Job:** make a longer blocklist without changing the one you were given.
- **You return:** a **new** list: everything in `blocklist`, then `ip` at the end.

### `first_and_last(events)`
- **Job:** pick out the first and the last item.
- **You return:** a list with exactly two items.

### `unique_count(ips)`
- **Job:** count how many **different** IPs there are. Repeats count once.
- **You return:** a number.

### `summary(ips)`
- **Job:** build one line of text for a message.
- **You return:** the text `Blocked: `, then the IPs in sorted order with a comma and a space between them. Return
  it, don't print it.

```python
is_blocked("1.1.1.1", ["1.1.1.1", "2.2.2.2"])   # True
should_alert("1.1.1.1", ["1.1.1.1"], ["9.9.9.9"])   # True
should_alert("1.1.1.1", ["1.1.1.1"], ["1.1.1.1"])   # False
add_ip("3.3.3.3", ["1.1.1.1"])   # ['1.1.1.1', '3.3.3.3']
first_and_last(["login", "read", "logout"])   # ['login', 'logout']
unique_count(["a", "b", "a"])   # 2
summary(["2.2.2.2", "1.1.1.1"])   # "Blocked: 1.1.1.1, 2.2.2.2"
```

## Write-up

- Attackers change IPs quickly. How would you expire old blocklist entries?
- Why might a "bad" IP belong to an innocent user? (Think VPNs and shared hosting.)
