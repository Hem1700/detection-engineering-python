def run(lab, check):
    def alert(i, critical, bad, failed):
        return {"id": i, "critical_asset": critical, "bad_ip": bad, "failed": failed}
    alerts = [alert(1, True, True, 0), alert(2, True, False, 0), alert(3, False, True, 99),
              alert(4, False, False, 10), alert(5, False, False, 9)]
    for a, want in zip(alerts, ["critical", "high", "high", "medium", "low"]):
        check(f"severity of alert {a['id']}", want, lab.severity, a)
    events = [{"user": "dana", "result": "fail"}, {"user": "lee", "result": "fail"},
              {"user": "dana", "result": "ok"}, {"user": "dana", "result": "fail"}]
    check("dana failed twice", 2, lab.count_failures, events, "dana")
    check("omar has none", 0, lab.count_failures, events, "omar")
    check("high alerts", [2, 3], lab.ids_with_severity, alerts, "high")
    check("nothing matches", [], lab.ids_with_severity, [], "high")
    f, k = "fail", "ok"
    check("3 failures then success", True, lab.success_after_failures, [f, f, f, k], 3)
    check("5 failures then success", True, lab.success_after_failures, [f, f, f, f, f, k], 3)
    check("only 2 in a row", False, lab.success_after_failures, [f, f, k], 3)
    check("streak broken by a success", False, lab.success_after_failures, [f, f, k, f, k], 3)
    check("never succeeds", False, lab.success_after_failures, [f, f, f, f], 3)
    check("attack in the middle", True, lab.success_after_failures, [k, f, f, f, k, f], 3)
