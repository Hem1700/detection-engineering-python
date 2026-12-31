# Mock interview (about 2 hours)

Answer out loud and record yourself. Guidance is in `solutions/level_10_drills.md`.

This is a rehearsal with four rounds. Each round starts with a short explanation of what the interviewer wants. Use a
timer, and don't open the guidance before you have answered.

## Round 1: coding (40 min)

**What is being asked:** Write a small program from nothing, while you say what you are doing. Part A of level 9 is in
[lab.md of level 9](../level_09_interview/lab.md): read a batch of alerts as text, remove repeats, add the owner and
build a summary.

- **Batch:** a group of items handled together.
- **Dedupe:** remove repeats.
- **Enrich:** add useful facts from another source.

**A complete answer contains:** working code, one or two runs on small data, and a spoken answer to both questions below.
For question 1, say what becomes slow or full first and what you would change. For question 2, name the cases you would
test and the result you expect for each.

Redo Level 9 Part A in an empty file, without notes. Then explain:

1. How would it cope with 10 million alerts?
2. How would you test it?

## Round 2: detection design (30 min)

**What is being asked:** Design a detection out loud, then defend it. The drills are in [drills.md](drills.md). About 10
minutes for each answer and 5 for its follow-ups fits the time.

**A complete answer contains:** the seven parts from the drills. For each follow-up:

| Follow-up | What your answer needs |
|---|---|
| 1. Too many alerts | How you find the cause, what you change, and how you check that attacks are still found |
| 2. Silent for months | The possible explanations, and how you would prove which one is true |
| 3. The attacker knows the rule | How they would avoid it, and what you would still see |

Pick two drills at random. After each answer, handle these follow-ups:

1. It fires 200 times a day. What do you do?
2. It hasn't fired for six months. Is it working?
3. The attacker knows your rule. What do they change?

## Round 3: system design (30 min)

**What is being asked:** Draw and explain a whole system, not one rule. There is no code to write.

- **Detection-as-code:** detection rules are kept, reviewed and tested like software.
- **Pipeline:** the steps that something passes through, one after another.
- **Slack:** a chat tool where the team receives alerts.
- **Triage:** the first look at an alert, to decide whether it is real.

**A complete answer contains:** your questions or assumptions, a drawing with every step from the idea to the alert, how
a rule is checked before it is used, what happens when a step fails, how you know that the system works, and who owns a
rule. For the AI part, add what the AI may do, what it may never do, and how you measure its mistakes.

Design a detection-as-code pipeline, from a new rule idea to an alert in Slack. Then add
AI-assisted triage to it.

## Round 4: experience (20 min)

**What is being asked:** Tell short, true stories about your own work. The interviewer wants to hear what **you** did and
what you learned. Four minutes for each story is enough.

**A complete answer contains** four parts:

| Part | What to say |
|---|---|
| Situation | Where you were, what the problem was, and why it mattered |
| Action | What you did yourself, and why you chose it |
| Result | What changed, with a number if you have one |
| Lesson | What you would do the same or differently today |

- **Production:** in real use, not only in a test.
- **Automate:** let a program do work that a person did by hand.

Prepare a real story for each, as situation, action, result and lesson:

1. A noisy detection you fixed, with numbers.
2. An incident where something was missed.
3. A disagreement with another team about risk.
4. Something you owned from idea to production.
5. Work you automated, and how you made it safe.

Use only true stories. If you haven't done one of these, say so and explain how you'd do it.

## Questions to ask them

**What is being asked:** At the end you ask the questions. This shows what you care about, and it helps you decide
whether you want the job. Pick two and listen for details.

1. How do you measure detection quality today?
2. What share of alerts is triaged with AI, and who reviews its mistakes?
3. What would make you say this hire went well after six months?
