import hashlib
import math


def run(lab, check):
    def rounded(*args):
        result = lab.robust_z(*args)
        return round(result, 2)
    check("normal value", 0.0, rounded, 10, [8, 9, 10, 11, 12])
    check("large value", 60.7, rounded, 100, [8, 9, 10, 11, 12])
    check("old attack in the history does not hide it", True, lambda: lab.robust_z(500, [10, 12, 11, 9, 10, 900]) > 3.5)
    check("too little history", None, lab.robust_z, 5, [1, 2, 3, 4])
    check("flat history, same value", 0.0, lab.robust_z, 3, [3] * 6)
    check("flat history, higher", math.inf, lab.robust_z, 4, [3] * 6)
    check("flat history, lower", -math.inf, lab.robust_z, 2, [3] * 6)

    check("entropy of one repeated letter", 0.0, lambda: abs(lab.entropy("aaaa")))
    check("entropy of 8 different letters", 3.0, lab.entropy, "abcdefgh")
    check("entropy of nothing", 0.0, lab.entropy, "")

    def q(client, name):
        return {"client": client, "name": name}
    def chunk(i):
        return hashlib.sha256(str(i).encode()).hexdigest()[:32]
    tunnel = [q("10.0.0.5", f"{chunk(i)}.Evil.example") for i in range(20)]
    words = [q("10.0.0.6", f"www{i}.shop.example") for i in range(50)]
    repeat = [q("10.0.0.7", f"{chunk(1)}.cdn.example")] * 100
    f = lab.dns_suspects
    check("tunnel found, ordinary names not", [("10.0.0.5", "evil.example")], f, tunnel + words + repeat)
    check("one below the limit", [], f, tunnel[:19])
    check("upper and lower case are the same name", [], f,
          tunnel[:10] + [q(x["client"], x["name"].upper()) for x in tunnel[:10]])
    check("data split over several labels", [("c", "evil.example")], f,
          [q("c", f"{chunk(i)}.{chunk(-i)}.evil.example") for i in range(20)])
    check("names without a subdomain", [], f, [q("c", "evil.example"), q("c", "localhost")] * 30)

    b = lab.is_beacon
    check("every 60 seconds", True, b, [i * 60 for i in range(10)])
    check("small jitter, unsorted", True, b, [300, 0, 61, 119, 181, 240])
    check("human browsing", False, b, [0, 5, 9, 300, 310, 900, 2000])
    check("too few events", False, b, [0, 60, 120, 180, 240])
    check("all at once", False, b, [5] * 10)

    seen = [{"host": f"lap-{i}", "process": "chrome.exe"} for i in range(9)]
    seen += [{"host": "lap-1", "process": "Upd8r.exe"}, {"host": "lap-1", "process": "upd8r.exe"}]
    check("rare process", ["upd8r.exe"], lab.rare_processes, seen)
    check("the limit is included", ["chrome.exe", "upd8r.exe"], lab.rare_processes, seen, 9)

    check("base rate surprise", (10010, 0.001), lab.alert_quality, 1_000_000, 10, 0.99, 0.01)
    check("no alerts", (0, None), lab.alert_quality, 1000, 0, 0.99, 0)
