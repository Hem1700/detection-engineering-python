# Lab 12: parse hostile logs into one schema

Target time: 90 minutes. Run `python3 check.py 12`.

## The goal

You turn messy logs from three different systems into one tidy format, so that one detection rule can
work on all of them. You also uncover PowerShell commands that an attacker has hidden by encoding them.
Security teams need this because every product names things differently, and because attackers control some of
the text that ends up in the logs.

## Words you need

| Word | Meaning |
|---|---|
| Parse | Read text and pull out the useful parts |
| Schema | An agreed list of field names. A common schema uses the same names for every source. |
| Normalise | Convert a record to the common schema |
| Source | The system a record came from: `okta`, `aws` or `sshd` |
| Okta | A service that handles company logins |
| `sshd` | The program on a Linux server that accepts SSH (remote) logins |
| `sshd[812]` | The program name and its process number. The number changes and is not needed. |
| Host | The machine that wrote the line, such as `web-01` |
| Port | A number that is part of a network connection, such as `52144` |
| `publickey` | Logging in with a key file instead of a password |
| `invalid user` | `sshd` writes this before the name when the account does not exist |
| `src_ip` | Source IP: the address the login came from |
| Outcome | Whether the login worked: `ok` or `fail` |
| Regular expression (regex) | A pattern that describes text. Python's `re` module uses them. |
| Log injection | An attacker puts fake log text inside a field they control, such as the username |
| Nested | A dictionary inside a dictionary. `actor.alternateId` means the key `alternateId` inside `actor`. |
| `ValueError` | Python's error for "this value makes no sense". You raise it yourself with `raise`. |
| Base64 | A way to write any data using only letters, digits, `+`, `/` and `=` |
| UTF-16LE | The way PowerShell stores text as bytes before it applies Base64. Python calls it `utf-16-le`. |
| Flag | An option in a command that begins with `-`, such as `-enc` |
| `iwr` | PowerShell's short name for `Invoke-WebRequest`, which downloads from the web |
| Hidden window | A PowerShell option that stops the user from seeing the window |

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

## Function by function

### `parse_sshd`

**Job:** Read one login line from an SSH server and pull out who, from where, how, and whether it worked.

**You get:**

- `line`: one line of text. It should handle these three shapes:

```text
Jan  5 10:00:01 web-01 sshd[812]: Failed password for dana from 203.0.113.50 port 52144 ssh2
Jan  5 10:00:03 web-01 sshd[812]: Failed password for invalid user admin from 203.0.113.50 port 52146 ssh2
Jan  5 10:02:11 web-01 sshd[830]: Accepted publickey for lee from 192.0.2.10 port 40022 ssh2: ED25519 SHA256:abc
```

**You return:** a dictionary with exactly the keys below, or `None` for any other line.

| Key | Type | Where it comes from |
|---|---|---|
| `time` | text | the start of the line, copied exactly: `"Jan  5 10:00:01"` |
| `host` | text | the word after the time: `"web-01"` |
| `user` | text | the name after `for`, without the words `invalid user` |
| `src_ip` | text | the address after the **last** `from` |
| `port` | `int` | the number after the **last** `port` |
| `method` | text | `"password"` or `"publickey"`, the word before `for` |
| `outcome` | text | `"fail"` for `Failed`, `"ok"` for `Accepted` |

**Rules:**

1. The program name must be `sshd`. The same message from another program, such as `cron[1]`, gives `None`.
2. The message must begin with `Failed` or `Accepted`, then `password` or `publickey`. Other `sshd` messages,
   such as `Connection closed by ...`, give `None`.
3. The words `invalid user ` before the name are optional and are not part of `user`.
4. The line ends with `ssh2`. After `ssh2` there may be a colon and extra text, which you ignore.
5. A username can contain spaces and even fake log text. Only the final `from ... port ...` of the login
   message is real. Everything before it belongs to the username.
6. Keep the username's upper and lower case as it is. `normalise` changes it later.

**Examples:**

```python
bad_user = "Jan  5 10:00:03 web-01 sshd[812]: Failed password for invalid user admin from 203.0.113.50 port 52146 ssh2"
key_login = "Jan  5 10:02:11 web-01 sshd[830]: Accepted publickey for lee from 192.0.2.10 port 40022 ssh2: ED25519 SHA256:abc"
injected = "Jan  5 10:00:01 web-01 sshd[812]: Failed password for invalid user x from 1.1.1.1 port 22 ssh2 from 203.0.113.50 port 52144 ssh2"
closed = "Jan  5 10:00:01 web-01 sshd[812]: Connection closed by 203.0.113.50 port 1"
other = "Jan  5 10:00:01 web-01 cron[1]: Failed password for dana from 203.0.113.50 port 52144 ssh2"
```

| Call | Result |
|---|---|
| `parse_sshd(bad_user)["user"]` | `"admin"` |
| `parse_sshd(key_login)` | `{"time": "Jan  5 10:02:11", "host": "web-01", "user": "lee", "src_ip": "192.0.2.10", "port": 40022, "method": "publickey", "outcome": "ok"}` |
| `parse_sshd(injected)["src_ip"]` | `"203.0.113.50"` |
| `parse_sshd(injected)["user"]` | `"x from 1.1.1.1 port 22 ssh2"` |
| `parse_sshd(closed)` | `None` |
| `parse_sshd(other)` | `None` |

**Watch out:**

- There are two spaces in `Jan  5`. Days with one digit are padded. Keep both spaces in `time`.
- `port` is a number, not text.
- If you believe the first `from`, you may block an innocent address. See "Log injection" in notes.md.

### `normalise`

**Job:** Translate a record from one of three systems into the same six fields, like translating three
languages into one.

**You get:**

- `source`: text, one of `"okta"`, `"aws"` or `"sshd"`
- `record`: a dictionary from that source. `okta` in "Your data" is one. For `sshd` it is the dictionary that
  `parse_sshd` returns.

**You return:** a dictionary that **always** has exactly these six keys:

| Key | From `okta` | From `aws` | From `sshd` |
|---|---|---|---|
| `time` | `published` | `eventTime` | `time` |
| `source` | the text `"okta"` | the text `"aws"` | the text `"sshd"` |
| `user` | `actor.alternateId` | `userIdentity.userName` | `user` |
| `src_ip` | `client.ipAddress` | `sourceIPAddress` | `src_ip` |
| `action` | always `"login"` | always `"login"` | always `"login"` |
| `outcome` | `"ok"` when `outcome.result` is `"SUCCESS"` | `"ok"` when `responseElements.ConsoleLogin` is `"Success"` | `"ok"` when `outcome` is `"ok"` |

**Rules:**

1. Copy `time` and `src_ip` without changing them.
2. `user` is lower case.
3. If `time`, `user` or `src_ip` is missing, its value is `None`. The key is still there.
4. `outcome` is `"fail"` in every case where it is not `"ok"`. That includes a **missing** outcome. It is
   never `None`.
5. Any part of a nested path may be missing or `None`. For example, `actor` can be missing, or be `None`.
   Neither may crash the function.
6. Any other `source` raises `ValueError`. Do not return `None` for it.

**Examples:**

```python
aws = {
    "eventTime": "2026-01-05T10:00:00Z",
    "userIdentity": {"userName": "Lee"},
    "sourceIPAddress": "192.0.2.10",
    "responseElements": {"ConsoleLogin": "Success"},
}
```

| Call | Result |
|---|---|
| `normalise("aws", aws)` | `{"time": "2026-01-05T10:00:00Z", "source": "aws", "user": "lee", "src_ip": "192.0.2.10", "action": "login", "outcome": "ok"}` |
| `normalise("okta", {**okta, "outcome": {"result": "FAILURE"}})["outcome"]` | `"fail"` |
| `normalise("okta", {"actor": None})` | `{"time": None, "source": "okta", "user": None, "src_ip": None, "action": "login", "outcome": "fail"}` |
| `normalise("sshd", parse_sshd(line))` | `{"time": "Jan  5 10:00:01", "source": "sshd", "user": "dana", "src_ip": "203.0.113.50", "action": "login", "outcome": "fail"}` |
| `normalise("fax", {})` | raises `ValueError` |

`{**okta, "outcome": ...}` means a copy of `okta` with `outcome` changed.

**Watch out:**

- `None` has no lower case. A missing user must not crash.
- The success words differ: `SUCCESS` for Okta, `Success` for AWS. They must match exactly.
- `host`, `port` and `method` from `parse_sshd` do not appear in the result.

### `decode_powershell`

**Job:** Find the encoded part of a PowerShell command and turn it back into readable text.

**You get:**

- `command`: one command as text, such as `"powershell -enc dwBoAG8AYQBtAGkA"`

**You return:** the decoded text (`str`). Return `None` when nothing is encoded, or when it cannot be decoded.

**Rules:**

1. The encoded text is the word that follows an encoding flag, after a space.
2. These count as encoding flags:
   - `-EncodedCommand`
   - any shortening made by cutting letters off the end, such as `-e`, `-en`, `-enc` or `-enco`
   - the special short name `-ec`
3. Upper and lower case in the flag do not matter. `-ENCO` works.
4. Other flags do not count, even when they begin with `e`. `-ep` means ExecutionPolicy.
5. Other flags, such as `-nop`, may come before the encoding flag.
6. The word after the flag must be valid Base64, and the bytes must be valid UTF-16LE text. If not, return
   `None`.

**Examples:** `dwBoAG8AYQBtAGkA` is `whoami` in encoded form.

| Call | Result |
|---|---|
| `decode_powershell("powershell.exe -nop -enc dwBoAG8AYQBtAGkA")` | `"whoami"` |
| `decode_powershell("powershell.exe -ENCO dwBoAG8AYQBtAGkA")` | `"whoami"` |
| `decode_powershell("powershell.exe -ec dwBoAG8AYQBtAGkA")` | `"whoami"` |
| `decode_powershell("powershell -ep bypass -File a.ps1")` | `None` |
| `decode_powershell("powershell -enc abc")` | `None` |
| `decode_powershell("powershell Get-Date")` | `None` |

**Watch out:**

- `-ec` is not a shortening of `EncodedCommand`, because the second letter there is `n`. It needs its own check.
- The case of the flag does not matter, but the case of the Base64 text does. Do not change it.
- Bad Base64 and bad UTF-16LE cause two different errors in Python. Neither may crash the function.

### `suspicious_command`

**Job:** List the reasons why a command looks bad, even when they are hidden inside the encoded part.

**You get:**

- `command`: one command as text, such as `"powershell -w hidden iwr http://x"`

**You return:** a sorted list of reasons. The only possible reasons are `"download"`, `"encoded"` and
`"hidden"`. Each appears at most once. Return `[]` when nothing is found.

**Rules:**

1. `"encoded"`: `decode_powershell` found something in the command.
2. `"download"`: the text contains `DownloadString`, `DownloadFile`, `Invoke-WebRequest`, or `iwr` as a
   whole word. A whole word means that `iwr` inside a longer word does not count.
3. `"hidden"`: the text has the flag `-WindowStyle` followed by a space and `hidden`. Any shortening of the
   flag made by cutting letters off the end counts, down to `-w`.
4. Check rules 2 and 3 on the visible command **and** on the decoded text. A match in either one is enough.
5. Upper and lower case never matter in rules 2 and 3.

**Examples:** `SQBXAFIAIABoAHQAdABwADoALwAvAHgA` is `IWR http://x` in encoded form.

| Call | Result |
|---|---|
| `suspicious_command("powershell Get-Date")` | `[]` |
| `suspicious_command("powershell (new-object net.webclient).downloadstring('http://x')")` | `["download"]` |
| `suspicious_command("powershell -WindowStyle Hidden Get-Date")` | `["hidden"]` |
| `suspicious_command("powershell -enc dwBoAG8AYQBtAGkA")` | `["encoded"]` |
| `suspicious_command("powershell -W Hidden -e SQBXAFIAIABoAHQAdABwADoALwAvAHgA")` | `["download", "encoded", "hidden"]` |
| `suspicious_command("powershell Get-Item myiwrfile.txt")` | `[]` |

**Watch out:**

- `decode_powershell` returns `None` for most commands. There is no decoded text to search then.
- The word `hidden` alone is not enough. It must follow the window flag.

This builds on `decode_powershell`, so finish that one first.

## Order of work

1. `normalise`: only dictionaries, as in level 3. It needs no regex.
2. `parse_sshd`: your first regex. Get the first line shape working, then add the others.
3. `decode_powershell`: find the flag first, then decode.
4. `suspicious_command`: uses `decode_powershell`.

## Write-up

- How would an attacker rewrite `DownloadString` so that your text match fails? What data would still show it?
- Syslog lines like these have no year and no timezone. What can go wrong?
