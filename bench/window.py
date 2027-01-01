"""Measures how fast an empty window opens. Needs a screen, which can be a virtual one.

    blood build window_bench.main --release -o target/window_bench
    python3 bench/window.py target/window_bench
"""

import statistics
import subprocess
import sys
import time

STARTS = 20


def steps(program):
    """Opens one window. Answers for each step the milliseconds since the start of the program."""
    # Blood's clock is the same one: CLOCK_MONOTONIC on Linux, CLOCK_UPTIME_RAW on macOS.
    started = time.monotonic_ns()
    result = subprocess.run([program, str(started)], capture_output=True, text=True, timeout=30)
    if result.returncode:
        sys.exit(f"The window did not open (exit code {result.returncode}). {result.stderr}")
    lines = [line.rsplit(": ", 1) for line in result.stdout.splitlines() if ": " in line]
    return {name: int(microseconds) / 1000 for name, microseconds in lines}


if __name__ == "__main__":
    # The first start reads the program from the disk, and the system may check it. That counts once for each installation.
    first = steps(sys.argv[1])
    runs = [steps(sys.argv[1]) for _ in range(STARTS)]
    print(f"{'milliseconds since the start':32}{'first time':>12}{'median':>10}{'worst':>10}   of {STARTS}")
    for name in first:
        times = [run[name] for run in runs]
        print(f"{name:32}{first[name]:12.1f}{statistics.median(times):10.1f}{max(times):10.1f}")
