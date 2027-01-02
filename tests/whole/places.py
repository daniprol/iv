"""Goes through what searches and compilers find, and completes what somebody types after `:`."""

from session import Session


def test_replaces_a_name_in_all_files(iv, folder):
    (folder / "src").mkdir()
    (folder / "a.txt").write_text("total = 1\nnothing\ntotal + 1\n")
    (folder / "src" / "b.txt").write_text("the total\n")
    session = Session(iv, [str(folder / "a.txt")], folder)
    session.wait_for("nothing")
    session.type(":grep -w total\r")
    session.wait_for("src/b.txt:1")
    session.type("G\r")
    session.wait_for("3 of 3")
    session.type(":cdo s/total/sum/\r")
    session.wait_for("Done at 3 places")
    session.type(":wa\r")
    session.wait_for("Saved")
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text() == "sum = 1\nnothing\nsum + 1\n"
    assert (folder / "src" / "b.txt").read_text() == "the sum\n"


def test_goes_to_what_make_finds(iv, folder):
    # Not a file in C. Where clangd is installed, iv says that the project needs trust for it, in place of the message below.
    (folder / "notes.txt").write_text("one\ntwo\nthree\n")
    (folder / "Makefile").write_text("all:\n\t@echo 'notes.txt:2:3: error: bad'; exit 1\n")
    session = Session(iv, [], folder)
    session.type(":make\r")
    session.wait_for("notes.txt:2:3")
    session.type("\r")
    session.wait_for("three")
    session.type(":ccl\r:cc\r")
    session.wait_for("1 of 1: error: bad")
    session.type("x:wa\r:qa\r")
    assert session.exit_code() == 0
    assert (folder / "notes.txt").read_text() == "one\ntw\nthree\n"


def test_completes_files_and_commands(iv, folder):
    (folder / "src").mkdir()
    (folder / "src" / "first file.txt").write_text("hello\n")
    session = Session(iv, [], folder)
    session.type(":ed\t")
    session.wait_for(":edit")
    session.type(" sr\t")
    session.wait_for("src/")
    session.type("\t")
    session.wait_for("first file.txt")
    session.type("\r")
    session.wait_for("hello")
    session.type(":q\r")
    assert session.exit_code() == 0
