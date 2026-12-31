# Level 5 exercises

## Q1: a function prints its result but has no `return`. What does `x = f()` store?

- A) The printed text, as print passes it back
- B) `False`, as the function did not succeed
- C) `None`, as nothing was returned by it
- D) Nothing, as Python raises an error here

## Q2: a rule fires at 10 or more. Which pair of tests is best at catching `>` typed for `>=`?

- A) 0 and 100, the most extreme inputs
- B) 11 and 12, values just over the limit
- C) 5 and 50, typical everyday examples
- D) 9 and 10, the values at the boundary

## Q3: why avoid a bare `except:` in a detection?

- A) It is slower than naming the error types
- B) It hides real bugs, so the rule fails silently
- C) It stops working in newer Python versions
- D) It catches only the first error that occurs

## Q4: write it

Write `is_night(hour)`, True from 22 to 5 inclusive. Then write four asserts for it.

Answers: `solutions/answers.md`
