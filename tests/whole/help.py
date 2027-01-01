"""The help in the terminal."""

from session import Session


def test_finding_and_reading_a_page(iv, folder):
    (folder / "notes.txt").write_text("my notes\n")
    session = Session(iv, ["notes.txt"], folder, rows=40, columns=120)
    session.wait_for("my notes")
    session.type("\x1bOPturn off line numbers")
    session.wait_for("iv.opt.number = true")
    session.type("\r")
    session.wait_for("Help › Options › Look")
    session.wait_for("How iv looks")
    session.type("gO")
    session.wait_for("Contents")
    session.type("Recording\r")
    session.wait_for("Recording keys and playing them")
    session.type("\x0f")
    session.wait_for("Help › Options › Look")
    session.type("q")
    session.wait_for("my notes")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_keys_that_can_come_next(iv, folder):
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type("\x17")
    session.wait_for("Opens a second window next to")
    session.type("v")
    session.wait_until(lambda screen: "Opens a second" not in screen.text(), "the box to go away")
    session.type(":describe tabstop\r")
    session.wait_for("K opens the page")
    session.type("K")
    session.wait_for("Help › Options › Tabs and indentation")
    session.type("q:qa!\r")
    assert session.exit_code() == 0
