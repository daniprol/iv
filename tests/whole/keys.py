"""Keys for which terminals send something that can mean two things."""

from session import Session
from terminals import WINDOWS

BACKSPACE = "\x7f"
CTRL_H = "\x08"
SETTINGS = "iv.keymap.set('n', '<C-h>', function() print('to the left') end)\n"


def start(iv, folder, backspace):
    """Starts iv in a terminal where the key Backspace sends this, in the way that `stty` writes it."""
    (folder / "iv").mkdir()
    (folder / "iv" / "init.lua").write_text(SETTINGS)
    (folder / "a.txt").write_text("one two\n")
    if WINDOWS:
        session = Session(iv, ["a.txt"], folder)
    else:
        session = Session("/bin/sh", ["-c", f"stty erase '{backspace}'; exec '{iv}' a.txt"], folder)
    session.wait_for("one two")
    return session


def saved_text(session, folder):
    session.type("\x1b")
    session.wait_for("NORMAL")
    session.type(":wq\r")
    assert session.exit_code() == 0
    return (folder / "a.txt").read_text()


def test_ctrl_h_is_not_backspace(iv, folder):
    session = start(iv, folder, "^?")
    session.type(f"ll{BACKSPACE}{CTRL_H}")
    session.wait_for("to the left")
    # While typing, both delete. What somebody pastes stays as it is.
    session.type(f"Aabcd{CTRL_H}{BACKSPACE}e\x1b[200~x{CTRL_H}y\x1b[201~{CTRL_H}z")
    assert saved_text(session, folder) == f"one twoabex{CTRL_H}z\n"


def test_backspace_works_if_the_terminal_sends_ctrl_h(iv, folder):
    if WINDOWS:
        # No terminal does that there.
        return
    session = start(iv, folder, "^H")
    session.type(f"$F{CTRL_H}")
    session.type(f"{CTRL_H}iX\x1b")
    session.wait_for("X")
    assert "to the left" not in session.screen.text()
    session.type(f"Aabc{CTRL_H}d")
    assert saved_text(session, folder) == "one tXwoabd\n"


def test_shift_enter_is_enter(iv, folder):
    """Newer terminals, such as kitty, have a code of its own for it."""
    session = start(iv, folder, "^?")
    session.type("A\x1b[13;2uthree\x1b[127;2u")
    assert saved_text(session, folder) == "one two\nthre\n"
