# Scorecard

Score each line right after the round: **1** weak, **2** good, **3** strong. Use the descriptions, not your mood.
Listen to your recording for at least one round, because we remember ourselves as clearer than we were.

This is a study tool. Real interviewers use their own scales.

| Round total (out of 15) | Meaning |
|---|---|
| 13 to 15 | Ready. Keep it warm, don't over-practise |
| 10 to 12 | Solid. Fix the lines where you scored 1 |
| 5 to 9 | Go back to the levels in the guide below |

## Round 1: coding

| Line | 1 weak | 2 good | 3 strong | Score |
|---|---|---|---|---|
| Clarify and plan | Starts typing at once | Asks about format and size, states a plan | Also finds the hard case first (late events, same-second events) | |
| Correctness | Fails a given example | Passes the examples | Also passes your own edge cases: exact limits, repeats, missing fields | |
| Code quality | One long block, unclear names | Small functions, clear names | Easy to change, with state and rules kept apart | |
| Testing | "It should work" | Runs a normal and an empty case | Tests limits and order out loud, and predicts the result before running | |
| Trade-offs | None, or only "use more servers" | Gives time and memory cost | Explains memory expiry, splitting by key and restarts | |

## Round 2: detection design

| Line | 1 weak | 2 good | 3 strong | Score |
|---|---|---|---|---|
| Threat and stages | Repeats the question | Names the stages | Chooses the best stage to detect and says why | |
| Data | "The logs" | Right source and useful fields | Also covers gaps, delay and what is not collected | |
| Logic | Vague, or one signal only | Filter, group, window, threshold | Combines weak signals, and the threshold comes from a backtest | |
| False positives and testing | "We'd tune it" | Names real causes, tests good and bad cases | Names the blind spot each exclusion creates, and simulates the whole chain | |
| Response and gaps | Stops at the alert | First triage step and one gap | Weighs customer harm, says who decides, adds another layer for each gap | |

## Round 3: system design

| Line | 1 weak | 2 good | 3 strong | Score |
|---|---|---|---|---|
| Requirements | Draws boxes at once | Asks about volume, delay and retention | Finds the requirement that shapes the design, such as "never lose events" | |
| Arithmetic | None, or wrong by 10 times or more | Average and peak are right | Uses the numbers to make a decision, and marks assumptions | |
| Design | Parts without a clear flow | Full path from source to human | Simple first version, deep on two hard parts | |
| Failure and safety | Not mentioned | Handles a crash and a retry | Handles silent failure, floods, bad changes and an attacker inside | |
| Choices | Lists tools | Explains one trade-off | Chooses, says what is given up, and orders the work | |

## Round 4: live incident

| Line | 1 weak | 2 good | 3 strong | Score |
|---|---|---|---|---|
| Facts and guesses | Mixes them | Keeps them apart when asked | States facts, theories and the test that separates them | |
| Changing course | Defends the first theory | Changes after a hint | Says at once which belief broke, and what follows | |
| Containment | Too late, or destroys evidence | Reasonable action | Weighs both costs, keeps evidence, and checks that it worked | |
| Scope | Only the first alert | Follows the identity or host | Follows sessions, new credentials, other victims and earlier dates | |
| Communication | None | Regular updates | Short, honest about unknowns, right people, next update time | |

## Round 5: experience and leadership

| Line | 1 weak | 2 good | 3 strong | Score |
|---|---|---|---|---|
| True and specific | General, or "we" all the time | Clear story with your own part | Survives three follow-ups with consistent detail | |
| Result | "It went well" | A result | A number or a visible change, and how it was measured | |
| Judgement | No choice described | Explains a choice | Explains the options you rejected and what it cost | |
| Learning | No mistakes admitted | Names a lesson | Shows what you did differently later | |
| Influence | Only your own tasks | Worked with others | Changed how a team works, without needing authority | |

If you wrote "I haven't done this" honestly and gave a clear plan, count that as 2, not 1.

## Rapid fire

One point for each question that you answered correctly in time and without bluffing.

| Points | Meaning |
|---|---|
| 26 to 30 | Strong |
| 20 to 25 | Good. Review the missed topics |
| Below 20 | Do ten questions a day until it changes |

A confident wrong answer counts as **minus 1**. Practise saying "I'm not sure, I'd check it this way".

## Low score? Review this

Pick at most three rows. Level numbers match the folders in this course. Level 18 is the investigation capstone with
several log sources. Level 19 is about debugging and reviewing broken detections.

| What went wrong | Review |
|---|---|
| Couldn't run a script or read an error message | 0, 19 |
| Slips with types, comparisons or `None` | 1, 3 |
| Lists, sets and slow lookups | 2, 9 |
| Nested or missing fields | 3, 6, 12 |
| Wrong branch, off-by-one at a threshold | 4, 5, 19 |
| Long, tangled functions, or no tests | 5 |
| Reading log files, one bad line breaks everything | 6, 12 |
| Grouping, counting, removing repeats | 7 |
| Calling an API, timeouts, retries | 8, 16 |
| Ran out of time or went silent while coding | 9 |
| Detection answers without a clear structure | 10 |
| Sliding windows, late events, memory growth (Problem A) | 11, 16 |
| Different log formats, encoded commands | 12 |
| Rules as data, checking rules, one broken rule stops all | 13, 19 |
| Multi-stage threats, linked credentials (Problem B), incidents | 14, 18 |
| Baselines, base rates, sample size, jitter | 15 |
| Lost or repeated alerts, crashes, silent sources | 16 |
| AI safety: injection, redaction, evaluation | 9, 17 |
| Incident scope, changing your theory, building a timeline | 14, 18 |
| Couldn't find why a rule was silent or wrong | 19 |
| Weak stories | 10 (mock interview, Round 4), and Round 5 of this level |

## Record

| Date | Coding | Detection | Design | Incident | Experience | Rapid fire | Top three fixes |
|---|---|---|---|---|---|---|---|
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |
