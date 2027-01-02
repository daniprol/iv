"""Edits the places of a list as one text: each place with the lines around it, from several files."""

import time

from session import Session


def make_files(folder):
    (folder / "src").mkdir()
    (folder / "a.txt").write_text("".join(f"line {number}\n" for number in range(1, 30)) + "total = 1\nlast\n")
    (folder / "src" / "b.txt").write_text("first\nthe total")


def search(iv, folder):
    """Opens everything with `total` in it as one text."""
    make_files(folder)
    session = Session(iv, [], folder)
    session.type(":grep total\r")
    session.wait_for("src/b.txt:2")
    session.type("i")
    session.wait_for("2 places in 2 files")
    return session


def test_changes_and_saves_files_together(iv, folder):
    session = search(iv, folder)
    session.wait_for("─ a.txt ─")
    session.wait_for("─ src/b.txt ─")
    session.type(":%s/total/sum/\r")
    session.wait_for("a.txt [+]")
    session.wait_for("src/b.txt [+]")
    session.type(":w\r")
    session.wait_for("Saved 2 files")
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text().endswith("line 29\nsum = 1\nlast\n")
    # As in every file, iv ends the last line.
    assert (folder / "src" / "b.txt").read_text() == "first\nthe sum\n"


def test_what_somebody_types_ahead_is_for_all_files(iv, folder):
    (folder / "small.txt").write_text("old\n")
    # It arrives long after the other one.
    (folder / "large.txt").write_text("old\n" + "a line that nobody looks for\n" * 2_000_000)
    session = Session(iv, [], folder)
    session.type(":grep old small.txt large.txt\r")
    session.wait_for("large.txt:1")
    session.type(":cedit 0\r:%s/old/new/\r:w\r")
    session.wait_for("Saved 2 files")
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert (folder / "small.txt").read_text() == "new\n"
    with open(folder / "large.txt") as large:
        assert large.readline() == "new\n"


def test_takes_back_a_change_of_all_files(iv, folder):
    session = search(iv, folder)
    session.type(":%d\r")
    session.wait_until(lambda screen: "the total" not in screen.text(), "an empty text")
    session.type("u")
    session.wait_for("the total")
    session.wait_for("total = 1")
    session.type(":w\r:qa\r")
    assert session.exit_code() == 0
    assert (folder / "src" / "b.txt").read_text() == "first\nthe total"


def test_does_not_quit_with_unsaved_files(iv, folder):
    session = search(iv, folder)
    session.type(":%s/total/sum/\r:q\r")
    session.wait_for(":q!")
    session.type(":qa!\r")
    assert session.exit_code() == 0
    assert (folder / "src" / "b.txt").read_text() == "first\nthe total"


def test_follows_a_file_that_changes_elsewhere(iv, folder):
    session = search(iv, folder)
    (folder / "a.txt").write_text("new\n" * 50 + "line 28\nline 29\ntotal = 2\nlast\n")
    session.wait_for("total = 2")
    session.type("/total =\rA + 1\x1b:w\r")
    session.wait_for("Saved")
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text() == "new\n" * 50 + "line 28\nline 29\ntotal = 2 + 1\nlast\n"


def test_keeps_both_if_a_changed_file_changes_elsewhere(iv, folder):
    session = search(iv, folder)
    session.type("/total =\rA + mine\x1b")
    session.wait_for("+ mine")
    (folder / "a.txt").write_text("theirs\n")
    session.type(":w\r")
    session.wait_for("changed")
    assert (folder / "a.txt").read_text() == "theirs\n"
    session.wait_for("+ mine")
    session.type(":qa!\r")
    assert session.exit_code() == 0


def test_enter_goes_to_the_file(iv, folder):
    session = search(iv, folder)
    session.type("/total =\r\r")
    session.wait_for("30:1")
    session.wait_for("line 20")
    session.type("x:w\r")
    session.wait_for("Saved")
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert "\notal = 1\n" in (folder / "a.txt").read_text()


def test_brings_unsaved_files_back_after_a_crash(iv, folder):
    session = search(iv, folder)
    session.type(":%s/total/sum/\r")
    session.wait_for("src/b.txt [+]")
    # Copies for a crash are written when somebody stops typing.
    time.sleep(2)
    session.crash()
    session = Session(iv, ["src/b.txt"], folder)
    session.wait_for(":recover")
    session.type(":recover\r")
    session.wait_for("the sum")
    session.crash()
