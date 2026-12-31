# Level 8: APIs and Slack webhooks

An alert is more useful if it already says whether the IP is known to be bad, and if it arrives where
people see it. For that, your program must talk to other programs.

An **API** is a service that programs talk to. Usually they do it over the web, with a language called
**HTTP**. You send a **request**, and the server sends back a **response**.

**Install once:** `python3 -m pip install --user requests "urllib3<2"`

## Words you need

| Word | Meaning |
|---|---|
| GET / POST | Ask for something / send something |
| Parameter | A value at the end of the web address, such as `?ip=203.0.113.50` |
| Header | Extra information sent with a request, such as the token |
| Token | A secret that proves who you are |
| Status code | The number that a server answers with. 200 means OK |
| Timeout | How many seconds to wait before giving up |
| Webhook | A secret web address. What you post to it appears in a Slack channel |
| Verdict | The service's answer: is this IP bad? |
| Enrich | Add useful facts to an alert, such as the verdict |

## A GET request

This is the normal form. The address is made up, so this one is only for reading:

```
response = requests.get(
    "https://intel.example/ip",
    params={"ip": "203.0.113.50"},
    headers={"Authorization": f"Bearer {token}"},
    timeout=5,
)
print(response.status_code)     # a number, such as 200
print(response.json())          # the answer as a dictionary
```

`response.json()` turns the JSON text of the answer into Python data, like `json.loads` in level 6.

Without `timeout`, `requests` can wait forever, and your whole program hangs.

You can build a request without sending it, to see what `requests` makes of your values:

```python
import requests

request = requests.Request("GET", "https://intel.example/ip", params={"ip": "203.0.113.50"},
                           headers={"Authorization": "Bearer t0k"}).prepare()
print(request.url)                         # https://intel.example/ip?ip=203.0.113.50
print(request.headers["Authorization"])    # Bearer t0k
```

`Bearer` is a fixed word, followed by one space and the token.

## Status codes

| Status | Meaning | What to do |
|---|---|---|
| 200 | OK | Use the data |
| 400 / 404 | Bad request / not found | Fix the request, don't retry |
| 401 / 403 | Not logged in / not allowed | Check the token, don't retry |
| 429 | Too many requests | Wait, then retry. The `Retry-After` header may say how long |
| 500 to 599 | The server has a problem | Wait, then retry a few times |

A bad status is **not** an error in Python. `requests.get` returns normally, and you must look at
`response.status_code` yourself.

## When there is no answer

If the server can't be reached or is too slow, `requests` raises an error. `requests.RequestException` covers
all of these errors, so you need only one `except`:

```python
import requests

try:
    response = requests.get("http://127.0.0.1:1", timeout=5)    # nothing is running there
    print("got status", response.status_code)
except requests.RequestException:
    print("no connection")                 # no connection
```

After an error, `response` has no value. Don't use it in or after the `except` part.

**An enrichment failure must never lose the alert.** Send it anyway and mark the intel "unknown".
"Unknown" is not the same as "clean", so say which one it is.

## Try again

A `for` loop limits the number of tries, and `time.sleep` waits. This example uses a list of status codes in place of
a real server:

```python
import time

answers = [500, 500, 200]
for attempt in range(3):
    if attempt > 0:
        time.sleep(0.1)                    # wait, but not before the first try
    if answers[attempt] == 200:
        break                              # it worked, so leave the loop
print("tries:", attempt + 1)               # tries: 3
```

Inside a function, `return` also leaves the loop. `continue` jumps to the next round at once.

In real programs, wait longer each time (1s, 2s, 4s). This is called **exponential backoff**.
Be careful with repeating a POST: if the first one did arrive, you post twice.

## Slack incoming webhook

Send JSON to the webhook, and the text appears in the channel. `json=` turns a dictionary into JSON for you:

```python
import requests

request = requests.Request("POST", "https://hooks.example/abc", json={"text": "Hi"}).prepare()
print(request.body.decode())               # {"text": "Hi"}
```

To really send it, use `requests.post` with the address, `json=` and a `timeout`. It returns a response with a
status code, like `requests.get`.

Anyone who has the URL can post to your channel, so treat it like a password.

## Escaping

Slack gives `&`, `<` and `>` a special meaning. **Escaping** means writing such a character in another way, so that
it is only shown. `&` becomes `&amp;`, `<` becomes `&lt;` and `>` becomes `&gt;`.
Without that, an attacker who chooses a username could add links, or notify everybody with `<!channel>`.

`replace` returns a new text, and you can use it several times. The order matters:

```python
print("x < y".replace("<", "&lt;"))        # x &lt; y
print("&lt;".replace("&", "&amp;"))        # &amp;lt;
```

The second line shows the trap: an `&` that you added yourself was changed again. So replace `&` first.

## Reading a value that may be missing

`.get(key, default)` gives the default if the key isn't there:

```python
print({}.get("verdict", "unknown"))        # unknown
```

## Secrets

Never put tokens in code or in git. Read them from the environment, which is a set of values that the computer
gives to your program when it starts:

```python
import os

token = os.environ.get("INTEL_TOKEN", "")
print(type(token))                         # <class 'str'>
```

## What you send out matters

If you look up internal addresses or full user details in an outside service, you leak data. Check first, and send only
what is needed.

An internal address is easy to recognise with `ipaddress`:

```python
import ipaddress

network = ipaddress.ip_network("10.0.0.0/8")            # all addresses that start with 10.
print(ipaddress.ip_address("10.1.2.3") in network)      # True
print(ipaddress.ip_address("203.0.113.50") in network)  # False
print(ipaddress.ip_address("203.0.113.50").is_private)  # True
```

**Trap:** the last line is `True` although this address isn't from your network. Python counts addresses that are
reserved for documentation as private. The problems therefore list the internal networks themselves.

## Check yourself

Answers are in `solutions/answers.md`.

### Q1: the threat-intel API times out while enriching an alert. Best behaviour?

- A) Send the alert, with its intel marked unknown
- B) Drop the alert, as it cannot be judged now
- C) Send the alert, with its intel marked clean
- D) Hold the alert, until the API answers again

### Q2: which response is most worth retrying after a wait?

- A) 401, as the login may work the next time
- B) 404, as the record may appear a bit later
- C) 429, as the server asked you to slow down
- D) 400, as the request may be read correctly

### Q3: where should the Slack webhook URL live?

- A) In the code, as webhooks can only post text
- B) In the README, so that the team can find it
- C) In a private git repo, as access is limited
- D) In a secret store, read when the job starts

### Q4: write it

Write out the `requests.post` call that sends "Test alert" to `webhook_url`.

## Interview questions

Answer these out loud after solving the problems.

- The intel API is down for an hour. What does the on-call analyst see?
- 5,000 alerts arrive in a minute. What breaks first, and how do you protect it?
- To use a real Slack webhook later, where would you keep its URL?
