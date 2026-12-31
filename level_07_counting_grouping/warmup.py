"""
Level 7 Warm-up: The Basics Behind Counting and Grouping

Do this before problems.py. Every problem here is small: 1 to 8 lines, and mostly one idea.
If a problem is hard, read the part of basics.md with the same letter first.

    python3 level_07_counting_grouping/warmup.py       run, and stop at the first unsolved problem
    python3 level_07_counting_grouping/warmup.py 5     run only problem 5

Parts A to D use everyday data: fruit, pets and shops. From problem 18 on you also get login
events, the same kind as in problems.py. One event is one login attempt:

    {"minute": 3, "user": "dana", "src_ip": "1.1.1.1", "result": "fail"}

    minute   when it happened, a whole number
    user     the account that somebody tried to log in to
    src_ip   the IP address the attempt came from
    result   "fail" or "ok"
"""
from collections import Counter, defaultdict


# #############################################################################
# PART A. Reading data
# #############################################################################

# =============================================================================
# 1. Get the Pet's Name                                                    Easy
#
# You are given pet, one dictionary.
# Return the value of its key "name". Every pet has this key.
#
# Example 1
#     Input:   pet = {"name": "Milo", "kind": "cat"}
#     Output:  "Milo"
#     Why:     "Milo" is stored under the key "name".
#
# Example 2
#     Input:   pet = {"kind": "dog", "name": "Rex"}
#     Output:  "Rex"
#     Why:     the position doesn't matter. Only the key does.
#
# Good to know
#     - Is the key a piece of text or a variable? See A1 in basics.md.
# =============================================================================
def get_name(pet):
    return None  # Write your code here


# =============================================================================
# 2. Get Any Value                                                         Easy
#
# You are given pet, one dictionary, and key, a variable that holds the name of a key.
# Return the value stored under that key. The key is always in the dictionary.
#
# Example 1
#     Input:   pet = {"name": "Milo", "kind": "cat"}, key = "kind"
#     Output:  "cat"
#     Why:     key holds the text "kind", and "cat" is stored under "kind".
#
# Example 2
#     Input:   pet = {"name": "Milo", "kind": "cat"}, key = "name"
#     Output:  "Milo"
#     Why:     the same pet, but this time key holds the text "name".
#
# Good to know
#     - Compare this with problem 1. See A1 in basics.md.
# =============================================================================
def get_value(pet, key):
    return None  # Write your code here


# =============================================================================
# 3. Price or Zero                                                         Easy
#
# You are given prices, a dictionary of fruit -> price, and fruit, the name of one fruit.
# Return the price of that fruit. If the shop doesn't have the fruit, return 0.
#
# Example 1
#     Input:   prices = {"apple": 2, "mango": 5}, fruit = "mango"
#     Output:  5
#     Why:     mango is in the dictionary, with the price 5.
#
# Example 2
#     Input:   prices = {"apple": 2, "mango": 5}, fruit = "pear"
#     Output:  0
#     Why:     there is no pear, so the answer is 0 and not an error.
#
# Good to know
#     - .get can take a second value, a fallback. See A2 in basics.md.
# =============================================================================
def price_or_zero(prices, fruit):
    return None  # Write your code here


# =============================================================================
# 4. Who Owns the Pet?                                                     Easy
#
# You are given pet, one dictionary. It may have the key "owner". Return a text:
#     - "missing" if there is no key "owner" at all
#     - "unknown" if the key is there and its value is None
#     - "blank"   if the key is there and its value is "" (empty text)
#     - the owner's name in every other case
#
# Example 1
#     Input:   pet = {"name": "Milo", "owner": None}
#     Output:  "unknown"
#     Why:     the key is there, but its value is None.
#
# Example 2
#     Input:   pet = {"name": "Milo"}
#     Output:  "missing"
#     Why:     there is no key "owner".
#
# Good to know
#     - `in` tells you whether a dictionary has a key. See A3 in basics.md.
# =============================================================================
def describe_owner(pet):
    return None  # Write your code here


# #############################################################################
# PART B. Loops and decisions
# #############################################################################

# =============================================================================
# 5. Tall Enough for the Ride                                              Easy
#
# You are given height and minimum, two whole numbers.
# Return True if height is at least minimum. If not, return False.
# "At least" means that the exact number is enough.
#
# Example 1
#     Input:   height = 120, minimum = 120
#     Output:  True
#     Why:     120 is exactly the minimum, and that is enough.
#
# Example 2
#     Input:   height = 119, minimum = 120
#     Output:  False
#     Why:     119 is one too short.
#
# Good to know
#     - The function must return the answer. Printing it is not enough. See B1 and B2 in basics.md.
# =============================================================================
def tall_enough(height, minimum):
    return None  # Write your code here


# =============================================================================
# 6. Count the Cats                                                        Easy
#
# You are given pets, a list of dictionaries. Every pet has the keys "name" and "kind".
# Return how many pets have the kind "cat". Return 0 if there are none.
#
# Example 1
#     Input:   pets = [{"name": "Milo", "kind": "cat"},
#                      {"name": "Rex", "kind": "dog"},
#                      {"name": "Luna", "kind": "cat"}]
#     Output:  2
#     Why:     Milo and Luna are cats. Rex is not.
#
# Example 2
#     Input:   pets = []
#     Output:  0
#     Why:     no pets, so no cats.
#
# Good to know
#     - = stores a value and == compares two values. See B1 and B3 in basics.md.
# =============================================================================
def count_cats(pets):
    return None  # Write your code here


# =============================================================================
# 7. Is There a Dog?                                                       Easy
#
# You are given pets, a list of dictionaries. Every pet has the keys "name" and "kind".
# Return True if at least one pet has the kind "dog". If there is no dog, return False.
#
# Example 1
#     Input:   pets = [{"name": "Milo", "kind": "cat"}, {"name": "Rex", "kind": "dog"}]
#     Output:  True
#     Why:     the first pet is a cat, but the second one is a dog.
#
# Example 2
#     Input:   pets = [{"name": "Milo", "kind": "cat"}, {"name": "Luna", "kind": "cat"}]
#     Output:  False
#     Why:     you only know this after looking at every pet.
#
# Good to know
#     - return ends the whole function at once, also in the middle of a loop. See B2 in basics.md.
# =============================================================================
def has_dog(pets):
    return None  # Write your code here


# =============================================================================
# 8. Pay for the Basket                                                    Easy
#
# You are given prices, a list of whole numbers.
# The shop puts everything in one box. The box costs 5.
# Return the sum of all prices, plus 5 for the box. The box is paid once.
# An empty basket still costs 5, because the box is always paid.
#
# Example 1
#     Input:   prices = [2, 3, 10]
#     Output:  20
#     Why:     2 + 3 + 10 is 15, and one box is 5.
#
# Example 2
#     Input:   prices = []
#     Output:  5
#     Why:     there is nothing in the basket, only the box.
#
# Good to know
#     - The spaces at the start of a line decide if it is part of the loop. See B3 in basics.md.
# =============================================================================
def basket_total(prices):
    return None  # Write your code here


# =============================================================================
# 9. The Highest Price                                                     Easy
#
# You are given prices, a list of whole numbers. Every price is more than 0.
# Return the highest price. Return 0 if the list is empty.
# Please use a loop here, not max(). The loop is what you are practising.
#
# Example 1
#     Input:   prices = [4, 9, 2]
#     Output:  9
#     Why:     9 is higher than 4 and 2.
#
# Example 2
#     Input:   prices = []
#     Output:  0
#     Why:     there are no prices.
#
# Good to know
#     - With an empty list, the lines inside the loop never run. See B4 in basics.md.
# =============================================================================
def highest_price(prices):
    return None  # Write your code here


# #############################################################################
# PART C. Lists, sets and dictionaries
# #############################################################################

# =============================================================================
# 10. Fruit You Can Afford                                                 Easy
#
# You are given prices, ONE dictionary of fruit -> price, and money, a whole number.
# Return a list with the names of the fruits that cost money or less.
# A fruit that costs exactly money is in the list. Keep the order of the dictionary.
# Return [] if there are none.
#
# Example 1
#     Input:   prices = {"apple": 2, "mango": 5, "pear": 3}, money = 3
#     Output:  ["apple", "pear"]
#     Why:     apple costs 2 and pear costs exactly 3. Mango costs too much.
#
# Example 2
#     Input:   prices = {"mango": 5}, money = 1
#     Output:  []
#     Why:     mango costs more than 1.
#
# Good to know
#     - You need the key and the value of each pair. See C1 in basics.md.
# =============================================================================
def affordable_fruit(prices, money):
    return None  # Write your code here


# =============================================================================
# 11. Count a Letter                                                       Easy
#
# You are given word, a text, and letter, a text with one letter.
# Return how many times letter is in word. Return 0 if it isn't there.
# Capital and small letters are different: "A" is not "a".
# Please use a loop here, not .count(). The loop is what you are practising.
#
# Example 1
#     Input:   word = "banana", letter = "a"
#     Output:  3
#     Why:     b-a-n-a-n-a has three letters a.
#
# Example 2
#     Input:   word = "Anna", letter = "a"
#     Output:  1
#     Why:     the first letter is a capital "A", so only the last letter counts.
#
# Good to know
#     - What does a loop over a text give you each time? See C1 in basics.md.
# =============================================================================
def count_letter(word, letter):
    return None  # Write your code here


# =============================================================================
# 12. Different Fruits                                                     Easy
#
# You are given basket, a list of fruit names. Some names are in it more than once.
# Return a SET with every different name. Return an empty set if the basket is empty.
#
# Example 1
#     Input:   basket = ["apple", "pear", "apple"]
#     Output:  {"apple", "pear"}
#     Why:     apple is there twice, but a set keeps each value once.
#
# Example 2
#     Input:   basket = []
#     Output:  set()
#     Why:     this is how Python writes an empty set.
#
# Good to know
#     - {} is not an empty set. See C2 in basics.md.
# =============================================================================
def different_fruits(basket):
    return None  # Write your code here


# =============================================================================
# 13. Remove the Repeats                                                   Easy
#
# You are given names, a list of names. Some names are in it more than once.
# Return a new LIST that has each name once, in the order in which they first appear.
#
# Example 1
#     Input:   names = ["Zoe", "Adam", "Zoe", "Ben"]
#     Output:  ["Zoe", "Adam", "Ben"]
#     Why:     the second Zoe is a repeat. The order stays the same.
#
# Example 2
#     Input:   names = []
#     Output:  []
#     Why:     no names, so an empty list.
#
# Good to know
#     - A set doesn't remember the order. A list does. See C2 and C3 in basics.md.
# =============================================================================
def remove_repeats(names):
    return None  # Write your code here


# =============================================================================
# 14. First Pet of Each Kind                                               Easy
#
# You are given pets, a list of dictionaries. Every pet has the keys "name" and "kind".
# For each kind, take only the first pet in the list.
# Return a list with the NAMES of these pets, in the order of the list.
#
# Example 1
#     Input:   pets = [{"name": "Milo", "kind": "cat"},
#                      {"name": "Luna", "kind": "cat"},
#                      {"name": "Rex", "kind": "dog"}]
#     Output:  ["Milo", "Rex"]
#     Why:     Milo is the first cat and Rex is the first dog. Luna is the second cat.
#
# Example 2
#     Input:   pets = []
#     Output:  []
#     Why:     there are no pets.
#
# Good to know
#     - What do you need to remember here, the name or the kind? See C3 in basics.md.
# =============================================================================
def first_of_each_kind(pets):
    return None  # Write your code here


# #############################################################################
# PART D. Counting
# #############################################################################

# =============================================================================
# 15. Count the Fruit                                                      Easy
#
# You are given basket, a list of fruit names.
# Return a normal dictionary: each fruit -> how many times it is in the basket.
# Do it by hand, with a loop and a dictionary. Don't use Counter yet.
#
# Example 1
#     Input:   basket = ["apple", "pear", "apple"]
#     Output:  {"apple": 2, "pear": 1}
#     Why:     apple is there twice and pear once.
#
# Example 2
#     Input:   basket = []
#     Output:  {}
#     Why:     there is nothing to count.
#
# Good to know
#     - The first time you meet a fruit, it isn't in the dictionary yet. See D1 in basics.md.
# =============================================================================
def count_fruit(basket):
    return None  # Write your code here


# =============================================================================
# 16. The Favourite Fruit                                                  Easy
#
# You are given basket, a list of fruit names.
# Return the NAME of the fruit that is in it most often. Return None if the basket is empty.
# There is never a tie for first place.
#
# Example 1
#     Input:   basket = ["pear", "apple", "apple"]
#     Output:  "apple"
#     Why:     apple is there twice and pear only once.
#
# Example 2
#     Input:   basket = []
#     Output:  None
#     Why:     an empty basket has no favourite.
#
# Good to know
#     - Counter has a method that puts the biggest count first. See D2 in basics.md.
#     - Look closely at what that method returns: a list, with tuples inside.
# =============================================================================
def favourite_fruit(basket):
    return None  # Write your code here


# #############################################################################
# PART E. Grouping
# #############################################################################

# =============================================================================
# 17. Group the Pets by Kind                                               Easy
#
# You are given pets, a list of dictionaries. Every pet has the keys "name" and "kind".
# Return a normal dictionary: each kind -> the SET of names of that kind.
# Do it by hand, with a normal dictionary. Don't use defaultdict yet.
#
# Example 1
#     Input:   pets = [{"name": "Milo", "kind": "cat"},
#                      {"name": "Rex", "kind": "dog"},
#                      {"name": "Luna", "kind": "cat"}]
#     Output:  {"cat": {"Milo", "Luna"}, "dog": {"Rex"}}
#     Why:     two names belong to "cat" and one belongs to "dog".
#
# Example 2
#     Input:   pets = []
#     Output:  {}
#     Why:     there is nothing to group.
#
# Good to know
#     - When exactly does a kind need a new empty set? See E1 in basics.md.
# =============================================================================
def group_by_kind(pets):
    return None  # Write your code here


# =============================================================================
# 18. IPs of Each User                                                     Easy
#
# From here on you also work with login events. The top of this file shows what they look like.
#
# You are given events, a list of login attempts.
# Return a normal dictionary: each user -> the SET of IPs (src_ip) that user's events came from.
# Use every event, "fail" and "ok".
#
# Example 1
#     Input:   events = [{"minute": 1, "user": "dana", "src_ip": "1.1.1.1", "result": "ok"},
#                        {"minute": 2, "user": "dana", "src_ip": "2.2.2.2", "result": "fail"},
#                        {"minute": 3, "user": "lee", "src_ip": "1.1.1.1", "result": "ok"}]
#     Output:  {"dana": {"1.1.1.1", "2.2.2.2"}, "lee": {"1.1.1.1"}}
#     Why:     dana came from two IPs and lee from one.
#
# Example 2
#     Input:   events = []
#     Output:  {}
#     Why:     no events, so no users.
#
# Good to know
#     - This is a good place to try defaultdict. See E2 in basics.md.
#     - A defaultdict is not a normal dictionary. dict(...) turns it into one.
# =============================================================================
def ips_by_user(events):
    return None  # Write your code here


# #############################################################################
# PART F. Labels made of several parts
# #############################################################################

# =============================================================================
# 19. Which Block of Ten?                                                  Easy
#
# Time is cut into blocks of 10 minutes. Minutes 0 to 9 are block 0, minutes 10 to 19 are
# block 1, minutes 20 to 29 are block 2, and so on.
#
# You are given minutes, a list of whole numbers. None of them is below 0.
# Return a list with the block number of each minute, in the same order.
#
# Example 1
#     Input:   minutes = [3, 9, 10, 27]
#     Output:  [0, 0, 1, 2]
#     Why:     3 and 9 are in block 0, 10 starts block 1, and 27 is in block 2.
#
# Example 2
#     Input:   minutes = []
#     Output:  []
#     Why:     there are no minutes.
#
# Good to know
#     - Python has two signs for division, / and //. See F1 in basics.md.
# =============================================================================
def block_numbers(minutes):
    return None  # Write your code here


# =============================================================================
# 20. Different Pairs of User and IP                                     Medium
#
# You are given events, a list of login attempts.
# Two events belong to the same pair if "user" AND "src_ip" are both equal.
# Return a list of the different pairs, each one as a tuple (user, src_ip).
# List each pair once, in the order in which they first appear.
#
# Example 1
#     Input:   events = [{"minute": 1, "user": "dana", "src_ip": "1.1.1.1", "result": "ok"},
#                        {"minute": 2, "user": "lee", "src_ip": "1.1.1.1", "result": "ok"},
#                        {"minute": 3, "user": "dana", "src_ip": "1.1.1.1", "result": "fail"}]
#     Output:  [("dana", "1.1.1.1"), ("lee", "1.1.1.1")]
#     Why:     lee has the same IP but is another user. The third event repeats the first pair.
#
# Example 2
#     Input:   events = [{"minute": 1, "user": "dana", "src_ip": "1.1.1.1", "result": "ok"},
#                        {"minute": 2, "user": "dana", "src_ip": "2.2.2.2", "result": "ok"}]
#     Output:  [("dana", "1.1.1.1"), ("dana", "2.2.2.2")]
#     Why:     the same user, but the IPs are different.
#
# Good to know
#     - A tuple is ONE value with several parts. See F2 in basics.md.
# =============================================================================
def different_pairs(events):
    return None  # Write your code here


# =============================================================================
# 21. Users in the Keys                                                    Easy
#
# You are given counts, a dictionary whose keys are tuples: (user, src_ip) -> a number.
# Return a sorted LIST of the users, from A to Z. List each user once.
#
# Example 1
#     Input:   counts = {("lee", "1.1.1.1"): 4, ("dana", "1.1.1.1"): 1, ("lee", "2.2.2.2"): 2}
#     Output:  ["dana", "lee"]
#     Why:     lee is in two keys but is listed once.
#
# Example 2
#     Input:   counts = {}
#     Output:  []
#     Why:     there are no keys.
#
# Good to know
#     - You can take one part out of a tuple by its position. See F3 in basics.md.
#     - sorted() also works on a set. What does it give back?
# =============================================================================
def users_in_keys(counts):
    return None  # Write your code here


# =============================================================================
# 22. Put It on Sale                                                       Easy
#
# You are given item, one dictionary, and new_price, a whole number.
# Return a NEW dictionary with everything from item, but with "price" set to new_price.
# If item has no "price" yet, the new dictionary gets one.
# Don't change the item you were given. The shop still needs the old price.
#
# Example 1
#     Input:   item = {"name": "ball", "price": 10}, new_price = 7
#     Output:  {"name": "ball", "price": 7}
#     Why:     only the price is different. item itself still says 10.
#
# Example 2
#     Input:   item = {"name": "rope"}, new_price = 4
#     Output:  {"name": "rope", "price": 4}
#     Why:     there was no price, so it is added.
#
# Good to know
#     - A second name for a dictionary is not a copy of it. See F4 in basics.md.
# =============================================================================
def put_on_sale(item, new_price):
    return None  # Write your code here


# #############################################################################
# PART G. Mixed review. Each problem combines two ideas from above.
# #############################################################################

# =============================================================================
# 23. Events per Block                                                   Medium
#
# You are given events, a list of login attempts.
# Time is cut into blocks of 10 minutes, as in problem 19: minutes 0 to 9 are block 0,
# minutes 10 to 19 are block 1, and so on.
# Return a normal dictionary: each block number -> how many events are in that block.
# Use every event, "fail" and "ok". Leave out blocks without events.
#
# Example 1
#     Input:   events = [{"minute": 2, "user": "dana", "src_ip": "1.1.1.1", "result": "ok"},
#                        {"minute": 9, "user": "lee", "src_ip": "1.1.1.1", "result": "fail"},
#                        {"minute": 31, "user": "dana", "src_ip": "1.1.1.1", "result": "ok"}]
#     Output:  {0: 2, 3: 1}
#     Why:     minutes 2 and 9 are in block 0. Minute 31 is in block 3.
#
# Example 2
#     Input:   events = []
#     Output:  {}
#     Why:     no events, so no blocks.
#
# Good to know
#     - This combines problems 15 and 19.
# =============================================================================
def events_per_block(events):
    return None  # Write your code here


# =============================================================================
# 24. How Many IPs per User?                                             Medium
#
# You are given events, a list of login attempts.
# Return a normal dictionary: each user -> the NUMBER of different IPs (src_ip) that user's
# events came from. Use every event, "fail" and "ok".
#
# Example 1
#     Input:   events = [{"minute": 1, "user": "dana", "src_ip": "1.1.1.1", "result": "ok"},
#                        {"minute": 2, "user": "dana", "src_ip": "1.1.1.1", "result": "ok"},
#                        {"minute": 3, "user": "dana", "src_ip": "2.2.2.2", "result": "fail"}]
#     Output:  {"dana": 2}
#     Why:     there are three events, but only two different IPs.
#
# Example 2
#     Input:   events = []
#     Output:  {}
#     Why:     no events, so no users.
#
# Good to know
#     - Problem 18 already does half of the work. You may call your own function, but then
#       problem 18 must be solved first.
#     - len() tells you how many values a set has.
# =============================================================================
def count_ips_per_user(events):
    return None  # Write your code here


# =============================================================================
# 25. Users with Many Failures                                           Medium
#
# You are given events, a list of login attempts, and limit, a whole number of 1 or more.
# Return a sorted list, from A to Z, of the users who have at least limit events with the
# result "fail". Events with the result "ok" don't count. Return [] if there are no such users.
#
# Example 1
#     Input:   events = [{"minute": 1, "user": "lee", "src_ip": "1.1.1.1", "result": "fail"},
#                        {"minute": 2, "user": "lee", "src_ip": "1.1.1.1", "result": "fail"},
#                        {"minute": 3, "user": "dana", "src_ip": "2.2.2.2", "result": "fail"}],
#              limit = 2
#     Output:  ["lee"]
#     Why:     lee failed exactly 2 times, and that is enough. dana failed only once.
#
# Example 2
#     Input:   events = [{"minute": 1, "user": "lee", "src_ip": "1.1.1.1", "result": "fail"},
#                        {"minute": 2, "user": "lee", "src_ip": "1.1.1.1", "result": "ok"}],
#              limit = 2
#     Output:  []
#     Why:     lee has two events, but only one of them is a failure.
#
# Good to know
#     - First count everything. Decide who is over the limit after that.
#     - After this one you are ready for problems.py.
# =============================================================================
def users_with_failures(events, limit):
    return None  # Write your code here


# =============================================================================
# Tests. No need to read or change anything below.
# =============================================================================
if __name__ == "__main__":
    import importlib.util
    import sys
    from pathlib import Path
    course = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(course))
    from leet import Check, main

    def pet(name, kind):
        return {"name": name, "kind": kind}

    def ev(minute, user, ip, result="ok"):
        return {"minute": minute, "user": user, "src_ip": ip, "result": result}

    milo, luna, rex, kiwi = pet("Milo", "cat"), pet("Luna", "cat"), pet("Rex", "dog"), pet("Kiwi", "bird")

    def item_after_sale():
        item = {"name": "ball", "price": 10}
        put_on_sale(item, 7)
        return item

    problems = [
        ("Get the Pet's Name", "get_name", [
            ([milo], "Milo"),
            ([{"kind": "dog", "name": "Rex"}], "Rex"),
            ([{"name": "name", "kind": "fish"}], "name"),
        ]),
        ("Get Any Value", "get_value", [
            ([milo, "kind"], "cat"),
            ([milo, "name"], "Milo"),
            ([{"name": "Rex", "age": 4}, "age"], 4),
        ]),
        ("Price or Zero", "price_or_zero", [
            ([{"apple": 2, "mango": 5}, "mango"], 5),
            ([{"apple": 2, "mango": 5}, "pear"], 0),
            ([{}, "apple"], 0),
        ]),
        ("Who Owns the Pet?", "describe_owner", [
            ([{"name": "Milo", "owner": None}], "unknown"),
            ([{"name": "Milo"}], "missing"),
            ([{"name": "Milo", "owner": ""}], "blank"),
            ([{"name": "Milo", "owner": "Sara"}], "Sara"),
            ([{}], "missing"),
        ]),
        ("Tall Enough for the Ride", "tall_enough", [
            ([120, 120], True),
            ([119, 120], False),
            ([150, 120], True),
            ([90, 100], False),
        ]),
        ("Count the Cats", "count_cats", [
            ([[milo, rex, luna]], 2),
            ([[]], 0),
            ([[rex, kiwi]], 0),
            ([[rex, milo]], 1),
        ]),
        ("Is There a Dog?", "has_dog", [
            ([[milo, rex]], True),
            ([[milo, luna]], False),
            ([[rex, milo]], True),
            ([[]], False),
        ]),
        ("Pay for the Basket", "basket_total", [
            ([[2, 3, 10]], 20),
            ([[]], 5),
            ([[4]], 9),
        ]),
        ("The Highest Price", "highest_price", [
            ([[4, 9, 2]], 9),
            ([[]], 0),
            ([[8, 3, 1]], 8),
            ([[1, 2, 6]], 6),
        ]),
        ("Fruit You Can Afford", "affordable_fruit", [
            ([{"apple": 2, "mango": 5, "pear": 3}, 3], ["apple", "pear"]),
            ([{"mango": 5}, 1], []),
            ([{"pear": 1, "apple": 1}, 9], ["pear", "apple"]),
            ([{}, 9], []),
        ]),
        ("Count a Letter", "count_letter", [
            (["banana", "a"], 3),
            (["Anna", "a"], 1),
            (["pear", "z"], 0),
            (["", "a"], 0),
        ]),
        ("Different Fruits", "different_fruits", [
            ([["apple", "pear", "apple"]], {"apple", "pear"}),
            ([[]], set()),
            ([["fig", "fig", "fig"]], {"fig"}),
        ]),
        ("Remove the Repeats", "remove_repeats", [
            ([["Zoe", "Adam", "Zoe", "Ben"]], ["Zoe", "Adam", "Ben"]),
            ([[]], []),
            ([["Eva", "Eva", "Eva"]], ["Eva"]),
            ([["Tom", "Sara", "Ben", "Zoe", "Sara", "Adam", "Tom", "Kim", "Eva"]],
             ["Tom", "Sara", "Ben", "Zoe", "Adam", "Kim", "Eva"]),
        ]),
        ("First Pet of Each Kind", "first_of_each_kind", [
            ([[milo, luna, rex]], ["Milo", "Rex"]),
            ([[]], []),
            ([[rex, milo, pet("Bo", "dog"), kiwi, luna]], ["Rex", "Milo", "Kiwi"]),
            ([[pet("Coco", "cat"), pet("Coco", "bird")]], ["Coco", "Coco"]),
        ]),
        ("Count the Fruit", "count_fruit", [
            ([["apple", "pear", "apple"]], {"apple": 2, "pear": 1}),
            ([[]], {}),
            ([["fig", "fig", "kiwi", "fig"]], {"fig": 3, "kiwi": 1}),
        ]),
        ("The Favourite Fruit", "favourite_fruit", [
            ([["pear", "apple", "apple"]], "apple"),
            ([[]], None),
            ([["fig"]], "fig"),
            ([["kiwi", "fig", "kiwi", "pear", "kiwi", "fig"]], "kiwi"),
        ]),
        ("Group the Pets by Kind", "group_by_kind", [
            ([[milo, rex, luna]], {"cat": {"Milo", "Luna"}, "dog": {"Rex"}}),
            ([[]], {}),
            ([[kiwi]], {"bird": {"Kiwi"}}),
            ([[milo, luna, milo, pet("Tiger", "cat")]], {"cat": {"Milo", "Luna", "Tiger"}}),
        ]),
        ("IPs of Each User", "ips_by_user", [
            ([[ev(1, "dana", "1.1.1.1"), ev(2, "dana", "2.2.2.2", "fail"), ev(3, "lee", "1.1.1.1")]],
             {"dana": {"1.1.1.1", "2.2.2.2"}, "lee": {"1.1.1.1"}}),
            ([[]], {}),
            ([[ev(1, "kim", "3.3.3.3"), ev(2, "kim", "3.3.3.3")]], {"kim": {"3.3.3.3"}}),
        ]),
        ("Which Block of Ten?", "block_numbers", [
            ([[3, 9, 10, 27]], [0, 0, 1, 2]),
            ([[]], []),
            ([[0, 19, 20, 105]], [0, 1, 2, 10]),
        ]),
        ("Different Pairs of User and IP", "different_pairs", [
            ([[ev(1, "dana", "1.1.1.1"), ev(2, "lee", "1.1.1.1"), ev(3, "dana", "1.1.1.1", "fail")]],
             [("dana", "1.1.1.1"), ("lee", "1.1.1.1")]),
            ([[ev(1, "dana", "1.1.1.1"), ev(2, "dana", "2.2.2.2")]],
             [("dana", "1.1.1.1"), ("dana", "2.2.2.2")]),
            ([[]], []),
            ([[ev(1, "dana", "1.1.1.1"), ev(2, "lee", "2.2.2.2"), ev(3, "dana", "2.2.2.2")]],
             [("dana", "1.1.1.1"), ("lee", "2.2.2.2"), ("dana", "2.2.2.2")]),
        ]),
        ("Users in the Keys", "users_in_keys", [
            ([{("lee", "1.1.1.1"): 4, ("dana", "1.1.1.1"): 1, ("lee", "2.2.2.2"): 2}], ["dana", "lee"]),
            ([{}], []),
            ([{("zoe", "1.1.1.1"): 1, ("omar", "1.1.1.1"): 1, ("adam", "9.9.9.9"): 7}],
             ["adam", "omar", "zoe"]),
        ]),
        ("Put It on Sale", "put_on_sale", [
            ([{"name": "ball", "price": 10}, 7], {"name": "ball", "price": 7}),
            ([{"name": "rope"}, 4], {"name": "rope", "price": 4}),
            ([{}, 1], {"price": 1}),
            Check('item is {"name": "ball", "price": 10} and new_price is 7. '
                  "After your function ran, item itself must still be the same.",
                  item_after_sale, {"name": "ball", "price": 10}),
        ]),
        ("Events per Block", "events_per_block", [
            ([[ev(2, "dana", "1.1.1.1"), ev(9, "lee", "1.1.1.1", "fail"), ev(31, "dana", "1.1.1.1")]],
             {0: 2, 3: 1}),
            ([[]], {}),
            ([[ev(10, "dana", "1.1.1.1"), ev(19, "dana", "1.1.1.1"), ev(20, "dana", "1.1.1.1")]],
             {1: 2, 2: 1}),
        ]),
        ("How Many IPs per User?", "count_ips_per_user", [
            ([[ev(1, "dana", "1.1.1.1"), ev(2, "dana", "1.1.1.1"), ev(3, "dana", "2.2.2.2", "fail")]],
             {"dana": 2}),
            ([[]], {}),
            ([[ev(1, "dana", "1.1.1.1"), ev(2, "lee", "1.1.1.1"), ev(3, "dana", "2.2.2.2"),
               ev(4, "dana", "3.3.3.3")]], {"dana": 3, "lee": 1}),
        ]),
        ("Users with Many Failures", "users_with_failures", [
            ([[ev(1, "lee", "1.1.1.1", "fail"), ev(2, "lee", "1.1.1.1", "fail"),
               ev(3, "dana", "2.2.2.2", "fail")], 2], ["lee"]),
            ([[ev(1, "lee", "1.1.1.1", "fail"), ev(2, "lee", "1.1.1.1")], 2], []),
            ([[], 1], []),
            ([[ev(i, user, "1.1.1.1", "fail") for i, user in enumerate(["zoe", "adam"] * 3)],
              2],
             ["adam", "zoe"]),
        ]),
    ]

    # --solution runs the model answers from solutions/level_07_warmup.py.
    if "--solution" in sys.argv:
        sys.argv.remove("--solution")
        spec = importlib.util.spec_from_file_location("solution", course / "solutions" / "level_07_warmup.py")
        answers = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(answers)
        for _, name, _ in problems:
            globals()[name] = getattr(answers, name)

    main(problems)
