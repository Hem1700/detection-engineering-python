import hashlib
import json
import tempfile
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
PASSWORD, PUSH, SESSION = "user.authentication.password", "user.mfa.push", "user.session.start"

# Fingerprints of the right answers on the real logs. They tell you right or wrong, and nothing else.
STORED = {
    "number of bad lines": "2c624232cdd22177",
    "idp time values": "ffa63906bed8a9b9",
    "idp identity values": "b621467b4ff9bdcf",
    "idp ip values": "9920d492172e7d64",
    "idp action values": "95347f894d1c7ee5",
    "idp success values": "74406988c9a62caf",
    "aws time values": "579219bd77c950e9",
    "aws identity values": "4ff8d54ba892119a",
    "aws ip values": "e8e16eae00aeb546",
    "aws action values": "933f6c86737e2405",
    "aws success values": "b46785980201b180",
    "aws target values": "66611fce3a4178c1",
    "aws key values": "48b08f213c8e9ee3",
    "github time values": "615dedc205369fa6",
    "github identity values": "2058115f65095771",
    "github ip values": "ad77f7cff1c593ea",
    "github action values": "9bbe0bf445624f69",
    "github success values": "77cb2f086a419b98",
    "github target values": "101bbbdf7be6a00c",
    "whole timeline in order": "fd5d29e77f1605f8",
    "spray IPs and starts": "802686c12c3efb0e",
    "sprays that worked": "622299fa707947e0",
    "compromised accounts": "2caabb223e87983a",
    "pivot result": "37ba4f564635d147",
    "blast radius": "55d2e277fe33bdfa",
    "attack timeline": "2b3a9014af524ef3",
}


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:16]


def run(lab, check):
    small_cases(lab, check)
    real_logs(lab, check)


def small_cases(lab, check):
    n = lab.normalise
    logins = {"dana-codes": "dana.reyes"}

    def out(time, source, identity, ip, action, success, target=None, key=None):
        return {"time": time, "source": source, "identity": identity, "ip": ip, "action": action,
                "success": success, "target": target, "key": key}

    def idp(when="1970-01-01T00:01:40Z", **changes):
        return {"published": when, "eventType": SESSION, "actor": {"alternateId": "Dana.Reyes@Example.com"},
                "client": {"ipAddress": "192.0.2.1"}, "outcome": {"result": "SUCCESS"}, **changes}
    good = out(100, "idp", "dana.reyes", "192.0.2.1", SESSION, True)
    check("idp: normal record", good, n, "idp", idp(), logins)
    check("idp: offset and milliseconds", good, n, "idp", idp("1970-01-01T02:01:40.900+02:00"), logins)
    check("idp: failure", {**good, "success": False}, n, "idp", idp(outcome={"result": "FAILURE"}), logins)
    check("idp: null parts become None", out(100, "idp", None, None, SESSION, False), n, "idp",
          idp(actor=None, client=None, outcome=None), logins)
    check("idp: a time without an offset is bad", None, n, "idp", idp("1970-01-01T00:01:40"), logins)
    check("idp: a null time is bad", None, n, "idp", idp(None), logins)
    check("idp: a missing action is bad", None, n, "idp", idp(eventType=None), logins)
    check("a record that is not a dict is bad", None, n, "idp", ["x"], logins)

    def aws(name, user, **changes):
        return {"eventTime": "1970-01-01T00:01:40Z", "eventName": name, "sourceIPAddress": "192.0.2.1",
                "userIdentity": user, **changes}
    svc = {"type": "IAMUser", "userName": "svc-app", "accessKeyId": "KEY1"}
    role = {"type": "AssumedRole", "principalId": "AROA1:Dana.Reyes@example.com", "accessKeyId": "KEY2"}
    check("aws: GetObject target", out(100, "aws", "svc-app", "192.0.2.1", "GetObject", True, "b1/a/b.txt", "KEY1"),
          n, "aws", aws("GetObject", svc, requestParameters={"bucketName": "b1", "key": "a/b.txt"}), logins)
    check("aws: new key ID is the target",
          out(100, "aws", "svc-app", "192.0.2.1", "CreateAccessKey", True, "KEY9", "KEY1"), n, "aws",
          aws("CreateAccessKey", svc, responseElements={"accessKey": {"accessKeyId": "KEY9"}}), logins)
    check("aws: denied call", out(100, "aws", "svc-app", "192.0.2.1", "CreateAccessKey", False, None, "KEY1"),
          n, "aws", aws("CreateAccessKey", svc, responseElements=None, errorCode="AccessDenied"), logins)
    check("aws: person behind a role", out(100, "aws", "dana.reyes", "192.0.2.1", "ListBuckets", True, None, "KEY2"),
          n, "aws", aws("ListBuckets", role), logins)
    check("aws: service name is not an IP", out(100, "aws", None, None, "GetBucketAcl", True), n, "aws",
          aws("GetBucketAcl", {"type": "AWSService"}, sourceIPAddress="cloudtrail.amazonaws.com"), logins)

    def hub(when, actor):
        return {"@timestamp": when, "action": "git.clone", "actor": actor, "actor_ip": "192.0.2.1", "repo": "o/r"}
    check("github: known login", out(100, "github", "dana.reyes", "192.0.2.1", "git.clone", True, "o/r"),
          n, "github", hub(100999, "Dana-Codes"), logins)
    check("github: unknown login is kept", out(100, "github", "ghost", "192.0.2.1", "git.clone", True, "o/r"),
          n, "github", hub(100000, "Ghost"), logins)
    check("github: text as a time is bad", None, n, "github", hub("yesterday", "ghost"), logins)

    def load_small():
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            (folder / "context.json").write_text(json.dumps(
                {"github_logins": logins, "shared_ips": [], "approved_scanners": []}))
            (folder / "idp.jsonl").write_text(json.dumps(idp()) + '\n\n{"published": \n')
            (folder / "aws.jsonl").write_text(json.dumps(aws("ListBuckets", svc)) + "\nnull\n")
            (folder / "github.jsonl").write_text(
                json.dumps(hub(100000, "a")) + "\n" + json.dumps(hub(5000, "b")) + "\n")
            events, bad = lab.load_all(folder)
            return [(e["time"], e["source"]) for e in events], bad
    check("load: sorted, ties keep order, 2 bad lines",
          ([(5, "github"), (100, "idp"), (100, "aws"), (100, "github")], 2), load_small)

    def ev(minute, who, ip, action=PASSWORD, success=True, target=None):
        return out(minute * 60, "idp", who, ip, action, success, target)

    def fails(ip, *pairs):
        return [ev(minute, who, ip, success=False) for minute, who in pairs]
    s = lab.spray_starts
    check("spray: exactly the window", {"A": 0}, s, fails("A", (0, "a"), (5, "b"), (10, "c")), 3, 10)
    check("spray: just outside", {}, s, fails("A", (0, "a"), (5, "b"), (11, "c")), 3, 10)
    check("spray: one user failing often is not a spray", {}, s,
          fails("A", (0, "a"), (1, "a"), (2, "a"), (3, "b")), 3, 10)
    check("spray: an old failure is not the start", {"A": 3000}, s,
          fails("A", (0, "a"), (50, "b"), (51, "c"), (52, "d")), 3, 10)
    check("spray: unknown identity or IP doesn't count", {}, s,
          fails("A", (0, "a"), (1, "b"), (2, None)) + fails(None, (0, "a"), (1, "b"), (2, "c")), 3, 10)

    h = lab.spray_hits
    check("hits: success at or after the start", {"A": ["a", "b"]}, h,
          [ev(1, "z", "A"), ev(5, "b", "A"), ev(9, "a", "A"), ev(9, "c", "B"), ev(9, "d", "A", PUSH)], {"A": 300}, [])
    check("hits: approved IP left out", {}, h, [ev(9, "a", "A")], {"A": 0}, ["A"])
    check("hits: no success, no entry", {}, h, [ev(9, "a", "A", success=False)], {"A": 0}, [])

    c = lab.compromised
    chain = [ev(5, "a", "A"), ev(6, "a", "A", PUSH, False), ev(7, "a", "A", PUSH, False), ev(8, "a", "A", PUSH)]
    check("compromised: two denied, then approved",
          {"a": {"password_at": 300, "approved_at": 480, "denied": 2}}, c, chain, {"A": 0}, {"A": ["a"]})
    check("compromised: never approved", {}, c, chain[:3], {"A": 0}, {"A": ["a"]})
    check("compromised: approval from another IP doesn't count", {}, c,
          chain[:3] + [ev(8, "a", "B", PUSH)], {"A": 0}, {"A": ["a"]})
    check("compromised: later denied pushes don't count",
          {"a": {"password_at": 300, "approved_at": 480, "denied": 2}}, c,
          chain + [ev(9, "a", "A", PUSH, False)], {"A": 0}, {"A": ["a"]})

    p = lab.pivot
    base = [ev(1, "a", "home"), ev(10, "a", "X"), ev(12, "a", "home"), ev(20, "b", "X"), ev(21, "c", "home")]
    check("pivot: new IP leads to b, home IP doesn't lead to c",
          {"identities": {"a": 600, "b": 1200}, "ips": ["X"]}, p, base, {"a": 600}, [])
    check("pivot: failed events link nobody", {"identities": {"a": 600}, "ips": ["X"]}, p,
          [ev(10, "a", "X"), ev(11, "b", "X", success=False)], {"a": 600}, [])
    check("pivot: shared IP ignored", {"identities": {"a": 600}, "ips": ["X"]}, p,
          [ev(10, "a", "X"), ev(30, "a", "office"), ev(31, "b", "office")], {"a": 600}, ["office"])
    check("pivot: follows a longer chain", {"identities": {"a": 600, "b": 660, "c": 780}, "ips": ["X", "Y", "Z"]}, p,
          [ev(14, "c", "Z"), ev(13, "c", "Y"), ev(12, "b", "Y"), ev(11, "b", "X"), ev(10, "a", "X")], {"a": 600}, [])
    check("pivot: a later find can move a time back", {"identities": {"a": 600, "b": 720}, "ips": ["W", "X", "Y"]}, p,
          [ev(10, "a", "X"), ev(11, "a", "Y"), ev(12, "b", "Y"), ev(13, "b", "W"), ev(15, "b", "X")], {"a": 600}, [])

    b = lab.blast_radius
    acts = [ev(1, "a", "X", "git.clone", True, "o/r2"), ev(1, "a", "X", "git.clone", True, "o/r1"),
            ev(2, "a", "X", "git.clone", True, "o/r1"), ev(2, "a", "home", "git.clone", True, "o/r3"),
            ev(3, "z", "X", "git.clone", True, "o/r4"), ev(3, "a", "X", "GetObject", True, "b1/k/1"),
            ev(4, "a", "X", "GetObject", True, "b1/k/1"), ev(4, "a", "X", "GetObject", True, "b1/k/2"),
            ev(5, "a", "X", "GetObject", False, "b2/k"), ev(6, "a", "X", "CreateAccessKey", True, "KEY9")]
    check("blast: distinct, successful, right identity and IP",
          {"repos": ["o/r1", "o/r2"], "buckets": {"b1": 2}, "new_keys": ["KEY9"]}, b, acts, ["a"], ["X"])
    check("blast: nothing found", {"repos": [], "buckets": {}, "new_keys": []}, b, acts, ["q"], ["X"])

    def row(first, action, success, count):
        return {"first": first, "identity": "a", "action": action, "success": success, "count": count}
    check("timeline: grouped, failures kept",
          [row("1970-01-01T00:01:00Z", "login", False, 2), row("1970-01-01T00:01:00Z", "login", True, 1),
           row("1970-01-01T00:03:00Z", "read", True, 1)], lab.attack_timeline,
          [ev(1, "a", "X", "login", True), ev(1, "a", "X", "login", False), ev(2, "a", "X", "login", False),
           ev(3, "a", "X", "read"), ev(4, "a", "home", "read"), ev(5, "z", "X", "read")], ["a"], ["X"])


def real_logs(lab, check):
    """Each step uses the results of your earlier steps, so fix the first failure first."""
    def need(result, name):
        if result is None:
            raise RuntimeError(f"{name} still returns None")
        return result

    def loaded():
        return need(lab.load_all(DATA), "load_all")

    def context():
        return lab.load_context(DATA)

    def starts():
        return need(lab.spray_starts(loaded()[0], 10, 30), "spray_starts")

    def hits():
        return need(lab.spray_hits(loaded()[0], starts(), context()["approved_scanners"]), "spray_hits")

    def entered():
        return need(lab.compromised(loaded()[0], starts(), hits()), "compromised")

    def pivoted():
        seeds = {name: info["password_at"] for name, info in entered().items()}
        return need(lab.pivot(loaded()[0], seeds, context()["shared_ips"]), "pivot")

    def blast():
        found = pivoted()
        return need(lab.blast_radius(loaded()[0], found["identities"], found["ips"]), "blast_radius")

    def story():
        found = pivoted()
        return need(lab.attack_timeline(loaded()[0], found["identities"], found["ips"]), "attack_timeline")

    def part(source, field):
        return lambda: [e[field] for e in loaded()[0] if e["source"] == source]
    steps = [("number of bad lines", lambda: loaded()[1])]
    for source in ("idp", "aws", "github"):
        for field in ("time", "identity", "ip", "action", "success", "target", "key"):
            if source == "aws" or field not in ("target", "key") or (source, field) == ("github", "target"):
                steps.append((f"{source} {field} values", part(source, field)))
    steps += [("whole timeline in order", lambda: loaded()[0]), ("spray IPs and starts", starts),
              ("sprays that worked", hits), ("compromised accounts", entered), ("pivot result", pivoted),
              ("blast radius", blast), ("attack timeline", story)]
    for name, step in steps:
        check(f"real logs: {name}", True, lambda step=step, name=name: fingerprint(step()) == STORED.get(name))
