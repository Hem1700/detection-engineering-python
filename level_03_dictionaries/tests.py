def run(lab, check):
    assets = {"web-01": {"owner": "platform", "critical": True}, "lap-9": {"owner": "it"}}
    a = {"id": 1, "user": "dana", "host": "web-01", "geo": {"country": "BR"}}
    check("user present", "dana", lab.get_user, a)
    check("user missing", "unknown", lab.get_user, {})
    check("country present", "BR", lab.get_country, a)
    check("geo missing", "unknown", lab.get_country, {})
    check("geo is None", "unknown", lab.get_country, {"geo": None})
    check("owner found", "platform", lab.get_owner, a, assets)
    check("host not in table", "unknown", lab.get_owner, {"host": "x"}, assets)
    check("host missing", "unknown", lab.get_owner, {}, assets)
    check("enrich adds both keys", {**a, "owner": "platform", "critical": True}, lab.enrich, a, assets)
    check("critical defaults to False", {"host": "lap-9", "owner": "it", "critical": False},
          lab.enrich, {"host": "lap-9"}, assets)
    check("original alert unchanged", False, lambda: "owner" in a)
    check("one line", "[1] dana on web-01", lab.one_line, a)
