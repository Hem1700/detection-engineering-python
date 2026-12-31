# Level 8: APIs and Slack webhooks

An **API** lets programs talk to each other, usually over HTTP. You use them to enrich alerts
(who owns this IP?), open tickets and post to Slack.

**Install once:** `python3 -m pip install --user requests "urllib3<2"`

## A safe GET request

    import requests

    response = requests.get(
        "https://intel.example.com/ip",
        params={"ip": "203.0.113.50"},                # becomes ?ip=203.0.113.50
        headers={"Authorization": f"Bearer {token}"}, # proves who you are
        timeout=5,                                    # seconds; always set this
    )
    response.raise_for_status()                       # raises an error on 4xx / 5xx
    data = response.json()                            # JSON text -> dict

Without `timeout`, `requests` can wait forever and your whole pipeline hangs.

| Status | Meaning | What to do |
|---|---|---|
| 200 | OK | use the data |
| 400 / 404 | bad request / not found | fix the request, don't retry |
| 401 / 403 | not logged in / not allowed | check the token, don't retry |
| 429 | too many requests | wait (see the `Retry-After` header), then retry |
| 500 to 599 | server problem | wait, then retry a few times |

## When it fails

Catch `requests.RequestException`, which covers timeouts and connection errors.

**An enrichment failure must never lose the alert.** Send it anyway and mark the
enrichment "unknown". "Unknown" is also not the same as "clean", so say which one it is.

Between retries wait longer each time (1s, 2s, 4s), which is called **exponential backoff**.
Be careful retrying a POST: if the first one did arrive, you may post twice.

## Slack incoming webhook

A webhook is a secret URL. Send it JSON and the text appears in a channel.

    requests.post(webhook_url, json={"text": "Alert: ..."}, timeout=5)

Anyone holding the URL can post, so treat it like a password. Slack also needs three
characters escaped: `&` to `&amp;`, `<` to `&lt;` and `>` to `&gt;`. Replace `&` first.
Without that, an attacker who controls a username could inject links or an `<!channel>` ping.

## Secrets

Never put tokens in code or in git. Read them from the environment:

```python
import os
token = os.environ.get("INTEL_TOKEN", "")
print(type(token))                       # <class 'str'>
```

## What you send out matters

Looking up internal addresses or full user details in a third-party service leaks data. Check
first, and send only what is needed.

**Trap:** `ipaddress.ip_address("203.0.113.50").is_private` is `True`, because Python counts
documentation ranges as private. The lab therefore lists the internal ranges itself.
