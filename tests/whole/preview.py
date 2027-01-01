"""The preview of Markdown, next to its text."""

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
