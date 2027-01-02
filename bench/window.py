"""Measures how fast iv's window opens next to an empty one, how long a key, scrolling and the help take, and what it does while nobody
types. Needs a screen, which can be a virtual one. Don't touch anything meanwhile: it takes about 20 seconds.

    blood build app_window.main --release -o target/iv-window
    blood build window_bench.main --release -o target/window_bench
    python3 bench/window.py target/iv-window target/window_bench

With --check at the end, it fails if a limit of docs/rfc.md doesn't hold, three times in a row.
"""

import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

STARTS = 20
# The computer may be busy with something else, so a limit only counts if it is broken each time.
ATTEMPTS = 3
# In milliseconds. What iv may add to an empty window, and how long it may work for a key.
MOST_ADDED = 10
MOST_FOR_A_KEY = 4
# GitHub's Macs are shared, and the slowest of 100 keys changes from 2 to 5 ms without a change in iv. Linux has the strict limit.
if platform.system() == "Darwin" and "CI" in os.environ:
    MOST_FOR_A_KEY = 8
# Opening a page of the help is rare, and has to fit into one picture of a screen with 60 in a second.
MOST_FOR_A_PAGE = 16
MOST_WHILE_IDLE = 20


def read_steps(stderr):
    """`a step: 1234` in microseconds, as a dictionary with milliseconds."""
    lines = [line.rsplit(": ", 1) for line in stderr.splitlines() if ": " in line]
    return {name: int(microseconds) / 1000 for name, microseconds in lines}


def start(program, arguments, environment):
    """Opens a window that closes itself. Answers for each step the milliseconds since the start of the program."""
    # Blood's clock is the same one: CLOCK_MONOTONIC on Linux, CLOCK_UPTIME_RAW on macOS.
    started = str(time.monotonic_ns())
    command = [program, *[started if argument == "NOW" else argument for argument in arguments]]
    # Only for a program that hangs. Without a graphics card, drawing 1600 pictures has taken more than a minute on a slow computer.
    result = subprocess.run(command, capture_output=True, text=True, timeout=180, env=environment)
    if result.returncode:
        sys.exit(f"{program} did not open a window (exit code {result.returncode}). {result.stderr}")
    return read_steps(result.stderr)


def added_by_iv(empty, iv):
    """How many milliseconds iv needs more than an empty window, without the time in which the system opens it."""
    def without_opening(steps):
        return steps["first picture is handed over"] - steps["window is open"] + steps["main runs"]
    return without_opening(iv) - without_opening(empty)


def processor_time(process):
    """How many milliseconds of the processor a program has used so far."""
    if platform.system() == "Linux":
        fields = Path(f"/proc/{process.pid}/stat").read_text().rsplit(")", 1)[1].split()
        return (int(fields[11]) + int(fields[12])) * 1000 / os.sysconf("SC_CLK_TCK")
    text = subprocess.run(["ps", "-o", "time=", "-p", str(process.pid)], capture_output=True, text=True).stdout.strip()
    minutes, seconds = text.split(":")
    return (int(minutes) * 60 + float(seconds)) * 1000


def measure_idle(program, file, environment):
    process = subprocess.Popen([program, file], env=environment, stderr=subprocess.DEVNULL)
    # macOS works on a new window for 7 seconds, about 20 ms in each.
    time.sleep(10 if platform.system() == "Darwin" else 2)
    before = processor_time(process)
    time.sleep(3)
    used = processor_time(process) - before
    process.terminate()
    process.wait()
    return used


def measure(iv, empty, file, environment):
    """Prints all numbers, and answers which limits don't hold."""
    problems = []
    # The first start reads the program from the disk, and the system may check it. That counts once for each installation.
    first = {program: start(program, arguments, environment) for program, arguments in
             [(empty, ["NOW"]), (iv, ["--measure-start", "NOW", file])]}
    # One after the other, so that whatever else the computer does slows both down.
    runs = [(start(empty, ["NOW"], environment), start(iv, ["--measure-start", "NOW", file], environment))
            for _ in range(STARTS)]
    print(f"{'milliseconds since the start':32}{'empty window':>14}{'iv':>8}{'iv, first time':>16}   medians of {STARTS}")
    for step in runs[0][1]:
        times = [statistics.median(run[i][step] for run in runs) for i in (0, 1)]
        print(f"{step:32}{times[0]:14.1f}{times[1]:8.1f}{first[iv][step]:16.1f}")
    # Both open the window with the same function, and how long that takes changes by 10 ms from one time to the next. So we
    # only compare what comes before and after it.
    added = statistics.median(added_by_iv(*run) for run in runs)
    print(f"iv adds {added:.1f} ms. The limit is {MOST_ADDED} ms.\n")
    if added > MOST_ADDED:
        problems.append("The window opens too slowly.")

    for name, milliseconds in start(empty, ["keys"], environment).items():
        print(f"{name:45}{milliseconds:8.2f} ms")
        # The computer itself can take a break in the worst one.
        most = MOST_FOR_A_PAGE if name.startswith("opening") else MOST_FOR_A_KEY
        if name.endswith("work of iv, 99 of 100") and milliseconds > most:
            problems.append(f"{name} takes too long.")

    idle = measure_idle(iv, file, environment)
    print(f"\nWork in 3 seconds without a key: {idle:.0f} ms. The limit is {MOST_WHILE_IDLE} ms.")
    if idle > MOST_WHILE_IDLE:
        problems.append("iv works while nobody types.")
    return problems


def main():
    iv, empty = sys.argv[1:3]
    with tempfile.TemporaryDirectory() as folder:
        settings = Path(folder, "iv/init.lua")
        settings.parent.mkdir()
        settings.write_text("iv.opt.number = true\niv.keymap.set('n', '<C-q>', function() iv.cmd('quit') end)\n")
        file = Path(folder, "small.txt")
        file.write_text("port = 8080\n" * 20)
        environment = {**os.environ, "XDG_CONFIG_HOME": folder}

        for _ in range(ATTEMPTS):
            problems = measure(iv, empty, str(file), environment)
            if not problems or "--check" not in sys.argv:
                break
            print("Too slow: " + " ".join(problems) + "\n")
    if problems and "--check" in sys.argv:
        sys.exit(1)


if __name__ == "__main__":
    main()
