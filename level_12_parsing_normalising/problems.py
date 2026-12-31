"""
Level 12: Parsing Hostile Logs Into One Format

Read notes.md first. Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_12_parsing_normalising/problems.py       run, and stop at the first unsolved problem
    python3 level_12_parsing_normalising/problems.py 3     run only problem 3

Problems 1 to 3 read lines from sshd, the program on a Linux server that accepts remote logins:

    Jan  5 10:00:01 web-01 sshd[812]: Failed password for dana from 203.0.113.50 port 52144 ssh2

    Jan  5 10:00:01   the time. Days with one digit have two spaces before them.
    web-01            the host, which is the machine that wrote the line
    sshd[812]         the program and its process number
    dana              the user that somebody tried to log in as
    203.0.113.50      the IP address the login came from
    52144             the port, a number that is part of the network connection

Problems 4 to 6 read records, which are dictionaries. okta is a login from Okta, a service that
handles company logins. aws is a login to Amazon's cloud:

    okta = {"published": "2026-01-05T10:00:00Z",
            "actor": {"alternateId": "Dana@Example.com"},
            "client": {"ipAddress": "203.0.113.50"},
            "outcome": {"result": "SUCCESS"}}

    aws = {"eventTime": "2026-01-05T10:00:00Z",
           "userIdentity": {"userName": "Lee"},
           "sourceIPAddress": "192.0.2.10",
           "responseElements": {"ConsoleLogin": "Success"}}

{**okta, "actor": None} means a copy of okta with "actor" changed to None.
"""
import base64
import re


# =============================================================================
# 1. Find the Process Number                                              Easy
#
# This is your first regular expression (regex), a pattern that describes text.
#
# You are given line, some text. Return the number in square brackets directly after "sshd",
# as an int. If there is more than one, use the first. Return None if there isn't one.
#
# Example 1
#     Input:   line = "web-01 sshd[812]: Connection closed"
#     Output:  812
#     Why:     812 is in the brackets after sshd. It is a number, not text.
#
# Example 2
#     Input:   line = "web-01 cron[77]: job started"
#     Output:  None
#     Why:     77 belongs to another program, cron.
#
# Good to know
#     - [ and ] have a special meaning in a regex. See "Special characters" in notes.md.
#     - re.search returns None when nothing matches.
# =============================================================================
def find_pid(line):
    return None  # Write your code here


# =============================================================================
# 2. Read the Last Address                                                Easy
#
# An attacker can choose the username, and can hide a fake address in it. So only the part at the
# very end of the text can be trusted.
#
# You are given text. If it ends with
#
#     from <ip> port <number>
#
# return the tuple (ip, port) of that final part. ip is text and port is an int. An ip has no
# spaces, and you don't have to check that it is a real address.
# Return None if the text doesn't end like that.
#
# Example 1
#     Input:   text = "dana from 203.0.113.50 port 52144"
#     Output:  ("203.0.113.50", 52144)
#     Why:     the text ends with one address and one port.
#
# Example 2
#     Input:   text = "x from 1.1.1.1 port 22 from 203.0.113.50 port 52144"
#     Output:  ("203.0.113.50", 52144)
#     Why:     the first address is fake. It is part of the username.
#
# Example 3
#     Input:   text = "from 1.1.1.1 port 22 was closed"
#     Output:  None
#     Why:     there is more text after the port.
#
# Good to know
#     - $ matches only at the end of the text. See "Regular expressions" in notes.md.
# =============================================================================
def last_address(text):
    return None  # Write your code here


# =============================================================================
# 3. Parse an SSH Login Line                                              Hard
#
# To parse means to read text and pull out the useful parts.
#
# You are given line, one line of text. A login line has one of these three shapes:
#
#   Jan  5 10:00:01 web-01 sshd[812]: Failed password for dana from 203.0.113.50 port 52144 ssh2
#   Jan  5 10:00:03 web-01 sshd[812]: Failed password for invalid user admin from 203.0.113.50 port 52146 ssh2
#   Jan  5 10:02:11 web-01 sshd[830]: Accepted publickey for lee from 192.0.2.10 port 40022 ssh2: ED25519 SHA256:abc
#
# Return a dictionary with exactly these keys, or None for any other line:
#
#     "time"      the start of the line, copied exactly: "Jan  5 10:00:01"
#     "host"      the word after the time: "web-01"
#     "user"      the name, without the words "invalid user"
#     "src_ip"    the address after the LAST "from"
#     "port"      the number after the LAST "port", as an int
#     "method"    "password" or "publickey" (a login with a key file)
#     "outcome"   "fail" for Failed, "ok" for Accepted
#
#     - The program must be sshd. The same message from another program gives None.
#     - The message must begin with Failed or Accepted, then password or publickey.
#     - "invalid user " is optional. sshd writes it when the account doesn't exist.
#     - The line ends with ssh2, or with ssh2, a colon and extra text. Ignore the extra text.
#     - A username can contain spaces and even fake log text. Only the final from ... port ...
#       is real. Everything before it belongs to the username.
#     - Keep upper and lower case in the username.
#
# Example 1
#     Input:   line = the first line above
#     Output:  {"time": "Jan  5 10:00:01", "host": "web-01", "user": "dana",
#               "src_ip": "203.0.113.50", "port": 52144, "method": "password", "outcome": "fail"}
#     Why:     all the parts come from the line. Failed becomes "fail".
#
# Example 2
#     Input:   line = the third line above
#     Output:  {"time": "Jan  5 10:02:11", "host": "web-01", "user": "lee",
#               "src_ip": "192.0.2.10", "port": 40022, "method": "publickey", "outcome": "ok"}
#     Why:     the text after "ssh2:" is ignored.
#
# Example 3
#     Input:   line = "Jan  5 10:00:01 web-01 sshd[812]: Connection closed by 203.0.113.50 port 1"
#     Output:  None
#     Why:     this is not a login.
#
# Example 4
#     Input:   line = the first line above, but the username is "x from 1.1.1.1 port 22 ssh2"
#     Output:  "user" is "x from 1.1.1.1 port 22 ssh2" and "src_ip" is "203.0.113.50"
#     Why:     the attacker wrote fake log text as the username. This is called log injection.
#
# Good to know
#     - Build the pattern piece by piece. See "Building a long pattern" in notes.md.
# =============================================================================
def parse_sshd(line):
    return None  # Write your code here


# =============================================================================
# 4. Look Inside Safely                                                   Easy
#
# Nested means a dictionary inside a dictionary. In okta, the user is at "actor", then
# "alternateId".
#
# You are given record (a dictionary) and two keys, outer and inner.
# Return the value at record[outer][inner]. Return None if:
#     - outer or inner is missing, or
#     - the value at outer is not a dictionary. It can be None, for example.
#
# Example 1
#     Input:   record = okta, outer = "actor", inner = "alternateId"
#     Output:  "Dana@Example.com"
#     Why:     both keys are there.
#
# Example 2
#     Input:   record = {"actor": None}, outer = "actor", inner = "alternateId"
#     Output:  None
#     Why:     you can't look inside None. The function must not crash.
#
# Good to know
#     - isinstance(x, dict) is True when x is a dictionary.
# =============================================================================
def get_inner(record, outer, inner):
    return None  # Write your code here


# =============================================================================
# 5. Normalise an Okta Login                                            Medium
#
# A schema is an agreed list of field names. To normalise a record means to turn it into that
# common schema, so that one rule can work on the logs of every product.
#
# You are given record, a dictionary from Okta such as okta at the top of this file.
# Return a dictionary that ALWAYS has exactly these six keys:
#
#     "time"      published
#     "source"    always the text "okta"
#     "user"      alternateId inside actor, in lower case
#     "src_ip"    ipAddress inside client
#     "action"    always the text "login"
#     "outcome"   "ok" when result inside outcome is exactly "SUCCESS", otherwise "fail"
#
#     - If time, user or src_ip is missing, its value is None. The key is still there.
#     - A missing outcome is "fail". It is never None.
#     - actor, client and outcome can each be missing or None. That must not crash.
#
# Example 1
#     Input:   record = okta
#     Output:  {"time": "2026-01-05T10:00:00Z", "source": "okta", "user": "dana@example.com",
#               "src_ip": "203.0.113.50", "action": "login", "outcome": "ok"}
#     Why:     the same facts, with common names and a lower case user.
#
# Example 2
#     Input:   record = {"actor": None}
#     Output:  {"time": None, "source": "okta", "user": None,
#               "src_ip": None, "action": "login", "outcome": "fail"}
#     Why:     nothing is known, but all six keys are there.
#
# Good to know
#     - Problem 4 already does part of the work. You may call your own function.
#     - None has no lower(). Check for it first.
# =============================================================================
def normalise_okta(record):
    return None  # Write your code here


# =============================================================================
# 6. Normalise Three Sources                                            Medium
#
# You are given source, a text, and record, a dictionary from that source.
# Return the same six keys as in problem 5. This is where the values come from:
#
#     key         source "okta"                 source "aws"                      source "sshd"
#     "time"      published                     eventTime                         time
#     "source"    "okta"                        "aws"                             "sshd"
#     "user"      alternateId inside actor      userName inside userIdentity      user
#     "src_ip"    ipAddress inside client       sourceIPAddress                   src_ip
#     "action"    "login"                       "login"                           "login"
#     "outcome"   "ok" when result inside       "ok" when ConsoleLogin inside     "ok" when outcome
#                 outcome is "SUCCESS"          responseElements is "Success"     is "ok"
#
#     - The other rules are the same as in problem 5, for all three sources: user is in lower
#       case, missing values are None, and an outcome that is not "ok" is "fail".
#     - An sshd record is a dictionary such as the one that problem 3 returns. Its other keys
#       (host, port and method) don't appear in the result.
#     - Any other source raises a ValueError. Don't return None for it.
#
# Example 1
#     Input:   source = "aws", record = aws
#     Output:  {"time": "2026-01-05T10:00:00Z", "source": "aws", "user": "lee",
#               "src_ip": "192.0.2.10", "action": "login", "outcome": "ok"}
#     Why:     the names come from the aws column.
#
# Example 2
#     Input:   source = "fax", record = {}
#     Output:  raises ValueError
#     Why:     nobody told the code about "fax". That is a mistake somebody must fix.
#
# Good to know
#     - You may call your functions from problems 4 and 5.
#     - See "Raising an error yourself" in notes.md.
# =============================================================================
def normalise(source, record):
    return None  # Write your code here


# =============================================================================
# 7. Decode Hidden Text                                                   Easy
#
# Base64 writes any data using only letters, digits, +, / and =. It hides text from a quick look,
# but it is not encryption: anybody can decode it. PowerShell (the Windows command tool) turns
# text into bytes with UTF-16LE before it applies Base64. Python calls that "utf-16-le".
#
# You are given encoded, a text. Undo both steps and return the original text.
# Return None if encoded is not valid Base64, or if its bytes are not valid UTF-16LE.
# A character that doesn't belong in Base64, such as "!", makes it invalid.
#
# Example 1
#     Input:   encoded = "dwBoAG8AYQBtAGkA"
#     Output:  "whoami"
#     Why:     whoami is a command that shows the current user.
#
# Example 2
#     Input:   encoded = "abc"
#     Output:  None
#     Why:     the length of Base64 text must be a multiple of 4.
#
# Example 3
#     Input:   encoded = "YQ=="
#     Output:  None
#     Why:     this is valid Base64, but it holds one byte. UTF-16LE needs at least two.
#
# Good to know
#     - See "Base64" in notes.md, especially validate=True.
# =============================================================================
def decode_text(encoded):
    return None  # Write your code here


# =============================================================================
# 8. Is This the Encoding Flag?                                         Medium
#
# A flag is an option in a command that begins with "-". PowerShell's flag -EncodedCommand says
# that a Base64 command comes next. PowerShell also accepts shorter forms of it.
#
# You are given word, one word of a command. Return True if it is one of these, otherwise False:
#
#     - "-EncodedCommand"
#     - "-EncodedCommand" with letters cut off the END, down to "-e". So "-enc" counts.
#     - "-ec", a special short name
#
# Upper and lower case don't matter. "-" alone doesn't count, and neither does a word without
# the "-".
#
# Example 1
#     Input:   word = "-enc"
#     Output:  True
#     Why:     it is the start of -EncodedCommand.
#
# Example 2
#     Input:   word = "-ENCO"
#     Output:  True
#     Why:     the case doesn't matter.
#
# Example 3
#     Input:   word = "-ep"
#     Output:  False
#     Why:     -ep means ExecutionPolicy, another flag. "encodedcommand" doesn't begin with "ep".
#
# Good to know
#     - text.startswith(...) can also be asked the other way round. See "Short forms" in notes.md.
# =============================================================================
def is_encoding_flag(word):
    return None  # Write your code here


# =============================================================================
# 9. Decode a PowerShell Command                                        Medium
#
# You are given command, one full command as text. Its words are separated by spaces.
# Find the first word that is an encoding flag (problem 8). The word right after it is the
# encoded text. Return it decoded (problem 7).
#
# Return None if there is no encoding flag, if no word follows it, or if that word can't be
# decoded. Other flags, such as -nop, can come first.
#
# Example 1
#     Input:   command = "powershell.exe -nop -enc dwBoAG8AYQBtAGkA"
#     Output:  "whoami"
#     Why:     -nop is another flag. -enc is the one that counts.
#
# Example 2
#     Input:   command = "powershell -ep bypass -File a.ps1"
#     Output:  None
#     Why:     none of these flags is an encoding flag.
#
# Example 3
#     Input:   command = "powershell -enc abc"
#     Output:  None
#     Why:     "abc" is not valid Base64.
#
# Good to know
#     - This needs your functions from problems 7 and 8, so finish those first.
#     - The case of the flag doesn't matter, but the case of the Base64 text does. Don't change it.
# =============================================================================
def decode_powershell(command):
    return None  # Write your code here


# =============================================================================
# 10. Why Is This Command Suspicious?                                     Hard
#
# You are given command, one full command as text.
# Return a sorted list of reasons. Each reason appears at most once. Return [] if there are none.
#
#     "encoded"    problem 9 finds and decodes hidden text in the command.
#     "download"   the text contains DownloadString, DownloadFile or Invoke-WebRequest, or
#                  iwr as a whole word. iwr is PowerShell's short name for Invoke-WebRequest.
#                  Inside a longer word, such as myiwrfile, iwr doesn't count.
#     "hidden"     the text has the flag -WindowStyle, and the next word is hidden. This hides
#                  the window from the user. Forms with letters cut off the end count too, down
#                  to -w.
#
#     - Look for "download" and "hidden" in the command AND in the decoded text.
#       A match in one of them is enough.
#     - Upper and lower case never matter.
#
# Example 1
#     Input:   command = "powershell -w hidden iwr http://x"
#     Output:  ["download", "hidden"]
#     Why:     iwr downloads, and -w hidden is short for -WindowStyle hidden.
#
# Example 2
#     Input:   command = "powershell -W Hidden -e SQBXAFIAIABoAHQAdABwADoALwAvAHgA"
#     Output:  ["download", "encoded", "hidden"]
#     Why:     the encoded text is "IWR http://x", so the download was hidden inside it.
#
# Example 3
#     Input:   command = "powershell Get-Item myiwrfile.txt"
#     Output:  []
#     Why:     iwr is only part of a longer word here.
#
# Good to know
#     - This needs your function from problem 9. It returns None for most commands.
#     - \b in a regex is the edge of a word. See "Whole words" in notes.md.
# =============================================================================
def suspicious_command(command):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    def enc(text):
        return base64.b64encode(text.encode("utf-16-le")).decode()

    head = "Jan  5 10:00:01 web-01 sshd[812]: "
    tail = " from 203.0.113.50 port 52144 ssh2"
    failed = {"time": "Jan  5 10:00:01", "host": "web-01", "user": "dana", "src_ip": "203.0.113.50",
              "port": 52144, "method": "password", "outcome": "fail"}

    okta = {"published": "2026-01-05T10:00:00Z", "actor": {"alternateId": "Dana@Example.com"},
            "client": {"ipAddress": "203.0.113.50"}, "outcome": {"result": "SUCCESS"}}
    aws = {"eventTime": "2026-01-05T10:00:00Z", "userIdentity": {"userName": "Lee"},
           "sourceIPAddress": "192.0.2.10", "responseElements": {"ConsoleLogin": "Success"}}
    from_okta = {"time": "2026-01-05T10:00:00Z", "source": "okta", "user": "dana@example.com",
                 "src_ip": "203.0.113.50", "action": "login", "outcome": "ok"}
    from_aws = {**from_okta, "source": "aws", "user": "lee", "src_ip": "192.0.2.10"}
    nothing = {"time": None, "source": "okta", "user": None, "src_ip": None, "action": "login",
               "outcome": "fail"}

    def unknown_source():
        try:
            return normalise("fax", {})
        except ValueError:
            return "ValueError"

    main([
        ("Find the Process Number", "find_pid", [
            (["web-01 sshd[812]: Connection closed"], 812),
            (["web-01 cron[77]: job started"], None),
            (["port 22 sshd[7]: ready"], 7),
            (["sshd: no number, port 22"], None),
            (["sshd[812]: hello sshd[99]"], 812),
        ]),
        ("Read the Last Address", "last_address", [
            (["dana from 203.0.113.50 port 52144"], ("203.0.113.50", 52144)),
            (["x from 1.1.1.1 port 22 from 203.0.113.50 port 52144"], ("203.0.113.50", 52144)),
            (["from 1.1.1.1 port 22 was closed"], None),
            (["nothing to see here"], None),
        ]),
        ("Parse an SSH Login Line", "parse_sshd", [
            ([head + "Failed password for dana" + tail], failed),
            (["Jan  5 10:02:11 web-01 sshd[830]: Accepted publickey for lee from 192.0.2.10 port 40022 "
              "ssh2: ED25519 SHA256:abc"],
             {"time": "Jan  5 10:02:11", "host": "web-01", "user": "lee", "src_ip": "192.0.2.10",
              "port": 40022, "method": "publickey", "outcome": "ok"}),
            ([head + "Connection closed by 203.0.113.50 port 1"], None),
            ([head + "Failed password for x from 1.1.1.1 port 22 ssh2" + tail],
             {**failed, "user": "x from 1.1.1.1 port 22 ssh2"}),
            (["Jan 15 10:00:03 web-01 sshd[812]: Failed password for invalid user Admin from 203.0.113.50 "
              "port 52146 ssh2"], {**failed, "time": "Jan 15 10:00:03", "user": "Admin", "port": 52146}),
            ([head + "Failed password for invalid user x from 1.1.1.1 port 22 ssh2: y" + tail],
             {**failed, "user": "x from 1.1.1.1 port 22 ssh2: y"}),
            (["Jan  5 10:00:01 web-01 cron[1]: Failed password for dana" + tail], None),
            ([head + "Failed password for dana" + tail + " again"], None),
        ]),
        ("Look Inside Safely", "get_inner", [
            ([okta, "actor", "alternateId"], "Dana@Example.com"),
            ([{"actor": None}, "actor", "alternateId"], None),
            ([{}, "actor", "alternateId"], None),
            ([{"actor": {}}, "actor", "alternateId"], None),
            ([{"actor": "dana"}, "actor", "alternateId"], None),
        ]),
        ("Normalise an Okta Login", "normalise_okta", [
            ([okta], from_okta),
            ([{"actor": None}], nothing),
            ([{**okta, "outcome": {"result": "FAILURE"}}], {**from_okta, "outcome": "fail"}),
            ([{**okta, "outcome": None, "client": None}], {**from_okta, "outcome": "fail", "src_ip": None}),
            ([{}], nothing),
        ]),
        ("Normalise Three Sources", "normalise", [
            (["aws", aws], from_aws),
            Check('normalise("fax", {}) must raise a ValueError', unknown_source, "ValueError"),
            (["okta", okta], from_okta),
            (["sshd", failed], {**from_okta, "time": "Jan  5 10:00:01", "source": "sshd", "user": "dana",
                                "outcome": "fail"}),
            (["sshd", {**failed, "user": "Dana", "outcome": "ok"}],
             {**from_okta, "time": "Jan  5 10:00:01", "source": "sshd", "user": "dana"}),
            (["aws", {"userIdentity": None, "responseElements": None}], {**nothing, "source": "aws"}),
            (["okta", {"actor": None}], nothing),
            (["sshd", {}], {**nothing, "source": "sshd"}),
        ]),
        ("Decode Hidden Text", "decode_text", [
            (["dwBoAG8AYQBtAGkA"], "whoami"),
            (["abc"], None),
            (["YQ=="], None),
            (["dwBo!AG8AYQBtAGkA"], None),
            ([enc("IWR http://x")], "IWR http://x"),
        ]),
        ("Is This the Encoding Flag?", "is_encoding_flag", [
            (["-enc"], True),
            (["-ENCO"], True),
            (["-ep"], False),
            (["-ec"], True),
            (["-e"], True),
            (["-EncodedCommand"], True),
            (["-"], False),
            Check('the answers for "enc" and "xenc", which have no "-"',
                  lambda: [is_encoding_flag("enc"), is_encoding_flag("xenc")], [False, False]),
        ]),
        ("Decode a PowerShell Command", "decode_powershell", [
            (["powershell.exe -nop -enc dwBoAG8AYQBtAGkA"], "whoami"),
            (["powershell -ep bypass -File a.ps1"], None),
            (["powershell -enc abc"], None),
            (["powershell.exe -EC dwBoAG8AYQBtAGkA"], "whoami"),
            (["powershell -ep bypass -EncodedCommand dwBoAG8AYQBtAGkA"], "whoami"),
            (["powershell Get-Date"], None),
            (["powershell -enc"], None),
            (["powershell -nop dwBoAG8AYQBtAGkA"], None),
        ]),
        ("Why Is This Command Suspicious?", "suspicious_command", [
            (["powershell -w hidden iwr http://x"], ["download", "hidden"]),
            (["powershell -W Hidden -e SQBXAFIAIABoAHQAdABwADoALwAvAHgA"], ["download", "encoded", "hidden"]),
            (["powershell Get-Item myiwrfile.txt"], []),
            (["powershell Get-Date"], []),
            (["powershell (new-object net.webclient).downloadstring('http://x')"], ["download"]),
            (["powershell -enc dwBoAG8AYQBtAGkA"], ["encoded"]),
            (["powershell -WindowStyle Normal Get-Item hidden"], []),
            (["powershell -enc " + enc("powershell -Window HIDDEN Get-Date")], ["encoded", "hidden"]),
        ]),
    ])
