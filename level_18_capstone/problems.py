"""
Level 18: Capstone Investigation

Read notes.md first. Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_18_capstone/problems.py       run, and stop at the first unsolved problem
    python3 level_18_capstone/problems.py 3     run only problem 3

The case
    You are on call at Larkfield, an invented software company. It is the evening of Wednesday
    11 March 2026. A stranger has emailed the finance team and claims to have "customer files".
    There is no proof attached. Did someone get in, how, and what did they reach?

    Staff work from the office, from home or through the VPN. The company pays for a security
    scanner. Some staff travel. Service accounts (accounts for programs) start with "svc-".

The files in data/, from 9 to 11 March 2026
    idp.jsonl      the identity provider, where staff sign in: passwords, MFA pushes, sessions
    aws.jsonl      AWS CloudTrail, the log of who did what in the Amazon cloud
    github.jsonl   the GitHub audit log, about the company's code
    context.json   GitHub login names, shared IPs, approved scanner IPs

    Some lines are broken, some fields are missing or null (None in Python), and the records are
    out of order.

An event
    Problems 1 to 3 turn the three kinds of records into one common format. It is called an event,
    and it has exactly these eight keys:

    {"time": 100, "source": "aws", "identity": "svc-app", "ip": "192.0.2.1", "action": "GetObject",
     "success": True, "target": "photos/a.png", "key": "KEY1"}

    time       UTC seconds since the start of 1970, a whole number
    source     "idp", "aws" or "github"
    identity   the account, in one common spelling, or None
    ip         the IP address, or None
    action     what was done, in the words of the source
    success    True or False
    target     what it was done to, or None
    key        the ID of the AWS access key that was used, or None

    Problems 5 to 10 work with a timeline, which is a list of events. Their examples are invented.
    They show only the keys that matter, and use short IPs such as "A" or "HOME" and small times.

The tests on the real logs
    The last test of each problem uses the real logs. It tells you only right or wrong, so that it
    doesn't spoil the case. It needs your earlier problems, so solve them in order.
    When all is solved, write the report. The template is in notes.md.
"""
import ipaddress
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

# Provided. Do not change.
PASSWORD = "user.authentication.password"   # the action of a password check
PUSH = "user.mfa.push"                      # the action of an MFA push


def load_context(folder):
    """Provided. Return the dictionary in context.json: github_logins, shared_ips, approved_scanners."""
    return json.loads((Path(folder) / "context.json").read_text())


def iso(seconds):
    """Provided. iso(0) gives "1970-01-01T00:00:00Z"."""
    return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# =============================================================================
# 1. Read One GitHub Record                                               Easy
#
# To normalise means to turn a record into the common format.
#
# You are given:
#     record   normally a dictionary such as
#              {"@timestamp": 100999, "action": "git.clone", "actor": "Dana-Codes",
#               "actor_ip": "192.0.2.1", "repo": "corp/web"}
#     logins   a dictionary: GitHub login in lower case -> identity
#
# Return an event with all eight keys:
#     time       "@timestamp" is in MILLISECONDS. Turn it into whole seconds, and never round up
#     source     "github"
#     identity   look up "actor", in lower case, in logins. If it isn't there, use the lower-case
#                login itself
#     ip         "actor_ip"
#     action     "action"
#     success    always True
#     target     "repo"
#     key        always None
#
# If "actor", "actor_ip" or "repo" is missing or None, use None for that value.
# Return None instead of an event if the record is bad:
#     - it isn't a dictionary
#     - "@timestamp" isn't an int
#     - "action" is missing or None
#
# Example 1
#     Input:   the record above, logins = {"dana-codes": "dana.reyes"}
#     Output:  {"time": 100, "source": "github", "identity": "dana.reyes", "ip": "192.0.2.1",
#               "action": "git.clone", "success": True, "target": "corp/web", "key": None}
#     Why:     100999 milliseconds is 100 full seconds.
#
# Example 2
#     Input:   the same record, but "@timestamp" is "yesterday"
#     Output:  None
#     Why:     we can't put it in the timeline without a time.
# =============================================================================
def normalise_github(record, logins):
    return None  # Write your code here


# =============================================================================
# 2. Read One Identity Provider Record                                  Medium
#
# You are given record, normally a dictionary such as
#     {"published": "1970-01-01T00:01:40.900Z",
#      "eventType": "user.session.start",
#      "actor": {"alternateId": "Dana.Reyes@corp.example"},
#      "client": {"ipAddress": "192.0.2.1"},
#      "outcome": {"result": "SUCCESS"}}
#
# Return an event with all eight keys. A dot means one level deeper:
#     time       "published" as UTC seconds, an int. Drop parts of a second, and never round up
#     source     "idp"
#     identity   actor.alternateId, in lower case, without the "@" and everything after it
#     ip         client.ipAddress
#     action     "eventType"
#     success    True if outcome.result is "SUCCESS", otherwise False
#     target     always None
#     key        always None
#
# "actor", "client" and "outcome" can be missing or None, and so can the fields inside them.
# The identity or IP is then None, and success is False.
# Return None instead of an event if the record is bad:
#     - it isn't a dictionary
#     - "eventType" is missing or None
#     - "published" is missing, None, or not a time
#     - "published" has no offset. The offset says how far a time is from UTC. "Z" means UTC, and
#       "+02:00" means two hours ahead of UTC
#
# Example 1
#     Input:   the record above
#     Output:  {"time": 100, "source": "idp", "identity": "dana.reyes", "ip": "192.0.2.1",
#               "action": "user.session.start", "success": True, "target": None, "key": None}
#
# Example 2
#     Input:   the same record, but "published" is "1970-01-01T02:01:40+02:00"
#     Output:  the same event, with "time": 100
#     Why:     02:01:40 at +02:00 is the same moment as 00:01:40 in UTC.
#
# Example 3
#     Input:   the same record, but "published" is "1970-01-01T00:01:40"
#     Output:  None
#     Why:     without an offset we would have to guess the real time.
#
# Good to know
#     - See "Reading a time" and "Fields inside fields" in notes.md.
#     - Problem 3 needs the same time rules. You may write a small helper function for them.
# =============================================================================
def normalise_idp(record):
    return None  # Write your code here


# =============================================================================
# 3. Read One AWS Record                                                  Hard
#
# You are given record, normally a dictionary such as
#     {"eventTime": "1970-01-01T00:01:40Z",
#      "eventName": "GetObject",
#      "sourceIPAddress": "192.0.2.1",
#      "userIdentity": {"type": "IAMUser", "userName": "svc-app", "accessKeyId": "KEY1"},
#      "requestParameters": {"bucketName": "photos", "key": "2026/a.png"},
#      "responseElements": None}
#
# In AWS, a bucket is like a top folder for files, and an object is one file in it. GetObject reads
# one object. CreateAccessKey makes a new access key, which is a credential for AWS.
#
# Return an event with all eight keys:
#     time       "eventTime", with the same rules as in problem 2
#     source     "aws"
#     identity   userIdentity.userName. If there is none AND userIdentity.type is "AssumedRole", use
#                the part of userIdentity.principalId after the ":". Otherwise None.
#                Lower case, without the "@" and everything after it
#     ip         "sourceIPAddress" if it is a valid IP address, otherwise None. AWS sometimes puts
#                the name of a service there
#     action     "eventName"
#     success    False if there is an "errorCode", otherwise True
#     target     for GetObject: the text "bucket/key", from requestParameters.bucketName and
#                    requestParameters.key
#                for CreateAccessKey: the ID of the NEW key, from
#                    responseElements.accessKey.accessKeyId
#                for any other action, or if a part is missing: None
#     key        userIdentity.accessKeyId, the key that made the call
#
# "userIdentity", "requestParameters", "responseElements" and any field inside them can be missing
# or None. Use None for the value then. A None "errorCode" is the same as no "errorCode".
# Return None instead of an event if the record is bad:
#     - it isn't a dictionary
#     - "eventName" is missing or None
#     - "eventTime" is bad, by the rules for "published" in problem 2
#
# Example 1
#     Input:   the record above
#     Output:  {"time": 100, "source": "aws", "identity": "svc-app", "ip": "192.0.2.1",
#               "action": "GetObject", "success": True, "target": "photos/2026/a.png",
#               "key": "KEY1"}
#
# Example 2
#     Input:   the same record, but "eventName" is "ListBuckets" and "userIdentity" is
#              {"type": "AssumedRole", "principalId": "AROA1:Dana.Reyes@corp.example"}
#     Output:  {"time": 100, "source": "aws", "identity": "dana.reyes", "ip": "192.0.2.1",
#               "action": "ListBuckets", "success": True, "target": None, "key": None}
#     Why:     a role is a set of permissions that a person borrows. The person's name is in
#              principalId.
#
# Example 3
#     Input:   {"eventTime": "1970-01-01T00:01:40Z", "eventName": "CreateAccessKey",
#               "sourceIPAddress": "config.amazonaws.com", "errorCode": "AccessDenied",
#               "responseElements": None}
#     Output:  {"time": 100, "source": "aws", "identity": None, "ip": None,
#               "action": "CreateAccessKey", "success": False, "target": None, "key": None}
#     Why:     the call was refused, so there is no new key. It is still a good event.
#
# Good to know
#     - ipaddress.ip_address(text) raises a ValueError if the text isn't an IP address.
# =============================================================================
def normalise_aws(record):
    return None  # Write your code here


# =============================================================================
# 4. Load All Logs into One Timeline                                    Medium
#
# You are given folder, the path of a folder with idp.jsonl, aws.jsonl, github.jsonl and
# context.json. Each line of a .jsonl file is one record, written as JSON.
# This problem uses your problems 1 to 3.
#
# Return a tuple (events, bad):
#     events   all events in one list, sorted by time, oldest first
#     bad      how many lines were bad
#
#     - Read idp first, then aws, then github. Events with the same time stay in reading order.
#     - The logins for problem 1 are the "github_logins" from load_context(folder).
#     - Skip blank lines. They aren't bad.
#     - A line is bad if it isn't valid JSON, or if your problem 1, 2 or 3 returns None for it.
#       Go on with the next line.
#
# Example 1
#     Input:   idp.jsonl:     a good record at second 50, then a blank line
#              aws.jsonl:     a line that is cut off in the middle, then a good record at second 50
#              github.jsonl:  the word null, then a good record at second 20
#     Output:  events are github (20), idp (50), aws (50), and bad is 2
#     Why:     null is valid JSON, but it isn't a dictionary.
#
# Example 2
#     Input:   three empty log files
#     Output:  ([], 0)
#
# Good to know
#     - json.loads raises json.JSONDecodeError for a broken line.
#     - Python's sort keeps the order of equal items.
# =============================================================================
def load_all(folder):
    return None  # Write your code here


# =============================================================================
# 5. When Did Each Password Spray Start?                                  Hard
#
# In a password spray, one IP tries passwords on many different accounts.
#
# You are given:
#     timeline    a list of events, sorted by time
#     min_users   how many DIFFERENT identities are needed
#     minutes     the length of the time window
#
# Use only events with the action PASSWORD (see the top of this file), with success False, and with
# both an IP and an identity (not None). Look at each IP separately.
#
# A window begins at one of the IP's failures and lasts `minutes` minutes. Both ends are included.
# An IP is a sprayer if one of its windows holds at least min_users different identities.
# Return a normal dictionary: each such IP -> the time of the failure that begins its EARLIEST such
# window. Return {} if there are none.
#
# Example 1
#     Input:   min_users = 3, minutes = 10, timeline = these failures:
#              [{"time": 0,    "identity": "ana", "ip": "A", "action": PASSWORD, "success": False},
#               {"time": 2000, "identity": "ben", "ip": "A", "action": PASSWORD, "success": False},
#               {"time": 2060, "identity": "cy",  "ip": "A", "action": PASSWORD, "success": False},
#               {"time": 2600, "identity": "dee", "ip": "A", "action": PASSWORD, "success": False}]
#     Output:  {"A": 2000}
#     Why:     2000 to 2600 is exactly 10 minutes. The lonely failure at 0 isn't part of it.
#
# Example 2
#     Input:   the same timeline, min_users = 3, minutes = 9
#     Output:  {}
#     Why:     the window from 2000 ends at 2540, so dee is outside.
#
# Good to know
#     - Times are in seconds, and the window is in minutes.
#     - See "Sliding windows" in notes.md.
# =============================================================================
def spray_starts(timeline, min_users, minutes):
    return None  # Write your code here


# =============================================================================
# 6. Which Passwords Did the Spray Find?                                  Easy
#
# You are given:
#     timeline    a list of events
#     starts      a dictionary: IP -> start time, as in problem 5
#     approved    a list of IPs that are allowed to do this, such as a security scanner
#
# Return a normal dictionary: IP -> sorted list of the identities whose password worked.
# Count an event only if ALL of these are true:
#     - the action is PASSWORD, success is True, and the identity isn't None
#     - its IP is in starts, and isn't in approved
#     - its time is at or after the start of that IP
# List each identity once. Leave out an IP where no password worked.
#
# Example 1
#     Input:   starts = {"A": 100, "S": 100}, approved = ["S"], timeline =
#              [{"time": 40,  "identity": "zoe", "ip": "A", "action": PASSWORD, "success": True},
#               {"time": 100, "identity": "ben", "ip": "A", "action": PASSWORD, "success": True},
#               {"time": 150, "identity": "ana", "ip": "A", "action": PASSWORD, "success": True},
#               {"time": 170, "identity": "cy",  "ip": "S", "action": PASSWORD, "success": True}]
#     Output:  {"A": ["ana", "ben"]}
#     Why:     zoe was before the start, and S is approved.
#
# Example 2
#     Input:   the same timeline, starts = {"A": 500}, approved = []
#     Output:  {}
# =============================================================================
def spray_hits(timeline, starts, approved):
    return None  # Write your code here


# =============================================================================
# 7. Which Accounts Were Really Entered?                                Medium
#
# A password alone isn't enough to get in. An MFA push must be approved too. That is a message on
# the user's phone that asks "is this you?". A push event has the IP of the login that asked for it,
# not the IP of the phone. success is False if the user rejected it or didn't answer.
#
# You are given:
#     timeline    a list of events
#     starts      a dictionary: IP -> start time, as in problem 5
#     hits        a dictionary: IP -> list of identities, as in problem 6
#
# For each IP and each of its identities in hits, use only the events with that IP AND identity:
#     password_at   the time of the first successful PASSWORD event at or after the IP's start
#     approved_at   the time of the first successful PUSH event at or after password_at
#     denied        how many PUSH events failed from password_at to approved_at (both included)
#
# Return a normal dictionary: identity -> {"password_at": ..., "approved_at": ..., "denied": ...}
# Leave out an identity without an approved push. If an identity was entered from two IPs, keep only
# the one with the earliest password_at.
#
# Example 1
#     Input:   starts = {"A": 50}, hits = {"A": ["ana"]}, timeline =
#              [{"time": 100, "identity": "ana", "ip": "A", "action": PASSWORD, "success": True},
#               {"time": 110, "identity": "ana", "ip": "A", "action": PUSH,     "success": False},
#               {"time": 130, "identity": "ana", "ip": "A", "action": PUSH,     "success": True},
#               {"time": 140, "identity": "ana", "ip": "A", "action": PUSH,     "success": False}]
#     Output:  {"ana": {"password_at": 100, "approved_at": 130, "denied": 1}}
#     Why:     the push at 140 came after the approval, so it isn't counted.
#
# Example 2
#     Input:   starts = {"A": 50}, hits = {"A": ["ben"]}, timeline =
#              [{"time": 150, "identity": "ben", "ip": "A", "action": PASSWORD, "success": True},
#               {"time": 160, "identity": "ben", "ip": "A", "action": PUSH,     "success": False},
#               {"time": 170, "identity": "ben", "ip": "B", "action": PUSH,     "success": True}]
#     Output:  {}
#     Why:     the approved push belongs to a login from another IP.
# =============================================================================
def compromised(timeline, starts, hits):
    return None  # Write your code here


# =============================================================================
# 8. Follow the Attacker                                                  Hard
#
# To pivot means to use one fact to find the next: from an account to an IP, and from that IP to
# another account. A compromised account is one that the attacker got into.
#
# You are given:
#     timeline     a list of events, in ANY order
#     seeds        a dictionary: identity -> time of compromise. You already know about these
#     shared_ips   a list of IPs that many people use, such as the office
#
# Use only successful events that have an identity and an IP. Ignore the shared IPs completely.
# "First use" is the time of the earliest such event of one identity from one IP.
#
#     1. An IP is an attacker IP if a compromised identity's first use of it is at or after that
#        identity's time of compromise.
#     2. Every identity that used an attacker IP is compromised. Its time of compromise is its
#        first use of any attacker IP. If it already has an earlier time, keep the earlier one.
#     3. Each find can lead to more. Repeat 1 and 2 until nothing changes.
#
# Return {"identities": {identity: time of compromise}, "ips": sorted list of attacker IPs}.
# The seeds are always in "identities". Don't change the seeds dictionary you were given.
#
# Example 1
#     Input:   seeds = {"ana": 500}, shared_ips = ["OFFICE"], timeline =
#              [{"time": 100, "identity": "ana", "ip": "HOME",   "success": True},
#               {"time": 500, "identity": "ana", "ip": "A",      "success": True},
#               {"time": 600, "identity": "ana", "ip": "HOME",   "success": True},
#               {"time": 650, "identity": "cy",  "ip": "HOME",   "success": True},
#               {"time": 700, "identity": "ben", "ip": "A",      "success": True},
#               {"time": 750, "identity": "dee", "ip": "A",      "success": False},
#               {"time": 800, "identity": "ben", "ip": "B",      "success": True},
#               {"time": 850, "identity": "ana", "ip": "OFFICE", "success": True},
#               {"time": 860, "identity": "eli", "ip": "OFFICE", "success": True}]
#     Output:  {"identities": {"ana": 500, "ben": 700}, "ips": ["A", "B"]}
#     Why:     A is new for ana, so it is an attacker IP. It leads to ben, and ben leads to B.
#              ana used HOME before 500, so HOME is her own. dee's login failed.
#
# Example 2
#     Input:   the same timeline and shared_ips, seeds = {"cy": 9000}
#     Output:  {"identities": {"cy": 9000}, "ips": []}
#     Why:     cy uses no new IP after 9000.
#
# Good to know
#     - Work through example 1 on paper first.
#     - A loop that runs until nothing changes: see "Pivoting" in notes.md.
# =============================================================================
def pivot(timeline, seeds, shared_ips):
    return None  # Write your code here


# =============================================================================
# 9. What Did the Attacker Reach?                                       Medium
#
# The blast radius is everything that the attacker reached.
#
# You are given:
#     timeline     a list of events
#     identities   the compromised identities, a list or a dictionary (`in` works for both)
#     ips          a list of the attacker IPs
#
# Use an event only if success is True, the target isn't None, its identity is in identities AND its
# IP is in ips. Return a dictionary with exactly these keys:
#
#     "repos"      sorted list of the different targets of "git.clone". A clone is a full copy of a
#                  repository, which is a project's code
#     "buckets"    a normal dictionary: bucket -> number of DIFFERENT objects read with "GetObject".
#                  The target is "bucket/object". The bucket ends at the FIRST "/"
#     "new_keys"   sorted list of the different targets of "CreateAccessKey"
#
# Example 1
#     Input:   identities = ["ana"], ips = ["A"], timeline =
#              these events. All of them have "identity": "ana":
#              [{"ip": "A",    "action": "git.clone", "success": True,  "target": "corp/web"},
#               {"ip": "HOME", "action": "git.clone", "success": True,  "target": "corp/docs"},
#               {"ip": "A",    "action": "GetObject", "success": True,  "target": "photos/25/a.png"},
#               {"ip": "A",    "action": "GetObject", "success": True,  "target": "photos/25/a.png"},
#               {"ip": "A",    "action": "GetObject", "success": True,  "target": "photos/26/b.png"},
#               {"ip": "A",    "action": "GetObject", "success": False, "target": "films/c.mp4"}]
#     Output:  {"repos": ["corp/web"], "buckets": {"photos": 2}, "new_keys": []}
#     Why:     one photo was read twice, which is still one object. The read of films was refused.
#              The clone from HOME was ana herself.
#
# Example 2
#     Input:   the same timeline and ips, identities = ["ben"]
#     Output:  {"repos": [], "buckets": {}, "new_keys": []}
#
# Good to know
#     - text.split("/", 1) splits only at the first slash.
# =============================================================================
def blast_radius(timeline, identities, ips):
    return None  # Write your code here


# =============================================================================
# 10. Tell the Story                                                    Medium
#
# A report can't show hundreds of events. Shrink them to a short list: who did what, since when, and
# how often.
#
# You are given timeline, identities and ips, as in problem 9.
# Use the events whose identity is in identities AND whose IP is in ips. Keep failed events too.
# Return a list with one dictionary for each different combination of identity, action and success:
#
#     {"first": "1970-01-01T00:01:00Z", "identity": "ana", "action": "login", "success": False,
#      "count": 2}
#
#     first    the time of the earliest event in the group, as text from iso (at the top of this file)
#     count    how many events are in the group
#
# Sort by first, then identity, then action, then success (False before True).
# Return [] if nothing matches.
#
# Example 1
#     Input:   identities = ["ana"], ips = ["A"], timeline =
#              [{"time": 60, "identity": "ana", "ip": "A",    "action": "login", "success": False},
#               {"time": 65, "identity": "ana", "ip": "A",    "action": "login", "success": False},
#               {"time": 70, "identity": "ana", "ip": "A",    "action": "login", "success": True},
#               {"time": 80, "identity": "ana", "ip": "HOME", "action": "login", "success": True}]
#     Output:  [{"first": "1970-01-01T00:01:00Z", "identity": "ana", "action": "login",
#                "success": False, "count": 2},
#               {"first": "1970-01-01T00:01:10Z", "identity": "ana", "action": "login",
#                "success": True, "count": 1}]
#     Why:     failures and successes are two groups. The event from HOME doesn't match.
#
# Example 2
#     Input:   the same timeline and ips, identities = ["ben"]
#     Output:  []
#
# Good to know
#     - A sort key can be a tuple. Python compares the first items, and then the next ones.
# =============================================================================
def attack_timeline(timeline, identities, ips):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import hashlib
    import sys
    import tempfile
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    DATA = Path(__file__).resolve().parent / "data"
    SESSION = "user.session.start"

    # Fingerprints of the right answers on the real logs. They tell right from wrong, and nothing else.
    STORED = {
        "number of bad lines": "2c624232cdd22177",
        "idp time": "ffa63906bed8a9b9",
        "idp identity": "b621467b4ff9bdcf",
        "idp ip": "9920d492172e7d64",
        "idp action": "95347f894d1c7ee5",
        "idp success": "74406988c9a62caf",
        "aws time": "579219bd77c950e9",
        "aws identity": "4ff8d54ba892119a",
        "aws ip": "e8e16eae00aeb546",
        "aws action": "933f6c86737e2405",
        "aws success": "b46785980201b180",
        "aws target": "66611fce3a4178c1",
        "aws key": "48b08f213c8e9ee3",
        "github time": "615dedc205369fa6",
        "github identity": "2058115f65095771",
        "github ip": "ad77f7cff1c593ea",
        "github action": "9bbe0bf445624f69",
        "github success": "77cb2f086a419b98",
        "github target": "101bbbdf7be6a00c",
        "timeline": "fd5d29e77f1605f8",
        "spray starts": "802686c12c3efb0e",
        "spray hits": "622299fa707947e0",
        "compromised": "2caabb223e87983a",
        "pivot": "37ba4f564635d147",
        "blast radius": "55d2e277fe33bdfa",
        "attack timeline": "2b3a9014af524ef3",
    }

    def right(name, value):
        try:
            text = json.dumps(value, sort_keys=True)
        except (TypeError, ValueError):
            return False
        return hashlib.sha256(text.encode()).hexdigest()[:16] == STORED[name]

    def need(number, name, value):
        """Return the result of an earlier problem, or stop with a clear message if it is wrong."""
        if not right(name, value):
            raise RuntimeError(f"your problem {number} isn't right on the real logs yet. "
                               f"Run problem {number} first")
        return value

    def real_records(source, function):
        """Check one source on its real log. Return True, or say which values are wrong."""
        events = []
        for line in (DATA / f"{source}.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            event = function(record)
            if event is not None:
                events.append(event)
        events.sort(key=lambda e: e["time"])
        for name in STORED:
            if name.startswith(source + " ") and not right(name, [e[name.split()[1]] for e in events]):
                return f"wrong: the {name.split()[1]} values"
        return True

    def real_github():
        logins = load_context(DATA)["github_logins"]
        return real_records("github", lambda record: normalise_github(record, logins))

    def real_idp():
        return real_records("idp", normalise_idp)

    def real_aws():
        return real_records("aws", normalise_aws)

    def real_load():
        for number, step in enumerate((real_github, real_idp, real_aws), start=1):
            if step() is not True:
                raise RuntimeError(f"your problem {number} isn't right on the real logs yet. "
                                   f"Run problem {number} first")
        events, bad = load_all(DATA)
        return right("timeline", events) and right("number of bad lines", bad)

    def timeline():
        result = load_all(DATA)
        return need(4, "timeline", result[0] if isinstance(result, tuple) else result)

    def context(name):
        return load_context(DATA)[name]

    def get_starts():
        return spray_starts(timeline(), 10, 30)

    def get_hits():
        events = timeline()
        starts = need(5, "spray starts", spray_starts(events, 10, 30))
        return spray_hits(events, starts, context("approved_scanners"))

    def get_compromised():
        return compromised(timeline(), need(5, "spray starts", get_starts()),
                           need(6, "spray hits", get_hits()))

    def get_pivot():
        entered = need(7, "compromised", get_compromised())
        seeds = {name: info["password_at"] for name, info in entered.items()}
        return pivot(timeline(), seeds, context("shared_ips"))

    def get_blast():
        found = need(8, "pivot", get_pivot())
        return blast_radius(timeline(), found["identities"], found["ips"])

    def get_story():
        found = need(8, "pivot", get_pivot())
        return attack_timeline(timeline(), found["identities"], found["ips"])

    def real(description, name, function):
        return Check(f"the real logs in data/: {description}.\n"
                     "    This test tells you only right (True) or wrong (False)",
                     lambda: right(name, function()), True)

    def real_source(source, function):
        return Check(f"the real log data/{source}.jsonl, all records.\n"
                     "    This test tells you only right (True), or which values are wrong", function, True)

    # ----- small cases -----
    logins = {"dana-codes": "dana.reyes"}

    def out(source, identity, ip, action, success, target=None, key=None, time=100):
        return {"time": time, "source": source, "identity": identity, "ip": ip, "action": action,
                "success": success, "target": target, "key": key}

    def hub(when=100999, **changes):
        return {"@timestamp": when, "action": "git.clone", "actor": "Dana-Codes",
                "actor_ip": "192.0.2.1", "repo": "corp/web", **changes}

    def idp(when="1970-01-01T00:01:40.900Z", **changes):
        return {"published": when, "eventType": SESSION, "actor": {"alternateId": "Dana.Reyes@corp.example"},
                "client": {"ipAddress": "192.0.2.1"}, "outcome": {"result": "SUCCESS"}, **changes}

    svc = {"type": "IAMUser", "userName": "svc-app", "accessKeyId": "KEY1"}

    def aws(name="GetObject", user=svc, **changes):
        return {"eventTime": "1970-01-01T00:01:40Z", "eventName": name, "sourceIPAddress": "192.0.2.1",
                "userIdentity": user, "requestParameters": {"bucketName": "photos", "key": "2026/a.png"},
                "responseElements": None, **changes}

    hub_good = out("github", "dana.reyes", "192.0.2.1", "git.clone", True, "corp/web")
    idp_good = out("idp", "dana.reyes", "192.0.2.1", SESSION, True)
    refused = {"eventTime": "1970-01-01T00:01:40Z", "eventName": "CreateAccessKey",
               "sourceIPAddress": "config.amazonaws.com", "errorCode": "AccessDenied",
               "responseElements": None}

    def load_small(idp_text, aws_text, github_text):
        """Write three small log files, and show (time, source) of each event."""
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            (folder / "context.json").write_text(json.dumps(
                {"github_logins": logins, "shared_ips": [], "approved_scanners": []}))
            (folder / "idp.jsonl").write_text(idp_text)
            (folder / "aws.jsonl").write_text(aws_text)
            (folder / "github.jsonl").write_text(github_text)
            events, bad = load_all(folder)
            return [(e["time"], e["source"]) for e in events], bad

    def load_example():
        at_50 = "1970-01-01T00:00:50Z"
        return load_small(json.dumps(idp(at_50)) + "\n\n",
                          '{"eventTime": \n' + json.dumps(aws(eventTime=at_50)) + "\n",
                          "null\n" + json.dumps(hub(20000)) + "\n")

    def load_logins():
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            (folder / "context.json").write_text(json.dumps({"github_logins": logins}))
            (folder / "idp.jsonl").write_text("")
            (folder / "aws.jsonl").write_text("")
            (folder / "github.jsonl").write_text(json.dumps(hub()) + "\n")
            return load_all(folder)

    def ev(time, identity, ip, action=PASSWORD, success=True):
        return {"time": time, "identity": identity, "ip": ip, "action": action, "success": success}

    def fails(ip, *pairs):
        return [ev(time, who, ip, PASSWORD, False) for time, who in pairs]

    def use(time, identity, ip, success=True):
        return {"time": time, "identity": identity, "ip": ip, "success": success}

    def act(action, target, identity="ana", ip="A", success=True):
        return {"identity": identity, "ip": ip, "action": action, "success": success, "target": target}

    def row(first, identity, action, success, count):
        return {"first": first, "identity": identity, "action": action, "success": success, "count": count}

    spray = fails("A", (0, "ana"), (2000, "ben"), (2060, "cy"), (2600, "dee"))
    found = [ev(40, "zoe", "A"), ev(100, "ben", "A"), ev(150, "ana", "A"), ev(170, "cy", "S")]
    chain = [ev(100, "ana", "A"), ev(110, "ana", "A", PUSH, False), ev(130, "ana", "A", PUSH),
             ev(140, "ana", "A", PUSH, False)]
    ben = [ev(150, "ben", "A"), ev(160, "ben", "A", PUSH, False), ev(170, "ben", "B", PUSH)]
    two_ips = [ev(100, "ana", "B"), ev(120, "ana", "B", PUSH), ev(200, "ana", "A"), ev(210, "ana", "A", PUSH)]
    before = [ev(10, "ana", "A"), ev(20, "ana", "A", PUSH), ev(100, "ana", "A"), ev(110, "ana", "A", PUSH, False),
              ev(120, "ana", "A", PUSH, False), ev(130, "ana", "A", PUSH)]
    moves = [use(100, "ana", "HOME"), use(500, "ana", "A"), use(600, "ana", "HOME"), use(650, "cy", "HOME"),
             use(700, "ben", "A"), use(750, "dee", "A", False), use(800, "ben", "B"),
             use(850, "ana", "OFFICE"), use(860, "eli", "OFFICE")]
    long_chain = [use(14, "cy", "Z"), use(13, "cy", "Y"), use(12, "ben", "Y"), use(11, "ben", "X"),
                  use(10, "ana", "X")]
    moved_back = [use(10, "ana", "X"), use(15, "ben", "X"), use(11, "ana", "Y"), use(12, "ben", "Y"),
                  use(13, "ben", "W")]

    def seeds_after_pivot():
        seeds = {"ana": 500}
        pivot(moves, seeds, ["OFFICE"])
        return seeds

    reads = [act("git.clone", "corp/web"), act("git.clone", "corp/docs", ip="HOME"),
             act("GetObject", "photos/25/a.png"), act("GetObject", "photos/25/a.png"),
             act("GetObject", "photos/26/b.png"), act("GetObject", "films/c.mp4", success=False)]
    logins_seen = [ev(60, "ana", "A", "login", False), ev(65, "ana", "A", "login", False),
                   ev(70, "ana", "A", "login"), ev(80, "ana", "HOME", "login")]

    main([
        ("Read One GitHub Record", "normalise_github", [
            ([hub(), logins], hub_good),
            ([hub("yesterday"), logins], None),
            ([hub(5999, actor="New-Person"), logins],
             out("github", "new-person", "192.0.2.1", "git.clone", True, "corp/web", time=5)),
            ([hub(actor=None, actor_ip=None, repo=None), logins],
             out("github", None, None, "git.clone", True)),
            ([hub(action=None), logins], None),
            ([["x"], logins], None),
            real_source("github", real_github),
        ]),
        ("Read One Identity Provider Record", "normalise_idp", [
            ([idp()], idp_good),
            ([idp("1970-01-01T02:01:40+02:00")], idp_good),
            ([idp("1970-01-01T00:01:40")], None),
            ([idp(outcome={"result": "FAILURE"})], {**idp_good, "success": False}),
            ([idp(actor=None, client=None, outcome=None)], out("idp", None, None, SESSION, False)),
            Check('four bad records: "published" is None, "published" is "yesterday", "eventType" is None,\n'
                  "    and the whole record is None. The output shows your answer for each",
                  lambda: [normalise_idp(r) for r in (idp(None), idp("yesterday"), idp(eventType=None), None)],
                  [None] * 4),
            real_source("idp", real_idp),
        ]),
        ("Read One AWS Record", "normalise_aws", [
            ([aws()], out("aws", "svc-app", "192.0.2.1", "GetObject", True, "photos/2026/a.png", "KEY1")),
            ([aws("ListBuckets", {"type": "AssumedRole", "principalId": "AROA1:Dana.Reyes@corp.example"})],
             out("aws", "dana.reyes", "192.0.2.1", "ListBuckets", True)),
            ([refused], out("aws", None, None, "CreateAccessKey", False)),
            ([aws("CreateAccessKey", responseElements={"accessKey": {"accessKeyId": "KEY9"}})],
             out("aws", "svc-app", "192.0.2.1", "CreateAccessKey", True, "KEY9", "KEY1")),
            ([aws(requestParameters=None, errorCode="AccessDenied")],
             out("aws", "svc-app", "192.0.2.1", "GetObject", False, None, "KEY1")),
            ([aws("GetBucketAcl", {"type": "AWSService", "principalId": "X1:helper"})],
             out("aws", None, "192.0.2.1", "GetBucketAcl", True)),
            Check('three bad records: "eventTime" has no offset, "eventName" is None, and the record is a list.\n'
                  "    The output shows your answer for each",
                  lambda: [normalise_aws(r) for r in (aws(eventTime="1970-01-01T00:01:40"), aws(None), ["x"])],
                  [None] * 3),
            real_source("aws", real_aws),
        ]),
        ("Load All Logs into One Timeline", "load_all", [
            Check("Example 1. The output shows ([(time, source) of each event], bad)", load_example,
                  ([(20, "github"), (50, "idp"), (50, "aws")], 2)),
            Check("Example 2: three empty log files", lambda: load_small("", "", ""), ([], 0)),
            Check("one GitHub record from the login Dana-Codes. context.json says that this is dana.reyes",
                  load_logins, ([hub_good], 0)),
            Check("blank lines and lines with only spaces are skipped, and aren't bad",
                  lambda: load_small("\n   \n" + json.dumps(idp()) + "\n", "\n", ""), ([(100, "idp")], 0)),
            Check("the real logs in data/: all events in the right order, and the number of bad lines.\n"
                  "    This test tells you only right (True) or wrong (False)", real_load, True),
        ]),
        ("When Did Each Password Spray Start?", "spray_starts", [
            ([spray, 3, 10], {"A": 2000}),
            ([spray, 3, 9], {}),
            ([fails("A", (0, "ana"), (60, "ana"), (120, "ana"), (180, "ben")), 3, 10], {}),
            ([[ev(0, "ana", "A"), ev(1, "ben", "A"), ev(2, "cy", "A")], 3, 10], {}),
            ([fails("A", (0, "ana"), (60, "ben"), (120, None))
              + fails(None, (200, "ana"), (201, "ben"), (202, "cy")), 3, 10], {}),
            ([fails("A", (0, "ana"), (1, "ben")) + fails("B", (2, "cy"), (3, "dee")), 3, 10], {}),
            ([fails("A", (0, "ana"), (10, "ben"), (5000, "ana"), (5010, "ben"))
              + fails("B", (6000, "ana"), (6000, "cy")), 2, 1], {"A": 0, "B": 6000}),
            real("spray_starts with 10 users and 30 minutes", "spray starts", get_starts),
        ]),
        ("Which Passwords Did the Spray Find?", "spray_hits", [
            ([found, {"A": 100, "S": 100}, ["S"]], {"A": ["ana", "ben"]}),
            ([found, {"A": 500}, []], {}),
            ([[ev(150, "ana", "A"), ev(160, "ana", "A"), ev(170, None, "A")], {"A": 0}, []], {"A": ["ana"]}),
            ([[ev(1, name, "A") for name in ("gus", "cy", "fay", "ana", "eli", "ben", "dee")], {"A": 0}, []],
             {"A": ["ana", "ben", "cy", "dee", "eli", "fay", "gus"]}),
            ([[ev(150, "ana", "A", PUSH), ev(160, "ben", "A", PASSWORD, False), ev(170, "cy", "B")],
              {"A": 0}, []], {}),
            real("spray_hits, with the result of your problem 5", "spray hits", get_hits),
        ]),
        ("Which Accounts Were Really Entered?", "compromised", [
            ([chain, {"A": 50}, {"A": ["ana"]}],
             {"ana": {"password_at": 100, "approved_at": 130, "denied": 1}}),
            ([ben, {"A": 50}, {"A": ["ben"]}], {}),
            ([chain + ben, {"A": 50}, {"A": ["ana", "ben"]}],
             {"ana": {"password_at": 100, "approved_at": 130, "denied": 1}}),
            ([before, {"A": 50}, {"A": ["ana"]}],
             {"ana": {"password_at": 100, "approved_at": 130, "denied": 2}}),
            ([two_ips, {"A": 0, "B": 0}, {"B": ["ana"], "A": ["ana"]}],
             {"ana": {"password_at": 100, "approved_at": 120, "denied": 0}}),
            ([two_ips, {"A": 0, "B": 0}, {"A": ["ana"], "B": ["ana"]}],
             {"ana": {"password_at": 100, "approved_at": 120, "denied": 0}}),
            real("compromised, with the results of your problems 5 and 6", "compromised", get_compromised),
        ]),
        ("Follow the Attacker", "pivot", [
            ([moves, {"ana": 500}, ["OFFICE"]], {"identities": {"ana": 500, "ben": 700}, "ips": ["A", "B"]}),
            ([moves, {"cy": 9000}, ["OFFICE"]], {"identities": {"cy": 9000}, "ips": []}),
            ([long_chain, {"ana": 10}, []],
             {"identities": {"ana": 10, "ben": 11, "cy": 13}, "ips": ["X", "Y", "Z"]}),
            ([moved_back, {"ana": 10}, []], {"identities": {"ana": 10, "ben": 12}, "ips": ["W", "X", "Y"]}),
            ([[use(10, "ana", "X"), use(11, None, "X"), use(12, "ana", None), use(13, "ben", None)],
              {"ana": 10}, []], {"identities": {"ana": 10}, "ips": ["X"]}),
            Check("the seeds dictionary you were given is not changed", seeds_after_pivot, {"ana": 500}),
            real("pivot, from the accounts of your problem 7 and their password_at times", "pivot", get_pivot),
        ]),
        ("What Did the Attacker Reach?", "blast_radius", [
            ([reads, ["ana"], ["A"]], {"repos": ["corp/web"], "buckets": {"photos": 2}, "new_keys": []}),
            ([reads, ["ben"], ["A"]], {"repos": [], "buckets": {}, "new_keys": []}),
            ([[act("git.clone", "corp/z"), act("git.clone", "corp/b"), act("git.clone", "corp/z"),
               act("git.clone", "corp/y"), act("git.clone", "corp/a"), act("git.clone", "corp/x"),
               act("git.clone", "corp/c", identity="zoe"), act("CreateAccessKey", "KEY9"),
               act("CreateAccessKey", "KEY2"), act("CreateAccessKey", None)], {"ana": 500}, ["A"]],
             {"repos": ["corp/a", "corp/b", "corp/x", "corp/y", "corp/z"], "buckets": {}, "new_keys": ["KEY2", "KEY9"]}),
            ([[act("GetObject", "photos/a.png"), act("GetObject", "music/a.mp3"),
               act("GetObject", "music/b.mp3", ip="B"), act("GetObject", None)], ["ana"], ["A", "B"]],
             {"repos": [], "buckets": {"photos": 1, "music": 2}, "new_keys": []}),
            real("blast_radius, with the result of your problem 8", "blast radius", get_blast),
        ]),
        ("Tell the Story", "attack_timeline", [
            ([logins_seen, ["ana"], ["A"]],
             [row("1970-01-01T00:01:00Z", "ana", "login", False, 2),
              row("1970-01-01T00:01:10Z", "ana", "login", True, 1)]),
            ([logins_seen, ["ben"], ["A"]], []),
            ([[ev(60, "ben", "A", "read"), ev(60, "ana", "A", "read"), ev(60, "ana", "A", "login"),
               ev(60, "ana", "A", "login", False)], {"ana": 0, "ben": 0}, ["A"]],
             [row("1970-01-01T00:01:00Z", "ana", "login", False, 1),
              row("1970-01-01T00:01:00Z", "ana", "login", True, 1),
              row("1970-01-01T00:01:00Z", "ana", "read", True, 1),
              row("1970-01-01T00:01:00Z", "ben", "read", True, 1)]),
            ([[ev(90, "ana", "B", "read"), ev(60, "ana", "A", "read"), ev(70, "zoe", "A", "read")],
              ["ana"], ["A", "B"]], [row("1970-01-01T00:01:00Z", "ana", "read", True, 2)]),
            real("attack_timeline, with the result of your problem 8", "attack timeline", get_story),
        ]),
    ])
