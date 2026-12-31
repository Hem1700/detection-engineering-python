from collections import Counter, defaultdict


def get_name(pet):
    return pet["name"]


def get_value(pet, key):
    return pet[key]


def price_or_zero(prices, fruit):
    return prices.get(fruit, 0)


def describe_owner(pet):
    if "owner" not in pet:
        return "missing"
    if pet["owner"] is None:
        return "unknown"
    if pet["owner"] == "":
        return "blank"
    return pet["owner"]


def tall_enough(height, minimum):
    return height >= minimum


def count_cats(pets):
    count = 0
    for pet in pets:
        if pet["kind"] == "cat":
            count = count + 1
    return count


def has_dog(pets):
    for pet in pets:
        if pet["kind"] == "dog":
            return True
    # Only after the loop do we know that there was no dog.
    return False


def basket_total(prices):
    total = 0
    for price in prices:
        total = total + price
    return total + 5


def highest_price(prices):
    highest = 0
    for price in prices:
        if price > highest:
            highest = price
    return highest


def affordable_fruit(prices, money):
    names = []
    for fruit, price in prices.items():
        if price <= money:
            names.append(fruit)
    return names


def count_letter(word, letter):
    count = 0
    for character in word:
        if character == letter:
            count = count + 1
    return count


def different_fruits(basket):
    # set(basket) does the same in one step.
    different = set()
    for fruit in basket:
        different.add(fruit)
    return different


def remove_repeats(names):
    seen = set()
    result = []
    for name in names:
        if name not in seen:
            seen.add(name)
            result.append(name)
    return result


def first_of_each_kind(pets):
    seen = set()
    names = []
    for pet in pets:
        # Ask about the kind, and store the kind.
        if pet["kind"] not in seen:
            seen.add(pet["kind"])
            names.append(pet["name"])
    return names


def count_fruit(basket):
    counts = {}
    for fruit in basket:
        counts[fruit] = counts.get(fruit, 0) + 1
    return counts


def favourite_fruit(basket):
    if not basket:
        return None
    # most_common(1) gives a list with one tuple, such as [("apple", 2)].
    name, count = Counter(basket).most_common(1)[0]
    return name


def group_by_kind(pets):
    groups = {}
    for pet in pets:
        kind = pet["kind"]
        if kind not in groups:
            groups[kind] = set()
        groups[kind].add(pet["name"])
    return groups


def ips_by_user(events):
    ips = defaultdict(set)
    for event in events:
        ips[event["user"]].add(event["src_ip"])
    return dict(ips)


def block_numbers(minutes):
    blocks = []
    for minute in minutes:
        blocks.append(minute // 10)
    return blocks


def different_pairs(events):
    seen = set()
    pairs = []
    for event in events:
        # Make the label first. Then ask about it.
        label = (event["user"], event["src_ip"])
        if label not in seen:
            seen.add(label)
            pairs.append(label)
    return pairs


def users_in_keys(counts):
    users = set()
    for key in counts:
        users.add(key[0])
    return sorted(users)


def put_on_sale(item, new_price):
    copy = dict(item)
    copy["price"] = new_price
    return copy


def events_per_block(events):
    counts = {}
    for event in events:
        block = event["minute"] // 10
        counts[block] = counts.get(block, 0) + 1
    return counts


def count_ips_per_user(events):
    counts = {}
    for user, ips in ips_by_user(events).items():
        counts[user] = len(ips)
    return counts


def users_with_failures(events, limit):
    failures = Counter()
    for event in events:
        if event["result"] == "fail":
            failures[event["user"]] += 1
    users = []
    for user, count in failures.items():
        if count >= limit:
            users.append(user)
    return sorted(users)
