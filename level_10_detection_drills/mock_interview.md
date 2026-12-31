# Mock interview (about 2 hours)

Answer out loud and record yourself. Guidance is in `solutions/level_10_drills.md`.

## Round 1: coding (40 min)

Redo Level 9 Part A in an empty file, without notes. Then explain:

1. How would it cope with 10 million alerts?
2. How would you test it?

## Round 2: detection design (30 min)

Pick two drills at random. After each answer, handle these follow-ups:

1. It fires 200 times a day. What do you do?
2. It hasn't fired for six months. Is it working?
3. The attacker knows your rule. What do they change?

## Round 3: system design (30 min)

Design a detection-as-code pipeline, from a new rule idea to an alert in Slack. Then add
AI-assisted triage to it.

## Round 4: experience (20 min)

Prepare a real story for each, as situation, action, result and lesson:

1. A noisy detection you fixed, with numbers.
2. An incident where something was missed.
3. A disagreement with another team about risk.
4. Something you owned from idea to production.
5. Work you automated, and how you made it safe.

Use only true stories. If you haven't done one of these, say so and explain how you'd do it.

## Questions to ask them

1. How do you measure detection quality today?
2. What share of alerts is triaged with AI, and who reviews its mistakes?
3. What would make you say this hire went well after six months?
