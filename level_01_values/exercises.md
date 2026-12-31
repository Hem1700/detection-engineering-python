# Lesson 1 exercises

## Q1 (re-check): what does this print?

```python
event_id = 4625
user = "dana"
failed = 3
failed = failed + 2
is_alert = failed >= 5 and user != "svc_backup"
print(f"Event {event_id}: {user} failed {failed} times, alert={is_alert}")
```

- A) `Event 4625: dana failed 3 times, alert=False`
- B) `Event 4625: dana failed 5 times, alert=True`
- C) It prints the braces literally
- D) `Event 4625: dana failed 5 times, alert=False`

My answer:

Score:

## Q2: a log field arrives as text. What does `"4625" == 4625` give?

- A) `True`, because both of them show the same digits
- B) An error, because the two types are different
- C) `False`, because text never equals a number
- D) `4625`, because Python converts the text first

## Q3: which line stores a value, and which one asks a question?

`port = 22` and `port == 22`. Answer in your own words.

## Q4: write it

Make variables for a host, a port and a risk score, then print one f-string using all three.

Answers: `solutions/answers.md`
