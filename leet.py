"""Runs one LeetCode-style problem. You don't need to edit or read this file."""
import copy
import inspect
from pprint import pformat


def show(label, value):
    text = pformat(value, sort_dicts=False, width=90)
    print(f"{label}\n    " + text.replace("\n", "\n    "))


def judge(function, cases):
    """cases is a list of (arguments, expected answer). Stops at the first wrong answer."""
    names = list(inspect.signature(function).parameters)
    for number, (arguments, expected) in enumerate(cases, start=1):
        try:
            answer = function(*copy.deepcopy(arguments))
        except Exception as error:
            print(f"\nRuntime Error on test {number} of {len(cases)}\n")
            for name, value in zip(names, arguments):
                show(f"Input: {name} =", value)
            print(f"Error:\n    {type(error).__name__}: {error}")
            return
        if answer != expected or type(answer) != type(expected):
            print(f"\nWrong Answer on test {number} of {len(cases)}\n")
            for name, value in zip(names, arguments):
                show(f"Input: {name} =", value)
            show("Your output:", answer)
            show("Expected:", expected)
            return
    print(f"\nAccepted: all {len(cases)} tests passed")
