# Level 19 exercises

## Q1: after a code clean-up, a rule went from 20 alerts a week to none. Tests pass. What first?

- A) Lower the threshold until the rule fires once again
- B) Read the whole clean-up line by line for mistakes
- C) Replay a stored real attack through the new version
- D) Wait one more week, because quiet weeks do happen

## Q2: a PR excludes devices whose name starts with `corp-`. Which question matters most?

- A) How many alerts a week does the exclusion remove?
- B) Who can set the device name, and is it verified?
- C) Does the match ignore upper and lower case names?
- D) Has the device team agreed to this naming format?

## Q3: you fixed a bug that hid an attack. Which test is worth the most?

- A) One that runs the function on a normal log line
- B) One that checks the function still returns a list
- C) One that checks that the rule file loads in CI
- D) One that fails on the old code and passes on new

## Q4: debugging story (3 minutes, spoken)

"A detection was running for six months and missed a real attack because of a bug. You find the bug today. Walk
me through the next 24 hours." Cover proof, the fix, the logs from those six months, who you tell, and how you
stop the same kind of bug in 300 other rules.

Answers: `solutions/answers_advanced.md`
