# Answers to the written exercises

Code answers are examples. Yours can look different and still be right.

## Level 0
Mission 3: the first line had no closing quote (`SyntaxError`), and `prnt` was a typo for `print`
(`NameError`).

## Level 1
- **Q1: B.** `failed` becomes 5. `5 >= 5` is True, and `"dana" != "svc_backup"` is True, so `and` gives
  True. A ignores the update, C would need the `f` to be missing, and D would be right for `failed > 5`.
- **Q2: C.** Text never equals a number, and comparing them with `==` gives no error. That's why a rule can
  silently never fire.
- **Q3:** `port = 22` stores 22 in `port`. `port == 22` asks whether they are equal and gives True or False.
- **Q4:** `host = "web-01"; port = 443; risk = 7.5; print(f"{host}:{port} has risk {risk}")`

## Level 2
- **Q1: B.** Counting starts at 0, so position 1 is the second item.
- **Q2: C.** `append` changes the list and returns `None`.
- **Q3: D.** Set lookups stay fast at any size. A list, even a sorted one, is checked item by item with `in`.
- **Q4:** `print(len(set(["dana", "lee", "dana", "omar"])))` prints 3.

## Level 3
- **Q1: A.** `.get` returns your default and doesn't change the dict.
- **Q2: D.** `b = a` makes a second name for the same dict. Use `dict(a)` for a copy.
- **Q3: C.** The key exists, so the default isn't used. You get `None`, and `None.get` crashes. Use
  `(e.get("device") or {}).get("os")`.
- **Q4:** `alert = {"id": 7, "user": "lee", "src_ip": "10.0.0.5"}` then
  `print(f"Alert {alert['id']}: {alert['user']} from {alert['src_ip']}")`

## Level 4
- **Q1: C.** The first true branch wins, so put the highest limit first.
- **Q2: A.** `continue` skips one item. Ending the loop is `break`.
- **Q3: D.** The counter goes back to 0 for every item.
- **Q4:**

      for n in [3, 12, 55]:
          if n >= 50:
              print("high")
          elif n >= 10:
              print("medium")
          else:
              print("low")

## Level 5
- **Q1: C.** Without `return`, a function gives back `None`.
- **Q2: D.** At 10, `>=` fires and `>` doesn't. The other pairs give the same result for both.
- **Q3: B.** It hides mistakes such as a mistyped variable name, so the rule looks healthy and catches nothing.
- **Q4:**

      def is_night(hour):
          return hour >= 22 or hour <= 5

      assert is_night(22) and is_night(5)
      assert not is_night(21)
      assert not is_night(6)
      assert is_night(0)

## Level 6
- **Q1: A.** `loads` reads a string, and `load` reads a file.
- **Q2: C.** Keep going, but make the loss visible.
- **Q3: D.** Trying to stop logging is worth a look even when it fails. It isn't always an attacker, though: it
  could be an admin or a broken script.
- **Q4:** `print(json.dumps({"rule": "test", "hits": 3}))`

## Level 7
- **Q1: C.** One source and many accounts is a spray. Failures per account shows only 1 each.
- **Q2: A.** A Counter gives 0 and doesn't add the key.
- **Q3: D.** Minute 9 is in window 0 and minute 10 is in window 1, so each holds only 3 users.
- **Q4:** `print(Counter(users).most_common(2))`

## Level 8
- **Q1: A.** Never lose the alert, and never present "unknown" as "clean".
- **Q2: C.** 429 means slow down and try later. The others need a change to the request or the login.
- **Q3: D.** Anyone with the URL can post to your channel. Private repos get copied and shared.
- **Q4:** `requests.post(webhook_url, json={"text": "Test alert"}, timeout=5)`

## Level 9
- **Q1: C.** Prompts and filters help but can be bypassed. A limit in code holds even when the model is fooled.
- **Q2: D.** Closed attacks are the failure that matters. The others are cost or quality issues to improve.
- **Q3: A.** Precision is 10 of 50 raised = 20%. Recall is 10 of 20 real attacks = 50%.
- **Q4:** cover shadow mode, code-enforced limits, output validation, hostile log text, human sampling, and
  missed attacks as the main measure.
