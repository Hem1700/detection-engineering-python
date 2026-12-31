import base64
import binascii
import re

SSHD = re.compile(
    r"^(?P<time>\w{3}\s+\d+ [\d:]{8}) (?P<host>\S+) sshd\[\d+\]: "
    r"(?P<result>Failed|Accepted) (?P<method>password|publickey) for (?:invalid user )?"
    r"(?P<user>.*) from (?P<src_ip>\S+) port (?P<port>\d+) ssh2(?:: .*)?$"
)
# The greedy (.*) for the user plus the $ at the end force src_ip to be the LAST "from ... port".


def parse_sshd(line):
    match = SSHD.match(line)
    if match is None:
        return None
    return {
        "time": match["time"],
        "host": match["host"],
        "user": match["user"],
        "src_ip": match["src_ip"],
        "port": int(match["port"]),
        "method": match["method"],
        "outcome": "ok" if match["result"] == "Accepted" else "fail",
    }


def _get(record, *path):
    for key in path:
        if not isinstance(record, dict):
            return None
        record = record.get(key)
    return record


def normalise(source, record):
    if source == "okta":
        when = _get(record, "published")
        user = _get(record, "actor", "alternateId")
        ip = _get(record, "client", "ipAddress")
        worked = _get(record, "outcome", "result") == "SUCCESS"
    elif source == "aws":
        when = _get(record, "eventTime")
        user = _get(record, "userIdentity", "userName")
        ip = _get(record, "sourceIPAddress")
        worked = _get(record, "responseElements", "ConsoleLogin") == "Success"
    elif source == "sshd":
        when, user, ip = record.get("time"), record.get("user"), record.get("src_ip")
        worked = record.get("outcome") == "ok"
    else:
        raise ValueError(f"unknown source: {source}")
    return {
        "time": when,
        "source": source,
        "user": user.lower() if user else None,
        "src_ip": ip,
        "action": "login",
        "outcome": "ok" if worked else "fail",
    }


def decode_powershell(command):
    for flag, value in re.findall(r"\s-(\w+)\s+([A-Za-z0-9+/=]+)", command):
        flag = flag.lower()
        if flag != "ec" and not "encodedcommand".startswith(flag):
            continue
        try:
            return base64.b64decode(value, validate=True).decode("utf-16-le")
        except (binascii.Error, UnicodeDecodeError):
            return None
    return None


def suspicious_command(command):
    decoded = decode_powershell(command)
    text = command + "\n" + (decoded or "")
    reasons = set()
    if decoded is not None:
        reasons.add("encoded")
    if re.search(r"downloadstring|downloadfile|invoke-webrequest|\biwr\b", text, re.IGNORECASE):
        reasons.add("download")
    for flag in re.findall(r"\s-(w\w*)\s+hidden\b", text, re.IGNORECASE):
        if "windowstyle".startswith(flag.lower()):
            reasons.add("hidden")
    return sorted(reasons)
