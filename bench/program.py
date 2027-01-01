"""Measures how fast iv is, and says if it is too slow.

    python3 bench/program.py target/iv                 against the limits of docs/rfc.md
    python3 bench/program.py target/iv target/main/iv  and against another iv, usually the one from `main`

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
    # How much more than the other iv is allowed.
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
    Row("Start to first picture, small file, with settings", "ms", measure.start, 100, statistics.median, 10, 1),
    Row("Memory, small file", "MB", measure.memory, 5, statistics.median, 30, 2),
    Row("Start to first picture, file of 100 MB", "ms", measure.start_large, 10, statistics.median, 10, 2),
    Row("Start until a letter can be typed, file of 100 MB", "ms", measure.start_typing_large, 10, statistics.median, 100, 20, was_reached=False),
    Row("Key to picture, file of 1 MB", "ms", measure.keys, 3, middle_key, 2, 0.2),
    Row("Key to picture, file of 1 MB, slowest key", "ms", measure.keys, 3, worst_key, 2, 1),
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


def problem_with(row, numbers):
    """What is wrong with the numbers of a row, if anything."""
    if row.was_reached and numbers[0] > row.limit:
        return f"more than {row.limit} {row.unit}"
    if len(numbers) > 1 and numbers[0] - numbers[1] > row.may_grow:
        return f"more than {row.may_grow} {row.unit} slower" if row.unit == "ms" else f"more than {row.may_grow} {row.unit} more"
    return None


def remark_about(row, numbers):
    return "ok" if numbers[0] <= row.limit else "not there yet"


def check_row(row, editors, folder):
    """Measures until the numbers are good, or were bad each time. Answers the last ones, and the problem."""
    for _ in range(ATTEMPTS):
        numbers = measure_row(row, editors, folder)
        problem = problem_with(row, numbers)
        if not problem:
            break
    return numbers, problem


def main():
    editors = [measure.iv(os.path.abspath(path)) for path in sys.argv[1:]]
    names = ["this iv", "the other"][: len(editors)]
    print(f"| What | {' | '.join(names)} | limit | |")
    print(f"|:--|{'--:|' * len(names)}--:|:--|")
    problems = []
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        measure.prepare(folder, editors)
        for row in ROWS:
            numbers, problem = check_row(row, editors, folder)
            shown = " | ".join(f"{number:.2f} {row.unit}" for number in numbers)
            print(f"| {row.what} | {shown} | {row.limit} {row.unit} | {problem or remark_about(row, numbers)} |", flush=True)
            if problem:
                problems.append(f"{row.what}: {problem}")
    if problems:
        print("\nToo slow:\n" + "\n".join(f"- {problem}" for problem in problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
