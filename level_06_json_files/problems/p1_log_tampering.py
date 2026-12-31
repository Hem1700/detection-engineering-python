"""
1. Log Tampering                                                       Easy

You are given event_name, the name of something that happened in AWS.

Return "cloudtrail_tampering" if event_name is "StopLogging" or "DeleteTrail".
Otherwise return None.

Example 1
    Input:   event_name = "StopLogging"
    Output:  "cloudtrail_tampering"
    Why:     somebody tried to turn off the AWS activity log.

Example 2
    Input:   event_name = "ConsoleLogin"
    Output:  None
    Why:     a login doesn't touch the log.

Good to know
    - event_name is always text.
"""


def log_tampering(event_name):
    # Write your code here
    return None


# ---------------- Tests: no need to change anything below ----------------
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from leet import judge
    judge(log_tampering, [
        (["StopLogging"], "cloudtrail_tampering"),
        (["ConsoleLogin"], None),
        (["DeleteTrail"], "cloudtrail_tampering"),
        (["DescribeInstances"], None),
    ])
