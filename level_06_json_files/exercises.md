# Level 6 exercises

## Q1: which call turns the text `'{"a": 1}'` into a dict?

- A) `json.loads(text)`, which reads a string
- B) `json.load(text)`, which reads the JSON
- C) `json.dumps(text)`, which writes a string
- D) `dict(text)`, which builds a dictionary

## Q2: one line in a 10 GB log is broken. What should your loader do?

- A) Stop at once, so that no bad data gets in
- B) Skip that line silently, as it is only one
- C) Skip that line, count it and report the count
- D) Replace it with an empty event and carry on

## Q3: `StopLogging` was denied (`errorCode: AccessDenied`). Should you alert?

- A) No, as the attempt failed and nothing changed
- B) Yes, as denied calls always mean an attacker
- C) No, as denied calls are not in CloudTrail
- D) Yes, as someone tried to switch logging off

## Q4: write it

Turn `{"rule": "test", "hits": 3}` into JSON text and print it.

Answers: `solutions/answers.md`
