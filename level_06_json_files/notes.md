# Level 6: JSON and files

**JSON** is the text format most logs and APIs use. It looks almost like Python.

| JSON | Python |
|---|---|
| `{"a": 1}` | dict |
| `[1, 2]` | list |
| `true` / `false` | `True` / `False` |
| `null` | `None` |

## Text to Python and back

```python
import json

raw = '{"user": "dana", "mfa": false, "ip": null}'
event = json.loads(raw)
print(event["mfa"], event["ip"])         # False None
print(json.dumps({"alert": True}))       # {"alert": true}
```

`loads` and `dumps` work with **s**trings. `load` and `dump` work with files.
`import` makes a library available; put imports at the top of the file.

## Files

`with` closes the file for you, even after an error.

```python
import tempfile
from pathlib import Path

path = Path(tempfile.mkdtemp()) / "events.jsonl"
with open(path, "w") as f:               # "w" replaces the file, "a" adds to it
    f.write('{"user": "dana"}\n')
    f.write('not json\n')
    f.write('{"user": "lee"}\n')
```

## JSON Lines and broken records

Log files often hold one JSON object per line (**JSONL**). Read them line by line so a
huge file never has to fit in memory, and expect broken lines.

```python
events = []
bad = 0
with open(path) as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            bad += 1
print(len(events), bad)                  # 2 1
```

Always count the bad lines. If they jump, your detection is going blind.

## Times

```python
from datetime import datetime, timedelta

start = datetime.fromisoformat("2026-01-05T10:00:00Z".replace("Z", "+00:00"))
end = datetime.fromisoformat("2026-01-05T10:07:00+00:00")
print(end - start <= timedelta(minutes=10))        # True
```

Python before 3.11 can't read a final `Z` (meaning UTC), so the `replace` is needed on yours.

## CloudTrail in one minute

**AWS CloudTrail** records API calls in an AWS account. Useful fields:

- `eventName`: the action, such as `StopLogging`
- `userIdentity`: who did it. IAM users have `userName`; assumed roles often have only `arn`
- `sourceIPAddress`: where from
- `requestParameters`: the details. **It can be null**
- `errorCode`: only there when the call failed, such as `AccessDenied`
