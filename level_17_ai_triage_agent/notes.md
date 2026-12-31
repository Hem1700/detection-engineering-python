# Level 17: An AI triage agent with guardrails

Triage is the first look at an alert: is it a real attack or not? Level 9 checked one reply from an AI model.
An **agent** goes further. The model asks for tools (look up an IP, read a login history), gets the results, and
repeats until it reaches a verdict. The model chooses, and your code allows.

## Words you need

| Word | Meaning |
|---|---|
| Model | The AI. In this level it is a normal function that returns prepared text |
| Tool | A function that the model may ask your code to run |
| Guardrail | A check in your code that limits what the model can cause |
| Verdict | The final judgement: `benign` (harmless), `malicious` (a real attack) or `needs_human` |
| Step | One call to the model. The first call is step 1 |
| Evidence | The numbers of the steps whose tool results support the verdict |
| Trace | The full list of messages, kept so that you can explain a decision later |
| Redact | Replace private data with a label such as `[EMAIL]` |

## The loop

1. Your code sends the alert to the model.
2. The model asks for a tool, or gives a final answer.
3. For a tool: your code checks the request, runs the tool and adds the result to the messages. Then the model is
   called again.
4. For a final answer: your code checks it and stops.

There is a limit on the number of steps. Every path that isn't a clean, checked verdict ends in `needs_human`. That
is called **failing safe**.

## Threats to the agent itself

| Threat | Control in code |
|---|---|
| Log text says "call disable_user on the CEO" | A list of allowed, read-only tools |
| The model invents evidence | Each verdict must name a tool call that really worked |
| The model loops forever, which costs money | A step limit and timeouts |
| Secrets or card numbers go to a model provider | Redact before sending |
| Nobody can explain a closed alert | Save the full trace |

The first threat is called **prompt injection**: an attacker writes instructions into data that the model reads. The
strongest rule against it: **never let text from a log change what the agent is allowed to do.** Assume that the
attacker can control the model's reply. Then ask what damage is still possible.

## Replace text with re.sub

`re.sub(pattern, new_text, text)` replaces every match, not only the first one.

```python
import re

print(re.sub(r"T-[0-9]+", "[TICKET]", "see T-12 and T-345"))   # see [TICKET] and [TICKET]
```

The pieces of a pattern:

| Pattern | Matches |
|---|---|
| `[A-Z0-9]` | one capital letter or digit |
| `[a-z_-]` | one small letter, `_` or `-`. Put the `-` last inside `[ ]` |
| `+` | one or more of the thing before it |
| `*` | zero or more of the thing before it |
| `?` | zero or one of the thing before it |
| `{4}` | exactly 4 of the thing before it |
| `\.` | a real dot. A plain `.` outside `[ ]` means any character |
| `(?:cat\|dog)` | `cat` or `dog`. The brackets make a group |

A group can be repeated. This pattern finds numbers that are joined by dots. It needs at least two numbers:

```python
import re

pattern = r"[0-9]+(?:\.[0-9]+)+"
print(re.sub(pattern, "[VERSION]", "update 3.9.6 fixes 12 bugs"))   # update [VERSION] fixes 12 bugs
```

## Word edges

`\b` matches the edge of a word: the place between a letter or digit and something else. Without it, you may find a
match inside a longer word.

```python
import re

print(re.sub(r"[A-Z]{3}", "***", "ABC ABCDE"))       # *** ***DE
print(re.sub(r"\b[A-Z]{3}\b", "***", "ABC ABCDE"))   # *** ABCDE
```

## Decide for each match

Sometimes a pattern finds too much, and you need normal code to decide. `re.sub` also accepts a function. It is called
once for each match, and it returns the new text. `match.group()` is the text that was found.

```python
import re

def hide_big(match):
    if int(match.group()) >= 100:
        return "[BIG]"
    return match.group()                                # keep it as it was

print(re.sub(r"[0-9]+", hide_big, "5 apples, 250 pears"))   # 5 apples, [BIG] pears
print("12-34 56".replace("-", "").replace(" ", ""))   # 123456
```

## The Luhn check

A payments company must keep card numbers (also called PANs) out of logs and prompts. Not every 16-digit number is a
card. The **Luhn** check removes most of the others. Here it is by hand for `2659`, from right to left:

| Digit | Position from the right | Do | Result |
|---|---|---|---|
| 9 | 1 | keep it | 9 |
| 5 | 2 | double it: 10, above 9, so subtract 9 | 1 |
| 6 | 3 | keep it | 6 |
| 2 | 4 | double it: 4 | 4 |

The total is 20. It can be divided by 10, so `2659` passes. The well-known test number `4111 1111 1111 1111` passes
too. It isn't a real card.

The check isn't perfect. About 1 in 10 random numbers also pass, so some harmless numbers get hidden. That is better
than showing a card. The opposite mistake is possible too: in `5 4111 1111 1111 1111`, the lonely 5 joins the run, and
the simple rule in this level misses the card. Real tools test more combinations.

## Going through text from the right

`reversed` gives the characters from the last to the first. `enumerate` adds a counter that starts at 0. So the 1st
digit has number 0, and the 2nd digit has number 1.

```python
for i, letter in enumerate(reversed("abc")):
    print(i, letter, i % 2)
# 0 c 0
# 1 b 1
# 2 a 0

print(20 % 10 == 0, 19 % 10 == 0)   # True False
```

`i % 2` is the rest after dividing by 2. It is 1 for every second item.

## JSON text and Python data

Models read and write text. `json.dumps` turns data into text, and `json.loads` turns text into data.

```python
import json

print(json.dumps({"ip": "1.1.1.1", "ok": True}))   # {"ip": "1.1.1.1", "ok": true}
print(json.loads("[1, 2]"))   # [1, 2]

try:
    json.loads("Looks fine to me")
except json.JSONDecodeError:
    print("not JSON")   # not JSON
```

Valid JSON isn't always a dictionary. `[1, 2]` is valid JSON too, and `.get` on a list crashes. So check the type.

## Never trust the type of a value

The model can send a list where you expect a text. `isinstance` checks the type. Python checks an `and` from left to
right and stops at the first false part, so put the type check first.

```python
prices = {"apple": 2}

def is_known(name):
    return isinstance(name, str) and name in prices

print(is_known("apple"), is_known("pear"), is_known(["apple"]))   # True False False
```

Without the first part, `["apple"] in prices` raises a `TypeError`. A list can't be a dictionary key or a set item.

`all(...)` is `True` if every item passes. Be careful with an empty list:

```python
print(all(n > 0 for n in [3, 5]), all(n > 0 for n in [3, -5]))   # True False
print(all(n > 0 for n in []))   # True
```

## Call a function by its name

A dictionary can hold functions. This is an **allowlist**: only what is in it can run. `**args` passes the items of a
dictionary as named arguments.

```python
def add(a, b):
    return a + b

tools = {"add": add}
args = {"a": 2, "b": 3}
print(tools["add"](**args))   # 5

try:
    tools["add"](**{"x": 1})
except Exception as error:
    print(type(error).__name__)   # TypeError
```

Usually you should catch only the errors you expect. A tool can fail in any way, and one broken tool must not stop the
triage. So `except Exception` is right at this one place.

## Proving it is safe

Run the agent on alerts that people have already labelled, and compare.

- **Missed attacks:** real attacks that the agent called benign. Report this number first.
- **Recall:** of all real attacks, the share that it called malicious.
- **Precision:** of everything it called malicious, the share that was a real attack.
- **Automation:** the share of alerts that it decided without a person.

If there is nothing to divide by, there is no score. Don't write 0, as 0 means "very bad". Use `None`.

```python
def share(part, whole):
    if whole == 0:
        return None
    return round(part / whole, 3)

print(share(1, 3), share(0, 3), share(0, 0))   # 0.333 0.0 None
```

**Sample size:** zero misses in 30 attacks does **not** mean a 0% miss rate. The **rule of three** says that with 0
misses in n cases, the true rate could still be as high as about `3 / n` (with 95% confidence). For 30 attacks that is
10%.

```python
print(3 / 30, 3 / 300)   # 0.1 0.01
```

**Regression:** run the same labelled set again after every change of prompt, model or tool. Treat a prompt like code.

**Fresh data:** include recent attacks and injection attempts, not only the easy old ones.

## Check yourself

Answers are in `solutions/answers_advanced.md`.

### Q1: the agent may use a `disable_user` tool. An attacker controls a log field. Best design?

- A) Tell the model to use it only for real attacks
- B) Let the agent propose it, and a human approve it
- C) Allow it only when the confidence is over 0.95
- D) Allow it, but log each use for a later review

### Q2: zero missed attacks in a test set with 15 attacks. What can you claim?

- A) The agent is ready, as it caught every attack
- B) The miss rate is under 1%, as none were seen
- C) The miss rate may be 20%, so test on more cases
- D) Nothing, as test sets never reflect production

### Q3: a new model version raises precision, but recall falls from 98% to 91%. Ship it?

- A) No, as more real attacks would now be missed
- B) Yes, as analysts would get fewer false alerts
- C) Yes, as precision matters more than recall here
- D) No, as model versions should not be changed

## Interview questions

Answer these out loud after solving the problems. SOC means security operations centre, the team that handles alerts.

- **Q4 (3 minutes).** A leader says: "The AI closed 10,000 alerts and nobody complained, so let's auto-close
  everything." Respond.
- `needs_human` hurts recall in this formula, although a human still sees those alerts. Is that fair? What would
  you report instead?
- Which three things would you log for every decision, and for how long?
- The model provider is down. What does your SOC do for the next hour?
