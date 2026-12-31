r"""
6. Findings To Text                                                    Medium

You are given findings, a list of dictionaries. Turn it into text that can be saved in a file.

Return one piece of text. Each finding is written as JSON, and each one is followed by a new
line, "\n". An empty list gives empty text, "".

Example 1
    Input:   findings = [{"rule": "a"}, {"rule": "b"}]
    Output:  '{"rule": "a"}\n{"rule": "b"}\n'

Example 2
    Input:   findings = []
    Output:  ""

Good to know
    - json.dumps({"rule": "a"}) gives the text '{"rule": "a"}'
    - "abc" + "\n" adds a new line to the end of a text.
    - You can begin with empty text and add to it in a loop, just as you count with a number.
"""


import json


def findings_to_text(findings):
    # Write your code here
    return None


# ---------------- Tests: no need to change anything below ----------------
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from leet import judge
    judge(findings_to_text, [
        ([[{"rule": "a"}, {"rule": "b"}]], '{"rule": "a"}\n{"rule": "b"}\n'),
        ([[]], ""),
        ([[{"rule": "x", "actor": "lee"}]], '{"rule": "x", "actor": "lee"}\n'),
    ])
