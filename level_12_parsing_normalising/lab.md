# Lab 12: parse hostile logs into one schema

Target time: 90 minutes. Run `python3 check.py 12`.

**`parse_sshd`** handles these lines and returns `None` for any other:

    Jan  5 10:00:01 web-01 sshd[812]: Failed password for dana from 203.0.113.50 port 52144 ssh2
    Jan  5 10:00:03 web-01 sshd[812]: Failed password for invalid user admin from 203.0.113.50 port 52146 ssh2
    Jan  5 10:02:11 web-01 sshd[830]: Accepted publickey for lee from 192.0.2.10 port 40022 ssh2: ED25519 SHA256:abc

**`normalise`** output always has exactly these keys:
`time, source, user, src_ip, action, outcome`. `action` is `login`. `outcome` is `ok` or `fail`. `user` is
lower case. Missing values become `None`. Raise `ValueError` for an unknown source.

| Field | `okta` | `aws` | `sshd` (output of `parse_sshd`) |
|---|---|---|---|
| time | `published` | `eventTime` | `time` |
| user | `actor.alternateId` | `userIdentity.userName` | `user` |
| src_ip | `client.ipAddress` | `sourceIPAddress` | `src_ip` |
| ok when | `outcome.result` is `SUCCESS` | `responseElements.ConsoleLogin` is `Success` | `outcome` is `ok` |

Any level of nesting may be missing or `None`.

**`suspicious_command`** returns a sorted list of reasons. Check the visible command **and** the decoded one:

- `encoded`: `decode_powershell` found something
- `download`: contains `DownloadString`, `DownloadFile`, `Invoke-WebRequest` or the word `iwr`
- `hidden`: `-w hidden` or `-WindowStyle hidden` (any shortening from `-w` up to the full word)

Upper and lower case never matter.

## Your data

`parse_sshd` gets one line of text. `normalise` gets a source name and a dictionary:

```python
line = "Jan  5 10:00:01 web-01 sshd[812]: Failed password for dana from 203.0.113.50 port 52144 ssh2"

okta = {
    "published": "2026-01-05T10:00:00Z",
    "actor": {"alternateId": "Dana@Example.com"},
    "client": {"ipAddress": "203.0.113.50"},
    "outcome": {"result": "SUCCESS"},
}
```

What your functions should return for this data:

```python
parse_sshd(line)
# {'time': 'Jan  5 10:00:01', 'host': 'web-01', 'user': 'dana', 'src_ip': '203.0.113.50', 'port': 52144, 'method': 'password', 'outcome': 'fail'}
normalise("okta", okta)
# {'time': '2026-01-05T10:00:00Z', 'source': 'okta', 'user': 'dana@example.com', 'src_ip': '203.0.113.50', 'action': 'login', 'outcome': 'ok'}
decode_powershell("powershell -enc dwBoAG8AYQBtAGkA")   # "whoami"
suspicious_command("powershell -w hidden iwr http://x")   # ['download', 'hidden']
```

## Write-up

- How would an attacker rewrite `DownloadString` so that your text match fails? What data would still show it?
- Syslog lines like these have no year and no timezone. What can go wrong?
