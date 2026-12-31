def run(lab, check):
    bad = ["203.0.113.50", "198.51.100.9"]
    check("blocked IP matches", True, lab.is_blocked, "203.0.113.50", bad)
    check("clean IP does not match", False, lab.is_blocked, "10.0.0.5", bad)
    check("alert on a blocked IP", True, lab.should_alert, "198.51.100.9", bad, [])
    check("allowlist wins", False, lab.should_alert, "198.51.100.9", bad, ["198.51.100.9"])
    check("a different IP on the allowlist changes nothing", True, lab.should_alert,
          "198.51.100.9", bad, ["192.0.2.200"])
    check("clean IP gives no alert", False, lab.should_alert, "10.0.0.5", bad, [])
    check("add_ip returns the longer list", bad + ["192.0.2.1"], lab.add_ip, "192.0.2.1", bad)
    check("add_ip left the original alone", 2, len, bad)
    check("first and last", ["login", "logout"], lab.first_and_last, ["login", "read", "logout"])
    check("unique count", 2, lab.unique_count, ["a", "b", "a"])
    check("summary is sorted", "Blocked: 198.51.100.9, 203.0.113.50", lab.summary, bad)
