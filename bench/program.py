"""Measures the whole program in a terminal of its own. Run by tools/bench.sh."""

import os
import statistics
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "tools"))
from session import Session  # noqa: E402

STARTS = 30
KEYS = 300
SETTINGS = "iv.opt.number = true\niv.keymap.set('n', '<C-q>', function() iv.cmd('quit') end)\n"


def first_picture(iv, folder):
    """Milliseconds from the start of the program until the text of a small file is drawn, with settings."""
    file = folder / "small.txt"
    file.write_text("port = 8080\n" * 20)
    times = []
    for _ in range(STARTS):
        session = Session(iv, [str(file)], folder)
        session.wait_for("8080")
        times.append((session.drawn - session.started) * 1000)
        session.type("\x11")
        session.exit_code()
    return times


def key_to_picture(iv, folder):
    """Milliseconds from a key until the letter is drawn, in a file of 1 MB."""
    file = folder / "large.txt"
    file.write_text("let some_name = another_name + 12345\n" * 27_000)
    session = Session(iv, [str(file)], folder, rows=40)
    session.wait_for("some_name")
    session.type("i")
    session.wait_for("INSERT")
    times = []
    typed = ""
    for i in range(KEYS):
        # Start a new line now and then, so that the letter stays on the screen.
        if i % 50 == 49:
            row = session.screen.row + 1
            session.type("\r")
            session.wait_until(lambda screen: screen.row == row, "a new line")
            typed = ""
        typed += "@#%&"[i % 4]
        start = time.perf_counter()
        session.type(typed[-1])
        session.wait_until(lambda screen: f" {typed}let some_name" in screen.lines()[screen.row], typed)
        times.append((session.drawn - start) * 1000)
    session.type("\x1b")
    session.wait_for("NORMAL")
    session.type(":q!\r")
    session.exit_code()
    return times


def show(name, times):
    print(f"{name}: median {statistics.median(times):.1f} ms, worst {max(times):.1f} ms, of {len(times)}")


if __name__ == "__main__":
    program = os.path.abspath(sys.argv[1])
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        (folder / "iv").mkdir()
        (folder / "iv/init.lua").write_text(SETTINGS)
        show("start to first picture, small file with settings", first_picture(program, folder))
        show("key to picture, file of 1 MB", key_to_picture(program, folder))
