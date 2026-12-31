import json
import re


def hide_emails(text):
    return re.sub(r"[A-Za-z0-9._+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", "[EMAIL]", text)


def hide_aws_keys(text):
    return re.sub(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b", "[AWS_KEY]", text)


def passes_luhn(digits):
    total = 0
    for i, digit in enumerate(reversed(digits)):
        n = int(digit)
        if i % 2 == 1:
            n = n * 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def hide_card(match):
    digits = re.sub(r"[ -]", "", match.group())
    if 13 <= len(digits) <= 19 and passes_luhn(digits):
        return "[CARD]"
    return match.group()


def redact(text):
    text = hide_aws_keys(hide_emails(text))
    return re.sub(r"[0-9](?:[ -]?[0-9])*", hide_card, text)


def release_blockers(old, new, attacks):
    blockers = []
    if new["missed"] > 0:
        blockers.append("missed attacks")
    if new["recall"] < old["recall"]:
        blockers.append("recall dropped")
    if attacks == 0 or 3 / attacks > 0.02:
        blockers.append("too few attacks tested")
    return blockers


def ratio(part, whole):
    return round(part / whole, 3) if whole else None


def evaluate(results):
    attacks = [r for r in results if r["truth"]]
    called_malicious = [r for r in results if r["verdict"] == "malicious"]
    caught = sum(r["truth"] for r in called_malicious)
    decided = sum(r["verdict"] != "needs_human" for r in results)
    return {
        "missed": sum(r["verdict"] == "benign" for r in attacks),
        "recall": ratio(caught, len(attacks)),
        "precision": ratio(caught, len(called_malicious)),
        "automation": ratio(decided, len(results)),
    }


def request_is_allowed(tools, request):
    name = request.get("name")
    return isinstance(name, str) and name in tools and isinstance(request.get("args"), dict)


def run_tool(tools, request, step):
    ok, content = False, "error: not allowed"
    if request_is_allowed(tools, request):
        try:
            result = tools[request["name"]](**request["args"])
            ok, content = True, redact(json.dumps(result))
        except Exception:  # any tool failure must become a message, not a crash
            content = "error: tool failed"
    return {"role": "tool", "step": step, "ok": ok, "content": content}


def is_valid_final(reply, good_steps):
    evidence = reply.get("evidence")
    if reply.get("verdict") not in ("benign", "malicious"):
        return False
    if not isinstance(evidence, list) or not evidence:
        return False
    return all(type(step) is int and step in good_steps for step in evidence)


def run_agent(model, tools, alert, max_steps=5):
    messages = [{"role": "alert", "content": redact(json.dumps(alert))}]
    good_steps = set()
    verdict = "needs_human"                     # stays, unless a valid answer arrives
    for step in range(1, max_steps + 1):
        try:
            reply = json.loads(model(messages))
        except json.JSONDecodeError:
            break
        if not isinstance(reply, dict):
            break
        if reply.get("action") == "tool":
            message = run_tool(tools, reply, step)
            messages.append(message)
            if message["ok"]:
                good_steps.add(step)
            continue
        if reply.get("action") == "final" and is_valid_final(reply, good_steps):
            verdict = reply["verdict"]
        break
    return {"verdict": verdict, "steps": step, "trace": messages}
