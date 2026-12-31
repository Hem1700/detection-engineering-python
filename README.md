# Python for Detection & Response

A self-paced course that starts from zero Python and ends with a full mock interview for detection and
response roles. All logs, names, IPs and keys are invented.

## How to use this folder

Open a terminal in this folder. Then, for each level:

1. Read `notes.md`, and type the examples yourself.
2. Do `exercises.md`, then compare with `solutions/answers.md`.
3. Read `lab.md` and edit `lab.py`.
4. Run `python3 check.py 1` (use your level number) until everything passes.
5. Answer the write-up questions in `lab.md`. That is the interview part.
6. Compare your code with `solutions/`, and tick the level off below.

Level 0 has three small scripts instead of a lab. Levels 10 and 20 have drills and mock interviews.
For level 20, open `level_20_final_loop/notes.md` first, then `loop.md`. `study_plan.md` has plans for 2 days,
1 week and 3 weeks before the interview.
Some checks pass before you start, because doing nothing is sometimes the right answer.
Try for 20 minutes before opening a solution.

| Level | You learn | You build | Done |
|---|---|---|---|
| 0 | Running, changing and fixing scripts | Your first printed alert | Passed |
| 1 | Values, variables, types, comparisons | Rule: brute force that succeeded | Lab passed 7/7 |
| 2 | Lists and sets | IP blocklist matching | Lab passed 11/11 |
| 3 | Dictionaries | Read and enrich an alert | Lab passed 12/12 |
| 4 | Conditions and loops | Severity scoring, failure streaks | Lab passed 15/15 |
| 5 | Functions and tests | MFA fatigue rule, plus tests that catch bugs | Lab passed 17/17 |
| 6 | JSON and files | Four rules over a CloudTrail log | |
| 7 | Counting and grouping | Password spray, dedupe, top-N | |
| 8 | APIs and Slack webhooks | Enrich an alert and post it (local fake server) | |
| 9 | Timed interview exercises | Alert batch, new country login, AI triage guardrails | |
| 10 | "Build this detection" drills | 10 drills and a full mock interview | |

## Advanced levels: final interview preparation

Finish levels 1 to 7 first. The target times are for a second attempt, so expect to need longer.

| Level | You learn | You build | Time | Done |
|---|---|---|---|---|
| 11 | Time, sliding windows, classes | Streaming spray detector, impossible travel | 1.5 h | |
| 12 | Regex, hostile logs, common schema | SSH parser, normaliser, PowerShell decoder | 1.5 h | |
| 13 | Rules as data | A Sigma-like rule engine with validation | 2 h | |
| 14 | Correlation and risk scoring | Attack sequences, risk alerts, incidents | 2 h | |
| 15 | Baselines and statistics | Outliers, DNS tunnels, beacons, base rates | 2 h | |
| 16 | Failure handling | A restartable job that never loses alerts | 2 h | |
| 17 | AI triage agents | Agent loop, redaction, release checks | 2-3 h | |
| 18 | Investigation | Capstone: find an attack across several logs | 3 h | |
| 19 | Debugging and review | Fix broken detections, review pull requests | 2 h | |
| 20 | Everything | A five-round mock final loop | 4.5 h | |

Written answers for these are in `solutions/answers_advanced.md`.

**Short on time?** Do the labs for 1 to 4 quickly, then spend most of it on 5, 7, 9 and 10.
From the advanced levels, pick 13, 17, 19 and 20.

Level 8 needs one install: `python3 -m pip install --user requests "urllib3<2"`
