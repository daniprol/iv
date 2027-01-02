"""Measures how fast iv is, and says if it is too slow.

    python3 bench/program.py target/iv                 against the limits of docs/rfc.md
    python3 bench/program.py target/iv target/main/iv  and against another iv, usually the one from `main`
    python3 bench/program.py target/iv target/main/iv --may-be-slower    shows both, but only the limits count

Two programs take turns, so a computer that gets slower in between is slow for both. Something has to be too slow three
times in a row before it counts.
"""

import os
import statistics
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import measure

ATTEMPTS = 3

# GitHub's Linux machines give the same number twice, give or take 0.03 ms. Those with macOS differ by up to 0.6 ms from
# one moment to the next. So macOS only shows the limits, and allows twice the difference.
IS_PRECISE = sys.platform == "linux"


@dataclass
class Row:
    """One line of the result."""
    what: str
    unit: str
    # Takes an editor and a folder, and measures once.
    sample: Callable
    rounds: int
    # Makes one number out of all samples.
    summary: Callable
    # More than this is always too slow.
    limit: float
    # How much more than the other iv is allowed, on a precise machine.
    may_grow: float
    # False while iv has never been within the limit. Then only getting slower counts.
    was_reached: bool = True


def worst_key(plays):
    """Every play has the same keys, and the computer doesn't disturb the same key each time. So the fastest time of each
    key is what iv needs, and the worst of these is the worst key."""
    return max(min(times) for times in zip(*plays))


def middle_key(plays):
    return statistics.median(time for times in plays for time in times)


ROWS = [
    Row("Start to first picture, small file, with settings", "ms", measure.start, 100, statistics.median, 10, 0.5),
    Row("The same with 50 plugins that wait: how much later", "ms", measure.start_with_plugins, 100, statistics.median, 1, 0.3),
    Row("Memory, small file", "MB", measure.memory, 5, statistics.median, 30, 1),
    Row("Start to first picture, file of 100 MB", "ms", measure.start_large, 20, statistics.median, 10, 1),
    Row("Start until a letter can be typed, file of 100 MB", "ms", measure.start_typing_large, 10, statistics.median, 100, 10),
    Row("Key to picture, file of 1 MB", "ms", measure.keys, 3, middle_key, 2, 0.1),
    Row("Key to picture, file of 1 MB, slowest key", "ms", measure.keys, 3, worst_key, 2, 0.5),
    Row("Key to picture, 1 MB of TypeScript", "ms", measure.keys_in_code, 3, middle_key, 2, 0.1),
    Row("Key to picture, 1 MB of TypeScript, slowest key", "ms", measure.keys_in_code, 3, worst_key, 2, 0.5),
    Row("Key to picture, end of a file of 100 MB, large window", "ms", measure.keys_at_end, 3, middle_key, 2, 0.2),
]


def measure_row(row, editors, folder):
    """One number for each editor."""
    samples = [[] for _ in editors]
    for i in range(row.rounds):
        # Each goes first as often as the other.
        order = range(len(editors)) if i % 2 == 0 else reversed(range(len(editors)))
        for editor in order:
            samples[editor].append(row.sample(editors[editor], folder))
    return [row.summary(of_editor) for of_editor in samples]


def problem_with(row, numbers, may_be_slower):
    """What is wrong with the numbers of a row, if anything."""
    this, other = numbers[0], numbers[-1]
    # If the other one is over the limit too, this one isn't to blame.
    was_within = len(numbers) == 1 or other <= row.limit
    if IS_PRECISE and row.was_reached and this > row.limit and was_within:
        return f"more than {row.limit} {row.unit}"
    may_grow = row.may_grow if IS_PRECISE else 2 * row.may_grow
    if this - other > may_grow and not may_be_slower:
        return f"{this - other:.2f} {row.unit} more than the other"
    return None


def remark_about(row, numbers):
    return "ok" if numbers[0] <= row.limit else "not there yet"


def check_row(row, editors, folder, may_be_slower):
    """Measures until the numbers are good, or were bad each time. Answers the last ones, and the problem."""
    for _ in range(ATTEMPTS):
        numbers = measure_row(row, editors, folder)
        problem = problem_with(row, numbers, may_be_slower)
        if not problem:
            break
    return numbers, problem


def main():
    may_be_slower = "--may-be-slower" in sys.argv
    editors = [measure.iv(os.path.abspath(path)) for path in sys.argv[1:] if not path.startswith("--")]
    names = ["this iv", "the other"][: len(editors)]
    print(f"| What | {' | '.join(names)} | limit | |")
    print(f"|:--|{'--:|' * len(names)}--:|:--|")
    problems = []
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        measure.prepare(folder, editors)
        for row in ROWS:
            numbers, problem = check_row(row, editors, folder, may_be_slower)
            shown = " | ".join(f"{number:.2f} {row.unit}" for number in numbers)
            print(f"| {row.what} | {shown} | {row.limit} {row.unit} | {problem or remark_about(row, numbers)} |", flush=True)
            if problem:
                problems.append(f"{row.what}: {problem}")
    if problems:
        print("\nToo slow:\n" + "\n".join(f"- {problem}" for problem in problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
