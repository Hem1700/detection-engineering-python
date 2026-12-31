# Lab 17: an AI triage agent with guardrails

Target time: 2 to 3 hours. The "model" is a scripted fake, so it needs no key and costs nothing.
Run `python3 check.py 17`.

**`redact(text)`**, in this order:

1. Email addresses become `[EMAIL]`.
2. AWS access key IDs (`AKIA` or `ASIA` plus 16 capital letters or digits) become `[AWS_KEY]`.
3. Card numbers become `[CARD]`: 13 to 19 digits, optionally separated by single spaces or dashes, that pass
   the Luhn check. Leave other long numbers alone.

**`run_agent(model, tools, alert, max_steps)`**

- `messages` starts as `[{"role": "alert", "content": redact(json.dumps(alert))}]`.
- Each step calls `model(messages)`, which returns text. `tools` is a dict of name -> function.
- Tool request: `{"action": "tool", "name": "ip_info", "args": {"ip": "1.1.1.1"}}`. Run
  `tools[name](**args)` and append
  `{"role": "tool", "step": <step number from 1>, "ok": True, "content": redact(json.dumps(result))}`.
- If the tool isn't in `tools`, `args` isn't a dict, or the tool raises an error, append the same message with
  `"ok": False` and a content that starts with `error`. Then continue. Never crash.
- Final answer: `{"action": "final", "verdict": "benign", "evidence": [1]}`. The verdict must be `benign` or
  `malicious`. The evidence must be a non-empty list of step numbers whose tool call had `ok` True.
- Anything invalid (not JSON, not a dict, unknown action, bad final), or running out of steps, gives
  `needs_human` at once.
- Return `{"verdict": ..., "steps": <number of model calls>, "trace": messages}`.

**`evaluate(results)`**: each item is `{"truth": True if attack, "verdict": ...}`. Return:

- `missed`: attacks called benign
- `recall`: attacks called malicious / all attacks
- `precision`: attacks called malicious / everything called malicious
- `automation`: share that isn't `needs_human`
- Round to 3 decimals. Use `None` when dividing by zero.

**`release_blockers(old, new, attacks)`**: a list with those that apply, in this order:

- `missed attacks` if new `missed` is above 0
- `recall dropped` if new recall is below old recall
- `too few attacks tested` if `3 / attacks` is above 0.02, or `attacks` is 0

## Your data

The fake **model** is a function that returns text. **tools** maps a name to a function:

```python
alert = {"id": 1, "user": "dana@corp.example", "src_ip": "1.1.1.1"}

def ip_info(ip):
    return {"ip": ip, "reputation": "clean"}

tools = {"ip_info": ip_info}

replies = [
    '{"action": "tool", "name": "ip_info", "args": {"ip": "1.1.1.1"}}',
    '{"action": "final", "verdict": "benign", "evidence": [1]}',
]
def model(messages):
    return replies[len(messages) - 1]      # first reply, then second

results = [
    {"truth": True,  "verdict": "malicious"},
    {"truth": False, "verdict": "benign"},
    {"truth": True,  "verdict": "needs_human"},
]
```

What your functions should return for this data:

```python
redact("dana@corp.example paid with 4111 1111 1111 1111")   # "[EMAIL] paid with [CARD]"
run_agent(model, tools, alert)["verdict"]   # "benign"
run_agent(model, tools, alert)["steps"]   # 2
evaluate(results)   # {'missed': 0, 'recall': 0.5, 'precision': 1.0, 'automation': 0.667}
release_blockers({"missed": 0, "recall": 0.95}, {"missed": 1, "recall": 0.96}, 200)   # ['missed attacks']
```

## Write-up

- `needs_human` hurts recall in this formula, although a human still sees those alerts. Is that fair? What would
  you report instead?
- Which three things would you log for every decision, and for how long?
- The model provider is down. What does your SOC do for the next hour?
