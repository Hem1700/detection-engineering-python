"""
Level 8: APIs and Slack

Read notes.md first. Install one library, once:

    python3 -m pip install --user requests "urllib3<2"

Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_08_apis_slack/problems.py       run, and stop at the first unsolved problem
    python3 level_08_apis_slack/problems.py 3     run only problem 3

You will build a small program that asks a service "is this IP bad?" and posts the alert to Slack.

An alert is a dictionary:

    {"severity": "high", "rule": "brute_force", "user": "dana", "src_ip": "203.0.113.50"}

Intel (short for threat intelligence) is what the service knows about an IP. It is a dictionary too:

    {"verdict": "malicious"}

The tests start a small fake server on your own computer. It plays the intel service and Slack.
Nothing goes to the internet. This is how it answers when you ask about an IP:

    203.0.113.50    status 200, {"verdict": "malicious"}
    203.0.113.20    status 200, {"verdict": "clean"}
    203.0.113.29    status 429 the first time, then status 200, {"verdict": "malicious"}
    203.0.113.30    status 500 every time
    203.0.113.44    status 404 every time

    status 200      it worked
    status 404      not found
    status 429      too many requests, slow down
    status 500      the server has a problem

These values are used in many problems:

    base_url      the start of the service's web address, such as "http://127.0.0.1:5000"
    token         a secret text that proves who you are, such as "t0k"
    webhook_url   the secret web address that Slack gives you for one channel
"""
import ipaddress
import sys
import time

# Provided. Do not change.
try:
    import requests
except ModuleNotFoundError:
    print("This level needs the requests library. Install it once with:\n"
          '    python3 -m pip install --user requests "urllib3<2"')
    sys.exit(1)

INTERNAL = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]


# Provided. Do not change.
def is_internal(ip):
    """Return True if ip belongs to the company's own network."""
    address = ipaddress.ip_address(ip)
    return any(address in network for network in INTERNAL)


# =============================================================================
# 1. Make Text Safe for Slack                                             Easy
#
# Slack gives the characters & < > a special meaning. For example, <!channel> notifies everybody
# in the channel. An attacker could choose that as a username.
#
# You are given text.
# Return the same text with & changed to &amp;  and < changed to &lt;  and > changed to &gt;
#
# Example 1
#     Input:   text = "<!channel>"
#     Output:  "&lt;!channel&gt;"
#     Why:     Slack now shows the characters and notifies nobody.
#
# Example 2
#     Input:   text = "a&b"
#     Output:  "a&amp;b"
#     Why:     & is special too.
#
# Good to know
#     - The order matters. Your new text contains & as well. See "Escaping" in notes.md.
# =============================================================================
def escape_slack(text):
    if "&" in text:
        text = text.replace("&" , "&amp;")
    if "<" in text:
        text = text.replace("<" , "&lt;")
    if ">" in text:
        text = text.replace(">" , "&gt;")
    return text


# =============================================================================
# 2. Build the Alert Message                                              Easy
#
# You are given one alert and its intel, both dictionaries.
# Return one line of text in exactly this form:
#
#     [HIGH] brute_force: dana from 203.0.113.50 (intel: malicious)
#
# These are the severity in capital letters, the rule, the user, the src_ip and the verdict.
# Make the user safe with escape_slack from problem 1.
# If intel has no "verdict", write unknown in its place.
#
# Example 1
#     Input:   alert = {"severity": "high", "rule": "brute_force", "user": "dana",
#                       "src_ip": "203.0.113.50"}
#              intel = {"verdict": "malicious"}
#     Output:  "[HIGH] brute_force: dana from 203.0.113.50 (intel: malicious)"
#     Why:     each value from the two dictionaries has its own place in the line.
#
# Example 2
#     Input:   the same alert, but the user is "<!channel>", and intel = {}
#     Output:  "[HIGH] brute_force: &lt;!channel&gt; from 203.0.113.50 (intel: unknown)"
#     Why:     the user is made safe, and there is no verdict.
#
# Good to know
#     - You need your problem 1.
# =============================================================================
def build_message(alert, intel):
    user = escape_slack(alert.get("user"))
    if not intel:
        verdict = "unknown"
    else:
        verdict = intel.get("verdict")
    alert_message = f'[{str(alert.get("severity")).upper()}] {alert.get("rule")}: {user} from {alert.get("src_ip")} (intel: {verdict})'
    return alert_message 
    


# =============================================================================
# 3. Is It Worth Asking Again?                                            Easy
#
# Every answer from a web server has a status code, a number that says how it went.
# After some problems it helps to ask again a moment later. After others it doesn't.
#
# You are given status, a whole number.
# Return True if status is 429, or if it is 500 or higher. Return False for all others.
#
# Example 1
#     Input:   status = 429
#     Output:  True
#     Why:     429 means "too many requests". A moment later it may work.
#
# Example 2
#     Input:   status = 404
#     Output:  False
#     Why:     404 means "not found". Asking again gives the same answer.
# =============================================================================
def should_retry(status):
    if status == 429 or status >= 500:
        return True
    else:
        return False


# =============================================================================
# 4. Ask the Service                                                      Easy
#
# A GET request asks a server for something. This is your first one.
#
# You are given base_url, ip and token, which are all text.
# Send one GET request with these parts:
#     address     base_url followed by /ip
#     parameter   ip, with the IP as its value
#     header      Authorization, with the value "Bearer " followed by the token
#     timeout     any number of seconds, such as 5
# Return the JSON from the answer as a dictionary. In this problem the status is always 200.
#
# Example 1
#     Input:   base_url = "http://127.0.0.1:5000", ip = "203.0.113.50", token = "t0k"
#     Output:  {"verdict": "malicious"}
#     Why:     this is what the service answers for that IP.
#
# Example 2
#     Input:   the same base_url and token, ip = "203.0.113.20"
#     Output:  {"verdict": "clean"}
#     Why:     the service knows this IP, and it is harmless.
#
# Good to know
#     - See "A GET request" in notes.md. The tests also look at what you sent.
#     - The port, here 5000, is different in every run. Always use base_url.
# =============================================================================
def get_intel(base_url, ip, token):
    response = requests.get(
        f"{base_url}/ip",
        params={"ip": ip},
        headers={"Authorization": f"Bearer {token}"},
        timeout=5,
    )
    return response.json()

# =============================================================================
# 5. Survive a Bad Answer                                               Medium
#
# Services break. Your program must not break with them.
#
# You are given base_url, ip and token. Send the same GET request as in problem 4, only once.
# Return a dictionary:
#     status 200                       the JSON from the answer
#     any other status                 {"verdict": "unknown"}
#     no connection to the service     {"verdict": "unknown"}
# Never crash because the service failed.
#
# Example 1
#     Input:   ip = "203.0.113.44"
#     Output:  {"verdict": "unknown"}
#     Why:     the service answers with status 404.
#
# Example 2
#     Input:   base_url = "http://127.0.0.1:1", ip = "203.0.113.50"
#     Output:  {"verdict": "unknown"}
#     Why:     nothing is running at that address, so there is no connection.
#
# Good to know
#     - "Unknown" is not "clean". Never say that an IP is clean because the service was down.
#     - See "When there is no answer" in notes.md.
# =============================================================================
def lookup_once(base_url, ip, token):
    try:
        response = requests.get(
        f"{base_url}/ip",
        params={"ip": ip},
        headers={"Authorization": f"Bearer {token}"},
        timeout=5,
    )
    except requests.RequestException:
        return {"verdict": "unknown"}
    if response.status_code == 200:
        return response.json()
    else:
        return {"verdict": "unknown"}

# =============================================================================
# 6. Try Once More                                                        Hard
#
# You are given base_url, ip and token. Send the same GET request as in problem 4.
# This time, some failures get ONE more try:
#
#     status 200                         return the JSON from the answer
#     status 429, or 500 and higher      wait 0.1 seconds and try once more
#     no connection                      wait 0.1 seconds and try once more
#     any other status, such as 404      return {"verdict": "unknown"}, without a second try
#
# If the second try isn't status 200 either, return {"verdict": "unknown"}.
# So you never send more than two requests.
#
# Example 1
#     Input:   ip = "203.0.113.29"
#     Output:  {"verdict": "malicious"}
#     Why:     the first answer is 429. The second try works.
#
# Example 2
#     Input:   ip = "203.0.113.30"
#     Output:  {"verdict": "unknown"}
#     Why:     both answers are 500. The service got exactly two requests.
#
# Example 3
#     Input:   ip = "203.0.113.44"
#     Output:  {"verdict": "unknown"}
#     Why:     the answer is 404. The service got exactly one request.
#
# Good to know
#     - You may call should_retry from problem 3.
#     - lookup_once hides the status code from you, so calling it isn't enough here.
#     - See "Try again" in notes.md.
# =============================================================================
def lookup_with_retry(base_url, ip, token):
    for attempt in range(2):
        try:
            response = requests.get(
            f"{base_url}/ip",
            params={"ip": ip},
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        except requests.RequestException:
            time.sleep(0.1)
            continue
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 429 or response.status_code >= 500:
            time.sleep(0.1)
        else:
            return {"verdict" : "unknown"}
    return {"verdict" : "unknown"}



# =============================================================================
# 7. Keep Internal Addresses Private                                    Medium
#
# An internal address belongs to your own company network. An outside service knows nothing about
# it, and sending it would tell strangers how your network looks.
#
# You are given base_url, ip and token.
# If ip is internal, return {"verdict": "internal"} and send NO request.
# Otherwise return what lookup_with_retry from problem 6 returns.
#
# Example 1
#     Input:   ip = "10.1.2.3"
#     Output:  {"verdict": "internal"}
#     Why:     10.1.2.3 is internal. The service never hears about it.
#
# Example 2
#     Input:   ip = "203.0.113.50"
#     Output:  {"verdict": "malicious"}
#     Why:     this address is outside, so you ask the service.
#
# Good to know
#     - is_internal(ip) at the top of this file is provided. It returns True or False.
#     - You need your problem 6.
# =============================================================================
def lookup_ip(base_url, ip, token):
    if is_internal(ip):
        return {"verdict": "internal"}
    else:
        return lookup_with_retry(base_url, ip, token)


# =============================================================================
# 8. Post to Slack                                                      Medium
#
# A POST request sends something to a server. A webhook is a secret web address: what you
# post to it appears in a Slack channel.
#
# You are given webhook_url and text.
# Send one POST request to webhook_url with the JSON {"text": text} and a timeout.
# Return True if the status is 200. Return False for any other status.
# Return False if there is no connection. Never crash, and never try a second time.
#
# Example 1
#     Input:   webhook_url = "http://127.0.0.1:5000/slack", text = "hello"
#     Output:  True
#     Why:     Slack answers with status 200 and receives {"text": "hello"}.
#
# Example 2
#     Input:   webhook_url = "http://127.0.0.1:5000/wrong", text = "hello"
#     Output:  False
#     Why:     there is no webhook at that address. The status is 404.
#
# Good to know
#     - Why only one try? If the first message did arrive, a second one would post it twice.
# =============================================================================
def post_slack(webhook_url, text):
    try:
        response = requests.post(
            webhook_url,
            json={"text": text},
            timeout = 5
        )
    except requests.RequestException:
        return False
    if response.status_code == 200:
        return True
    else:
        return False


# =============================================================================
# 9. Handle One Alert                                                     Hard
#
# Now put everything together.
#
# You are given alert, base_url, token and webhook_url.
#     1. Look up the alert's src_ip with lookup_ip.
#     2. Build the message with build_message.
#     3. Post it to webhook_url with post_slack.
# Return what post_slack returned.
# If the intel service is down, the message must still go out, with the verdict unknown.
#
# Example 1
#     Input:   alert = {"severity": "high", "rule": "brute_force", "user": "dana",
#                       "src_ip": "203.0.113.50"}, and both services work
#     Output:  True
#     Why:     Slack receives
#              {"text": "[HIGH] brute_force: dana from 203.0.113.50 (intel: malicious)"}
#
# Example 2
#     Input:   the same alert, but base_url = "http://127.0.0.1:1", where nothing is running
#     Output:  True
#     Why:     Slack still receives the alert, ending with (intel: unknown).
#
# Good to know
#     - You need your problems 1, 2, 6, 7 and 8. This function can be very short.
# =============================================================================
def handle_alert(alert, base_url, token, webhook_url):
    src_ip = alert.get("src_ip")
    intel = lookup_ip(base_url , src_ip, token)
    text = build_message(alert , intel)
    if post_slack(webhook_url, text):
        return True
    else:
        return False
        


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import json
    import os
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from pathlib import Path
    from urllib.parse import parse_qs, urlparse
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1"
    sent = []       # every request that the learner's code tried to send
    received = []   # every request that reached the fake server

    class Fake(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, status, body):
            data = body.encode()
            self.send_response(status)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            url = urlparse(self.path)
            ip = parse_qs(url.query).get("ip", [""])[0]
            tries = 1 + sum(1 for r in received if r["ip"] == ip)
            received.append({"path": url.path, "ip": ip, "time": time.monotonic(),
                             "Authorization": self.headers.get("Authorization")})
            if url.path != "/ip" or ip in ("", "203.0.113.44"):
                self.reply(404, "{}")
            elif ip == "203.0.113.30":
                self.reply(500, "{}")
            elif ip == "203.0.113.29" and tries == 1:
                self.reply(429, "{}")
            else:
                verdict = "clean" if ip == "203.0.113.20" else "malicious"
                self.reply(200, json.dumps({"verdict": verdict}))

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            try:
                data = json.loads(body)
            except ValueError:
                data = None
            received.append({"path": self.path, "ip": None, "json": data})
            if self.path != "/slack":
                self.reply(404, "no_service")
            elif data is None:
                self.reply(400, "invalid_payload")
            else:
                self.reply(200, "ok")

    real_request = requests.Session.request

    def watched_request(self, method, url, **options):
        sent.append({"timeout": options.get("timeout")})
        return real_request(self, method, url, **options)

    requests.Session.request = watched_request
    server = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    hook = base + "/slack"
    dead = "http://127.0.0.1:1"
    BAD, FLAKY, BROKEN, MISSING = "203.0.113.50", "203.0.113.29", "203.0.113.30", "203.0.113.44"
    malicious, unknown, internal = {"verdict": "malicious"}, {"verdict": "unknown"}, {"verdict": "internal"}
    dana = {"severity": "high", "rule": "brute_force", "user": "dana", "src_ip": BAD}

    # The names are looked up while the tests run, so that --solution can replace the functions.
    def answer(name, *inputs):
        sent.clear()
        received.clear()
        return globals()[name](*inputs)

    def after(look, name, *inputs):
        answer(name, *inputs)
        return look()

    def has_timeout():
        return bool(sent) and all(request["timeout"] is not None for request in sent)

    def waited():
        return len(received) == 2 and received[1]["time"] - received[0]["time"] >= 0.09

    def lookup(name, ip, expected, note="", url=base):
        where = "base_url" if url == base else f'"{url}"'
        return Check(f'{name}({where}, "{ip}", "t0k"){note}', lambda: answer(name, url, ip, "t0k"), expected)

    def about(name, ip, question, look, expected, url=base):
        return Check(question, lambda: after(look, name, url, ip, "t0k"), expected)

    def slack_text():
        return [request["json"] for request in received if request["path"] == "/slack"]

    down = ", where nothing is running"
    main([
        ("Make Text Safe for Slack", "escape_slack", [
            (["<!channel>"], "&lt;!channel&gt;"),
            (["a&b"], "a&amp;b"),
            (["<!channel> a&b"], "&lt;!channel&gt; a&amp;b"),
            (["dana"], "dana"),
            (["<<&&>>"], "&lt;&lt;&amp;&amp;&gt;&gt;"),
        ]),
        ("Build the Alert Message", "build_message", [
            ([dana, malicious], "[HIGH] brute_force: dana from 203.0.113.50 (intel: malicious)"),
            ([{**dana, "user": "<!channel>"}, {}],
             "[HIGH] brute_force: &lt;!channel&gt; from 203.0.113.50 (intel: unknown)"),
            ([{"severity": "low", "rule": "scan", "user": "lee", "src_ip": "10.1.2.3"}, internal],
             "[LOW] scan: lee from 10.1.2.3 (intel: internal)"),
        ]),
        ("Is It Worth Asking Again?", "should_retry", [
            ([429], True),
            ([404], False),
            ([500], True),
            ([503], True),
            ([499], False),
            ([430], False),
            ([200], False),
        ]),
        ("Ask the Service", "get_intel", [
            lookup("get_intel", BAD, malicious),
            lookup("get_intel", "203.0.113.20", {"verdict": "clean"}),
            about("get_intel", BAD, "the Authorization header that the service received, with token \"t0k\"",
                  lambda: received[-1]["Authorization"], "Bearer t0k"),
            about("get_intel", BAD, "did your request have a timeout?", has_timeout, True),
        ]),
        ("Survive a Bad Answer", "lookup_once", [
            lookup("lookup_once", MISSING, unknown, ", which answers 404"),
            lookup("lookup_once", BAD, unknown, down, dead),
            lookup("lookup_once", BAD, malicious, ", which answers 200"),
            lookup("lookup_once", BROKEN, unknown, ", which answers 500"),
            about("lookup_once", BROKEN, "how many requests you send when the answer is 500",
                  lambda: len(sent), 1),
            about("lookup_once", BAD, "did your request have a timeout?", has_timeout, True),
        ]),
        ("Try Once More", "lookup_with_retry", [
            lookup("lookup_with_retry", FLAKY, malicious, ", which answers 429 and then 200"),
            lookup("lookup_with_retry", BROKEN, unknown, ", which always answers 500"),
            about("lookup_with_retry", BROKEN, "how many requests you send when every answer is 500",
                  lambda: len(sent), 2),
            Check("your answer, and how many requests you send, when the answer is 404",
                  lambda: (answer("lookup_with_retry", base, MISSING, "t0k"), len(sent)), (unknown, 1)),
            Check("your answer, and how many requests you try to send, when there is no connection",
                  lambda: (answer("lookup_with_retry", dead, BAD, "t0k"), len(sent)), (unknown, 2)),
            Check("your answer, and how many requests you send, when the first answer is 200",
                  lambda: (answer("lookup_with_retry", base, BAD, "t0k"), len(sent)), (malicious, 1)),
            about("lookup_with_retry", FLAKY, "did you wait 0.1 seconds between the two tries?", waited, True),
            about("lookup_with_retry", FLAKY, "did both requests have a timeout?", has_timeout, True),
        ]),
        ("Keep Internal Addresses Private", "lookup_ip", [
            lookup("lookup_ip", "10.1.2.3", internal),
            lookup("lookup_ip", BAD, malicious),
            about("lookup_ip", "10.1.2.3", "how many requests you send for the internal address 10.1.2.3",
                  lambda: len(sent), 0),
            lookup("lookup_ip", "192.168.1.9", internal),
            lookup("lookup_ip", FLAKY, malicious, ", which answers 429 and then 200"),
            lookup("lookup_ip", BAD, unknown, down, dead),
        ]),
        ("Post to Slack", "post_slack", [
            Check('post_slack(webhook_url, "hello")', lambda: answer("post_slack", hook, "hello"), True),
            Check('post_slack to an address that answers 404', lambda: answer("post_slack", base + "/wrong", "hello"),
                  False),
            Check('all messages that Slack received after post_slack(webhook_url, "hello")',
                  lambda: after(slack_text, "post_slack", hook, "hello"), [{"text": "hello"}]),
            Check("your answer, and how many requests you try to send, when there is no connection",
                  lambda: (answer("post_slack", dead, "hello"), len(sent)), (False, 1)),
            Check("did your request have a timeout?", lambda: after(has_timeout, "post_slack", hook, "hello"), True),
        ]),
        ("Handle One Alert", "handle_alert", [
            Check("handle_alert for dana's alert, when both services work",
                  lambda: answer("handle_alert", dana, base, "t0k", hook), True),
            Check("your answer, and what Slack received, when the intel service is down",
                  lambda: (answer("handle_alert", dana, dead, "t0k", hook), slack_text()),
                  (True, [{"text": "[HIGH] brute_force: dana from 203.0.113.50 (intel: unknown)"}])),
            Check("what Slack received for dana's alert, when both services work",
                  lambda: after(slack_text, "handle_alert", dana, base, "t0k", hook),
                  [{"text": "[HIGH] brute_force: dana from 203.0.113.50 (intel: malicious)"}]),
            Check("what Slack received when the alert's src_ip is 10.1.2.3",
                  lambda: after(slack_text, "handle_alert", {**dana, "src_ip": "10.1.2.3"}, base, "t0k", hook),
                  [{"text": "[HIGH] brute_force: dana from 10.1.2.3 (intel: internal)"}]),
            Check("handle_alert when Slack is down",
                  lambda: answer("handle_alert", dana, base, "t0k", dead), False),
        ]),
    ])
