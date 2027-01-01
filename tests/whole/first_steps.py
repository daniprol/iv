"""Uses iv as a person would: opens files, types, saves, quits. Run by tools/check.sh."""

import fcntl
import os
import stat
import struct
import subprocess
import sys
import tempfile
import termios
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "tools"))
from session import Session  # noqa: E402


def edits_and_saves(iv, folder):
    """Typing, saving and quitting. Permissions of the file stay, and a link stays a link."""
    real = folder / "notes.txt"
    real.write_text("one\ntwo\n")
    real.chmod(0o640)
    link = folder / "link.txt"
    link.symlink_to(real)
    session = Session(iv, [str(link)], folder)
    session.wait_for("one")
    session.type("jlihello \x1b")
    session.type(":w\r")
    session.wait_for("Saved")
    session.type(":q\r")
    assert session.exit_code() == 0
    assert real.read_text() == "one\nthello wo\n"
    assert link.is_symlink()
    assert stat.S_IMODE(real.stat().st_mode) == 0o640


def types_faster_than_the_file_loads(iv, folder):
    """All keys arrive at once, before anything is on the screen."""
    file = folder / "fast.txt"
    file.write_text("x")
    session = Session(iv, [str(file)], folder)
    session.type("iabc\x1b:wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "abcx"


def makes_a_new_file(iv, folder):
    file = folder / "new.txt"
    session = Session(iv, [str(file)], folder)
    session.wait_for("new file")
    session.type("ié\x1b:wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "é"


def runs_settings(iv, folder):
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text(
        "iv.opt.number = true\niv.keymap.set('n', '<C-q>', function() iv.cmd('quit') end)\n"
    )
    file = folder / "a.txt"
    file.write_text("text")
    session = Session(iv, [str(file)], folder)
    session.wait_for("  1 text")
    session.type("\x11")
    assert session.exit_code() == 0


def starts_with_broken_settings(iv, folder):
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text("iv.opt.number = true\nnonsense.x = 1\n")
    session = Session(iv, [], folder)
    session.wait_for("init.lua:2:")
    session.type(":q\r")
    assert session.exit_code() == 0


def does_not_lose_changes(iv, folder):
    """`:q` stays when something isn't saved, or can't be."""
    file = folder / "a.txt"
    file.write_text("old")
    session = Session(iv, [str(file)], folder)
    session.wait_for("old")
    session.type("inew \x1b:q\r")
    session.wait_for("isn't saved")
    session.type(":w missing/folder/a.txt\r")
    session.wait_for("Can't save")
    session.type(":q!\r")
    assert session.exit_code() == 0
    assert file.read_text() == "old"


def works_in_a_terminal_of_any_size(iv, folder):
    """Splits and moves the cursor while the terminal changes its size, down to one cell."""
    file = folder / "a.txt"
    file.write_text("some words\twith 漢字\n" * 30)
    session = Session(iv, [str(file)], folder)
    session.wait_for("some words")
    session.type("\x17v\x17s")
    sizes = [(1, 1), (2, 3), (3, 200), (50, 2), (5, 20), (24, 80)]
    for i, (rows, columns) in enumerate(sizes):
        fcntl.ioctl(session.terminal, termios.TIOCSWINSZ, struct.pack("HHHH", rows, columns, 0, 0))
        # Keys that scroll, the wheel, and a click. Two clicks in the same place would select a word.
        column = 1 + i % 2
        session.type(f"\x04\x1b[<65;1;1M\x1b[<0;{column};1M\x1b[<0;{column};1mjl\x15")
    session.type("ihello")
    session.wait_for("INSERT")
    session.type("\x1b")
    session.wait_for("NORMAL")
    session.type(":w\r:qa\r")
    assert session.exit_code() == 0
    assert "hello" in file.read_text()


def needs_a_terminal(iv, _folder):
    result = subprocess.run([iv], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=5)
    assert result.returncode == 2
    assert "needs a terminal" in result.stderr


TESTS = [
    edits_and_saves,
    types_faster_than_the_file_loads,
    makes_a_new_file,
    runs_settings,
    starts_with_broken_settings,
    does_not_lose_changes,
    works_in_a_terminal_of_any_size,
    needs_a_terminal,
]

if __name__ == "__main__":
    program = os.path.abspath(sys.argv[1])
    for test in TESTS:
        with tempfile.TemporaryDirectory() as folder:
            test(program, Path(folder))
        print(f"ok {test.__name__}")
