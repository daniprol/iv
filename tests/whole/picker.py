"""The picker: finding files and text by typing a few letters."""

import re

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


def test_goes_back_to_the_last_file(iv, folder):
    """In the same iv, and in the next one."""
    for name in ["a.txt", "b.txt", "c.txt"]:
        (folder / name).write_text(f"this is {name}\n")
    session = Session(iv, ["c.txt"], folder)
    session.wait_for("this is c.txt")
    session.type(":e b.txt\r\x10\r")
    session.wait_for("this is c.txt")
    session.type(":q\r")
    assert session.exit_code() == 0
    session = Session(iv, ["a.txt"], folder)
    session.wait_for("this is a.txt")
    session.type("\x10\r")
    session.wait_for("this is c.txt")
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


def test_finds_a_pattern_in_text_that_is_not_saved(iv, folder):
    """Only in some files, and `:pick last` goes on with the next line."""
    (folder / "a.py").write_text("one = 1\n")
    (folder / "b.md").write_text("two1\n")
    session = Session(iv, ["a.py"], folder)
    session.wait_for("one = 1")
    session.type("otwo2\rtwo3\x1b:pick text\r/^two\\d -- *.py")
    session.wait_for("2 in 2 files")
    session.type("\r")
    session.wait_for("2:1")
    session.type(":pick last\r\x1b[B\r")
    session.wait_for("3:1")
    session.type(":q!\r")
    assert session.exit_code() == 0


def test_finds_files_outside_of_the_project(iv, folder):
    for name in ("shop/main.py", "shop/out.log", "notes/zoo.md", ".cache/zoo.bin"):
        (folder / name).parent.mkdir(exist_ok=True)
        (folder / name).write_text("")
    (folder / "shop/.git").mkdir()
    (folder / "shop/.gitignore").write_text("*.log\n")
    session = Session(iv, [], folder / "shop", columns=100, variables={"HOME": str(folder), "USERPROFILE": str(folder)})
    session.wait_for("NORMAL")
    session.type("\x10zoo")
    session.wait_for("Nothing matches.")
    session.type("\x07")
    session.wait_for("~/notes/zoo.md")
    assert "Files everywhere in ~" in session.screen.text() and ".cache/zoo.bin" not in session.screen.text()
    session.type("\x05")
    session.wait_for("~/.cache/zoo.bin")
    # Back in the project, with what Git ignores.
    session.type("\x07\x15log")
    session.wait_for("out.log")
    session.type("\x15~/no\t")
    session.wait_for("Files in ~/notes/")
    session.type("\r")
    session.wait_for("zoo.md  ")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_sends_everything_to_the_list(iv, folder):
    """More than the picker shows, and then a command changes all of it."""
    (folder / "many.txt").write_text("old word\n" * 700)
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type(":pick text\rold\x11")
    session.wait_for("700")
    session.type(":cdo s/old/new/\r:wa\r:qa\r")
    assert session.exit_code() == 0
    assert (folder / "many.txt").read_text() == "new word\n" * 700


def test_colours_the_preview(iv, folder):
    """Without waiting, iv knows nothing about Go, so these colours are from the worker."""
    (folder / "main.go").write_text("package main\n\nfunc main() {}\n")
    session = Session(iv, [], folder, rows=30, columns=120)
    session.wait_for("NORMAL")
    session.type("\x10")
    session.wait_for("func main")
    session.wait_until(lambda screen: re.search(rb"\x1b\[3[1-6]mpackage", session.last_output), "the colour of a word")
    session.type("\x1b:q\r")
    assert session.exit_code() == 0
