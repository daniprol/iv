"""What iv shows when nobody has said what to open."""

from pathlib import Path

from session import Session

LOGO = (Path(__file__).parents[2] / "art/logo.txt").read_text().splitlines()


def test_starts_with_the_logo(iv, folder):
    """The one from `art/logo.txt`, until somebody types."""
    session = Session(iv, [], folder)
    session.wait_for("opens a file")
    lines = session.screen.lines()
    for part in LOGO:
        assert any(part in line for line in lines), session.picture()
    session.type("ihello")
    session.wait_for("hello")
    assert "█" not in session.screen.text(), session.picture()
    session.type("\x1b:q!\r")
    assert session.exit_code() == 0


def test_shows_no_logo_with_a_file(iv, folder):
    """Also if the file is empty, new, or can't be read."""
    (folder / "empty.txt").write_text("")
    (folder / "folder").mkdir()
    for name in ["empty.txt", "new.txt", "folder"]:
        session = Session(iv, [name], folder)
        session.wait_for("NORMAL")
        session.type("i")
        session.wait_for("INSERT")
        session.type("\x1b")
        session.wait_for("NORMAL")
        assert "█" not in session.screen.text(), session.picture()
        session.type(":q!\r")
        assert session.exit_code() == 0
