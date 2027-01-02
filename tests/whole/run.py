"""Runs the tests of the whole program. Every function in this folder whose name starts with `test_` is one.

    python3 tests/whole/run.py target/iv           all tests
    python3 tests/whole/run.py target/iv resize    those with "resize" in their name

A test gets the path of iv and an empty folder. Each one runs in a process of its own, so they can run at the same time.
"""

import concurrent.futures
import faulthandler
import functools
import importlib
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))

SECONDS_PER_TEST = 60
# The installer for Windows is another one: install.ps1. tests/whole/install_on_windows.ps1 tests it. And a script can't stand for
# Blood there, so only tests/build tries own plugins. `iv ctl` needs Unix sockets, and the other computer of remote.py is made of scripts.
NOT_ON_WINDOWS = ["install", "own_plugins", "ctl", "remote"]
# The name of a file can't have a `:` there, and Ctrl-Z doesn't stop a program. The agent that gets
# notes is a script for Unix, and the other one uses `iv ctl`. Git can't ask a program for a password that is a script. A terminal
# always reads there, and writes the codes for the cursor in its own way.
TESTS_NOT_ON_WINDOWS = [
    "test_a_file_can_look_like_a_place", "test_goes_back_to_the_shell", "test_an_agent_gets_three_notes_in_one_go", "test_an_agent_asks_for_notes",
    "test_each_agent_gets_the_notes_about_its_files",
    "test_a_missing_password_says_what_to_do",
    "test_waits_for_a_terminal_that_reads_nothing", "test_gives_the_cursor_back",
]
# iv uses more than one thread, and so does the test next to it.
AT_THE_SAME_TIME = max(os.cpu_count() // 2, 1)


def all_tests():
    """Pairs of a file and a function in it."""
    for file in sorted(HERE.glob("*.py")):
        if file != Path(__file__) and not (sys.platform == "win32" and file.stem in NOT_ON_WINDOWS):
            module = importlib.import_module(file.stem)
            for name in vars(module):
                if name.startswith("test_") and not (sys.platform == "win32" and name in TESTS_NOT_ON_WINDOWS):
                    yield file.stem, name


def run_in_own_process(program, test):
    """Answers whether it worked, and the line to show."""
    start = time.perf_counter()
    try:
        result = subprocess.run(
            [sys.executable, __file__, "--one", program, *test],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", timeout=SECONDS_PER_TEST,
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        worked, output = result.returncode == 0, result.stdout
    except subprocess.TimeoutExpired:
        worked, output = False, f"It did not end within {SECONDS_PER_TEST} seconds.\n"
    name = f"{test[0]}.{test[1]}"
    return worked, f"{'ok' if worked else 'FAILED'} {name} ({time.perf_counter() - start:.1f} s)\n{output}"


def run_here(program, file, name):
    if sys.platform == "win32":
        # Python would write other line ends there, and the tests are about every byte.
        Path.write_text = functools.partialmethod(Path.write_text, newline="\n")
    # A test that hangs says in which line.
    faulthandler.dump_traceback_later(SECONDS_PER_TEST - 5, exit=True)
    folder = tempfile.TemporaryDirectory()
    try:
        path = Path(folder.name)
        # GitHub's computers say RUNNER~1 in this path, and Git says the whole name. Nobody has a home folder like that.
        getattr(importlib.import_module(file), name)(program, path.resolve() if sys.platform == "win32" else path)
    finally:
        remove(folder)


def remove(folder):
    """On Windows, nobody can remove the folder of a program that runs. A `git` that iv has started may need a moment to end."""
    end = time.perf_counter() + 5
    while True:
        try:
            return folder.cleanup()
        except PermissionError:
            if time.perf_counter() > end:
                raise
            time.sleep(0.1)


def main():
    if sys.argv[1] == "--one":
        run_here(*sys.argv[2:])
        return 0
    program = os.path.abspath(sys.argv[1])
    wanted = sys.argv[2] if len(sys.argv) > 2 else ""
    tests = [test for test in all_tests() if wanted in ".".join(test)]
    if not tests:
        print(f"No test has {wanted!r} in its name.")
        return 1
    failed = []
    with concurrent.futures.ThreadPoolExecutor(AT_THE_SAME_TIME) as pool:
        results = pool.map(lambda test: run_in_own_process(program, test), tests)
        for test, (worked, line) in zip(tests, results):
            print(line, end="", flush=True)
            if not worked:
                failed.append(".".join(test))
    print(f"{len(tests) - len(failed)} of {len(tests)} tests passed")
    if failed:
        print("These failed: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
