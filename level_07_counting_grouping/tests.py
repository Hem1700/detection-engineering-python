def run(lab, check):
    def ev(minute, user, ip, result="fail"):
        return {"minute": minute, "user": user, "src_ip": ip, "result": result}
    spray = [ev(i, f"user{i}", "203.0.113.50") for i in range(5)]
    brute = [ev(1, "dana", "198.51.100.9") for _ in range(20)]
    office = [ev(1, f"staff{i}", "192.0.2.10", "ok") for i in range(30)]
    slow = [ev(i * 10, f"user{i}", "203.0.113.7") for i in range(6)]
    everything = spray + brute + office + slow

    check("top 2 sources", [("198.51.100.9", 20), ("203.0.113.7", 6)], lab.top_sources, everything, 2)
    check("users grouped by IP", {"a": {"x", "y"}, "b": {"x"}}, lab.failed_users_by_ip,
          [ev(1, "x", "a"), ev(1, "y", "a"), ev(2, "x", "a"), ev(1, "x", "b"), ev(1, "z", "c", "ok")])
    check("spray is found", ["203.0.113.50"], lab.detect_spray, spray)
    check("brute force on one user is not spray", [], lab.detect_spray, brute)
    check("successful logins are ignored", [], lab.detect_spray, office)
    check("slow spray is missed at 10 minutes", [], lab.detect_spray, slow)
    check("slow spray is found with a 60-minute window", ["203.0.113.7"], lab.detect_spray, slow, 5, 60)
    check("one below the threshold", [], lab.detect_spray, spray[:4])
    longer = spray + [ev(10 + i, f"user{i}", "203.0.113.50") for i in range(5)]
    check("an IP seen in two windows is listed once", ["203.0.113.50"], lab.detect_spray, longer)

    a = {"id": 1, "rule": "spray", "user": "x", "src_ip": "a"}
    b = {"id": 2, "rule": "spray", "user": "y", "src_ip": "a"}
    c = {"id": 3, "rule": "spray", "user": "x", "src_ip": "a"}
    check("dedupe merges and counts", [{**a, "count": 2}, {**b, "count": 1}], lab.dedupe, [a, b, c])
    check("dedupe left the input alone", False, lambda: "count" in a)
    check("dedupe of nothing", [], lab.dedupe, [])
