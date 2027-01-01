# LeetCode practice list

49 problems, in the order I'd do them. Done so far: 25. Put an `x` in the box when you finish one.

**You don't need all of them.** Move to the next step when you can solve two in a row without help.

## Before you start

- Choose **Python3** as the language.
- Ignore `class Solution` and `self`. Write your code under the `def` line.
- `nums: List[int]` only says what you get: a list of numbers. `-> bool` says what to return.
- To use `Counter`, you can write `from collections import Counter` at the top.
- Try for 15 to 20 minutes. If you are stuck, read the part of [basics.md](basics.md) named under the step.
- Two days later, solve one again without looking. That shows what really stuck.

## Step 1: Loops and `if`

Go through a list, check each item, and count or remember something. Do 4 or 5 of these. Help: Part B.

| Done | Problem | Difficulty | What it practises |
|---|---|---|---|
| [x] | [Richest Customer Wealth](https://leetcode.com/problems/richest-customer-wealth/) | Easy | keep the best one so far |
| [x] | [Count Items Matching a Rule](https://leetcode.com/problems/count-items-matching-a-rule/) | Easy | loop, compare, count |
| [x] | [Number of Employees Who Met the Target](https://leetcode.com/problems/number-of-employees-who-met-the-target/) | Easy | "at least" is `>=` |
| [x] | [Running Sum of 1d Array](https://leetcode.com/problems/running-sum-of-1d-array/) | Easy | a total that grows inside the loop |
| [x] | [Find Numbers with Even Number of Digits](https://leetcode.com/problems/find-numbers-with-even-number-of-digits/) | Easy | a loop with one decision |
| [x] | [Kids With the Greatest Number of Candies](https://leetcode.com/problems/kids-with-the-greatest-number-of-candies/) | Easy | find the biggest first, then compare |
| [x] | [Fizz Buzz](https://leetcode.com/problems/fizz-buzz/) | Easy | the order of `if` and `elif` |
| [x] | [Number of Senior Citizens](https://leetcode.com/problems/number-of-senior-citizens/) | Easy | cut a piece out of a text, then compare |
| [x] | [Max Consecutive Ones](https://leetcode.com/problems/max-consecutive-ones/) | Easy | a streak that goes back to 0, as in Level 4 |

## Step 2: Have I seen this before?

Use a set and `in`. Ask first, then add. Help: Part C.

| Done | Problem | Difficulty | What it practises |
|---|---|---|---|
| [x] | [Contains Duplicate](https://leetcode.com/problems/contains-duplicate/) | Easy | the basic pattern |
| [x] | [First Letter to Appear Twice](https://leetcode.com/problems/first-letter-to-appear-twice/) | Easy | ask first, then add |
| [x] | [Jewels and Stones](https://leetcode.com/problems/jewels-and-stones/) | Easy | `in` while you count |
| [x] | [Check if the Sentence Is Pangram](https://leetcode.com/problems/check-if-the-sentence-is-pangram/) | Easy | how many different letters? |
| [x] | [Intersection of Two Arrays](https://leetcode.com/problems/intersection-of-two-arrays/) | Easy | what is in both? Like a blocklist |
| [x] | [Unique Email Addresses](https://leetcode.com/problems/unique-email-addresses/) | Easy | clean up the text first, then use a set |
| [x] | [Contains Duplicate II](https://leetcode.com/problems/contains-duplicate-ii/) | Easy | remember **where** you saw it: a dictionary |

## Step 3: Counting

A dictionary of counts, or `Counter`. Write the first two by hand, without `Counter`. Help: Part D.

| Done | Problem | Difficulty | What it practises |
|---|---|---|---|
| [x] | [First Unique Character in a String](https://leetcode.com/problems/first-unique-character-in-a-string/) | Easy | count first, then decide |
| [x] | [Valid Anagram](https://leetcode.com/problems/valid-anagram/) | Easy | compare two counts |
| [x] | [Sum of Unique Elements](https://leetcode.com/problems/sum-of-unique-elements/) | Easy | use only what occurs once |
| [x] | [Majority Element](https://leetcode.com/problems/majority-element/) | Easy | the most common one |
| [x] | [Ransom Note](https://leetcode.com/problems/ransom-note/) | Easy | are there enough of each? |
| [x] | [Find Lucky Integer in an Array](https://leetcode.com/problems/find-lucky-integer-in-an-array/) | Easy | loop over `.items()` |
| [x] | [Unique Number of Occurrences](https://leetcode.com/problems/unique-number-of-occurrences/) | Easy | a dictionary and a set together |
| [x] | [Kth Distinct String in an Array](https://leetcode.com/problems/kth-distinct-string-in-an-array/) | Easy | count, but keep the order |
| [x] | [Most Common Word](https://leetcode.com/problems/most-common-word/) | Easy | clean up text, skip some words, count |

## Step 4: Grouping, merging and top-N

A dictionary whose values are lists, sets or totals. Help: Parts E and F.

| Done | Problem | Difficulty | What it practises |
|---|---|---|---|
| [ ] | [Merge Similar Items](https://leetcode.com/problems/merge-similar-items/) | Easy | add up by key, close to `merge_alerts` |
| [ ] | [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) | Medium | your `top_sources` |
| [ ] | [Group Anagrams](https://leetcode.com/problems/group-anagrams/) | Medium | your `users_tried_by_ip`, with a clever label |
| [ ] | [Top K Frequent Words](https://leetcode.com/problems/top-k-frequent-words/) | Medium | top-N with a rule for ties |
| [ ] | [Subdomain Visit Count](https://leetcode.com/problems/subdomain-visit-count/) | Medium | one line of input adds to several counts |
| [ ] | [Find Players With Zero or One Losses](https://leetcode.com/problems/find-players-with-zero-or-one-losses/) | Medium | count, then sort people into two lists |
| [ ] | [Group the People Given the Group Size They Belong To](https://leetcode.com/problems/group-the-people-given-the-group-size-they-belong-to/) | Medium | fill a box, and start a new one when it is full |

## Before Level 9

Level 9 has three new skills: sorting by a rule, building text, and checking whether input is valid. Do two or three
problems from each part, easy ones first.

### Sorting by a rule

Help: "Sorting by two things" in the [Level 9 notes](../level_09_interview/notes.md).

| Done | Problem | Difficulty | What it practises |
|---|---|---|---|
| [ ] | [Sort the People](https://leetcode.com/problems/sort-the-people/) | Easy | sort one thing by another |
| [ ] | [Sort Array by Increasing Frequency](https://leetcode.com/problems/sort-array-by-increasing-frequency/) | Easy | sort by two things, as in Level 9 |
| [ ] | [Relative Ranks](https://leetcode.com/problems/relative-ranks/) | Easy | sort, then give each one a place |
| [ ] | [Sort Characters By Frequency](https://leetcode.com/problems/sort-characters-by-frequency/) | Medium | count, sort, build a text |
| [ ] | [Reorder Data in Log Files](https://leetcode.com/problems/reorder-data-in-log-files/) | Medium | real log lines, sorted by two rules |

### Reading and building text

Help: `.split()`, `.replace()` and `" ".join(...)`.

| Done | Problem | Difficulty | What it practises |
|---|---|---|---|
| [ ] | [Defanging an IP Address](https://leetcode.com/problems/defanging-an-ip-address/) | Easy | what analysts do so that nobody clicks a bad IP |
| [ ] | [Goal Parser Interpretation](https://leetcode.com/problems/goal-parser-interpretation/) | Easy | replace, in the right order |
| [ ] | [Split Strings by Separator](https://leetcode.com/problems/split-strings-by-separator/) | Easy | `split`, and leave out empty parts |
| [ ] | [Crawler Log Folder](https://leetcode.com/problems/crawler-log-folder/) | Easy | go through log lines and keep a number up to date |

### Checking whether input is valid

This is what Level 9 does with the AI's answer: trust nothing, and check every rule.

| Done | Problem | Difficulty | What it practises |
|---|---|---|---|
| [ ] | [Valid Word](https://leetcode.com/problems/valid-word/) | Easy | several rules, and all must be true |
| [ ] | [Validate IP Address](https://leetcode.com/problems/validate-ip-address/) | Medium | split, then check each part. Useful in security |
| [ ] | [Design Authentication Manager](https://leetcode.com/problems/design-authentication-manager/) | Medium | login tokens that expire: a class, a dictionary and time |

### One classic

| Done | Problem | Difficulty | What it practises |
|---|---|---|---|
| [ ] | [Two Sum](https://leetcode.com/problems/two-sum/) | Easy | the best-known interview question: "have I seen the number I need?" |

## Step 5: Real detections

Wait with these until Level 7 is finished. They are security rules in disguise. Help: Part F, and Level 7 problem 5.

| Done | Problem | Difficulty | What it practises |
|---|---|---|---|
| [ ] | [Number of Recent Calls](https://leetcode.com/problems/number-of-recent-calls/) | Easy | count only what is inside a time window |
| [ ] | [Alert Using Same Key-Card Three or More Times in a One Hour Period](https://leetcode.com/problems/alert-using-same-key-card-three-or-more-times-in-a-one-hour-period/) | Medium | group by person, then check a time window |
| [ ] | [High-Access Employees](https://leetcode.com/problems/high-access-employees/) | Medium | almost the same rule, so a good repeat |
| [ ] | [Invalid Transactions](https://leetcode.com/problems/invalid-transactions/) | Medium | fraud detection: same name, other city, within 60 minutes |

## Four questions to ask before you write code

1. What do I go through, one at a time?
2. What do I have to remember: a number, a set or a dictionary?
3. What happens for each item, and what happens once at the end?
4. What should come back if the input is empty?
