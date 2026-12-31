# Level 4 exercises

## Q1: score is 95. The code checks `if score >= 50: "medium"`, then `elif score >= 90: "high"`. Result?

- A) `"high"`, as Python picks the closest match
- B) Both of them, as both conditions are true
- C) `"medium"`, as the first true branch wins
- D) `"high"`, as the last true branch wins

## Q2: what does `continue` do inside a `for` loop?

- A) Skips to the next item in the same loop
- B) Ends the loop and runs the code after it
- C) Restarts the loop from the first item
- D) Does nothing, it only marks an empty block

## Q3: you set `count = 0` inside the loop instead of before it. What happens?

- A) It works, but the loop runs a little slower
- B) It works, as Python remembers the old value
- C) It crashes, as `count` is defined many times
- D) It resets on every item, so totals are wrong

## Q4: write it

Loop over `[3, 12, 55]` and print `low`, `medium` or `high` for each (10 and 50 are the limits).

Answers: `solutions/answers.md`
