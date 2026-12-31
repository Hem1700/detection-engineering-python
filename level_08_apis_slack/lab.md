# Lab 8: enrich an alert and post it to Slack

## The goal

An alert is more useful if it already says whether the IP is known to be bad, and if it arrives where people see it.
You will ask a **threat intelligence** service about an IP, build a message, and post it to Slack. The hard part is
what happens when the service is slow or down: the alert must still go out.

First run `python3 -m pip install --user requests "urllib3<2"`, once. Then complete `lab.py` and run
`python3 check.py 8`. The checker starts a small fake server **on your own machine** that plays both services. Nothing
goes to the internet.

## Words you need

| Word | Meaning |
|---|---|
| API | A service that programs talk to over the web |
| GET / POST | Ask for something / send something |
| Status code | The number a server answers with. 200 means OK |
| 404 | Not found. Asking again won't help |
| 429 | Too many requests. Wait, then ask again |
| 500 and above | The server has a problem. It may work a moment later |
| Token | A secret that proves who you are |
| Header | Extra information sent with a request, such as the token |
| Webhook | A secret web address. What you post to it appears in a Slack channel |
| Timeout | How many seconds to wait before giving up |
| Verdict | The service's answer: is this IP bad? |

## Function by function

### 1. `escape_slack(text)`
- **Job:** make text safe for Slack. An attacker could choose a username like `<!channel>` to alert everybody.
- **You return:** the text with `&` changed to `&amp;`, `<` to `&lt;` and `>` to `&gt;`. Change `&` first, or you'll
  damage the other two.

### 2. `build_message(alert, intel)`
- **Job:** write the one-line message.
- **You get:** an alert, and the answer from `lookup_ip`, such as `{"verdict": "malicious"}`.
- **You return:** text in exactly this form:
  `[HIGH] brute_force: dana from 203.0.113.50 (intel: malicious)`
- It is made of: the severity in capital letters, the rule, the user (made safe with `escape_slack`), the IP, and the
  verdict.

### 3. `post_slack(webhook_url, text)`
- **Job:** send the message.
- **You return:** `True` if the server answers with status 200. `False` for any other status, and `False` if the
  connection fails. Never crash, and try only once.
- **Send:** a POST with the JSON `{"text": text}` and a timeout.

### 4. `lookup_ip(base_url, ip, token)`
- **Job:** ask the service about one IP.
- **You get:** the start of the web address, such as `"http://127.0.0.1:5000"`, the IP, and the secret token.
- **You return:** always a dictionary. Never crash because the service failed.
- **Send:** a GET to `base_url` followed by `/ip`, with the parameter `ip`, the header `Authorization` with the value
  `Bearer ` plus the token, and a timeout.

| What happens | What to do |
|---|---|
| The IP is internal (use the provided `is_internal`) | Return `{"verdict": "internal"}`. Send **no** request |
| Status 200 | Return the JSON from the answer |
| Status 429, or 500 and above, or no connection | Wait 0.1 seconds and try **once** more |
| The second try fails too | Return `{"verdict": "unknown"}` |
| Any other status, such as 404 | Return `{"verdict": "unknown"}` at once, without a second try |

### 5. `handle_alert(alert, base_url, token, webhook_url)`
- **Job:** do the whole thing for one alert, using the functions above: look up the alert's `src_ip`, build the
  message, post it.
- **You return:** whatever `post_slack` returned. If the lookup service is down, the message still goes out, with
  "unknown" as the verdict.

## Your data

An **alert** is what your rule raised. **intel** is what the lookup API answered:

```python
alert = {"severity": "high", "rule": "brute_force", "user": "dana", "src_ip": "203.0.113.50"}
intel = {"verdict": "malicious"}
```

What your functions should return for this data:

```python
is_internal("10.1.2.3")   # True
escape_slack("<!channel> a&b")   # "&lt;!channel&gt; a&amp;b"
build_message(alert, intel)   # "[HIGH] brute_force: dana from 203.0.113.50 (intel: malicious)"
```

- `base_url` is text such as `"http://127.0.0.1:5000"`. `token` is text such as `"t0k"`. The checker supplies both.
- `lookup_ip(base_url, "203.0.113.50", token)` returns a dictionary such as `{"verdict": "malicious"}`.
- `post_slack(webhook_url, "hello")` returns `True` or `False`.

## Write-up

- The intel API is down for an hour. What does the on-call analyst see?
- 5,000 alerts arrive in a minute. What breaks first, and how do you protect it?
- To use a real Slack webhook later, where would you keep its URL?
