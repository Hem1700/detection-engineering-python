"""
5. Key For Someone Else                                                Medium

You are given one event, a dictionary. CreateAccessKey means that somebody made a new key
for AWS. Making one for yourself is normal. Making one for another person is suspicious.

    What happened       event -> "eventName"
    Who made the key    event -> "userIdentity"      -> "userName"
    Who it is for       event -> "requestParameters" -> "userName"
    Refused by AWS?     event -> "errorCode"

Return "access_key_for_other_user" if ALL of these are true:
    - the event name is "CreateAccessKey"
    - AWS did not refuse it: there is no "errorCode" in the event
    - the event says who the key is for
    - that is a different person from the one who made it
Otherwise return None.

Example 1
    Input:   event = {"eventName": "CreateAccessKey",
                      "userIdentity": {"userName": "lee"},
                      "requestParameters": {"userName": "svc_backup"}}
    Output:  "access_key_for_other_user"
    Why:     lee made a key for svc_backup.

Example 2
    Input:   event = {"eventName": "CreateAccessKey",
                      "userIdentity": {"userName": "omar"},
                      "requestParameters": None}
    Output:  None
    Why:     no name is given, which means that omar made a key for omar.

Good to know
    - "userIdentity" and "requestParameters" can be missing, or be None.
"""


def key_for_someone_else(event):
    # Write your code here
    return None


# ---------------- Tests: no need to change anything below ----------------
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from leet import judge
    judge(key_for_someone_else, [
        ([{"eventName": "CreateAccessKey", "userIdentity": {"userName": "lee"},
           "requestParameters": {"userName": "svc_backup"}}], "access_key_for_other_user"),
        ([{"eventName": "CreateAccessKey", "userIdentity": {"userName": "omar"},
           "requestParameters": None}], None),
        ([{"eventName": "CreateAccessKey", "userIdentity": {"userName": "omar"},
           "requestParameters": {"userName": "omar"}}], None),
        ([{"eventName": "CreateAccessKey", "errorCode": "AccessDenied", "userIdentity": {"userName": "lee"},
           "requestParameters": {"userName": "svc_backup"}}], None),
        ([{"eventName": "ConsoleLogin", "userIdentity": {"userName": "lee"}}], None),
        ([{}], None),
    ])
