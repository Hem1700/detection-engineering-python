# Level 10: "Build this detection"

In this level you don't write Python. An interviewer names an attack, and you explain in words how you would detect it.
Read these notes first. Then open [problems.md](problems.md). It has a worked example, 10 drills and a mock interview.

## The answer structure

Every answer has the same seven parts. Learn the order, and you'll never wonder what to say next.

1. **Threat:** what the attacker is doing and why, in one sentence.
2. **Data source:** which log, which fields, and what you'd check about coverage and delay.
3. **Logic:** pseudo-query with filter, group, window and threshold.
4. **False positives:** who does this legitimately, and how you tune without a blind spot.
5. **Testing:** known-bad and known-good events, a backtest on past logs, and a safe simulation.
6. **Response:** severity, what the alert shows, first triage step, what can be automated.
7. **Gaps:** how an attacker gets around it, and which other rule covers that.

Points 6 and 7 are what separate a senior answer from a correct one.

## Words you need

| Word | Meaning |
|---|---|
| Coverage | Whether the log includes all users and systems that you care about |
| Delay | How long an event takes to arrive in the log |
| Filter | The condition that decides which events you look at |
| Grouping | What you count together, such as "for each user" |
| Window | The stretch of time you count in, such as 10 minutes |
| Threshold | The number that must be reached before the rule alerts |
| Distinct | Different. Three logins by the same person are one distinct user |
| False positive | An alert about something harmless |
| Tuning | Changing a rule so that it gives fewer false positives |
| Blind spot | An attack that you can no longer see, often because of an exclusion that is too wide |
| Boundary case | A test exactly at the limit, or one step below it |
| Backtest | Running the new rule over old logs, to see what it would have found |
| Simulation | Doing the attack yourself, safely and with permission, to see if the rule alerts |
| Triage | The first look at an alert, to decide whether it is real |

## Pseudo-query template

A pseudo-query looks like a database search, but it only has to be clear to a person.

    FROM   <log source>
    WHERE  <event type and conditions>
    GROUP BY <who or what>, window <time>
    HAVING <count or distinct count> >= <threshold>
    EXCEPT <narrow, documented exclusions>

You already know each line from Python:

| Line | What you did in Python |
|---|---|
| `FROM` | The list that you loop over |
| `WHERE` | The `if` that skips events |
| `GROUP BY` | The key of your dictionary |
| `window` | `minute // 10`, as in level 7 |
| `HAVING` | `>= threshold`, on a count or on the length of a set |
| `EXCEPT` | A second, narrow `if` for known harmless cases |

Here it is filled in, for a rule about downloads:

    FROM   file server log
    WHERE  action = download
    GROUP BY user, window 1 hour
    HAVING distinct(file) >= 200
    EXCEPT user = svc_backup AND src_ip = the backup server

## How to find the logic in a log

Each drill has a few sample log lines. Ask these questions:

1. What do the attack lines have in common? That is often what you **group by**.
2. What is different from line to line? That is often what you **count**.
3. What do the normal lines have that the attack lines don't? That is your **filter** or your **exclusion**.
4. Would one single line be enough to alert? Then you need no threshold.

## Three traps

- **An exclusion that is too wide.** "Ignore the backup account" hides an attacker who steals that account. "Ignore the
  backup account **when it comes from the backup server**" is much safer.
- **A threshold from nowhere.** Say a starting number, and say that you'd set the final one with a backtest.
- **Trusting silence.** A rule without alerts may be broken. Say how you'd notice that the log stopped arriving.

## How to practise

1. Read the scenario and the sample log. Set a timer for 10 minutes.
2. Say your answer out loud, then write short notes for the seven parts.
3. Compare with the model answer, and give yourself points with the rubric in [problems.md](problems.md#scoring).
4. Repeat the drill after a few days. Your second answer should be shorter and clearer.
