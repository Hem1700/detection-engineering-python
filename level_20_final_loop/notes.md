# Level 20: The full final loop

This level is a rehearsal. It has no lab and no automatic check. You need a timer, a notebook and a way to record
yourself.

| File | Use it for |
|---|---|
| [study_plan.md](study_plan.md) | Choosing what to do in the days you have |
| [loop.md](loop.md) | The timed mock loop, five rounds |
| [rapid_fire.md](rapid_fire.md) | 30 short technical questions, easier to hard |
| [scorecard.md](scorecard.md) | Scoring each round and finding the level to review |
| [../solutions/level_20_final_loop.md](../solutions/level_20_final_loop.md) | Model answers. Open them only after you have answered |

## How a final loop usually works

Often it is three to six interviews of 45 to 60 minutes, on one day or spread over several. Each interviewer covers a
different area, writes notes on their own, and the group then compares them. A weak round can be offset by strong
ones, so never give up on the day because one round went badly.

**Formats vary a lot.** The rounds in this level are a sensible guess at what such a role tests. They are not any
company's real questions. Ask the recruiter:

1. How many rounds, how long is each, and what does each one test?
2. Is coding live? In which language and editor? Can I run the code and look things up?
3. May I use AI tools? Assume no until someone says yes.
4. Is system design about security systems or general systems?
5. Who will I meet, and what level is this role?

These are normal questions. Asking them is not a weakness.

## What changes at senior level

A mid-level answer is often correct. A senior answer is also **owned**. It includes the parts that hurt later:
cost, failure, people, and how you would know that it stopped working.

| Topic | Mid-level | Senior |
|---|---|---|
| Unclear question | Starts solving | States an assumption, says what would change it, then starts |
| Threshold | Picks a number | Picks a starting number and says how a backtest will set it |
| False positives | Adds an exclusion | Adds a narrow exclusion and names the blind spot it creates |
| Failure | Mentions it if asked | Designs for it first: late logs, dead rules, a full queue |
| Trade-off | Says "it depends" | Says what it depends on, then chooses |
| Other teams | "I'd tell them" | Knows who decides, what they need, and by when |
| Being wrong | Defends the first idea | Says "that breaks my assumption" and changes the plan |

### Example 1: detection

*Question: how would you detect a stolen session cookie?*

> **Mid-level:** I'd alert when one session is used from two countries.

> **Senior:** I'd alert when one session ID changes both network owner and device fingerprint within a few minutes.
> Country alone is noisy because of VPNs, and it misses an attacker in the same country. I'd start with both signals
> together and check the volume on 30 days of logs. The gap is malware that uses the victim's own browser. Session
> logs can't show that, so I'd need endpoint data for it.

Why it is better: it names the noise, the gap and the source that covers the gap.

### Example 2: coding

*Question: your code works. What about 100 million events?*

> **Mid-level:** I'd use a faster language or more servers.

> **Senior:** It is one pass, so time is fine. Memory is the problem, because I keep one entry for each account
> forever. I'd expire entries older than the window. After that memory depends on active accounts, not on total
> events. If one machine still isn't enough, I'd split by account, because no rule here compares two accounts.

Why it is better: it finds the real limit first, and explains why the split is safe.

### Example 3: incident

*Question: a service key is used from an unknown network. What do you do?*

> **Mid-level:** I'd disable the key and investigate.

> **Senior:** First I'd check what it has done in the last hour and what breaks if I disable it. That takes about two
> minutes. If it has created credentials or touched secrets, I disable it now and accept the outage. I'd also check
> for sessions it already started, because disabling a key does not end those. I'd open an incident channel and tell
> the service owner while I do it.

Why it is better: it weighs the harm, has a clear trigger for acting, and knows the containment is incomplete.

### Example 4: disagreement

*Question: a product team refuses your new control. What do you do?*

> **Mid-level:** I'd explain the risk and escalate if they still refuse.

> **Senior:** I'd ask what the control costs them, since they may know something I don't. Then I'd offer a cheaper
> version, such as applying it only to risky payouts. If we still disagree, I'd write one page with the risk, the
> options and a named decision owner. If they accept the risk, I record it with a review date and add a detection
> for that gap.

Why it is better: the disagreement ends in a decision, not in a stalemate. In a real interview, replace this with
something you truly did.

## How to structure a system design answer (45 minutes)

| Minutes | Do this | Say something like |
|---|---|---|
| 0 to 5 | Ask about users, volume, delay, retention and what must never happen | "Is losing an event worse than a late alert?" |
| 5 to 10 | Do the arithmetic out loud | "6 billion a day is about 70,000 a second on average" |
| 10 to 20 | Draw the simplest full path, from source to human | "Here is one event, end to end" |
| 20 to 35 | Go deep on two hard parts | "The two risks are late data and rule quality" |
| 35 to 40 | Break it yourself | "If the queue is down for two hours, then..." |
| 40 to 45 | Trade-offs, rollout, and what you'd build first | "With three months, I would leave out..." |

**Useful numbers.** A day has 86,400 seconds, so 1 billion events a day is about 11,600 a second. 1 KB times
1 billion is 1 TB. Always give average **and** peak. Always say which numbers are assumptions.

**Little's law** is worth remembering: items in progress = arrival rate x time each one takes. If 2 alerts arrive
per second and each needs 30 seconds, about 60 are in progress at once.

**Security designs need four extra things.** Say who can change a rule, how you know it still works, what happens when
an attacker floods it, and what it does when it fails.

## How to structure an incident answer

Repeat this loop each time you get a new fact:

1. **Know:** facts, with their source. Keep them apart from guesses.
2. **Think:** at least two explanations. Name the evidence that would separate them.
3. **Do:** the next one to three actions, with an owner. Prefer actions you can undo.
4. **Tell:** who needs to know now, and when the next update is.

Then work through **scope, contain, remove, recover, learn**. These overlap. You often contain before you know the
full scope.

**Decide on containment by comparing two costs:** the harm of waiting ten more minutes, and the harm of the action if
you are wrong. When money or secrets are leaving, act early.

**Preserve evidence before you destroy it.** Deleting a container or rebuilding a laptop can remove the only proof.

**Expect to be contradicted.** Interviewers change the facts on purpose. A strong reply is: "That breaks my theory
that this was a password attack. The changes came from an internal tool, so I'm now looking at employee sessions."

**Know the limits of your authority.** Legal, privacy and compliance teams decide on notifying customers and
regulators. Your job is to give them accurate facts quickly.

## How to recover when you are stuck

| Situation | What to do |
|---|---|
| You don't understand the question | Repeat it in your own words and ask if that is right |
| Your mind goes blank | Say "let me take 30 seconds", then write down what you know |
| You don't know a fact | "I don't remember the exact event name. I'd look for the call that creates a key." Never invent one |
| The code fails | Read the error out loud, choose the smallest input that breaks, and trace it by hand |
| You're running out of time | Stop, describe the missing part, and say how you'd test it |
| You chose the wrong approach | "I'd change this. It fails when events arrive late. Here is the fix." |
| You get a hint | Use it. A hint is help, not a penalty you must argue with |
| One round went badly | Write one line about it, drink water, start the next one clean |

Two rules matter most. Don't go silent, and don't bluff. An interviewer can work with "I'm not sure, but I'd check
it this way". A confident wrong fact makes them doubt everything else.

## How to use this level

1. Read these notes, then pick a plan in [study_plan.md](study_plan.md).
2. Run [loop.md](loop.md) with a timer. Speak out loud, even when alone.
3. Score yourself with [scorecard.md](scorecard.md) **before** you read the solutions, then again after.
4. Review only the levels that the scorecard points to.
