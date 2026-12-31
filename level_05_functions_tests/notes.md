# Level 5: Functions and tests

A **function** is a named, reusable block. Inputs go in as **parameters**, and `return`
hands back a result. "Detection as code" mostly means each rule is a function with tests,
kept in version control and reviewed like any other code.

```python
def is_brute_force(failed, threshold=10):
    """True when failed logins reach the threshold."""
    return failed >= threshold

print(is_brute_force(12))                # True
print(is_brute_force(12, threshold=20))  # False
```

`threshold=10` is a **default**: used unless the caller passes something else. It lets you
tune a rule without editing its logic.

## return is not print

`print` shows text to a person. `return` gives a value back to the program. A function with no
`return` gives back `None`. Rules should return, so that tests and other code can use the result.

## Scope

Variables made inside a function exist only there. Pass in what you need and return what you made.

## Trap: a list as a default

```python
def add(item, items=[]):
    items.append(item)
    return items

print(add("a"))                          # ['a']
print(add("b"))                          # ['a', 'b']
```

The default list is created once and shared by every call. Use `items=None`, then create a new
list inside when it is `None`.

## Handling errors

```python
def to_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default

print(to_int("14"), to_int("n/a"), to_int(None))   # 14 0 0
```

Catch only the errors you expect. A bare `except:` hides real bugs.
Think about the default too: turning a broken count into 0 could hide an attack, so real
pipelines also count and report bad records.

## Tests

`assert` stays silent when the statement is true and crashes when it is false.

```python
assert is_brute_force(10) is True        # exactly at the limit
assert is_brute_force(9) is False        # just below it
```

Test these for every detection:

1. **True positive:** a clear attack fires.
2. **Harmless activity:** normal behaviour stays quiet.
3. **Boundary:** exactly at the threshold, and one below.
4. **Time window:** just inside and just outside.
5. **Messy data:** missing fields, empty input.

Teams usually run tests with `pytest`: put functions named `test_...` in a file named
`test_....py`, then run `pytest`. CI runs them before a rule can be merged.
