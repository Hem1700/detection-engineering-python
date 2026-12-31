# Level 3: Dictionaries

A **dictionary** (dict) stores **key: value** pairs. You look things up by name, not
position. Nearly every log event and alert you handle in Python is a dict.

```python
alert = {"id": 101, "user": "dana", "severity": "high"}
print(alert["user"])                     # dana
```

## Missing keys

Real logs have missing fields. Square brackets crash with `KeyError`; `.get()` doesn't.

```python
print(alert.get("src_ip"))               # None
print(alert.get("src_ip", "unknown"))    # unknown
print("src_ip" in alert)                 # False
```

Use `[]` when a missing field means something is badly wrong and you want to know.
Use `.get()` when the field is optional. A detection that crashes on one odd event
stops protecting you, so choose on purpose.

## Adding and changing

```python
alert["status"] = "open"
alert["severity"] = "critical"
print(len(alert))                        # 4
```

## Dicts inside dicts

```python
event = {"user": "lee", "geo": {"country": "BR", "city": "Recife"}}
print(event["geo"]["country"])                      # BR
print(event.get("device", {}).get("os", "unknown")) # unknown
```

`event.get("device", {})` returns an empty dict when `device` is missing, so the second
`.get` still works.

**Trap:** if the key exists but its value is `None`, you get `None`, not the default.
Write `(event.get("device") or {}).get("os", "unknown")` to cover both cases.

## Enrichment: a lookup table

```python
assets = {"web-01": {"owner": "platform", "critical": True}}
print(assets.get("web-01", {}).get("owner", "unknown"))   # platform
```

## Copying

```python
copy = dict(alert)
copy["user"] = "changed"
print(alert["user"])                     # dana
```

`copy = alert` doesn't copy; it gives the same dict a second name. `dict(alert)` makes
a new one (dicts nested inside are still shared).
`{**alert, "owner": "it"}` copies and adds a key in one step.

## Keys, values, items

```python
print(list(copy.keys()))                 # ['id', 'user', 'severity', 'status']
```

`.values()` gives the values, and `.items()` gives the pairs. You'll loop over them next.
