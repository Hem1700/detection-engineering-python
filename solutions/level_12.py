import base64
import re

SSHD = re.compile(
    r"^(?P<time>\w{3}\s+\d+ [\d:]{8}) (?P<host>\S+) sshd\[\d+\]: "
    r"(?P<result>Failed|Accepted) (?P<method>password|publickey) for (?:invalid user )?"
    r"(?P<user>.*) from (?P<src_ip>\S+) port (?P<port>\d+) ssh2(?:: .*)?$"
)
# The greedy (.*) for the user plus the $ at the end force src_ip to be the LAST "from ... port".


def find_pid(line):
    match = re.search(r"sshd\[(\d+)\]", line)
    return int(match.group(1)) if match else None


def last_address(text):
    match = re.search(r"from (\S+) port (\d+)$", text)
    return (match.group(1), int(match.group(2))) if match else None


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


def get_inner(record, outer, inner):
    inside = record.get(outer)
    return inside.get(inner) if isinstance(inside, dict) else None


def common(source, time, user, src_ip, worked):
    return {
        "time": time,
        "source": source,
        "user": user.lower() if user else None,
        "src_ip": src_ip,
        "action": "login",
        "outcome": "ok" if worked else "fail",
    }


def normalise_okta(record):
    return common("okta", record.get("published"), get_inner(record, "actor", "alternateId"),
                  get_inner(record, "client", "ipAddress"),
                  get_inner(record, "outcome", "result") == "SUCCESS")


def normalise(source, record):
    if source == "okta":
        return normalise_okta(record)
    if source == "aws":
        return common("aws", record.get("eventTime"), get_inner(record, "userIdentity", "userName"),
                      record.get("sourceIPAddress"),
                      get_inner(record, "responseElements", "ConsoleLogin") == "Success")
    if source == "sshd":
        return common("sshd", record.get("time"), record.get("user"), record.get("src_ip"),
                      record.get("outcome") == "ok")
    raise ValueError(f"unknown source: {source}")


def decode_text(encoded):
    try:
        return base64.b64decode(encoded, validate=True).decode("utf-16-le")
    except ValueError:  # covers both bad Base64 and bad UTF-16LE
        return None


def is_encoding_flag(word):
    if not word.startswith("-") or word == "-":
        return False
    name = word[1:].lower()
    return name == "ec" or "encodedcommand".startswith(name)


def decode_powershell(command):
    words = command.split()
    for word, following in zip(words, words[1:]):
        if is_encoding_flag(word):
            return decode_text(following)
    return None


def suspicious_command(command):
    decoded = decode_powershell(command)
    text = (command + "\n" + (decoded or "")).lower()
    reasons = set()
    if decoded is not None:
        reasons.add("encoded")
    if re.search(r"downloadstring|downloadfile|invoke-webrequest|\biwr\b", text):
        reasons.add("download")
    words = text.split()
    for word, following in zip(words, words[1:]):
        if word.startswith("-w") and "-windowstyle".startswith(word) and following == "hidden":
            reasons.add("hidden")
    return sorted(reasons)
