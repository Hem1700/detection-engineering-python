def run(lab, check):
    e = {"eventName": "ConsoleLogin", "userIdentity": {"type": "Root"}, "count": 7, "ip": "10.1.0.5",
         "user": "Dana@corp.example"}
    g, m = lab.get_field, lab.match_value
    check("top-level field", 7, g, e, "count")
    check("nested field", "Root", g, e, "userIdentity.type")
    check("missing part", None, g, e, "userIdentity.a.b")
    check("path through a non-dict", None, g, e, "eventName.x")

    check("equal, ignoring case", True, m, "Root", "", "root")
    check("equal numbers", True, m, 7, "", 7)
    check("list means any", True, m, "Root", "", ["admin", "root"])
    check("empty list matches nothing", False, m, "Root", "", [])
    check("contains", True, m, "Dana@corp.example", "contains", "CORP")
    check("startswith", False, m, "dana", "startswith", "x")
    check("endswith", True, m, "Dana@corp.example", "endswith", ".example")
    check("gte at the limit", True, m, 7, "gte", 7)
    check("gte on text does not crash", False, m, "7", "gte", 7)
    check("cidr inside", True, m, "10.1.0.5", "cidr", "10.1.0.0/16")
    check("cidr is not text matching", False, m, "10.100.0.1", "cidr", "10.1.0.0/16")
    check("cidr on a bad IP", False, m, "AWS Internal", "cidr", "10.1.0.0/16")
    check("cidr on a number", False, m, 167837701, "cidr", "10.1.0.0/16")
    check("None never matches", False, m, None, "contains", "x")

    def unknown():
        try:
            m("a", "regexx", "a")
        except ValueError:
            return "ValueError"
    check("unknown modifier raises", "ValueError", unknown)

    rule = {"id": "r1", "title": "Root login", "severity": "high",
            "selection": {"eventName": "ConsoleLogin", "userIdentity.type": "Root"},
            "tests": [{"event": e, "match": True}, {"event": {}, "match": False}]}
    office = {**rule, "id": "r2", "filter": {"ip|cidr": "10.1.0.0/16"}}
    partial = {**rule, "filter": {"ip|cidr": "10.1.0.0/16", "user": "lee"}}
    check("match without a filter", True, lab.matches, rule, e)
    check("empty filter excludes nothing", True, lab.matches, {**rule, "filter": {}}, e)
    check("filter excludes", False, lab.matches, office, e)
    check("filter needs every line", True, lab.matches, partial, e)
    check("one selection line differs", False, lab.matches, rule, {**e, "eventName": "x"})

    v = lab.validate
    check("good rule", [], v, rule)
    check("empty rule", ["missing id", "missing selection", "missing severity", "missing tests",
                         "missing title"], v, {})
    check("empty selection is a problem", ["missing selection"], v, {**rule, "selection": {}})
    check("bad severity and modifier", ["bad severity", "unknown modifier: like"], v,
          {**rule, "severity": "huge", "filter": {"a|like": 1}})
    check("only positive tests", ["needs a matching and a non-matching test"], v,
          {**rule, "tests": rule["tests"][:1]})

    check("rule's own tests pass", [], lab.run_rule_tests, rule)
    check("rule's own tests find the bad filter", [0], lab.run_rule_tests, office)

    broken = {**rule, "id": "bad", "selection": {"count|like": 1}}
    good_alert = {"rule_id": "r1", "severity": "high", "event": e}
    check("a broken rule does not stop the others",
          ([good_alert, good_alert], [{"rule_id": "bad", "error": "ValueError"}]),
          lab.run_rules, [broken, rule], [e, {}, e])
