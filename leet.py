"""Runs LeetCode-style problems. You don't need to edit or read this file."""
import contextlib
import copy
import importlib.util
import inspect
import io
import sys
import traceback
from pathlib import Path
from pprint import pformat

TODO = "# Write your code here"


class Check:
    """A test that is described in words, for things that aren't simply input -> output."""

    def __init__(self, description, run, expected):
        self.description, self.run, self.expected = description, run, expected


def show(label, value, limit=30):
    lines = pformat(value, sort_dicts=False, width=90).split("\n")
    if len(lines) > limit:
        lines = lines[:limit] + [f"... and {len(lines) - limit} more lines"]
    print("\n".join([label] + ["    " + line for line in lines]))


def show_input(function, case):
    if isinstance(case, Check):
        print(f"Test:\n    {case.description}")
        return
    for name, value in zip(inspect.signature(function).parameters, case[0]):
        show(f"Input: {name} =", value)


def show_printed(text):
    if text.strip():
        print("You printed:\n    " + text.rstrip()[:3000].replace("\n", "\n    "))


def not_started(function):
    """True if nothing but the starter lines is there."""
    lines = [line.strip() for line in inspect.getsource(function).split("\n")]
    code = [line for line in lines if line and not line.startswith(("def ", "class ", "#"))]
    return any(TODO in line for line in code) and all(TODO in line for line in code)


def judge(function, cases, details=True):
    """Run the cases and stop at the first wrong one. Return True if all are right.
    With details, show the input and output of every test, not only of a wrong one."""
    for number, case in enumerate(cases, start=1):
        expected = case.expected if isinstance(case, Check) else case[1]
        printed = io.StringIO()
        try:
            with contextlib.redirect_stdout(printed):
                if isinstance(case, Check):
                    answer = case.run()
                else:
                    answer = function(*copy.deepcopy(case[0]))
        except Exception as error:
            print(f"\nRuntime Error on test {number} of {len(cases)}\n")
            show_input(function, case)
            show_printed(printed.getvalue())
            print(f"Error:\n    {type(error).__name__}: {error}")
            # Show the last line that is in the learner's file, not one inside a library.
            yours = [step for step in traceback.extract_tb(error.__traceback__)
                     if step.filename == inspect.getsourcefile(function)]
            if yours:
                print(f"Your line {yours[-1].lineno}:\n    {yours[-1].line}")
            return False
        right = answer == expected and type(answer) == type(expected)
        if right and not details:
            continue
        print(f"\n{'Test' if right else 'Wrong Answer on test'} {number} of {len(cases)}"
              f"{': correct' if right else ''}\n")
        show_input(function, case)
        show_printed(printed.getvalue())
        show("Your output:", answer)
        if not right:
            show("Expected:", expected)
            return False
    print(f"\nAccepted: all {len(cases)} tests passed")
    return True


def main(problems):
    """problems is a list of (title, function name, cases).

    python3 problems.py              run from problem 1 and stop at the first one to work on
    python3 problems.py 3            run only problem 3, and show every input and output
    python3 problems.py --solution   run the model answers
    """
    module = sys.modules["__main__"]
    folder = Path(module.__file__).resolve().parent
    arguments = sys.argv[1:]
    solution = "--solution" in arguments
    if solution:
        number = folder.name.split("_")[1]
        path = folder.parent / "solutions" / f"level_{number}.py"
        spec = importlib.util.spec_from_file_location("solution", path)
        answers = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(answers)
        for _, name, _ in problems:
            setattr(module, name, getattr(answers, name))
        arguments.remove("--solution")
    wanted = int(arguments[0]) if arguments else None
    if wanted is not None and not 1 <= wanted <= len(problems):
        sys.exit(f"There are problems 1 to {len(problems)}.")
    solved = 0
    for number, (title, name, cases) in enumerate(problems, start=1):
        if wanted not in (None, number):
            continue
        function = getattr(module, name)
        print(f"\n===== {number}. {title} =====")
        if not solution and not_started(function):
            print(f"\nNot started. Write {name} where it says '{TODO}'.")
            break
        if not judge(function, cases, details=wanted is not None):
            break
        solved += 1
    if wanted is None:
        print(f"\nSolved {solved} of {len(problems)}")
    sys.exit(0 if solved == (len(problems) if wanted is None else 1) else 1)
