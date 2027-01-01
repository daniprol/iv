"""iv and the terminal around it: sizes, wide letters, pasting, and leaving it as it was."""

import signal

from session import Session


def test_gives_the_terminal_back(iv, folder):
    """Also if somebody ends iv from outside."""
    for end in [lambda session: session.type(":q\r"), lambda session: session.signal(signal.SIGTERM)]:
        session = Session(iv, [], folder)
        session.wait_for("NORMAL")
        assert session.screen.is_alternate
        end(session)
        session.exit_code()
        assert not session.screen.is_alternate
        assert session.screen.is_cursor_visible
        # Nothing is left switched on, such as messages about the mouse, that a shell wouldn't understand.
        assert session.screen.modes == {"25"}, session.screen.modes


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


def test_survives_tiny_sizes(iv, folder):
    (folder / "a.txt").write_text("some text with a tab\there\n" * 100)
    session = Session(iv, ["a.txt"], folder)
    for rows, columns in [(1, 1), (2, 2), (1, 80), (24, 1), (24, 80)]:
        session.resize(rows, columns)
        session.type("jl")
    session.wait_for("NORMAL")
    session.type(":q\r")
    assert session.exit_code() == 0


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
    assert (folder / "new.txt").read_text() == "one\n:q!\n\ttwo"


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
