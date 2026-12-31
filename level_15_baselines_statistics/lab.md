# Lab 15: outliers, DNS tunnels, beacons and rarity

Target time: 2 hours. Run `python3 check.py 15`.

## The goal

You build six small tools that use simple maths to find unusual behaviour: a strange number, random-looking
text, a machine-like rhythm or a program that almost nobody runs. Security teams want them because new
attacks often match no known pattern, but still look different from normal. The last tool shows how many of a
detector's alerts are real.

## Words you need

| Word | Meaning |
|---|---|
| Baseline | What is normal for a user or a computer, learned from the past |
| Outlier | A value far away from the normal ones |
| Mean | The average: the sum divided by how many there are |
| Median | The middle value after sorting. One extreme value hardly moves it. |
| MAD | Median absolute deviation: the median of the distances from the median. It says how much values normally vary. |
| Robust z-score | How far a value is from the median, measured in normal-sized steps |
| `math.inf`, `-math.inf` | Python's values for plus infinity and minus infinity |
| DNS | The system that turns names such as `www.shop.example` into IP addresses |
| DNS query | One request to look up a name |
| Client | The computer that sent the query |
| Label | One part of a DNS name between the dots. `www.shop.example` has three labels. |
| Parent domain | In this lab, the last two labels: `shop.example` |
| Subdomain | In this lab, everything before the last two labels: `www` |
| DNS tunnel | Smuggling data out of a network by hiding it in the subdomains of DNS queries |
| Entropy | A measure of how random text looks, in bits per character. `aaaa` has 0. |
| Beacon | Malware that contacts its owner on a regular timer |
| Gap | The time between one connection and the next |
| Jitter | Small random changes in the timing |
| Standard deviation | How much values spread around the mean. This lab uses the population version, `statistics.pstdev`. |
| Coefficient of variation (CV) | The standard deviation divided by the mean. Near 0 means very regular. |
| Host | A computer, such as `lap-1` |
| Process | A running program, such as `chrome.exe` |
| Recall | The share of real attacks that the detector catches. `0.99` means 99%. |
| False positive rate | The share of harmless events that cause an alert by mistake. `0.01` means 1%. |
| Precision | The share of alerts that are real attacks |
| `1_000_000` | One million. Python ignores the underscores. |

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

## Function by function

`mean`, `median` and `pstdev` are already imported at the top of lab.py.

### `robust_z`

**Job:** Say how unusual a number is compared with the past, like asking whether today's bill is strange
for this customer.

**You get:**

- `value`: the new number, such as `100`
- `history`: a list of earlier numbers, such as `[8, 9, 10, 11, 12]`

**You return:** a `float`. It is positive when `value` is above the median and negative when it is below.
Return `None` when there is too little history.

**Rules:**

1. Fewer than 5 numbers in `history` gives `None`. Exactly 5 is enough.
2. Otherwise the score is `0.6745 * (value - median) / MAD`. The median comes from `history`.
3. MAD is the median of the distances between each number in `history` and that median. A distance is never
   negative.
4. When MAD is 0, the formula cannot be used. Return instead:
   - `0.0` if `value` equals the median
   - `math.inf` if `value` is higher
   - `-math.inf` if `value` is lower
5. Do not round the result.

**Examples:**

| Call | Result |
|---|---|
| `robust_z(10, [8, 9, 10, 11, 12])` | `0.0` |
| `round(robust_z(100, [8, 9, 10, 11, 12]), 2)` | `60.7` |
| `round(robust_z(7, [8, 9, 10, 11, 12]), 2)` | `-2.02` |
| `robust_z(500, [10, 12, 11, 9, 10, 900]) > 3.5` | `True` |
| `robust_z(5, [1, 2, 3, 4])` | `None` |
| `robust_z(3, [3, 3, 3, 3, 3, 3])` | `0.0` |
| `robust_z(4, [3, 3, 3, 3, 3, 3])` | `math.inf` |
| `robust_z(2, [3, 3, 3, 3, 3, 3])` | `-math.inf` |

**Watch out:**

- The fourth example has an old attack (900) in the history. The median keeps it from hiding the new one. The
  mean would not.
- Return `0.0`, not `0`. The checker treats them as different types.

### `entropy`

**Job:** Measure how random a piece of text looks. Repeated letters score low, and many different characters
score high.

**You get:**

- `text`: a string, such as `"abcdefgh"`

**You return:** a `float`, in bits per character. Return `0.0` for empty text.

**Rules:**

1. For each different character, find its share: how often it appears, divided by the length of the text.
2. Multiply each share by its base-2 logarithm (`math.log2`). Add up the results and change the sign, so that
   the answer is not negative.
3. Empty text gives `0.0`.
4. Do not round the result.

**Examples:**

| Call | Result |
|---|---|
| `entropy("abcdefgh")` | `3.0` |
| `entropy("aabb")` | `1.0` |
| `round(entropy("www1"), 2)` | `0.81` |
| `abs(entropy("aaaa"))` | `0.0` |
| `entropy("")` | `0.0` |

**Watch out:**

- `entropy("aaaa")` may show as `-0.0`. That is fine, because Python treats it as equal to `0.0`.
- Empty text has length 0, so dividing by the length would crash.

The notes explain this measure under "Entropy: how random does text look?".

### `dns_suspects`

**Job:** Find computers that may be smuggling data out through DNS: many different, random-looking subdomains
under one parent domain.

**You get:**

- `queries`: a list of dictionaries with `client` (text) and `name` (text), such as
  `{"client": "10.0.0.5", "name": "a8f3k2q9.evil.example"}`
- `min_unique`: how many different subdomains are needed, default `20`
- `min_entropy`: how random they must look on average, default `3.0`

**You return:** a sorted list of tuples `(client, parent domain)`. The parent domain is lower case. Return `[]`
when nothing is suspicious.

**Rules:**

1. Upper and lower case in `name` do not matter. Two names that differ only in case are the same name.
2. The parent domain is the last two labels of `name`. The subdomain is everything before them, with its dots.
   For `ab.cd.evil.example`, the parent domain is `evil.example` and the subdomain is `ab.cd`.
3. Skip names with fewer than three labels, such as `evil.example` and `localhost`. They have no subdomain.
4. Judge each pair of client and parent domain separately.
5. Count **different** subdomains. The same name asked 100 times counts once.
6. A pair is suspicious when **both** of these are true:
   - it has `min_unique` or more different subdomains (inclusive)
   - the average entropy of those different subdomains is `min_entropy` or more (inclusive)
7. For the average, use each different subdomain once. Take the entropy of the whole subdomain, not of each
   label.

**Examples:**

```python
def ask(client, name):
    return {"client": client, "name": name}

shouting = [ask("c", "a8f3k2q9.evil.example"), ask("c", "A8F3K2Q9.Evil.Example")]
split_up = [ask("c", "a8f3.k2q9.evil.example"), ask("c", "z7x1.m4p6.evil.example")]
ordinary = [ask("c", "www1.shop.example"), ask("c", "www2.shop.example")]
two_clients = [ask("a", "a8f3k2q9.evil.example"), ask("b", "z7x1m4p6.evil.example")]
no_subdomain = [ask("c", "evil.example"), ask("c", "localhost")]
```

| Call | Result | Why |
|---|---|---|
| `dns_suspects(queries, min_unique=2)` | `[("10.0.0.5", "evil.example")]` | two different random names |
| `dns_suspects(queries)` | `[]` | the default needs 20 |
| `dns_suspects(shouting, min_unique=2)` | `[]` | the same name twice |
| `dns_suspects(split_up, min_unique=2)` | `[("c", "evil.example")]` | the data is split over two labels |
| `dns_suspects(ordinary, min_unique=2)` | `[]` | the entropy is too low |
| `dns_suspects(two_clients, min_unique=2)` | `[]` | each client has only one |
| `dns_suspects(no_subdomain, min_unique=1)` | `[]` | both names are skipped |

**Watch out:**

- Attackers can split data over several labels. Everything before the last two labels belongs to the subdomain.
- Each item must be a tuple with round brackets, not a list.

This builds on `entropy`.

### `is_beacon`

**Job:** Decide whether connections come at such regular times that a machine must be making them, like the
ticking of a clock.

**You get:**

- `times`: a list of numbers in seconds, in **any order**, such as `[0, 60, 120, 181, 240, 300]`
- `min_events`: how many times are needed, default `6`
- `max_cv`: the largest coefficient of variation that still counts as regular, default `0.1`

**You return:** exactly `True` or `False`.

**Rules:**

1. Fewer than `min_events` times gives `False`. Exactly `min_events` is enough.
2. Put the times in order. A gap is the time between one and the next. Six times give five gaps.
3. If the mean gap is 0, return `False`.
4. The coefficient of variation is the standard deviation of the gaps divided by the mean gap. Use
   `pstdev`, not `stdev`.
5. Return `True` when it is `max_cv` or less (inclusive). Otherwise return `False`.

**Examples:**

| Call | Result | Why |
|---|---|---|
| `is_beacon([0, 60, 120, 180, 240, 300])` | `True` | every 60 seconds |
| `is_beacon([300, 0, 61, 119, 181, 240])` | `True` | unsorted, with a little jitter |
| `is_beacon([0, 5, 9, 300, 310, 900, 2000])` | `False` | irregular, like a person |
| `is_beacon([0, 60, 120, 180, 240])` | `False` | only 5 times |
| `is_beacon([5, 5, 5, 5, 5, 5, 5, 5, 5, 5])` | `False` | all at once, so the mean gap is 0 |

**Watch out:**

- When everything happens at the same second, dividing by the mean gap would crash.
- Measure how regular the **gaps** are, not the times themselves.

### `rare_processes`

**Job:** List the programs that run on very few computers. A program that only one laptop has deserves a look.

**You get:**

- `events`: a list of dictionaries with `host` (text) and `process` (text), such as
  `{"host": "lap-1", "process": "chrome.exe"}`
- `max_hosts`: the largest number of hosts that still counts as rare, default `1`

**You return:** a sorted list of process names in lower case, each name once. Return `[]` when none are rare.

**Rules:**

1. Upper and lower case in `process` do not matter. `Upd8r.exe` and `upd8r.exe` are the same program.
2. Count **different** hosts for each process, not events.
3. A process is rare when it was seen on `max_hosts` hosts or fewer (inclusive).

**Examples:**

```python
twice = [{"host": "lap-1", "process": "Upd8r.exe"}, {"host": "lap-1", "process": "upd8r.exe"}]
```

| Call | Result | Why |
|---|---|---|
| `rare_processes(events)` | `["upd8r.exe"]` | chrome is on two hosts |
| `rare_processes(events, 2)` | `["chrome.exe", "upd8r.exe"]` | two hosts are now allowed |
| `rare_processes(twice)` | `["upd8r.exe"]` | two events, but one host |
| `rare_processes([])` | `[]` | no events |

**Watch out:**

- A program that runs 100 times on one laptop is still rare.

This is the same kind of grouping as `failed_users_by_ip` in level 7.

### `alert_quality`

**Job:** Work out how many alerts a detector will make each day, and what share of them will be real.

**You get:**

- `events`: the number of events per day, such as `1_000_000`. This total includes the attacks.
- `attacks`: how many of those events are real attacks, such as `10`
- `recall`: the share of attacks that are caught, from 0 to 1, such as `0.99`
- `false_positive_rate`: the share of harmless events that cause an alert, from 0 to 1, such as `0.01`

**You return:** a tuple `(alerts per day, precision)`. The first is a whole number (`int`). The second is a
number rounded to 3 decimals, or `None` when there are no alerts at all.

**Rules:**

1. True alerts are `attacks` times `recall`.
2. False alerts are the harmless events times `false_positive_rate`. The harmless events are `events` minus
   `attacks`.
3. Alerts per day are the true alerts plus the false alerts, rounded to a whole number.
4. Precision is the true alerts divided by all alerts, rounded to 3 decimals. Use the numbers from **before**
   rounding.
5. If there are no alerts at all, return `(0, None)`.

**Examples:**

| Call | Result | Why |
|---|---|---|
| `alert_quality(1_000_000, 10, 0.99, 0.01)` | `(10010, 0.001)` | about 10 real alerts among 10,010 |
| `alert_quality(1000, 100, 0.5, 0)` | `(50, 1.0)` | no false alerts, so every alert is real |
| `alert_quality(1000, 0, 0.99, 0)` | `(0, None)` | no alerts at all |

**Watch out:**

- With no alerts, the precision would mean dividing by zero. That is why it is `None`.
- `0.001` means that 1 alert in 1,000 is real. Detectors that sound good can still be very noisy. See "Base
  rates" in notes.md.

## Order of work

1. `alert_quality`: plain arithmetic.
2. `rare_processes`: grouping, as in level 7.
3. `robust_z`: one formula and two special cases.
4. `is_beacon`: gaps, then one division.
5. `entropy`: short, but the maths is new.
6. `dns_suspects`: the longest, and it uses `entropy`.

## Write-up

- "The last two labels" is wrong for `example.co.uk`. What is the effect, and how do you fix it?
- Malware adds 50% random delay. What happens to `is_beacon`, and what would you add?
- How do you stop an attacker from training your baseline?
