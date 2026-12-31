# Lesson 1: Values, variables, types

A **value** is a piece of data. A **variable** is a name that points to a value.
A **type** is the kind of data, which decides what you can do with it.

| Type | Meaning | Security example |
|------|---------|------------------|
| `int` | whole number | `port = 443` |
| `float` | decimal number | `risk_score = 7.5` |
| `str` | text, in quotes | `src_ip = "10.0.0.8"` |
| `bool` | `True` or `False` | `mfa_used = False` |
| `None` | no value | `threat_intel_match = None` |

## Assigning and updating

One `=` means "store this". Python works out the right side first, then stores it.

    alerts_open = 10
    alerts_open = alerts_open - 4   # now 6

## Comparing

A comparison produces a `bool`. Two `==` asks "are these equal?".

    port == 22      # equal
    port != 22      # not equal
    port >= 1024    # greater than or equal

`and` needs both sides True. `or` needs at least one. `not` flips the value.

## f-strings

An `f` before the quotes makes Python replace `{name}` with that variable's value.
Without the `f`, the braces are printed as they are.

    host = "web-01"
    print(f"Host: {host}")   # Host: web-01
    print("Host: {host}")    # Host: {host}

## Common trap: numbers that arrive as text

Log fields often arrive as strings. `"4625" == 4625` is `False`, so a detection
can silently never fire. Convert first: `int("4625") == 4625` is `True`.
