"""The picker: finding files and text by typing a few letters."""

from session import Session


def project_in(folder):
    (folder / "src").mkdir()
    (folder / "src/main.py").write_text("import os\n\ndef start():\n    print('hello')\n")
    (folder / "src/other.py").write_text("nothing = 1\n")
    (folder / "notes.txt").write_text("remember the milk\n")


def test_finds_a_file(iv, folder):
    """With a preview of it, and with the name of the file when it is open."""
    project_in(folder)
    session = Session(iv, [], folder, rows=30, columns=120)
    session.wait_for("NORMAL")
    session.type("\x10smain")
    session.wait_for("def start")
    session.type("\r")
    session.wait_for("NORMAL  src/main.py")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_finds_text(iv, folder):
    """Goes to the line, and typing goes on there."""
    project_in(folder)
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type(":pick text\rhello")
    session.wait_for("src/main.py:4:")
    session.type("\r")
    session.wait_for("4:12")
    session.type("iwell, \x1b:wq\r")
    assert session.exit_code() == 0
    assert "print('well, hello')" in (folder / "src/main.py").read_text()


def test_types_faster_than_it_finds(iv, folder):
    """All keys arrive at once. Each goes where it would have gone if somebody had waited."""
    project_in(folder)
    session = Session(iv, [], folder)
    session.type("\x10notes\riX\x1b:wq\r")
    assert session.exit_code() == 0
    assert (folder / "notes.txt").read_text() == "Xremember the milk\n"


def test_quits_in_the_middle_of_a_search(iv, folder):
    for number in range(300):
        (folder / f"{number}.txt").write_text("some words\n" * 10_000)
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type(":pick text\rnot there")
    session.type("\x1b:q\r")
    assert session.exit_code(seconds=3) == 0
