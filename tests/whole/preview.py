"""Markdown as people will read it, next to its text or in the place of it."""

from session import Session


def test_follows_a_markdown_text(iv, folder):
    (folder / "notes.md").write_text("# Notes\n\nSome **bold** words.\n" + "\n- another line\n" * 40 + "\n## The end\n")
    session = Session(iv, ["notes.md"], folder, columns=120)
    session.wait_for("**bold**")
    session.type(":preview\r")
    session.wait_for("Some bold words.")
    session.type("Othis is *new*\x1b")
    session.wait_for("this is new")
    session.type("G")
    session.wait_until(lambda screen: screen.text().count("The end") == 2, "the same place")
    session.type(":q!\r")
    assert session.exit_code() == 0


def test_presents_a_text_in_its_own_window(iv, folder):
    (folder / "notes.md").write_text("# Notes\n\nSome **bold** words, and [more](more.md).\n")
    (folder / "more.md").write_text("# More\n\nEven *more* words.\n")
    session = Session(iv, ["notes.md"], folder)
    session.wait_for("**bold**")
    session.type("/words\r m")
    session.wait_for("Some bold words, and more.")
    assert "**" not in session.screen.text()
    session.type("inew \x1b")
    session.wait_for("**bold** new words")
    session.wait_for("NORMAL")
    session.type(" m")
    session.wait_for("Some bold new words")
    session.type(":w\r")
    session.wait_for("Saved")
    assert "Some bold new words" in session.screen.text()
    assert "**bold** new words" in (folder / "notes.md").read_text()
    session.type("\r")
    session.wait_for("Even more words.")
    session.type("\x0f")
    session.wait_for("Some bold new words")
    session.type(":q\r")
    assert session.exit_code() == 0
