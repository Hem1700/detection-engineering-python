import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

os.environ["NO_PROXY"] = "127.0.0.1"
SEEN = {"ips": [], "auth": [], "slack": []}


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
        ip = parse_qs(urlparse(self.path).query).get("ip", [""])[0]
        SEEN["ips"].append(ip)
        SEEN["auth"].append(self.headers.get("Authorization"))
        tries = SEEN["ips"].count(ip)
        if ip == "203.0.113.29" and tries == 1:
            self.reply(429, "{}")
        elif ip == "203.0.113.30":
            self.reply(500, "{}")
        elif ip == "203.0.113.44":
            self.reply(404, "{}")
        else:
            self.reply(200, json.dumps({"verdict": "malicious"}))

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.path != "/slack":
            self.reply(404, "no_service")
            return
        try:
            SEEN["slack"].append(json.loads(body))
            self.reply(200, "ok")
        except json.JSONDecodeError:
            self.reply(400, "invalid_payload")


def run(lab, check):
    server = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    hook = base + "/slack"
    dead = "http://127.0.0.1:1"
    unknown = {"verdict": "unknown"}
    look = lab.lookup_ip

    check("known bad IP", {"verdict": "malicious"}, look, base, "203.0.113.50", "t0k")
    check("token sent in the header", "Bearer t0k", lambda: SEEN["auth"][-1])
    check("internal IP", {"verdict": "internal"}, look, base, "10.1.2.3", "t0k")
    check("internal IP was never sent", False, lambda: "10.1.2.3" in SEEN["ips"])
    check("429, then success on retry", {"verdict": "malicious"}, look, base, "203.0.113.29", "t0k")
    check("500 every time", unknown, look, base, "203.0.113.30", "t0k")
    check("500 was tried exactly twice", 2, lambda: SEEN["ips"].count("203.0.113.30"))
    check("404", unknown, look, base, "203.0.113.44", "t0k")
    check("404 was not retried", 1, lambda: SEEN["ips"].count("203.0.113.44"))
    check("API unreachable", unknown, look, dead, "203.0.113.50", "t0k")

    check("escape for Slack", "&lt;!channel&gt; a&amp;b", lab.escape_slack, "<!channel> a&b")
    alert = {"severity": "high", "rule": "brute_force", "user": "dana", "src_ip": "203.0.113.50"}
    want = "[HIGH] brute_force: dana from 203.0.113.50 (intel: malicious)"
    check("message", want, lab.build_message, alert, {"verdict": "malicious"})
    check("message escapes the user",
          "[HIGH] brute_force: &lt;!channel&gt; from 203.0.113.50 (intel: unknown)",
          lab.build_message, {**alert, "user": "<!channel>"}, unknown)
    check("post works", True, lab.post_slack, hook, "hello")
    check("Slack received it", {"text": "hello"}, lambda: SEEN["slack"][-1])
    check("wrong URL returns False", False, lab.post_slack, base + "/wrong", "hello")
    check("Slack unreachable returns False", False, lab.post_slack, dead, "hello")
    check("whole flow", True, lab.handle_alert, alert, base, "t0k", hook)
    check("whole flow message", {"text": want}, lambda: SEEN["slack"][-1])
    check("alert still sent when intel is down", True, lab.handle_alert, alert, dead, "t0k", hook)
    server.shutdown()
