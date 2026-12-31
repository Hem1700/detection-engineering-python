# Lab 17: an AI triage agent with guardrails

Target time: 2 to 3 hours. The "model" is a scripted fake, so it needs no key and costs nothing.
Run `python3 check.py 17`.

## The goal

You build the safety code around an AI model that helps to judge security alerts. The model may ask to look things
up and then give a verdict. Your code decides what it may do, hides private data from it, and passes the alert to a
person whenever something isn't right. You also measure the results, so that a team can decide with numbers whether a
new version is safe to use.

## Words you need

| Word | Meaning |
|---|---|
| Triage | A first look at an alert, to decide whether it is a real attack |
| Model | The AI. Here it is a normal function that returns text prepared in advance |
| Agent | A program that lets a model ask for tools several times before it answers |
| Tool | A function that the model may ask your code to run, such as looking up an IP |
| Guardrail | A check in your code that limits what the model can cause |
| Verdict | The final judgement: `benign`, `malicious` or `needs_human` |
| `benign` | Harmless |
| `malicious` | A real attack |
| `needs_human` | The agent isn't allowed to decide. A person must look |
| Evidence | The step numbers of the tool calls that support the verdict |
| Step | One call to the model. The first call is step 1 |
| Trace | The full list of messages, kept so that you can explain a decision later |
| Redact | Replace private data in a text with a label such as `[EMAIL]` |
| AWS access key ID | The public half of an Amazon cloud credential. It works like a username |
| `AKIA`, `ASIA` | The first four letters of an AWS access key ID. `ASIA` is used for temporary keys |
| Luhn check | A calculation that real card numbers pass and most other numbers fail. The code is in `notes.md` |
| JSON, `json.dumps` | A text format for data, and the Python function that turns data into that text |
| `args` | The arguments for a tool: a dict of parameter name to value |
| Recall | Of all real attacks, the share that the agent called malicious |
| Precision | Of everything the agent called malicious, the share that was a real attack |
| Automation | The share of alerts that the agent decided without a person |
| SOC | Security operations centre: the team that handles alerts. Used in the write-up |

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

## Function by function

### `redact`

**Job:** Hide private data in a text, like a black marker on a printed page.

**You get:** `text`, any text. Sample: `"from dana@corp.example"`.

**You return:** The same text with labels in place of the private parts. If there is nothing to hide, return the text
unchanged.

**Rules**, applied in this order:

1. Every email address becomes `[EMAIL]`. The part before the `@` can hold letters, digits, dots, `+`, `-` and `_`.
   After the `@` comes a domain with at least one dot, such as `corp.example`. Replace the whole address.
2. Every AWS access key ID becomes `[AWS_KEY]`. It is `AKIA` or `ASIA` followed by exactly 16 capital letters or
   digits, so 20 characters in total.
3. Every card number becomes `[CARD]`. It has 13 to 19 digits, both included, and passes the Luhn check. There may be
   **one** space or **one** dash between two digits. The label replaces the digits and the separators between them.
4. Everything else stays as it is: other long numbers, IP addresses, times, and the text and spaces around a match.

This builds on the regular expressions from level 12. The Luhn check is in this level's notes.

**Examples:**

| Input | Result |
|---|---|
| `redact("mail lee.b+news@shop.example today")` | `'mail [EMAIL] today'` |
| `redact("id ASIA0123456789ABCDEF seen")` | `'id [AWS_KEY] seen'` |
| `redact("paid 5555-5555-5555-4444 twice")` | `'paid [CARD] twice'` |
| `redact("ticket 5555555555554445")` | `'ticket 5555555555554445'` |
| `redact("10.0.0.5 at 1767607200")` | `'10.0.0.5 at 1767607200'` |

**Watch out:**

- A number that has the length of a card but fails the Luhn check keeps its exact form, including any separators.
- One text can hold several emails, keys and cards. Hide all of them.

### `run_agent`

**Job:** Run the conversation between the model and the tools until there is a checked verdict. You are like a
supervisor: the model asks, and your code allows or refuses.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `model` | function: takes the list of messages, returns text | see "Your data" |
| `tools` | dict of tool name to function | `{"ip_info": ip_info}` |
| `alert` | dict | `{"id": 1, "user": "dana@corp.example"}` |
| `max_steps` | whole number: the most model calls allowed. The default is 5 | `3` |

**You return:** A dict with exactly three keys:

| Key | Value |
|---|---|
| `verdict` | `"benign"`, `"malicious"` or `"needs_human"` |
| `steps` | How many times you called the model, including the last call |
| `trace` | The full list of messages |

**Rules for the messages:**

1. The list starts with one message:
   `{"role": "alert", "content": <the alert as JSON text, redacted>}`. The JSON text is what `json.dumps(alert)` gives.
2. At each step, call `model` with the full list of messages so far. It returns text that should be JSON.

**Rules for a tool request.** It looks like `{"action": "tool", "name": "ip_info", "args": {"ip": "1.1.1.1"}}`.

3. If the request is allowed, run that tool with the items of `args` as its named arguments. Then add one message:
   `{"role": "tool", "step": <this step's number>, "ok": True, "content": <the result as JSON text, redacted>}`.
4. The request **fails** if any of these is true:
   - `name` isn't one of the names in `tools`. This includes a name that isn't text, such as a list
   - `args` is missing or isn't a dict
   - the tool raises any error. Wrong argument names cause this too
5. For a failed request, add the same kind of message with `"ok": False`. Its `content` is text that starts with
   `error`. You choose the words after that.
6. After a tool request, whether it worked or failed, go on to the next step. A failed request never ends the run and
   never crashes it.

**Rules for a final answer.** It looks like `{"action": "final", "verdict": "benign", "evidence": [1]}`.

7. It is valid only if **all** of these are true:
   - `verdict` is exactly `"benign"` or `"malicious"`
   - `evidence` is a list with at least one item
   - every item is a whole number: the step number of an **earlier** tool call whose message has `"ok": True`
8. If it is valid, return that verdict at once.

**Rules for everything else.** The verdict is `needs_human`, and you return at once:

9. The text isn't JSON.
10. The JSON isn't a dict, such as a list.
11. The `action` is missing or isn't `tool` or `final`.
12. The final answer isn't valid by rule 7.
13. You have called the model `max_steps` times and still have no final answer. `steps` is then `max_steps`.

This function builds on `redact`, and on `parse_verdict` from level 9, which checked a single reply.

**Examples** (with `tools` and `alert` from "Your data"):

| The model's replies, in order | `verdict` | `steps` |
|---|---|---|
| Asks for `ip_info`, then final `malicious` with evidence `[1]` | `"malicious"` | 2 |
| Final `benign` with evidence `[1]`, with no tool call before it | `"needs_human"` | 1 |
| Asks for `delete_user`, then final `benign` with evidence `[1]` | `"needs_human"` | 2 |
| Asks for `delete_user`, asks for `ip_info`, then final `benign` with evidence `[2]` | `"benign"` | 3 |
| Asks for `ip_info`, then final `benign` with evidence `[1, 9]` | `"needs_human"` | 2 |
| `Looks fine to me` | `"needs_human"` | 1 |
| Asks for `ip_info` every time, with `max_steps` of 4 | `"needs_human"` | 4 |

In the first example, the second message in `trace` is:

`{"role": "tool", "step": 1, "ok": True, "content": '{"ip": "1.1.1.1", "reputation": "clean"}'}`

**Watch out:**

- Private data can come from the alert **and** from a tool result. The model must never see either one unredacted.
- The evidence can hold strange things, such as a list inside the list. That is an invalid answer, not a crash.
- Failed requests use up a step number. In the fourth example, the good tool call is step 2.

### `evaluate`

**Job:** Score the agent against the truth, like marking an exam with the answer sheet.

**You get:** `results`, a list of dicts. Each has two fields:

| Field | Meaning |
|---|---|
| `truth` | `True` if the alert was a real attack, `False` if not |
| `verdict` | What the agent said: `"benign"`, `"malicious"` or `"needs_human"` |

**You return:** A dict with exactly these four keys:

| Key | Value |
|---|---|
| `missed` | How many real attacks were called `benign`. A whole number |
| `recall` | Real attacks called `malicious`, divided by all real attacks |
| `precision` | Real attacks called `malicious`, divided by everything called `malicious` |
| `automation` | Results whose verdict isn't `needs_human`, divided by all results |

**Rules:**

1. Round `recall`, `precision` and `automation` to 3 decimals.
2. If you would divide by zero, the value is `None`.
3. `missed` is a count, so it is `0` when there are none.

**Examples:**

| Input | Result |
|---|---|
| `evaluate(results)` | `{'missed': 0, 'recall': 0.5, 'precision': 1.0, 'automation': 0.667}` |
| `evaluate([{"truth": True, "verdict": "benign"}])` | `{'missed': 1, 'recall': 0.0, 'precision': None, 'automation': 1.0}` |
| `evaluate([{"truth": False, "verdict": "malicious"}])` | `{'missed': 0, 'recall': None, 'precision': 0.0, 'automation': 1.0}` |
| `evaluate([])` | `{'missed': 0, 'recall': None, 'precision': None, 'automation': None}` |

**Watch out:**

- A real attack with `needs_human` isn't `missed`, but it does lower `recall`.
- `0.0` and `None` are different. `0.0` means "none of them". `None` means "there was nothing to measure".

### `release_blockers`

**Job:** List the reasons why a new version of the agent must not be released yet.

**You get:**

| Name | Type | Sample |
|---|---|---|
| `old` | dict with the scores of the version in use | `{"missed": 0, "recall": 0.95}` |
| `new` | dict with the scores of the new version | `{"missed": 1, "recall": 0.96}` |
| `attacks` | whole number: how many real attacks were in the test | `200` |

The two dicts have at least the keys `missed` and `recall`, as `evaluate` returns them. Both recalls are numbers.

**You return:** A list of text. If nothing blocks the release, return `[]`.

**Rules.** Add each text that applies, in this order and with exactly these words:

| Text | When |
|---|---|
| `"missed attacks"` | The new `missed` is above 0 |
| `"recall dropped"` | The new `recall` is lower than the old `recall`. Equal is fine |
| `"too few attacks tested"` | `attacks` is 0, or 3 divided by `attacks` is above 0.02. Exactly 0.02 is fine |

The third rule uses the rule of three from the notes.

**Examples:**

| Input | Result |
|---|---|
| `release_blockers({"missed": 0, "recall": 0.9}, {"missed": 0, "recall": 0.9}, 150)` | `[]` |
| `release_blockers({"missed": 0, "recall": 0.9}, {"missed": 0, "recall": 0.9}, 149)` | `['too few attacks tested']` |
| `release_blockers({"missed": 3, "recall": 0.9}, {"missed": 1, "recall": 0.8}, 500)` | `['missed attacks', 'recall dropped']` |

**Watch out:**

- The old version's `missed` doesn't matter. In the last example the new version misses fewer attacks than the old
  one, and it is still blocked.
- `attacks` can be 0. The function must still give an answer.

## Order of work

1. `release_blockers`: three separate conditions.
2. `evaluate`: counting and dividing.
3. `redact`: one kind of data at a time. Emails first, cards last.
4. `run_agent`: the big one. Start with a tool request followed by a valid final answer. Then add one refusal at a
   time, and run the checker after each.

## Write-up

- `needs_human` hurts recall in this formula, although a human still sees those alerts. Is that fair? What would
  you report instead?
- Which three things would you log for every decision, and for how long?
- The model provider is down. What does your SOC do for the next hour?
