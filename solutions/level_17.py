import json
import re


def _luhn(digits):
    total = 0
    for i, digit in enumerate(reversed(digits)):
        n = int(digit)
        if i % 2 == 1:
            n = n * 2 - 9 if n > 4 else n * 2
        total += n
    return total % 10 == 0


def _hide_card(match):
    digits = re.sub(r"\D", "", match.group())
    return "[CARD]" if _luhn(digits) else match.group()


def redact(text):
    text = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[EMAIL]", text)
    text = re.sub(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b", "[AWS_KEY]", text)
    return re.sub(r"\b\d(?:[ -]?\d){12,18}\b", _hide_card, text)


def _run_tool(tools, request):
    """Return (ok, content). The model only names a tool. This code decides whether it may run."""
    name, args = request.get("name"), request.get("args")
    if not isinstance(name, str) or name not in tools:
        return False, "error: tool not allowed"
    if not isinstance(args, dict):
        return False, "error: args must be an object"
    try:
        return True, redact(json.dumps(tools[name](**args)))
    except Exception as error:  # boundary: one tool failure must not end the triage
        return False, f"error: {type(error).__name__}"


def _valid_final(reply, good_steps):
    evidence = reply.get("evidence")
    return (reply.get("verdict") in ("benign", "malicious")
            and isinstance(evidence, list) and len(evidence) > 0
            and all(type(step) is int and step in good_steps for step in evidence))


def run_agent(model, tools, alert, max_steps=5):
    messages = [{"role": "alert", "content": redact(json.dumps(alert))}]
    good_steps = set()

    def finish(verdict, steps):
        return {"verdict": verdict, "steps": steps, "trace": messages}

    for step in range(1, max_steps + 1):
        try:
            reply = json.loads(model(messages))
        except ValueError:
            return finish("needs_human", step)
        if not isinstance(reply, dict):
            return finish("needs_human", step)
        if reply.get("action") == "tool":
            ok, content = _run_tool(tools, reply)
            if ok:
                good_steps.add(step)
            messages.append({"role": "tool", "step": step, "ok": ok, "content": content})
        elif reply.get("action") == "final" and _valid_final(reply, good_steps):
            return finish(reply["verdict"], step)
        else:
            return finish("needs_human", step)
    return finish("needs_human", max_steps)


def _ratio(part, whole):
    return round(part / whole, 3) if whole else None


def evaluate(results):
    attacks = [r for r in results if r["truth"]]
    called_malicious = [r for r in results if r["verdict"] == "malicious"]
    caught = sum(r["truth"] for r in called_malicious)
    decided = sum(r["verdict"] != "needs_human" for r in results)
    return {
        "missed": sum(r["verdict"] == "benign" for r in attacks),
        "recall": _ratio(caught, len(attacks)),
        "precision": _ratio(caught, len(called_malicious)),
        "automation": _ratio(decided, len(results)),
    }


def release_blockers(old, new, attacks):
    blockers = []
    if new["missed"] > 0:
        blockers.append("missed attacks")
    if new["recall"] < old["recall"]:
        blockers.append("recall dropped")
    if attacks == 0 or 3 / attacks > 0.02:
        blockers.append("too few attacks tested")
    return blockers
