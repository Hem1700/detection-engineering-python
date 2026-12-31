"""
2. Login Without MFA                                                   Easy

You are given three pieces of text about one event:
    event_name   what happened
    result       "Success" or "Failure"
    mfa_used     "Yes" or "No"

Return "console_login_without_mfa" if ALL of these are true:
    - event_name is "ConsoleLogin"
    - result is "Success"
    - mfa_used is "No"
Otherwise return None.

Example 1
    Input:   event_name = "ConsoleLogin", result = "Success", mfa_used = "No"
    Output:  "console_login_without_mfa"
    Why:     somebody got in with only a password.

Example 2
    Input:   event_name = "ConsoleLogin", result = "Success", mfa_used = "Yes"
    Output:  None
    Why:     they used MFA, so this is normal.

Example 3
    Input:   event_name = "ConsoleLogin", result = "Failure", mfa_used = "No"
    Output:  None
    Why:     they didn't get in.
"""


def login_without_mfa(event_name, result, mfa_used):
    # Write your code here
    return None


# ---------------- Tests: no need to change anything below ----------------
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from leet import judge
    judge(login_without_mfa, [
        (["ConsoleLogin", "Success", "No"], "console_login_without_mfa"),
        (["ConsoleLogin", "Success", "Yes"], None),
        (["ConsoleLogin", "Failure", "No"], None),
        (["CreateUser", "Success", "No"], None),
    ])
