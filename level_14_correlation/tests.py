import time


def run(lab, check):
    def ev(t, user, kind):
        return {"time": t, "user": user, "type": kind}
    steps = ["reset", "login", "rule"]
    f = lab.find_sequence
    good = [ev(0, "dana", "reset"), ev(5, "dana", "login"), ev(9, "dana", "rule")]
    check("simple chain", ["dana"], f, good, steps, 60)
    check("unsorted input", ["dana"], f, good[::-1], steps, 60)
    check("wrong order", [], f, [ev(0, "a", "rule"), ev(1, "a", "login"), ev(2, "a", "reset")], steps, 60)
    check("steps from different users", [], f, [ev(0, "a", "reset"), ev(1, "b", "login"), ev(2, "a", "rule")], steps, 60)
    check("other events in between", ["dana"], f, good + [ev(6, "dana", "read"), ev(7, "dana", "reset")], steps, 60)
    check("exactly the window", ["a"], f, [ev(0, "a", "reset"), ev(1, "a", "login"), ev(60, "a", "rule")], steps, 60)
    check("just outside", [], f, [ev(0, "a", "reset"), ev(1, "a", "login"), ev(61, "a", "rule")], steps, 60)
    check("chain begins at the second reset", ["a"], f,
          [ev(0, "a", "reset"), ev(300, "a", "reset"), ev(310, "a", "login"), ev(320, "a", "rule")], steps, 60)
    check("same step twice needs two events", [], f, [ev(0, "a", "login")], ["login", "login"], 60)

    def sig(t, entity, rule, score):
        return {"time": t, "entity": entity, "rule": rule, "score": score}
    r = lab.risk_alerts
    check("three rules add up", {"dana": 100}, r,
          [sig(0, "dana", "a", 20), sig(5, "dana", "b", 40), sig(9, "dana", "c", 40)], 100, 60)
    check("one noisy rule is not enough", {}, r, [sig(i, "dana", "a", 20) for i in range(30)], 100, 60)
    check("highest score of a rule counts", {"d": 100}, r,
          [sig(0, "d", "a", 10), sig(1, "d", "a", 60), sig(2, "d", "b", 40)], 100, 60)
    check("signals too far apart", {}, r, [sig(0, "d", "a", 60), sig(61, "d", "b", 60)], 100, 60)
    check("best window is reported", {"d": 110}, r,
          [sig(0, "d", "a", 50), sig(50, "d", "b", 50), sig(100, "d", "c", 60)], 100, 60)
    check("entities stay separate", {}, r, [sig(0, "x", "a", 60), sig(0, "y", "b", 60)], 100, 60)

    def al(i, *entities):
        return {"id": i, "entities": list(entities)}
    g = lab.group_incidents
    check("linked through a third alert", [[1, 2, 3], [4]], g,
          [al(1, "dana", "web"), al(3, "db"), al(2, "web", "db"), al(4, "lee")])
    check("proxy joins everything", [[1, 2]], g, [al(1, "dana", "proxy"), al(2, "lee", "proxy")])
    check("proxy ignored", [[1], [2]], g, [al(1, "dana", "proxy"), al(2, "lee", "proxy")], ["proxy"])
    check("alert without entities stands alone", [[1], [2]], g, [al(1), al(2)])
    check("no alerts", [], g, [])

    def long_chain():
        n = 5000
        begin = time.time()
        result = g([al(i, f"e{i}", f"e{i + 1}") for i in range(n)])
        return result == [list(range(n))] and time.time() - begin < 3
    check("chain of 5,000 alerts, no recursion crash", True, long_chain)
