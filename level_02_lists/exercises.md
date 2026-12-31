# Level 2 exercises

## Q1: `ips = ["a", "b", "c"]`. What is `ips[1]`?

- A) `"a"`, since the count begins at one
- B) `"b"`, since the count begins at zero
- C) `"c"`, since it is one from the end
- D) An error, since `ips` contains text

## Q2: what is `result` after `result = ["x"].append("y")`?

- A) `["x", "y"]`, as append adds to the end
- B) `["y", "x"]`, as append adds to the start
- C) `None`, as append changes the list in place
- D) `"y"`, as append returns the item it added

## Q3: you match 50,000 events a second against 2 million bad IPs. Best container?

- A) A list, because it keeps the IPs in order
- B) A sorted list, because `in` skips ahead in it
- C) A string, because `in` also works on text
- D) A set, because lookups stay fast as it grows

## Q4: write it

From `["dana", "lee", "dana", "omar"]`, print the number of unique users.

Answers: `solutions/answers.md`
