"""
4. Admin Rights Given                                                  Medium

You are given one event, a dictionary. AttachUserPolicy means that somebody gave a user
a set of permissions, called a policy.

    What happened       event -> "eventName"
    Which policy        event -> "requestParameters" -> "policyArn"
    Refused by AWS?     event -> "errorCode"

Return "admin_policy_attached" if ALL of these are true:
    - the event name is "AttachUserPolicy"
    - AWS did not refuse it: there is no "errorCode" in the event
    - the policy ends with "/AdministratorAccess"
Otherwise return None.

Example 1
    Input:   event = {"eventName": "AttachUserPolicy",
                      "requestParameters": {"policyArn": "arn:aws:iam::aws:policy/AdministratorAccess"}}
    Output:  "admin_policy_attached"

Example 2
    Input:   event = {"eventName": "AttachUserPolicy", "errorCode": "AccessDenied",
                      "requestParameters": {"policyArn": "arn:aws:iam::aws:policy/AdministratorAccess"}}
    Output:  None
    Why:     AWS refused, so nobody got admin rights.

Example 3
    Input:   event = {"eventName": "AttachUserPolicy",
                      "requestParameters": {"policyArn": "arn:aws:iam::aws:policy/ReadOnlyAccess"}}
    Output:  None
    Why:     reading only is not admin.

Good to know
    - "requestParameters" can be missing, or be None.
    - "report.txt".endswith(".txt") gives True.
"""


def admin_rights_given(event):
    # Write your code here
    return None


# ---------------- Tests: no need to change anything below ----------------
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from leet import judge
    judge(admin_rights_given, [
        ([{"eventName": "AttachUserPolicy",
           "requestParameters": {"policyArn": "arn:aws:iam::aws:policy/AdministratorAccess"}}], "admin_policy_attached"),
        ([{"eventName": "AttachUserPolicy", "errorCode": "AccessDenied",
           "requestParameters": {"policyArn": "arn:aws:iam::aws:policy/AdministratorAccess"}}], None),
        ([{"eventName": "AttachUserPolicy",
           "requestParameters": {"policyArn": "arn:aws:iam::aws:policy/ReadOnlyAccess"}}], None),
        ([{"eventName": "ConsoleLogin", "requestParameters": None}], None),
        ([{}], None),
    ])
