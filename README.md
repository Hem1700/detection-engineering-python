# Python for Detection & Response

A self-paced course that starts from zero Python and ends with a full mock interview for detection and
response roles. All logs, names, IPs and keys are invented.

## How to use this folder

Open a terminal in this folder and work through the levels in order.

**Levels 7 to 20** have two files:

- `notes.md`: the concepts with small examples, a short quiz and interview questions. Read this first.
- `problems.py`: LeetCode-style problems from easy to hard, with their tests in the same file.

Write your code where it says `# Write your code here`, save, and run the file:

    python3 level_07_counting_grouping/problems.py        run, and stop at the first unsolved problem
    python3 level_07_counting_grouping/problems.py 3      run only problem 3, and show every input and output

You see **Accepted**, or the first input that went wrong with your output and the expected one.

**Levels 1 to 5** are labs: read `notes.md` and `lab.md`, edit `lab.py`, then run `python3 check.py 1` with your
level number. **Level 0** has three small scripts. **Level 6** has both: solve the small problems in `problems/`
first, then the lab.

Try for 20 minutes before you open `solutions/`.

## Basics

| Level | You learn | You build | Done |
|---|---|---|---|
| 0 | Running, changing and fixing scripts | Your first printed alert | Passed |
| 1 | Values, variables, types, comparisons | Rule: brute force that succeeded | Lab passed 7/7 |
| 2 | Lists and sets | IP blocklist matching | Lab passed 11/11 |
| 3 | Dictionaries | Read and enrich an alert | Lab passed 12/12 |
| 4 | Conditions and loops | Severity scoring, failure streaks | Lab passed 15/15 |
| 5 | Functions and tests | MFA fatigue rule, plus tests that catch bugs | Lab passed 17/17 |
| 6 | JSON and files | Four rules over a CloudTrail log | Lab passed 17/17 |
| 7 | Counting and grouping | Password spray, top-N, merging alerts | Solved 6 of 6 |
| 8 | APIs and Slack webhooks | Enrich an alert and post it (local fake server) | Solved 9 of 9 |
| 9 | Timed interview practice | Alert batch, new country login, AI triage guardrails |  |
| 10 | Detection design, in words | 10 drills with sample logs, and a mock interview |  |

## Advanced: final interview preparation

| Level | You learn | You build | Done |
|---|---|---|---|
| 11 | Time, sliding windows, classes | Streaming spray detector, impossible travel |  |
| 12 | Regex, hostile logs, common schema | SSH parser, normaliser, PowerShell decoder |  |
| 13 | Rules as data | A Sigma-like rule engine with validation |  |
| 14 | Correlation and risk scoring | Attack sequences, risk alerts, incidents |  |
| 15 | Baselines and statistics | Outliers, DNS tunnels, beacons, base rates |  |
| 16 | Failure handling | A restartable job that never loses alerts |  |
| 17 | AI triage agents | Redaction, tool limits, the agent loop, release checks |  |
| 18 | Investigation | Capstone: find an attack across several logs |  |
| 19 | Debugging and review | Fix broken detections, review pull requests |  |
| 20 | Everything | A five-round mock final loop |  |

**Notes on single levels**

- Level 7 has extra practice: `basics.md`, and 25 very small problems in `warmup.py`. Do these first.
- [leetcode.md](leetcode.md) is a list of LeetCode problems that practise the same skills.
- Level 8 needs one install: `python3 -m pip install --user requests "urllib3<2"`
- Level 10 is answered in words, in `problems.md`.
- Level 18 also has a `data/` folder with the logs that you investigate.
- Level 20 has the spoken rounds, a scorecard and study plans in `mock_loop.md`.

**Short on time?** Go quickly through 1 to 4, then spend most of it on 5, 7, 9 and 10. From the advanced levels,
pick 13, 17, 19 and 20.
