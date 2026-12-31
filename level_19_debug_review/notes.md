# Level 19: Debug and review broken detections

A detection that crashes gets fixed the same day. A detection that runs, looks healthy and finds nothing can
stay broken for a year. This level is about the second kind. Final interviews test it in two ways: "here is some
code, what is wrong with it?" and "here is a pull request, would you approve it?"

## The method

1. **Reproduce.** Run the code on input that shows the problem. No input means no proof.
2. **Shrink.** Remove input until the problem disappears, then put the last piece back.
3. **Guess.** Say one cause out loud, and what you would see if it were true. Then check that one thing.
4. **Fix.** Change the smallest part that explains the problem. One fix at a time.
5. **Test.** Add a test that fails on the old code and passes on the new code. Keep it forever.

Don't skip step 3. Changing lines until the output looks right often hides the bug instead of fixing it.

## Reproduce and shrink: an example

The rule should find users with an impossible number of downloads. Someone says it "misses people".

```python
def heavy_users(rows, limit):
    totals = {}
    for user, count in rows:
        totals[user] = count
    return [user for user, total in totals.items() if total >= limit]

rows = [("dana", 40), ("lee", 5), ("dana", 70), ("sam", 2), ("dana", 1)]
print(heavy_users(rows, 100))            # []
print(heavy_users([("dana", 70), ("dana", 70)], 100))   # []
print(heavy_users([("dana", 140)], 100))                # ['dana']
```

Two rows fail and one row works. So the guess is: "the second row replaces the first instead of adding to it."
If that is true, the total after 70 and 70 is 70. That is quick to check, and it points at one line.

```python
def heavy_users(rows, limit):
    totals = {}
    for user, count in rows:
        totals[user] = totals.get(user, 0) + count
    return [user for user, total in totals.items() if total >= limit]

assert heavy_users([("dana", 70), ("dana", 70)], 100) == ["dana"]    # the new test
print(heavy_users(rows, 100))            # ['dana']
```

To look inside code, put `print(repr(value))` before the line you doubt. `repr` shows quotes and spaces, so you
can see that `'5'` is text and `'dana '` has a space at the end.

## Read a traceback from the bottom

```text
Traceback (most recent call last):
  File "job.py", line 9, in <module>
    print(count_by_country(events))
  File "job.py", line 4, in count_by_country
    country = event["geo"]["country"]
TypeError: 'NoneType' object is not subscriptable
```

1. **Last line:** what went wrong. Something was `None`, and the code used `[...]` on it.
2. **The lines just above it:** where. Line 4, in `count_by_country`.
3. **Further up:** how the program got there. Line 9 called it.

Here `event["geo"]` is `None`. If the key were missing, you would see `KeyError: 'geo'` instead. The place that
crashed is not always the place that is wrong. Ask where the bad value came from.

Sometimes the last frames are inside a library. Go up until you reach a file that you own.

## Silent bugs that matter most in detection code

Look for these first. Each one runs without any error.

| Kind | Question to ask |
|---|---|
| Errors hidden | If this rule crashes on every event, who finds out? |
| Edge of a limit | What happens at exactly the threshold, and exactly the window? |
| Time | Are these real times in UTC, or text? |
| Data lost | Is the number of items out the same as the number in? |
| Shared data | Does this function change something that its caller still uses? |
| Shared memory | Does anything survive from one call to the next? |
| Grouping | Can two victims, or two attackers, end up under one key? |
| Matching | Could a longer or different value also match this? |
| Falsy values | Are 0, `""` and `[]` treated as "not set"? |
| Order | What decides the order, and is it the order I want? |

Some of these surprise people who know the syntax well. Run them yourself.

```python
hosts = ["web1", "web2", "db1"]
owners = ["ana", "raj"]
print(list(zip(hosts, owners)))          # [('web1', 'ana'), ('web2', 'raj')]

sizes = (n for n in [10, 20, 30])        # round brackets: a generator, which can be read once
print(sum(sizes))                        # 60
print(sum(sizes))                        # 0

original = {"user": "dana", "tags": ["vip"]}
shallow = dict(original)                 # a new outer dict, but the same inner list
shallow["tags"].append("test")
print(original["tags"])                  # ['vip', 'test']

retries = 0
print(retries or 5)                      # 5
print("cat" in "concatenate")            # True
print(sorted(["9", "10", "8"]))          # ['10', '8', '9']
```

A default value is created once, when Python reads the `def` line. It is not created again for each call.

```python
def remember(item, box=[]):
    box.append(item)
    return box

print(remember("a"))                     # ['a']
print(remember("b"))                     # ['a', 'b']
```

A function made in a loop looks up the loop variable when it **runs**, not when it is made.

```python
greeters = [lambda: name for name in ["dana", "lee"]]
print([greet() for greet in greeters])   # ['lee', 'lee']

greeters = [lambda name=name: name for name in ["dana", "lee"]]
print([greet() for greet in greeters])   # ['dana', 'lee']
```

The second version uses the "created once" behaviour on purpose, to save each value.

## After the fix: was this already used against us?

In detection work, a bug fix has a second half. The old code ran on real logs, so it may have missed real
attacks. After fixing it:

- Work out **when** the bug arrived, from the file's history.
- Run the fixed rule over the logs from that whole period.
- Triage what it finds as if it were new. It may be an old, live intrusion.
- Look for the same mistake in other rules.
- Tell people. "We were blind to this from March to June" is uncomfortable and necessary.

## Review a detection pull request

Read the description first and write down what it **claims**. Then check whether the code does that.

1. **Behaviour:** what would an attacker do, and does this logic see it?
2. **Coverage:** is there another API, tool or path to the same result?
3. **Fields:** who controls each field? A user agent, a hostname and a file name can all be chosen by an
   attacker.
4. **Exclusions:** what is the worst thing that could hide in here? Is it narrow, owned, and does it expire?
5. **Grouping:** does the key match the threat? One victim, one source and one session are different questions.
6. **Threshold:** which data supports the number? Ask for a backtest.
7. **Tests:** is there a real attack, a normal case, and a case at the edge? Would they fail if the rule broke?
8. **Operations:** who owns it, what does the analyst do first, and does the alert say who, what, where and
   when?

You won't find every problem, so put them in order. Say what **blocks** the merge, what should be fixed soon,
and what is only a preference.

## Write comments people can act on

A weak comment is "This exclusion is too broad."

A strong comment has the risk, an example and a way forward: "Anyone can set this header, so an attacker who
copies it is never seen. Could we match the job's role ID instead? I'm happy to pair on it."

Say what is good too. A person who feels attacked stops sending you pull requests, and then nobody reviews their
rules.
