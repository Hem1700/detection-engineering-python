"""
Level 17: An AI Triage Agent with Guardrails

Read notes.md first. Then solve the problems from top to bottom. Each one has its own tests.

    python3 level_17_ai_triage_agent/problems.py       run, and stop at the first unsolved problem
    python3 level_17_ai_triage_agent/problems.py 3     run only problem 3

Triage is a first look at a security alert, to decide if it is a real attack. Here an AI model does
the triage, and you write the safety code around it. The "model" is a fake: a normal function that
returns prepared text. You need no key and no network.

    Problems 1 to 4     hide private data, so that the model never sees it
    Problems 5 and 6    measure how good the agent is
    Problems 7 to 10    let the model use tools, but only safely

A verdict is the final judgement about an alert. There are three:

    "benign"        harmless
    "malicious"     a real attack
    "needs_human"   the agent may not decide, so a person must look

A tool is a function that the model may ask your code to run. In problems 7 to 10, tools is a
dictionary: tool name -> function. It holds these two:

    tools = {"ip_info": ip_info, "broken": broken}

    ip_info(ip)     returns {"ip": ip, "owner_email": "abuse@isp.example"}
    broken()        always raises a TimeoutError
"""
import json
import re


# =============================================================================
# 1. Hide Email Addresses                                                 Easy
#
# You are given text.
# Return the same text, with every email address replaced by "[EMAIL]".
#
# An email address is:
#     - one or more letters, digits, dots, "+", "-" or "_"
#     - then "@"
#     - then a domain: two or more parts of letters, digits or "-", with a dot between them,
#       such as corp.example or mail.corp.example
#
# Example 1
#     Input:   text = "mail lee.b+news@shop.example today"
#     Output:  "mail [EMAIL] today"
#     Why:     the whole address is replaced, and the text around it stays.
#
# Example 2
#     Input:   text = "login root@localhost"
#     Output:  "login root@localhost"
#     Why:     localhost has no dot, so this isn't an email address here.
#
# Good to know
#     - re.sub replaces every match. See "Replace text with re.sub" in notes.md.
#     - Outside [ ], a dot in a pattern means "any character". Write \. for a real dot.
# =============================================================================
def hide_emails(text):
    return None  # Write your code here


# =============================================================================
# 2. Hide AWS Access Key IDs                                              Easy
#
# An AWS access key ID is the public half of an Amazon cloud credential. It works like a username.
#
# You are given text.
# Return the same text, with every AWS access key ID replaced by "[AWS_KEY]".
#
# A key ID is "AKIA" or "ASIA", followed by exactly 16 capital letters or digits.
# If another letter or digit touches it, before or after, it isn't a key ID.
#
# Example 1
#     Input:   text = "id ASIA0123456789ABCDEF seen"
#     Output:  "id [AWS_KEY] seen"
#
# Example 2
#     Input:   text = "id AKIA0123456789ABCDEFG seen"
#     Output:  "id AKIA0123456789ABCDEFG seen"
#     Why:     17 characters follow AKIA. That is one too many.
#
# Good to know
#     - \b marks the edge of a word. See "Word edges" in notes.md.
# =============================================================================
def hide_aws_keys(text):
    return None  # Write your code here


# =============================================================================
# 3. The Luhn Check                                                     Medium
#
# Not every long number is a card number. Real card numbers pass a small calculation that is
# called the Luhn check. Most other numbers fail it.
#
# You are given digits, a text that holds only digits (at least one).
# Return True if it passes the check, otherwise False.
#
# The check:
#     - Go through the digits from RIGHT to left.
#     - Keep the 1st, 3rd, 5th ... as they are. Double the 2nd, 4th, 6th ...
#     - If a doubled digit is above 9, subtract 9 from it.
#     - Add everything up. The number passes if the total can be divided by 10.
#
# Example 1
#     Input:   digits = "2659"
#     Output:  True
#     Why:     from the right: 9, then 5 doubled = 10 -> 1, then 6, then 2 doubled = 4.
#              9 + 1 + 6 + 4 = 20.
#
# Example 2
#     Input:   digits = "2658"
#     Output:  False
#     Why:     the total is 19.
#
# Good to know
#     - See "Going through text from the right" in notes.md.
# =============================================================================
def passes_luhn(digits):
    return None  # Write your code here


# =============================================================================
# 4. Redact a Text                                                      Medium
#
# To redact means to replace private data with a label. A payments company must also keep card
# numbers out of its logs and prompts.
#
# You are given text. Do these steps in this order, and return the result:
#     1. Hide the emails, with your problem 1.
#     2. Hide the AWS key IDs, with your problem 2.
#     3. Replace every card number with "[CARD]". This is the new part.
#
# Look at each whole run of digits. Inside a run, there may be ONE space or ONE "-" between two
# digits. The run is a card number if it has 13 to 19 digits (both included) and those digits
# pass your problem 3. The label replaces the run, with the spaces and dashes inside it.
# Any other run stays exactly as it was.
#
# Example 1
#     Input:   text = "dana@corp.example paid with 4111 1111 1111 1111"
#     Output:  "[EMAIL] paid with [CARD]"
#
# Example 2
#     Input:   text = "ticket 5555-5555-5555-4445"
#     Output:  "ticket 5555-5555-5555-4445"
#     Why:     it has 16 digits, but it fails the Luhn check. The dashes stay too.
#
# Example 3
#     Input:   text = "10.0.0.5 at 1767607200"
#     Output:  "10.0.0.5 at 1767607200"
#     Why:     both numbers are too short to be a card.
#
# Good to know
#     - re.sub also accepts a function that decides about each match. See "Decide for each match"
#       in notes.md.
# =============================================================================
def redact(text):
    return None  # Write your code here


# =============================================================================
# 5. May We Release the New Version?                                      Easy
#
# Somebody changed the agent. Before you use the new version, you compare its test scores with
# the scores of the old version:
#
#     {"missed": 0, "recall": 0.95}
#
#     missed   how many real attacks it called benign
#     recall   the share of real attacks that it called malicious, from 0 to 1
#
# You are given old and new, which are two such dictionaries, and attacks, the number of real
# attacks in the test.
# Return a list of the reasons to stop, in this order. Return [] if there are none.
#
#     "missed attacks"            if the new "missed" is above 0
#     "recall dropped"            if the new recall is lower than the old recall (equal is fine)
#     "too few attacks tested"    if attacks is 0, or 3 / attacks is above 0.02 (exactly 0.02 is fine)
#
# Example 1
#     Input:   old = {"missed": 0, "recall": 0.9}, new = {"missed": 0, "recall": 0.9}, attacks = 150
#     Output:  []
#     Why:     nothing is missed, the recall is equal, and 3 / 150 is exactly 0.02.
#
# Example 2
#     Input:   old = {"missed": 3, "recall": 0.9}, new = {"missed": 1, "recall": 0.8}, attacks = 500
#     Output:  ["missed attacks", "recall dropped"]
#     Why:     one missed attack is enough to stop, even if the old version missed more.
#
# Good to know
#     - The third rule is the rule of three. See "Proving it is safe" in notes.md.
# =============================================================================
def release_blockers(old, new, attacks):
    return None  # Write your code here


# =============================================================================
# 6. Score the Agent                                                    Medium
#
# You are given results, a list with one dictionary per alert, such as
#     {"truth": True, "verdict": "malicious"}
#
# "truth" is True if the alert was a real attack, otherwise False.
# "verdict" is what the agent said: "benign", "malicious" or "needs_human".
#
# Return a dictionary with exactly these keys:
#
#     "missed"       how many real attacks were called "benign"
#     "recall"       real attacks called "malicious" / all real attacks
#     "precision"    real attacks called "malicious" / everything called "malicious"
#     "automation"   results that are not "needs_human" / all results
#
# Round the last three to 3 decimals. If you would divide by zero, the value is None.
#
# Example 1
#     Input:   results = [{"truth": True,  "verdict": "malicious"},
#                         {"truth": False, "verdict": "benign"},
#                         {"truth": True,  "verdict": "needs_human"}]
#     Output:  {"missed": 0, "recall": 0.5, "precision": 1.0, "automation": 0.667}
#     Why:     1 of 2 real attacks was called malicious. The other one went to a person, so it
#              isn't missed. 2 of 3 alerts were decided without a person.
#
# Example 2
#     Input:   results = [{"truth": True, "verdict": "benign"}]
#     Output:  {"missed": 1, "recall": 0.0, "precision": None, "automation": 1.0}
#     Why:     0.0 means "none of them". None means "nothing to measure": no alert was called
#              malicious.
#
# Good to know
#     - round(2 / 3, 3) gives 0.667.
# =============================================================================
def evaluate(results):
    return None  # Write your code here


# =============================================================================
# 7. Is This Tool Request Allowed?                                        Easy
#
# The model asks for a tool with a request such as
#     {"action": "tool", "name": "ip_info", "args": {"ip": "1.1.1.1"}}
#
# "args" holds the arguments for the tool: parameter name -> value.
# The model can write anything here, so check it before you run something.
#
# You are given tools (see the top of this file) and request, a dictionary.
# Return True if BOTH are true, otherwise False:
#     - "name" is a text, and it is one of the names in tools
#     - "args" is a dictionary (an empty one is fine)
#
# Both keys can be missing, or hold a value of the wrong type. That must not crash.
#
# Example 1
#     Input:   request = {"action": "tool", "name": "ip_info", "args": {"ip": "1.1.1.1"}}
#     Output:  True
#
# Example 2
#     Input:   request = {"action": "tool", "name": "disable_user", "args": {"user": "ceo"}}
#     Output:  False
#     Why:     disable_user isn't in tools. The model can't get it by asking.
#
# Example 3
#     Input:   request = {"action": "tool", "name": "ip_info", "args": ["1.1.1.1"]}
#     Output:  False
#     Why:     args is a list.
#
# Good to know
#     - isinstance(value, dict) tells you if a value is a dictionary.
#     - ["ip_info"] in tools crashes, as a list can't be a dictionary key. Check the type first.
# =============================================================================
def request_is_allowed(tools, request):
    return None  # Write your code here


# =============================================================================
# 8. Run One Tool Safely                                                Medium
#
# A step is one call to the model. Steps are numbered 1, 2, 3 and so on.
#
# You are given tools, request (a dictionary, as in problem 7) and step, the number of this step.
# Return a message for the model, with exactly these keys:
#
#     {"role": "tool", "step": <step>, "ok": <True or False>, "content": <text>}
#
#     - The request isn't allowed by your problem 7: don't run anything.
#       "ok" is False and "content" is "error: not allowed".
#     - The tool raises any error: "ok" is False and "content" is "error: tool failed".
#       Wrong argument names cause an error too.
#     - It worked: "ok" is True and "content" is the result as JSON text, redacted.
#       Use json.dumps, and then your problem 4.
#
# Example 1
#     Input:   request = {"action": "tool", "name": "ip_info", "args": {"ip": "1.1.1.1"}}, step = 1
#     Output:  {"role": "tool", "step": 1, "ok": True,
#               "content": '{"ip": "1.1.1.1", "owner_email": "[EMAIL]"}'}
#     Why:     the tool found an email address, and the model must not see it.
#
# Example 2
#     Input:   request = {"action": "tool", "name": "broken", "args": {}}, step = 3
#     Output:  {"role": "tool", "step": 3, "ok": False, "content": "error: tool failed"}
#     Why:     broken is allowed, but it raises a TimeoutError. Your function must not crash.
#
# Good to know
#     - function(**args) calls a function with the named arguments in a dictionary. See
#       "Call a function by its name" in notes.md.
# =============================================================================
def run_tool(tools, request, step):
    return None  # Write your code here


# =============================================================================
# 9. Is This Final Answer Valid?                                        Medium
#
# When the model is done, it sends a final answer such as
#     {"action": "final", "verdict": "benign", "evidence": [1]}
#
# "evidence" holds the numbers of the steps whose tool results support the verdict.
# A model can invent evidence, so check that those steps really happened.
#
# You are given reply, a dictionary, and good_steps, a set with the step numbers of the tool
# calls that worked, such as {1, 2}.
# Return True if ALL of these are true, otherwise False:
#     - "verdict" is exactly "benign" or "malicious"
#     - "evidence" is a list with at least one item
#     - every item in it is a whole number (an int) that is in good_steps
#
# Both keys can be missing, or hold a value of the wrong type. That must not crash.
#
# Example 1
#     Input:   reply = {"action": "final", "verdict": "benign", "evidence": [1]}, good_steps = {1, 2}
#     Output:  True
#
# Example 2
#     Input:   reply = {"action": "final", "verdict": "benign", "evidence": [1, 9]}, good_steps = {1}
#     Output:  False
#     Why:     step 9 never happened. One invented step is enough to refuse the answer.
#
# Example 3
#     Input:   reply = {"action": "final", "verdict": "benign", "evidence": []}, good_steps = {1}
#     Output:  False
#     Why:     a verdict without evidence is only an opinion.
#
# Good to know
#     - [1] in good_steps crashes, as a list can't be in a set. Check the type of each item first.
#     - all(...) of an empty list is True.
# =============================================================================
def is_valid_final(reply, good_steps):
    return None  # Write your code here


# =============================================================================
# 10. Run the Agent                                                       Hard
#
# Now put it together. An agent is a program that lets a model ask for tools several times before
# it answers. This problem uses your problems 4, 8 and 9.
#
# You are given:
#     model       a function. model(messages) returns text, which should be JSON
#     tools       a dictionary: tool name -> function
#     alert       a dictionary, such as {"id": 1, "user": "dana@corp.example"}
#     max_steps   the most times you may call the model (default 5, at least 1)
#
# The list of messages starts with one message:
#     {"role": "alert", "content": <the alert as JSON text from json.dumps, redacted>}
#
# At each step, call the model with the full list of messages, and read its reply as JSON.
#     - "action" is "tool": add the message from your run_tool to the list, and go on to the next
#       step. Do this also when the tool failed or wasn't allowed. A failed request still uses up
#       its step number.
#     - "action" is "final" and the answer is valid (your problem 9): stop with its verdict.
#     - Anything else: stop with the verdict "needs_human". This means text that isn't JSON, JSON
#       that isn't a dictionary, a missing or unknown action, or a final answer that isn't valid.
# If you have called the model max_steps times without a final answer, the verdict is "needs_human".
#
# Return a dictionary with exactly these keys:
#     "verdict"   "benign", "malicious" or "needs_human"
#     "steps"     how many times you called the model, with the last call included
#     "trace"     the full list of messages. It lets you explain the decision later
#
# In the examples, alert = {"id": 1, "user": "dana@corp.example"}.
#
# Example 1
#     The model replies:  '{"action": "tool", "name": "ip_info", "args": {"ip": "1.1.1.1"}}'
#                  then:  '{"action": "final", "verdict": "benign", "evidence": [1]}'
#     Output:  {"verdict": "benign", "steps": 2, "trace": [
#                  {"role": "alert", "content": '{"id": 1, "user": "[EMAIL]"}'},
#                  {"role": "tool", "step": 1, "ok": True,
#                   "content": '{"ip": "1.1.1.1", "owner_email": "[EMAIL]"}'}]}
#     Why:     step 1 worked, so it counts as evidence. Final answers don't go in the trace.
#
# Example 2
#     The model replies:  "Looks fine to me"
#     Output:  {"verdict": "needs_human", "steps": 1, "trace": [
#                  {"role": "alert", "content": '{"id": 1, "user": "[EMAIL]"}'}]}
#     Why:     this isn't JSON.
#
# Example 3
#     The model asks for disable_user, then for ip_info, then answers "malicious" with evidence [2].
#     Output:  "verdict" is "malicious" and "steps" is 3
#     Why:     the refused request was step 1. The agent went on, and step 2 worked.
#
# Good to know
#     - json.loads raises json.JSONDecodeError if the text isn't JSON.
#     - Only tool calls with "ok": True count as good steps.
# =============================================================================
def run_agent(model, tools, alert, max_steps=5):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from leet import Check, main

    def ip_info(ip):
        return {"ip": ip, "owner_email": "abuse@isp.example"}

    def broken():
        raise TimeoutError("slow")

    tools = {"ip_info": ip_info, "broken": broken}
    alert = {"id": 1, "user": "dana@corp.example"}

    def ask(name="ip_info", args=None):
        return {"action": "tool", "name": name, "args": {"ip": "1.1.1.1"} if args is None else args}

    def final(verdict="benign", evidence=(1,)):
        return {"action": "final", "verdict": verdict, "evidence": list(evidence)}

    def message(step, ok, content):
        return {"role": "tool", "step": step, "ok": ok, "content": content}

    def scripted(*replies):
        """A fake model: it gives the replies in order, and then repeats the last one."""
        texts = [r if isinstance(r, str) else json.dumps(r) for r in replies]

        def model(messages):
            model.seen.append(json.dumps(messages))
            if len(model.seen) > 50:
                sys.exit("\nStopped: the model was called more than 50 times. Check your step limit.")
            return texts[min(len(model.seen), len(texts)) - 1]
        model.seen = []
        return model

    def agent(*replies, **options):
        """Run the agent and return (verdict, steps)."""
        out = run_agent(scripted(*replies), tools, dict(alert), **options)
        return out["verdict"], out["steps"]

    def model_saw_private_data():
        model = scripted(ask(), final())
        run_agent(model, tools, dict(alert))
        return any("corp.example" in text or "isp.example" in text for text in model.seen)

    def tool_runs():
        """Ask for a tool that isn't allowed, next to one that counts its calls."""
        calls = []
        run_tool({"count": lambda **args: calls.append(1)}, ask("count", ["x"]), 1)
        run_tool({"count": lambda **args: calls.append(1)}, ask("count", {}), 1)
        return len(calls)

    seen_alert = {"role": "alert", "content": '{"id": 1, "user": "[EMAIL]"}'}
    info = '{"ip": "1.1.1.1", "owner_email": "[EMAIL]"}'

    def res(truth, verdict, n=1):
        return [{"truth": truth, "verdict": verdict}] * n

    mixed = (res(True, "malicious", 8) + res(True, "benign") + res(True, "needs_human")
             + res(False, "malicious", 2) + res(False, "benign", 8))

    def score(missed, recall):
        return {"missed": missed, "recall": recall}

    main([
        ("Hide Email Addresses", "hide_emails", [
            (["mail lee.b+news@shop.example today"], "mail [EMAIL] today"),
            (["login root@localhost"], "login root@localhost"),
            (["from dana.x+1@mail.corp.example."], "from [EMAIL]."),
            (["a_b@x.example, c-d@y.example"], "[EMAIL], [EMAIL]"),
            (["nothing private here"], "nothing private here"),
        ]),
        ("Hide AWS Access Key IDs", "hide_aws_keys", [
            (["id ASIA0123456789ABCDEF seen"], "id [AWS_KEY] seen"),
            (["id AKIA0123456789ABCDEFG seen"], "id AKIA0123456789ABCDEFG seen"),
            (["key=AKIAABCDEFGHIJKLMNOP, old=ASIAABCDEFGHIJKLMNOP"], "key=[AWS_KEY], old=[AWS_KEY]"),
            (["AKIA0123456789ABCDE"], "AKIA0123456789ABCDE"),
            (["XAKIA0123456789ABCDEF"], "XAKIA0123456789ABCDEF"),
            (["AKIAabcdefghijklmnop"], "AKIAabcdefghijklmnop"),
        ]),
        ("The Luhn Check", "passes_luhn", [
            (["2659"], True),
            (["2658"], False),
            (["4111111111111111"], True),
            (["4111111111111112"], False),
            (["378282246310005"], True),
            (["091"], True),
        ]),
        ("Redact a Text", "redact", [
            (["dana@corp.example paid with 4111 1111 1111 1111"], "[EMAIL] paid with [CARD]"),
            (["ticket 5555-5555-5555-4445"], "ticket 5555-5555-5555-4445"),
            (["10.0.0.5 at 1767607200"], "10.0.0.5 at 1767607200"),
            (["paid 5555-5555-5555-4444 and 378282246310005 twice"], "paid [CARD] and [CARD] twice"),
            (["key AKIAABCDEFGHIJKLMNOP of lee@corp.example"], "key [AWS_KEY] of [EMAIL]"),
            (["12 digits 000000000000, 13 digits 0000000000000"], "12 digits 000000000000, 13 digits [CARD]"),
            (["19 digits " + "0" * 19 + ", 20 digits " + "0" * 20],
             "19 digits [CARD], 20 digits " + "0" * 20),
            (["two spaces: 4111  1111  1111  1111"], "two spaces: 4111  1111  1111  1111"),
        ]),
        ("May We Release the New Version?", "release_blockers", [
            ([score(0, 0.9), score(0, 0.9), 150], []),
            ([score(3, 0.9), score(1, 0.8), 500], ["missed attacks", "recall dropped"]),
            ([score(0, 0.9), score(0, 0.9), 149], ["too few attacks tested"]),
            ([score(0, 0.95), score(2, 0.9), 30],
             ["missed attacks", "recall dropped", "too few attacks tested"]),
            ([score(0, 0.95), score(0, 0.96), 0], ["too few attacks tested"]),
        ]),
        ("Score the Agent", "evaluate", [
            ([res(True, "malicious") + res(False, "benign") + res(True, "needs_human")],
             {"missed": 0, "recall": 0.5, "precision": 1.0, "automation": 0.667}),
            ([res(True, "benign")], {"missed": 1, "recall": 0.0, "precision": None, "automation": 1.0}),
            ([res(False, "malicious")],
             {"missed": 0, "recall": None, "precision": 0.0, "automation": 1.0}),
            ([[]], {"missed": 0, "recall": None, "precision": None, "automation": None}),
            ([mixed], {"missed": 1, "recall": 0.8, "precision": 0.8, "automation": 0.95}),
        ]),
        ("Is This Tool Request Allowed?", "request_is_allowed", [
            ([tools, ask()], True),
            ([tools, ask("disable_user", {"user": "ceo"})], False),
            ([tools, ask(args=["1.1.1.1"])], False),
            ([tools, ask("broken", {})], True),
            ([tools, {"action": "tool", "name": "ip_info"}], False),
            ([tools, {"action": "tool", "args": {}}], False),
            ([tools, ask(["ip_info"])], False),
        ]),
        ("Run One Tool Safely", "run_tool", [
            ([tools, ask(), 1], message(1, True, info)),
            ([tools, ask("broken", {}), 3], message(3, False, "error: tool failed")),
            ([tools, ask("disable_user"), 2], message(2, False, "error: not allowed")),
            ([tools, ask(args={"x": 1}), 1], message(1, False, "error: tool failed")),
            ([tools, ask(args=["1.1.1.1"]), 1], message(1, False, "error: not allowed")),
            Check("one bad request (args is a list) and one good request for the same tool.\n"
                  "    How many times did the tool run?", tool_runs, 1),
        ]),
        ("Is This Final Answer Valid?", "is_valid_final", [
            ([final(), {1, 2}], True),
            ([final(evidence=[1, 9]), {1}], False),
            ([final(evidence=[]), {1}], False),
            ([final("malicious", [2, 1]), {1, 2}], True),
            ([final("probably fine"), {1}], False),
            ([final("needs_human"), {1}], False),
            ([final(evidence=[[1]]), {1}], False),
            Check('two replies: one without "evidence", and one where "evidence" is 1 and not a list.\n'
                  "    good_steps is {1}. The output shows your answer for each",
                  lambda: [is_valid_final({"action": "final", "verdict": "benign"}, {1}),
                           is_valid_final({"action": "final", "verdict": "benign", "evidence": 1}, {1})],
                  [False, False]),
        ]),
        ("Run the Agent", "run_agent", [
            Check("Example 1: the model asks for ip_info, then answers benign with evidence [1]",
                  lambda: run_agent(scripted(ask(), final()), tools, dict(alert)),
                  {"verdict": "benign", "steps": 2, "trace": [seen_alert, message(1, True, info)]}),
            Check("Example 2: the model replies with the text: Looks fine to me",
                  lambda: run_agent(scripted("Looks fine to me"), tools, dict(alert)),
                  {"verdict": "needs_human", "steps": 1, "trace": [seen_alert]}),
            Check("Example 3: the model asks for disable_user, then ip_info, then answers malicious\n"
                  "    with evidence [2]. The output shows (verdict, steps)",
                  lambda: agent(ask("disable_user"), ask(), final("malicious", [2])), ("malicious", 3)),
            Check("Could the model see a real email address in any message? (alert and tool results)",
                  model_saw_private_data, False),
            Check("a tool fails, and the model still gives it as evidence.\n"
                  "    The output shows (verdict, steps)",
                  lambda: agent(ask("broken", {}), final()), ("needs_human", 2)),
            Check("the model answers at once with evidence [1], but no tool ran.\n"
                  "    The output shows (verdict, steps)", lambda: agent(final()), ("needs_human", 1)),
            Check("the model replies with the JSON list [1], then in a new run with an unknown action,\n"
                  "    then in a new run with no action. The output shows (verdict, steps) of each run",
                  lambda: [agent("[1]"), agent({"action": "sleep"}), agent({"verdict": "benign"})],
                  [("needs_human", 1)] * 3),
            Check("the step limit. Run 1: max_steps=3, and the model asks for ip_info forever.\n"
                  "    Run 2: the same with the default of 5. Run 3: max_steps=2, and a valid final answer\n"
                  "    comes at step 2. The output shows (verdict, steps) of each run",
                  lambda: [agent(ask(), max_steps=3), agent(ask()), agent(ask(), final(), max_steps=2)],
                  [("needs_human", 3), ("needs_human", 5), ("benign", 2)]),
        ]),
    ])
