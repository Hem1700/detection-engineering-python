# Level 7 basics

Read one part, then solve the problems of that part in `warmup.py`. You don't have to read
everything first. The text after `#` at the end of a `print` line is what Python prints.

| Part | Problems |
|------|----------|
| A. Reading data | 1 to 4 |
| B. Loops and decisions | 5 to 9 |
| C. Lists, sets and dictionaries | 10 to 14 |
| D. Counting | 15 and 16 |
| E. Grouping | 17 and 18 |
| F. Labels made of several parts | 19 to 22 |
| G. Mixed review | 23 to 25 |

## Which tool for which question?

| Your question | Tool | How to start it empty |
|---------------|------|-----------------------|
| What are the items, in order, repeats allowed? | list, `.append(x)` | `[]` |
| Which different values are there? | set, `.add(x)` | `set()` |
| Have I seen this before? | set, `x in seen` | `set()` |
| What belongs to this key? | dictionary, `d[key]` | `{}` |
| How many of each? | dictionary with numbers, or `Counter` | `{}` or `Counter()` |
| Which one is there most often? | `Counter`, `.most_common(n)` | `Counter()` |
| Which values belong to each key? | dictionary of sets, or `defaultdict(set)` | `{}` or `defaultdict(set)` |
| Are two or more fields the same together? | tuple as a label, `(a, b)` | not needed |
| Which block of time is this? | `minute // 10` | not needed |
| Is it enough? ("at least") | `>=` | not needed |

## A. Reading data

### A1. Quotes or no quotes

With quotes, it is text. Without quotes, it is a variable, and Python looks up what is in it.

```python
book = {"title": "Dune", "pages": 600}
print(book["title"])   # Dune

wanted = "pages"
print(book[wanted])   # 600
```

- `book[title]` crashes with a `NameError`, because there is no variable called `title`.
- `book["wanted"]` crashes with a `KeyError`, because the book has no key `"wanted"`.

### A2. A key that may be missing

`book["author"]` crashes with a `KeyError` if the key isn't there. `.get` doesn't crash.
It gives `None`, or the fallback that you choose.

```python
book = {"title": "Dune"}
print(book.get("author"))   # None
print(book.get("author", "nobody"))   # nobody
print(book.get("title", "nobody"))   # Dune
```

### A3. None, empty text and missing are three different things

```python
a = {"author": None}
b = {"author": ""}
c = {}
print("author" in a, "author" in b, "author" in c)   # True True False
print(a["author"] is None, b["author"] is None)   # True False
print(b["author"] == "")   # True
```

The fallback of `.get` is only used if the key is missing. A stored `None` stays `None`.

```python
a = {"author": None}
print(a.get("author", "nobody"))   # None
```

## B. Loops and decisions

### B1. = stores, == compares, >= means at least

```python
age = 18
print(age == 18)   # True
print(age > 18)   # False
print(age >= 18)   # True
```

"At least 18" is `>=`. With `==`, a person of 19 would be refused. With `>`, a person of
exactly 18 would be refused.

A comparison alone on a line does nothing. Python works out True or False and throws it away.
You need `if` to act on it.

```python
colour = "red"
message = "start"

colour == "blue"
message = "this line runs anyway"
print(message)   # this line runs anyway

if colour == "blue":
    message = "this line runs only for blue"
print(message)   # this line runs anyway
```

`if colour = "blue":` is a `SyntaxError`. Then nothing in the file can run.

### B2. return gives the answer back, print only shows it

```python
def show_double(n):
    print(n * 2)   # 10

def give_double(n):
    return n * 2

first = show_double(5)
second = give_double(5)
print(first)   # None
print(second)   # 10
```

A function without `return` gives back `None`. The tests look at what comes back.

`return` also ends the function at once. A `return` inside a loop stops the loop.

```python
def too_early(numbers):
    for number in numbers:
        return number

print(too_early([7, 8, 9]))   # 7
```

This is right only if you already know the answer. If you need to see every item first, put the
`return` after the loop.

### B3. The spaces at the start of a line matter

Lines that are pushed to the right belong to the `for` or `if` above them.

```python
steps = []
for number in [1, 2, 3]:
    if number == 2:
        steps.append("inside the if")
    steps.append("inside the loop")
steps.append("after the loop")

print(steps.count("inside the if"))   # 1
print(steps.count("inside the loop"))   # 3
print(steps.count("after the loop"))   # 1
```

Ask yourself about every line: once for each item, only for some items, or once at the end?

### B4. Create your variable before the loop

With an empty list, the lines inside the loop never run. A variable that is created only inside
the loop then doesn't exist, and using it crashes.

```python
words = []
longest = "nothing"
for word in words:
    longest = word
print(longest)   # nothing
```

There is a second reason. A line such as `total = 0` inside the loop runs for every item, so it
throws away your work each time.

## C. Lists, sets and dictionaries

### C1. What does the loop give me?

It depends on what you loop over.

```python
cars = [{"brand": "Fiat", "doors": 3}, {"brand": "Volvo", "doors": 5}]
brands = []
for car in cars:                      # a list of dictionaries: one whole dictionary each time
    brands.append(car["brand"])
print(brands)   # ['Fiat', 'Volvo']

doors = {"Fiat": 3, "Volvo": 5}
print([x for x in doors])   # ['Fiat', 'Volvo']
print([x for x in doors.values()])   # [3, 5]
print([x for x in doors.items()])   # [('Fiat', 3), ('Volvo', 5)]

print([x for x in "Fiat"])   # ['F', 'i', 'a', 't']
```

| You loop over | You get each time |
|---------------|-------------------|
| a list of dictionaries | one dictionary |
| one dictionary | a key |
| `d.values()` | a value |
| `d.items()` | a key and its value |
| a text | one letter |

(`[x for x in doors]` is a short way to write a loop that fills a list.)

With `.items()` you can give the key and the value their own names:

```python
doors = {"Fiat": 3, "Volvo": 5}
total = 0
last = None
for brand, number in doors.items():
    total = total + number
    last = brand
print(total, last)   # 8 Volvo
```

### C2. List, set or dictionary?

```python
colours = ["red", "blue", "red"]   # a list keeps the order and the repeats
colours.append("green")
print(colours)   # ['red', 'blue', 'red', 'green']

different = {"red", "blue"}        # a set keeps each value once, in no fixed order
different.add("red")
print(len(different))   # 2

stock = {"red": 4}                 # a dictionary keeps a value for each key
stock["blue"] = 1
print(stock)   # {'red': 4, 'blue': 1}
```

A list has `.append`. A set has `.add`. A dictionary has neither. You write `stock[key] = value`.

Be careful with the empty ones:

```python
print(type([]))   # <class 'list'>
print(type(set()))   # <class 'set'>
print(type({}))   # <class 'dict'>
```

### C3. Have I seen this before?

Keep a set of what you have seen. For each item, ask first and store second.

```python
seen = set()
answers = []
for colour in ["red", "blue", "red"]:
    answers.append(colour in seen)
    seen.add(colour)
print(answers)   # [False, False, True]
```

Store exactly the thing that you ask about. If you ask about the colour but store the size, the
answer is always "no, never seen".

## D. Counting

### D1. Counting by hand

`counts[x] + 1` crashes the first time, because `x` isn't in the dictionary yet. `.get` with the
fallback 0 solves that: "the count so far, or 0 if there is none".

```python
counts = {}
for colour in ["red", "blue", "red"]:
    counts[colour] = counts.get(colour, 0) + 1
print(counts)   # {'red': 2, 'blue': 1}
```

### D2. Counter does the same for you

```python
from collections import Counter

counts = Counter(["red", "blue", "red"])
print(counts["red"], counts["pink"])   # 2 0
print(dict(counts))   # {'red': 2, 'blue': 1}
```

`most_common(n)` gives a list of tuples, with the biggest count first. Take it apart step by step:

```python
from collections import Counter

top = Counter(["red", "blue", "red"]).most_common(1)
print(top)   # [('red', 2)]
print(top[0])   # ('red', 2)
print(top[0][0])   # red
print(Counter([]).most_common(1))   # []
```

The last list is empty. It has no `[0]`, so asking for it crashes with an `IndexError`.

## E. Grouping

### E1. Grouping by hand

Each key gets its own set. Create the empty set only if the key is new.

```python
sizes = {}
for colour, size in [("red", "S"), ("red", "L"), ("blue", "M")]:
    if colour not in sizes:
        sizes[colour] = set()
    sizes[colour].add(size)
print(sorted(sizes["red"]))   # ['L', 'S']
print(sorted(sizes["blue"]))   # ['M']
```

Without the `if`, the set is replaced by a new empty one each time. Only the last size is left:

```python
sizes = {}
for colour, size in [("red", "S"), ("red", "L")]:
    sizes[colour] = set()
    sizes[colour].add(size)
print(sizes)   # {'red': {'L'}}
```

### E2. defaultdict creates the empty set for you

```python
from collections import defaultdict

sizes = defaultdict(set)
for colour, size in [("red", "S"), ("red", "L"), ("blue", "M")]:
    sizes[colour].add(size)
print(len(sizes["red"]))   # 2

normal = dict(sizes)
print(type(normal))   # <class 'dict'>
```

Write `defaultdict(set)`, not `defaultdict(set())`. You give it the tool, not a finished set.

## F. Labels made of several parts

### F1. / and //

`/` gives a number with a decimal point. `//` divides and drops the part after the point.

```python
print(37 / 10)   # 3.7
print(37 // 10)   # 3
print(30 // 10, 39 // 10, 40 // 10)   # 3 3 4
```

So all minutes from 30 to 39 get the same number, 3. That is their block.

### F2. A tuple is one label

A tuple is one value with several parts. Two tuples are equal only if every part is equal.

```python
seen = set()
seen.add(("red", "S"))
print(("red", "S") in seen)   # True
print(("red", "L") in seen)   # False
print("red" in seen)   # False
```

The last line is False because the set holds the whole pair, not the parts.

`a and b not in seen` does not check both. Python reads it as "a is not empty, and b is not in
seen". It never looks for a:

```python
seen = {"red", "S"}
colour = "red"
size = "L"
print(colour and size not in seen)   # True
```

Red is in the set, but Python didn't check that. Checking the parts one by one doesn't help
either, because red with S and red with L are two different pairs. Make one label from both parts.

Make the label before you ask about it, and make it new for each item. That means inside the
loop, above the `if`. Otherwise you ask about the label of the item before.

### F3. Tuples as keys, and one part of a tuple

```python
stock = {("red", "S"): 4, ("blue", "M"): 1}
print(stock[("red", "S")])   # 4

key = ("red", "S")
print(key[0])   # red
print(key[1])   # S
```

`sorted()` takes a list, a set or a dictionary, and always gives back a list.

```python
print(sorted({"red", "blue"}))   # ['blue', 'red']
```

### F4. Copy a dictionary before you change it

`second = first` doesn't make a copy. It is a second name for the same dictionary.

```python
first = {"title": "Dune"}
second = first
second["title"] = "Emma"
print(first)   # {'title': 'Emma'}

first = {"title": "Dune"}
second = dict(first)
second["title"] = "Emma"
print(first)   # {'title': 'Dune'}
print(second)   # {'title': 'Emma'}
```

## G. Mixed review

There is nothing new here. Before you write code, answer these in plain words:

1. Which events do I use? All of them, or only some?
2. What is my label or key?
3. What do I keep for each key: a number, or a set?
4. What do I do once, after the loop?
5. What should come back if the input is empty?

## What the error says

| Error | It often means |
|-------|----------------|
| `NameError` | You forgot the quotes, or misspelled a variable. |
| `KeyError` | The dictionary doesn't have that key. |
| `UnboundLocalError` | The variable was created only inside a loop or an `if` that didn't run. |
| `IndexError` | You asked for an item of a list that is too short, often an empty one. |
| `AttributeError: 'dict' object has no attribute 'add'` | You started with `{}` instead of `set()`. |
| `TypeError: string indices must be integers` | You looped over one dictionary and got keys, which are text. |

## The same ideas on LeetCode

Go from top to bottom. Leave the last one until Level 7 is finished.

| Idea | Problem | Difficulty |
|---|---|---|
| Loops and `if` | [Richest Customer Wealth](https://leetcode.com/problems/richest-customer-wealth/) | Easy |
| Loops and `if` | [Count Items Matching a Rule](https://leetcode.com/problems/count-items-matching-a-rule/) | Easy |
| Have I seen this? | [Contains Duplicate](https://leetcode.com/problems/contains-duplicate/) | Easy |
| Have I seen this? | [First Letter to Appear Twice](https://leetcode.com/problems/first-letter-to-appear-twice/) | Easy |
| Have I seen this? | [Jewels and Stones](https://leetcode.com/problems/jewels-and-stones/) | Easy |
| Counting | [First Unique Character in a String](https://leetcode.com/problems/first-unique-character-in-a-string/) | Easy |
| Counting | [Unique Number of Occurrences](https://leetcode.com/problems/unique-number-of-occurrences/) | Easy |
| Counting | [Kth Distinct String in an Array](https://leetcode.com/problems/kth-distinct-string-in-an-array/) | Easy |
| Grouping and top-N | [Top K Frequent Elements](https://leetcode.com/problems/top-k-frequent-elements/) | Medium |
| Grouping and top-N | [Group Anagrams](https://leetcode.com/problems/group-anagrams/) | Medium |
| Grouping and top-N | [Subdomain Visit Count](https://leetcode.com/problems/subdomain-visit-count/) | Medium |
| Labels and time windows | [Alert Using Same Key-Card Three or More Times](https://leetcode.com/problems/alert-using-same-key-card-three-or-more-times-in-a-one-hour-period/) | Medium |

Choose Python3. Ignore `class Solution` and `self`, and write your code under the `def` line.
