# Level 12: Regex, hostile logs and one common schema

Not every log is JSON. You also have to assume an attacker controls part of what you parse.

## Regular expressions

| Piece | Matches |
|---|---|
| `\d+` | one or more digits |
| `\S+` | one or more characters that aren't spaces |
| `.*` | anything, as **much** as possible (greedy) |
| `.*?` | anything, as **little** as possible (lazy) |
| `^` / `$` | start / end of the text |
| `(?P<name>...)` | capture this part under a name |
| `(?:...)?` | an optional group that isn't captured |

```python
import re

pattern = re.compile(r"^user=(?P<user>\S+) port=(?P<port>\d+)$")
match = pattern.match("user=dana port=22")
print(match.group("user"), int(match.group("port")))   # dana 22
print(pattern.match("something else"))                 # None
```

The `r` before the quotes stops Python from treating `\` specially. Always handle `None`, or `.group`
crashes.

## Log injection

An SSH username can contain spaces. Suppose an attacker logs in with this username:

    x from 1.1.1.1 port 22 ssh2

The log line now holds **two** "from ... port ..." parts. A careless pattern records the fake IP, and you
block an innocent address. Defend by anchoring to the end of the line with `$`, so that only the real final
part can match.

## Normalising

Okta says `actor.alternateId`, AWS says `userIdentity.userName`. If every rule must know every format, you
write each rule many times. Map each source to one **common schema** once, and rules stay simple. OCSF and
Elastic Common Schema are public examples.

Decide what happens to unknown input. Raising an error for an unknown **source** is right, because it is a
configuration mistake. One odd **record** should be counted and set aside.

## Encoded PowerShell

`powershell -enc <text>` runs a Base64 command encoded as UTF-16LE. PowerShell accepts any clear shortening,
so `-e`, `-enc` and `-EncodedCommand` all work. A rule that looks only for `-enc` followed by a space misses
the others.

```python
import base64

encoded = base64.b64encode("whoami".encode("utf-16-le")).decode()
print(encoded)                                          # dwBoAG8AYQBtAGkA
print(base64.b64decode(encoded).decode("utf-16-le"))    # whoami
```
