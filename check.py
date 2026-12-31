"""Lab checker. Usage, from the python-dr folder:

    python3 check.py 3              check your lab for level 3
    python3 check.py 3 --solution   run the same checks on the model answer
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    args = [a for a in sys.argv[1:] if a != "--solution"]
    if len(args) != 1 or not args[0].isdigit():
        sys.exit(__doc__)
    level = int(args[0])
    folders = sorted(ROOT.glob(f"level_{level:02d}_*"))
    if not folders:
        sys.exit(f"There is no level {level}.")
    folder = folders[0]
    if (folder / "problems.py").exists():
        extra = ["--solution"] if "--solution" in sys.argv else []
        sys.exit(subprocess.call([sys.executable, str(folder / "problems.py")] + extra))
    if not (folder / "tests.py").exists():
        sys.exit(f"Level {level} has no automatic check. Open {folder.name}/ and follow the notes.")

    sys.path.insert(0, str(folder))
    lab_path = folder / "lab.py"
    # Level 1 was first saved as detection.py, so use whichever file was saved last.
    earlier = folder / "lab_bruteforce_success" / "detection.py"
    if earlier.exists() and earlier.stat().st_mtime > lab_path.stat().st_mtime:
        lab_path = earlier
    if "--solution" in sys.argv:
        lab_path = ROOT / "solutions" / f"level_{level:02d}.py"
    print(f"Checking {lab_path.relative_to(ROOT)}\n")
    try:
        lab = load("lab", lab_path)
    except ModuleNotFoundError as error:
        sys.exit(f"Missing library: {error.name}. Install it once with:\n"
                 '    python3 -m pip install --user requests "urllib3<2"')
    tests = load("lab_tests", folder / "tests.py")
    score = {"passed": 0, "total": 0}

    def check(label, want, func, *func_args):
        score["total"] += 1
        try:
            got = func(*func_args)
        except Exception as error:
            print(f"FAIL  {label}\n      crashed with {type(error).__name__}: {error}")
            return
        if got == want and type(got) == type(want):
            score["passed"] += 1
            print(f"PASS  {label}")
        else:
            print(f"FAIL  {label}\n      expected: {want!r}\n      got:      {got!r}")

    tests.run(lab, check)
    print(f"\nLevel {level}: {score['passed']}/{score['total']} passed")
    sys.exit(0 if score["passed"] == score["total"] else 1)


if __name__ == "__main__":
    main()
