# Level 14 exercises

## Q1: a rule fires 30 times at 5 points on one user. The threshold is 100. What should happen?

- A) Alert, as the total reaches 150 points
- B) Alert, as thirty events cannot be chance
- C) No alert, as one repeated rule is one signal
- D) No alert, as each one is below the threshold

## Q2: all incidents suddenly merge into one with 400 alerts. Most likely cause?

- A) A shared entity, such as a proxy IP, links them
- B) A large attack, as real campaigns link that way
- C) A short time window, which joins separate events
- D) A duplicate alert ID, which overwrites the others

## Q3: what is the biggest cost of moving from single rules to risk scoring?

- A) It needs more storage, as all signals are kept
- B) It cannot use existing rules, so all are rewritten
- C) It raises alert volume, as more signals are used
- D) It is harder to explain and tune why an alert fired

## Q4: design (10 minutes, spoken)

Set scores for: login from a new country, MFA reset, first use of an admin API, mass file download, and
impossible travel. Defend each number. How would you check them with data?

Answers: `solutions/answers_advanced.md`
