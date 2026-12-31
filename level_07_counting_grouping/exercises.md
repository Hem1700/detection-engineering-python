# Level 7 exercises

## Q1: one IP fails once against each of 200 accounts. Which count finds it best?

- A) Failures per account, over a short time
- B) Distinct source IP addresses per account
- C) Distinct accounts per source IP address
- D) Total failures, across the whole company

## Q2: `c = Counter(["a"])`. What does `c["b"]` return?

- A) `0`, as a Counter treats missing keys as zero
- B) `None`, as a Counter works like a `.get()`
- C) A `KeyError`, as a Counter is still a dict
- D) `1`, as a Counter adds the key when asked

## Q3: a fixed 10-minute window needs 5 users. Three fail at minute 9, three more at minute 10. Result?

- A) It fires, as six users failed within minutes
- B) It misses, as a spray needs over ten users
- C) It fires twice, as both windows see traffic
- D) It misses, as the attack spans two windows

## Q4: write it

From a list of usernames, print the two most frequent and their counts.

Answers: `solutions/answers.md`
