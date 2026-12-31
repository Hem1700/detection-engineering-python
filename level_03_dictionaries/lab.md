# Lab 3: read and enrich an alert

An alert that says "web-01, dana" isn't much help. **Enrichment** adds context, such as who
owns the machine and how important it is, so an analyst can decide quickly.

Replace each `return None` in `lab.py`, then run `python3 check.py 3`.

## Your data

```python
alert = {"id": 1, "user": "dana", "host": "web-01", "geo": {"country": "BR"}}

# assets is a table of all machines. Each key is a host name.
assets = {
    "web-01": {"owner": "platform", "critical": True},
    "lap-9":  {"owner": "it"},
}
```

## Function by function

### `get_user(alert)`
- **Job:** who is this alert about?
- **You return:** the value of `user`, or the text `"unknown"` if that key is missing.

### `get_country(alert)`
- **Job:** which country did it come from? The country is inside the inner dictionary `geo`.
- **You return:** the country, or `"unknown"`. `geo` can be missing, and it can also be `None`.

### `get_owner(alert, assets)`
- **Job:** who owns the machine in this alert? Take the host name from the alert, then find it in `assets`.
- **You return:** the owner, or `"unknown"` if the alert has no host or the host isn't in the table.

### `enrich(alert, assets)`
- **Job:** make a fuller copy of the alert, so an analyst doesn't have to look things up.
- **You return:** a **new** dictionary with everything from the alert plus two keys:
  - `owner`: the same answer as `get_owner`
  - `critical`: the machine's `critical` value from `assets`, or `False` if there isn't one
- The alert you were given must not change.

### `one_line(alert)`
- **Job:** describe the alert in one short line.
- **You return:** text in exactly this form: `[1] dana on web-01`. That is the id in square brackets, the user, the
  word "on" and the host. `id`, `user` and `host` are always there.

```python
get_user({})   # "unknown"
get_country(alert)   # "BR"
get_country({"geo": None})   # "unknown"
get_owner(alert, assets)   # "platform"
get_owner({"host": "nope"}, assets)   # "unknown"
enrich({"host": "lap-9"}, assets)   # {'host': 'lap-9', 'owner': 'it', 'critical': False}
one_line(alert)   # "[1] dana on web-01"
```

## Write-up

- What other lookups would help triage a login alert?
- If the asset table is out of date, what goes wrong?
