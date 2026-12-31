# Level 17 exercises

## Q1: the agent may use a `disable_user` tool. An attacker controls a log field. Best design?

- A) Tell the model to use it only for real attacks
- B) Let the agent propose it, and a human approve it
- C) Allow it only when the confidence is over 0.95
- D) Allow it, but log each use for a later review

## Q2: zero missed attacks in a test set with 15 attacks. What can you claim?

- A) The agent is ready, as it caught every attack
- B) The miss rate is under 1%, as none were seen
- C) The miss rate may be 20%, so test on more cases
- D) Nothing, as test sets never reflect production

## Q3: a new model version raises precision, but recall falls from 98% to 91%. Ship it?

- A) No, as more real attacks would now be missed
- B) Yes, as analysts would get fewer false alerts
- C) Yes, as precision matters more than recall here
- D) No, as model versions should not be changed

## Q4: say it (3 minutes)

A leader says: "The AI closed 10,000 alerts and nobody complained, so let's auto-close everything." Respond.

Answers: `solutions/answers_advanced.md`
