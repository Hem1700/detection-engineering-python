"""Runs LeetCode-style problems. You don't need to edit or read this file."""
import copy
import importlib.util
import inspect
import sys
from pathlib import Path
from pprint import pformat

TODO = "# Write your code here"


class Check:
    """A test that is described in words, for things that aren't simply input -> output."""

    def __init__(self, description, run, expected):
        self.description, self.run, self.expected = description, run, expected


def show(label, value):
    text = pformat(value, sort_dicts=False, width=90)
    print(f"{label}\n    " + text.replace("\n", "\n    "))


def show_input(function, case):
    if isinstance(case, Check):
        print(f"Test:\n    {case.description}")
        return
    for name, value in zip(inspect.signature(function).parameters, case[0]):
        show(f"Input: {name} =", value)


def judge(function, cases):
    """Run the cases and stop at the first wrong one. Return True if all are right."""
    for number, case in enumerate(cases, start=1):
        expected = case.expected if isinstance(case, Check) else case[1]
        try:
            if isinstance(case, Check):
                answer = case.run()
            else:
                answer = function(*copy.deepcopy(case[0]))
        except Exception as error:
            print(f"\nRuntime Error on test {number} of {len(cases)}\n")
            show_input(function, case)
            line = error.__traceback__
            while line.tb_next:
                line = line.tb_next
            print(f"Error:\n    {type(error).__name__}: {error}")
            print(f"    in {Path(line.tb_frame.f_code.co_filename).name}, line {line.tb_lineno}")
            return False
        if answer != expected or type(answer) != type(expected):
            print(f"\nWrong Answer on test {number} of {len(cases)}\n")
            show_input(function, case)
            show("Your output:", answer)
            show("Expected:", expected)
            return False
    print(f"\nAccepted: all {len(cases)} tests passed")
    return True


def main(problems):
    """problems is a list of (title, function name, cases).

    python3 problems.py              run from problem 1 and stop at the first one to work on
    python3 problems.py 3            run only problem 3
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
        if not solution and TODO in inspect.getsource(function):
            print(f"\nNot started. Write {name}, and delete the line that says '{TODO}'.")
            break
        if not judge(function, cases):
            break
        solved += 1
    if wanted is None:
        print(f"\nSolved {solved} of {len(problems)}")
    sys.exit(0 if solved == (len(problems) if wanted is None else 1) else 1)
