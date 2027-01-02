"""iv and the terminal around it: sizes, wide letters, pasting, and leaving it as it was."""

import signal
import threading
import time

from session import Session
from terminals import WINDOWS


def test_gives_the_terminal_back(iv, folder):
    """Also if somebody ends iv from outside. Windows gives a program no chance to do anything then."""
    ends = [lambda session: session.type(":q\r"), lambda session: session.signal(signal.SIGTERM)]
    # Windows asks for these two itself, for the time that the terminal is open.
    others = {"1004", "9001"} if WINDOWS else set()
    for end in ends[:1] if WINDOWS else ends:
        session = Session(iv, [], folder)
        session.wait_for("NORMAL")
        assert session.screen.is_alternate
        end(session)
        session.exit_code()
        assert not session.screen.is_alternate
        assert session.screen.is_cursor_visible
        # Nothing is left switched on, such as messages about the mouse, that a shell wouldn't understand.
        assert session.screen.modes - others == {"25"}, session.screen.modes


def test_waits_for_a_terminal_that_reads_nothing(iv, folder):
    """As on a slow line, or after Ctrl-S. iv once ended there without a word, when nothing but the shape of the cursor was to be sent."""
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    # For each of them, iv sends a few bytes, until no more fit in. Then it takes no keys either, and on a Mac only few of them fit in.
    # So somebody else types, and we read nothing for a while.
    typing = threading.Thread(target=type_escapes, args=[session], daemon=True)
    typing.start()
    typing.join(3)
    while typing.is_alive():
        session.read_what_is_there()
    session.type("i")
    session.wait_for("INSERT")
    session.type("\x1b")
    session.wait_for("NORMAL")
    session.type(":q\r")
    assert session.exit_code() == 0


def type_escapes(session):
    for _ in range(12_000):
        session.type("\x1b")
        time.sleep(0.0001)


def test_gives_the_cursor_back(iv, folder):
    """Its shape changes with the mode, and its colour with the theme."""
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type("i")
    session.wait_until(lambda _: b"\x1b[6 q" in session.last_output, "a thin cursor")
    session.type("\x1b")
    session.wait_until(lambda _: b"\x1b[2 q" in session.last_output.rpartition(b"\x1b[6 q")[2], "a wide cursor")
    for theme, colour in [("nord", b"#d8dee9"), ("gruvbox-light", b"#3c3836")]:
        session.type(f":theme {theme}\r")
        session.wait_until(lambda _: b"\x1b]12;" + colour in session.last_output, f"the cursor of {theme}")
    session.type(":q\r")
    assert session.exit_code() == 0
    assert session.last_output.rfind(b"\x1b[0 q") > session.last_output.rfind(b"\x1b[2 q")
    assert session.last_output.rfind(b"\x1b]112\x07") > session.last_output.rfind(b"\x1b]12;")


def test_fits_every_size(iv, folder):
    """The line with the mode is always the second from below."""
    file = folder / "a.txt"
    file.write_text("some text\n" * 100)
    session = Session(iv, ["a.txt"], folder)
    for rows, columns in [(24, 80), (10, 40), (60, 200), (3, 20), (24, 80)]:
        session.resize(rows, columns)
        session.wait_until(
            lambda screen: screen.lines()[-2].startswith(" NORMAL") and screen.lines()[0].startswith("some text"[:columns]),
            f"a picture with {rows} rows and {columns} columns",
        )
    session.type(":q\r")
    assert session.exit_code() == 0


def test_works_in_a_terminal_of_any_size(iv, folder):
    """Splits and moves the cursor while the terminal changes its size, down to one cell."""
    file = folder / "a.txt"
    file.write_text("some words\twith 漢字\n" * 30)
    session = Session(iv, [str(file)], folder)
    session.wait_for("some words")
    session.type("\x17v\x17s")
    for i, (rows, columns) in enumerate([(1, 1), (2, 3), (3, 200), (50, 2), (5, 20), (24, 80)]):
        session.resize(rows, columns)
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


def test_puts_the_cursor_after_wide_letters(iv, folder):
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type("i漢字é👍x")
    session.wait_until(lambda screen: screen.lines()[0] == "漢字é👍x", "the line with wide letters")
    session.wait_until(lambda screen: (screen.row, screen.column) == (0, 8), "the cursor in column 8")
    session.type("\x1b:q!\r")
    assert session.exit_code() == 0


def test_pastes_text_and_not_keys(iv, folder):
    """Inside these two codes, the terminal sends what somebody has pasted. Nothing in it may be taken for a command."""
    session = Session(iv, ["new.txt"], folder)
    session.wait_for("NORMAL")
    session.type("i\x1b[200~one\r\n:q!\r\ttwo\x1b[201~\x1b:wq\r")
    assert session.exit_code() == 0
    assert (folder / "new.txt").read_text() == "one\n:q!\n\ttwo\n"


def test_opens_a_file_that_somebody_drops(iv, folder):
    """Terminals paste its path then. Text that only looks like a path is text."""
    dropped = folder / "one file.txt"
    dropped.write_text("dropped here")
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type(f"\x1b[200~'{dropped}' \x1b[201~")
    session.wait_for("dropped here")
    session.type("\x1b[200~/not/there \x1b[201~")
    session.wait_for("/not/there dropped here")
    session.type(f"o\x1b[200~{folder}\x1b[201~\x1b:w\r")
    session.wait_for("Saved")
    assert dropped.read_text().splitlines() == ["/not/there dropped here", str(folder)]
    session.type(":q\r")
    assert session.exit_code() == 0


def test_notifies_somebody_who_looks_at_another_program(iv, folder):
    """This terminal doesn't say that it can show notifications, so its bell rings."""
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text('''
        iv.command("Later", function() iv.run({ "sleep", "0.1" }) iv.notify("The build is done.") end)
    ''')
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type(":Later\r")
    session.wait_for("The build is done.")
    session.type("j\x1b[O:Later\r")
    session.wait_until(lambda screen: screen.bells == 1, "one bell")
    session.type("\x1b[I:q\r")
    assert session.exit_code() == 0


def test_shows_windows_side_by_side(iv, folder):
    (folder / "a.txt").write_text("same text")
    session = Session(iv, ["a.txt"], folder)
    session.wait_for("same text")
    session.type(":vsplit\r")
    session.wait_until(lambda screen: screen.lines()[0].count("same text") == 2, "two windows")
    session.type(":q\r")
    session.wait_until(lambda screen: screen.lines()[0].count("same text") == 1, "one window")
    session.type(":q\r")
    assert session.exit_code() == 0
