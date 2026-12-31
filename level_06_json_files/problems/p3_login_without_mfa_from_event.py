"""
3. Login Without MFA, From a Real Event                                Medium

This is problem 2 again. This time you get the whole event, a dictionary, and have
to take the three values out yourself.

    What happened    event -> "eventName"
    Result           event -> "responseElements"    -> "ConsoleLogin"
    MFA used         event -> "additionalEventData" -> "MFAUsed"

Return "console_login_without_mfa" for a successful console login without MFA.
Otherwise return None.

Example 1
    Input:   event = {"eventName": "ConsoleLogin",
                      "responseElements": {"ConsoleLogin": "Success"},
                      "additionalEventData": {"MFAUsed": "No"}}
    Output:  "console_login_without_mfa"

Example 2
    Input:   event = {"eventName": "StopLogging", "responseElements": None}
    Output:  None
    Why:     it isn't a login. It must not crash either.

Good to know
    - "responseElements" and "additionalEventData" can be missing, or be None.
    - You solved the same difficulty in Level 3, get_country.
"""


def login_without_mfa(event):
    # Write your code here
    return None


# ---------------- Tests: no need to change anything below ----------------
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from leet import judge
    judge(login_without_mfa, [
        ([{"eventName": "ConsoleLogin", "responseElements": {"ConsoleLogin": "Success"},
           "additionalEventData": {"MFAUsed": "No"}}], "console_login_without_mfa"),
        ([{"eventName": "StopLogging", "responseElements": None}], None),
        ([{"eventName": "ConsoleLogin", "responseElements": {"ConsoleLogin": "Success"},
           "additionalEventData": {"MFAUsed": "Yes"}}], None),
        ([{"eventName": "ConsoleLogin", "responseElements": {"ConsoleLogin": "Failure"},
           "additionalEventData": {"MFAUsed": "No"}}], None),
        ([{}], None),
    ])
