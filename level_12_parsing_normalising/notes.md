# Level 12: Regex, hostile logs and one common schema

Not every log is JSON. You also have to assume that an attacker controls part of what you parse. To **parse**
means to read text and pull out the useful parts.

## Regular expressions

A regular expression (regex) is a pattern that describes text. Python's `re` module uses them.

| Piece | Matches |
|---|---|
| `\d` | one digit |
| `\d+` | one or more digits |
| `\w` | one letter, digit or `_` |
| `\s+` | one or more spaces |
| `\S+` | one or more characters that aren't spaces |
| `\d{2}` | exactly 2 digits |
| `[\d:]` | one character that is a digit or a colon |
| `cat\|dog` | `cat` or `dog` (outside a table, write a plain vertical bar) |
| `.*` | anything, as **much** as possible (greedy) |
| `.*?` | anything, as **little** as possible (lazy) |
| `^` / `$` | start / end of the text |
| `( ... )` | capture this part, so that you can read it later |
| `(?P<name>...)` | capture this part under a name |
| `(?:...)?` | an optional group that isn't captured |

Start with `re.search`, which looks for the pattern anywhere in the text. It returns a match, or `None`.
`group(1)` is what the first pair of round brackets captured. It is always text.

```python
import re

match = re.search(r"room (\d+)", "meet in room 42 at noon")
print(match.group(1))                    # 42
print(type(match.group(1)))              # <class 'str'>
print(int(match.group(1)) + 1)           # 43
print(re.search(r"room (\d+)", "no number"))   # None
print(re.search(r"room (\d+)$", "meet in room 42 at noon"))   # None
```

The last one is `None` because `$` says that the text must end right after the number.
The `r` before the quotes stops Python from treating `\` specially. Always handle `None`, or `.group` crashes.

`match` is like `search`, but the pattern must fit from the start of the text. `re.compile` stores a pattern.

```python
import re

pattern = re.compile(r"^user=(?P<user>\S+) port=(?P<port>\d+)$")
match = pattern.match("user=dana port=22")
print(match.group("user"), int(match.group("port")))   # dana 22
print(match["user"])                                   # dana
print(pattern.match("something else"))                 # None
```

## Special characters

`[`, `]`, `(`, `)`, `.`, `*`, `+`, `?`, `|`, `$` and `^` have a special meaning in a pattern. Put a `\` in
front when you mean the character itself.

```python
import re

print(re.search(r"item\[(\d+)\]", "item[3]").group(1))   # 3
print(re.search(r"item[(\d+)]", "item[3]"))              # None
```

## Greedy and lazy

```python
import re

text = "a-b-c"
print(re.search(r"(.*)-", text).group(1))    # a-b
print(re.search(r"(.*?)-", text).group(1))   # a
```

Greedy runs to the **last** `-`. Lazy stops at the first one.

## Building a long pattern

Don't write a long pattern in one go. Start with the first part, run it, then add the next part.
`(?:...)?` skips a part that is only sometimes there, and `|` gives a choice.

```python
import re

start = r"^(?P<day>\w{3}) (?P<clock>[\d:]{5}) "
rest = r"(?P<what>opened|closed) door (?:number )?(?P<door>\d+)(?:, .*)?$"
print(re.match(start, "Mon 09:15 opened door 7")["clock"])                # 09:15
print(re.match(start + rest, "Mon 09:15 opened door 7")["door"])          # 7
print(re.match(start + rest, "Tue 18:02 closed door number 7, loudly")["door"])   # 7
print(re.match(start + rest, "Tue 18:02 painted door 7"))                 # None
```

Two strings joined with `+` make one longer pattern. If a pattern gives `None`, cut it shorter until it
matches. The part you cut last is the wrong one.

Some logs pad a day with one digit, as in `Jan  5` with two spaces. `\s+` matches one space or two.

## Log injection

An SSH username can contain spaces. Suppose an attacker logs in with this username:

    x from 1.1.1.1 port 22 ssh2

The log line now holds **two** "from ... port ..." parts. A careless pattern records the fake IP, and you
block an innocent address. Defend by anchoring to the end of the line with `$`, so that only the real final
part can match.

## Looking inside nested dictionaries

**Nested** means a dictionary inside a dictionary. The outer key can be missing, or its value can be `None`,
and `None` has no `.get`.

```python
order = {"id": 7, "buyer": {"name": "Lee"}, "shop": None}
print(order.get("buyer").get("name"))        # Lee
print(order.get("shop"))                     # None
print(isinstance(order.get("shop"), dict))   # False
print(isinstance(order.get("buyer"), dict))  # True
```

`order.get("shop").get("name")` would crash. Check with `isinstance` before you go one level deeper.

## Normalising

A **schema** is an agreed list of field names. Okta says `actor.alternateId`, AWS says
`userIdentity.userName`. If every rule must know every format, you write each rule many times. Map each source
to one **common schema** once, and rules stay simple. OCSF and Elastic Common Schema are public examples.

Always return the same keys, even when a value is missing. `x if test else y` chooses between two values:

```python
name = None
print({"name": name.upper() if name else None})   # {'name': None}
name = "lee"
print({"name": name.upper() if name else None})   # {'name': 'LEE'}
```

## Raising an error yourself

Decide what happens to unknown input. Raising an error for an unknown **source** is right, because it is a
configuration mistake. One odd **record** should be counted and set aside.

```python
def wheels(vehicle):
    if vehicle == "car":
        return 4
    raise ValueError(f"unknown vehicle: {vehicle}")

print(wheels("car"))                     # 4
try:
    wheels("boat")
except ValueError as error:
    print(error)                         # unknown vehicle: boat
```

## Base64

Computers store text as bytes. An **encoding** such as UTF-16LE says which bytes stand for which letter.
**Base64** then writes bytes using only letters, digits, `+`, `/` and `=`. It isn't encryption, because
anybody can decode it.

```python
import base64

data = "hi".encode("utf-16-le")
print(data)                                             # b'h\x00i\x00'
encoded = base64.b64encode(data).decode()
print(encoded)                                          # aABpAA==
print(base64.b64decode(encoded))                        # b'h\x00i\x00'
print(b"h\x00i\x00".decode("utf-16-le"))                # hi
```

Each step can fail. Both errors are kinds of `ValueError`, so one `except ValueError` catches both.

```python
import base64
import binascii

print(issubclass(binascii.Error, ValueError))           # True
print(issubclass(UnicodeDecodeError, ValueError))       # True
print(base64.b64decode("aA!BpAA=="))                    # b'h\x00i\x00'
try:
    base64.b64decode("aA!BpAA==", validate=True)
except ValueError:
    print("not valid Base64")                           # not valid Base64
```

**Trap:** without `validate=True`, Python silently skips characters such as `!`.

## Encoded PowerShell

PowerShell is the Windows command tool. `powershell -enc <text>` runs a Base64 command encoded as UTF-16LE.
PowerShell accepts any clear shortening, so `-e`, `-enc` and `-EncodedCommand` all work. A rule that looks
only for `-enc` followed by a space misses the others.

## Short forms

To accept every shortening of a word, ask whether the **full** word begins with what the person typed.
Watch out for empty text, because every text begins with it.

```python
full = "verbose"
print(full.startswith("verb"))           # True
print(full.startswith("vx"))             # False
print(full.startswith(""))               # True
print("-Verb"[1:].lower())               # verb
```

## Words that come in pairs

`split()` cuts a text into words. `zip(words, words[1:])` gives each word together with the next one.

```python
words = "copy -to disk".split()
print(words)                             # ['copy', '-to', 'disk']
print(list(zip(words, words[1:])))       # [('copy', '-to'), ('-to', 'disk')]
```

## Whole words

`\b` is the edge of a word. `re.IGNORECASE` ignores upper and lower case.

```python
import re

print(bool(re.search(r"\bcat\b", "the cat sat")))                  # True
print(bool(re.search(r"\bcat\b", "concatenate")))                  # False
print(bool(re.search(r"\bcat\b|dog", "Hotdog CAT", re.IGNORECASE)))   # True
```

## Check yourself

Answers are in `solutions/answers_advanced.md`.

### Q1: `re.search(r"from (.*) port", "from a port 1 from b port 2").group(1)` gives?

- A) `a`, as the search stops at the first match
- B) `b`, as the search begins from the far end
- C) `a port 1 from b`, as `.*` takes all it can
- D) `None`, as the text has two possible matches

### Q2: 2% of a source's records stop parsing after a vendor update. Best first response?

- A) Set them aside, alert the team and replay them later
- B) Skip them, as 98% coverage is still very strong
- C) Stop the pipeline until the parser is corrected
- D) Loosen the parser until every record gets through

### Q3: why normalise before running rules instead of inside each rule?

- A) It makes every rule run faster on large volumes
- B) It lets one rule cover sources added later on
- C) It means that raw logs no longer need storing
- D) It removes false positives caused by bad fields

## Interview questions

Answer these after solving the problems. `solutions/answers_advanced.md` has notes on them.

- How would an attacker rewrite `DownloadString` so that your text match fails? What data would still show it?
- Syslog lines like these have no year and no timezone. What can go wrong?

### Q4: write it

Write a pattern that captures the IP and the status from `10.0.0.5 - GET /admin 403`. What would an attacker
put in the path to confuse it?
