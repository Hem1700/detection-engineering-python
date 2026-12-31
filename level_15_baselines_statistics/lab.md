# Lab 15: outliers, DNS tunnels, beacons and rarity

Target time: 2 hours. Run `python3 check.py 15`.

- **`robust_z`**: the formula in the notes. Return `None` with fewer than 5 values of history. If MAD is 0,
  return `0.0` when the value equals the median, otherwise `math.inf` or `-math.inf`.
- **`dns_suspects`**: group by client and parent domain (the last two labels, lower case). The subdomain is
  everything before that. Suspicious when there are at least `min_unique` different subdomains **and** their
  average entropy is at least `min_entropy`. Skip names with no subdomain.
- **`is_beacon`**: at least `min_events` times (in seconds, any order), and the coefficient of variation of the
  gaps is at most `max_cv`. Use the population standard deviation, `statistics.pstdev`. If the mean gap is
  0, return `False`.
- **`rare_processes`**: names seen on at most `max_hosts` different hosts. Ignore case.

## Your data

Most inputs here are plain numbers or lists:

```python
history = [8, 9, 10, 11, 12]                    # downloads per day for one user
times = [0, 60, 120, 181, 240, 300]             # seconds at which one host connected

queries = [
    {"client": "10.0.0.5", "name": "a8f3k2q9.evil.example"},
    {"client": "10.0.0.5", "name": "z7x1m4p6.evil.example"},
]
events = [
    {"host": "lap-1", "process": "chrome.exe"},
    {"host": "lap-2", "process": "chrome.exe"},
    {"host": "lap-1", "process": "Upd8r.exe"},
]
```

What your functions should return for this data:

```python
round(robust_z(100, history), 1)   # 60.7
entropy("abcdefgh")   # 3.0
dns_suspects(queries, min_unique=2)   # [('10.0.0.5', 'evil.example')]
is_beacon(times)   # True
rare_processes(events)   # ['upd8r.exe']
alert_quality(1_000_000, 10, 0.99, 0.01)   # (10010, 0.001)
```

## Write-up

- "The last two labels" is wrong for `example.co.uk`. What is the effect, and how do you fix it?
- Malware adds 50% random delay. What happens to `is_beacon`, and what would you add?
- How do you stop an attacker from training your baseline?
